"""Executable conservative C2M AND/OR -> FR -> ECC -> reencode adapter.

Rows hold 128 payload columns plus extended Hamming parity columns. The
complementary and FR computations run on the entire encoded rows. An AP result
is sensed once and is written consistently to its three scratch rows. The bank
ECC checker and bank nonlinear encoder are protected, as declared in the plan.
This is a generic protection port, not the paper's optimized Johnson-counter
microprogram or a claim of optimal RCA+ECC cost.
"""
from collections import Counter
from functools import lru_cache
import math
import random


class DUE(RuntimeError):
    pass


class ExtendedHamming:
    def __init__(self,payload_bits=128):
        self.k=payload_bits
        self.r=0
        while (1<<self.r)<self.k+self.r+1:
            self.r+=1
        self.n=self.k+self.r+1
        self.positions=tuple(i for i in range(1,self.k+self.r+1) if i&(i-1))
        assert len(self.positions)==self.k
        self.payload_mask=(1<<self.k)-1
        self.mask=(1<<self.n)-1
        self.check_masks=tuple(sum(1<<i for i in range(1,self.n) if i&(1<<a)) for a in range(self.r))

    @lru_cache(maxsize=65536)
    def encode(self,payload):
        assert 0<=payload<=self.payload_mask
        word=sum(((payload>>a)&1)<<pos for a,pos in enumerate(self.positions))
        for a,mask in enumerate(self.check_masks):
            word|=((word&mask).bit_count()&1)<<(1<<a)
        word|=word.bit_count()&1
        assert self.syndrome(word)==(0,0)
        return word

    @lru_cache(maxsize=65536)
    def payload(self,word):
        return sum(((word>>pos)&1)<<a for a,pos in enumerate(self.positions))

    @lru_cache(maxsize=65536)
    def syndrome(self,word):
        assert 0<=word<=self.mask
        syndrome=sum(((word&mask).bit_count()&1)<<a for a,mask in enumerate(self.check_masks))
        return syndrome,word.bit_count()&1

    @lru_cache(maxsize=65536)
    def invert(self,word):
        # Valid nonlinear consumers need parity(P(~a))=P(a)^P(all ones),
        # not a blind complement of every encoded bit.
        return word^self.encode(self.payload_mask)


class Faults:
    """Cell opportunities counted at actual destructive MAJ sense results."""
    def __init__(self,p=0.,seed=1,positions=(),paper_informed=False):
        assert 0<=p<=1
        self.p=p
        self.rng=random.Random(seed)
        self.positions=sorted(positions)
        self.pos=0
        self.N=0
        self.F=0
        self.paper_informed=paper_informed
        self.next=self._gap() if p else None

    def _gap(self):
        if self.p==1:return 0
        return int(math.log1p(-self.rng.random())/math.log1p(-self.p))

    def apply(self,value,width,a,b,c):
        end=self.N+width
        flip=0
        if self.p:
            while self.next<end:
                flip^=1<<(self.next-self.N)
                self.next+=1+self._gap()
        else:
            while self.pos<len(self.positions) and self.positions[self.pos]<end:
                at=self.positions[self.pos]
                assert at>=self.N
                flip^=1<<(at-self.N)
                self.pos+=1
        if self.paper_informed:
            # Paper-informed sensitivity only: uniform 000/111 sensing is
            # taken as fault-free. This state-dependent path uses direct MC.
            uniform=(a&b&c)|(~a&~b&~c)
            flip&=~uniform&((1<<width)-1)
        self.F+=flip.bit_count()
        self.N=end
        return value^flip


class RawRows:
    def __init__(self,columns,faults=None,keep_trace=False):
        self.columns=columns
        self.mask=(1<<columns)-1
        self.faults=faults or Faults()
        self.counts=Counter()
        self.trace=[] if keep_trace else None
        self.nextrow=0

    def copy(self,value):
        self.counts['COPY']+=1
        self.counts['AAP']+=1
        return value

    def invert(self,value):
        self.counts['NOT']+=1
        self.counts['AAP']+=2
        return value^self.mask

    def majority(self,a,b,c):
        value=(a&b)|(a&c)|(b&c)
        sensed=self.faults.apply(value,self.columns,a,b,c)
        scratch=[a,b,c]
        scratch[:]=[sensed]*3
        assert scratch[0]==scratch[1]==scratch[2]
        self.counts['MAJ']+=1
        self.counts['AP']+=1
        if self.trace is not None:
            self.trace.append(dict(op='MAJ_DESTRUCTIVE',before=[a,b,c],after=scratch[:],
                                   N_end=self.faults.N,scratch_rows=list(range(self.nextrow,self.nextrow+3))))
        self.nextrow+=3
        return sensed

    def constant(self,bit):
        self.counts['INIT']+=1
        return self.mask if bit else 0


class C2MRows:
    def __init__(self,codec=None,faults=None,h=1,max_retries=3,keep_trace=False):
        self.codec=codec or ExtendedHamming()
        self.raw=RawRows(self.codec.n,faults,keep_trace)
        self.h=h
        self.max_retries=max_retries
        self.counts=Counter()
        self.records=[]
        self.columns=self.codec.k
        self.mask=self.codec.payload_mask

    @property
    def faults(self):return self.raw.faults

    def constant(self,bit):
        self.counts['INIT']+=1
        return self.codec.encode(self.mask if bit else 0)

    def copy(self,word):
        assert self.codec.syndrome(word)==(0,0)
        self.counts['COPY']+=1
        return self.raw.copy(word)

    def invert(self,word):
        assert self.codec.syndrome(word)==(0,0)
        self.counts['NOT']+=1
        self.raw.counts['NOT']+=1
        self.raw.counts['AAP']+=2
        self.counts['parity_linear_updates']+=self.codec.r+1
        result=self.codec.invert(word)
        assert self.codec.syndrome(result)==(0,0)
        return result

    def _sense(self,a,b,c):
        return self.raw.majority(self.raw.copy(a),self.raw.copy(b),self.raw.copy(c))

    def pair(self,a,b,targets=('and','or')):
        assert self.codec.syndrome(a)==self.codec.syndrome(b)==(0,0)
        self.counts['paired_macros']+=1
        retained=(a,b)
        self.counts['checkpoint_save_bits']+=2*self.codec.n
        for attempt in range(self.max_retries+1):
            a,b=retained
            # Intermediate rows are intentionally not valid encodings.
            u=self._sense(a,b,0)
            v=self._sense(a,b,self.codec.mask)
            detected=False
            checks=[]
            for _ in range(self.h):
                not_u=self.raw.invert(u)
                fr=self._sense(v,not_u,0)
                syndrome=self.codec.syndrome(fr)
                self.counts['ECC_checks']+=1
                self.counts['gather_read_bytes']+=(self.codec.n+7)//8
                checks.append(syndrome)
                detected|=syndrome!=(0,0)
            if self.raw.trace is not None:
                self.records.append(dict(attempt=attempt,inputs=[a,b],IR2_and=u,IR1_or=v,
                    checks=checks,detected=detected,N=self.faults.N,F=self.faults.F))
            if detected:
                self.counts['detections']+=1
                if attempt==self.max_retries:raise DUE('C2M macro replay budget exhausted')
                self.counts['retries']+=1
                self.counts['checkpoint_restore_bits']+=2*self.codec.n
                continue
            # Reencode actual target payload, including an undetected wrong
            # payload. No golden value is used by the runtime adapter.
            outputs={}
            for target in targets:
                payload=self.codec.payload(u if target=='and' else v)
                outputs[target]=self.codec.encode(payload)
                self.counts['ECC_encodes']+=1
                self.counts['gather_read_bytes']+=(self.codec.k+7)//8
                self.counts['parity_write_bits']+=self.codec.r+1
            self.counts['macro_commits']+=1
            return outputs
        raise AssertionError('unreachable')

    def majority(self,a,b,c):
        self.counts['logical_MAJ']+=1
        uv=self.pair(a,b)
        w=self.pair(c,uv['or'],('and',))['and']
        return self.pair(uv['and'],w,('or',))['or']


def add(machine,a,b,width,carry=None):
    carry=machine.constant(0) if carry is None else carry
    result=[]
    for i in range(width):
        ai,bi=a[i],b[i]
        nc=machine.invert(carry)
        co=machine.majority(machine.copy(ai),machine.copy(bi),machine.copy(carry))
        temp=machine.majority(machine.copy(ai),machine.copy(bi),machine.copy(nc))
        so=machine.majority(machine.invert(co),machine.copy(temp),machine.copy(carry))
        result.append(so)
        carry=co
    return result


def pack_values(values,width,codec=None):
    raw=[sum(((v%(1<<width)>>bit)&1)<<col for col,v in enumerate(values)) for bit in range(width)]
    return [codec.encode(v) for v in raw] if codec else raw


def unpack_values(rows,width,columns,codec=None):
    raw=[codec.payload(v) for v in rows] if codec else rows
    values=[sum(((raw[b]>>i)&1)<<b for b in range(width)) for i in range(columns)]
    return [v-(1<<width) if v>>(width-1) else v for v in values]


def dot_rows(machine,coefficients,x,source_width):
    """Signed full-width n-by8 product, then full-width checkpoint sum."""
    assert len(coefficients)==len(x)>0
    m=len(coefficients[0])
    assert all(len(row)==m for row in coefficients)
    product_width=source_width+8
    accwidth=product_width+(len(x)-1).bit_length()
    zero=machine.constant(0)
    one=machine.constant(1)
    accumulator=[zero]*accwidth
    codec=machine.codec if isinstance(machine,C2MRows) else None
    for values,xv in zip(coefficients,x):
        assert all(-(1<<(source_width-1))<=v<(1<<(source_width-1)) for v in values)
        assert -128<=xv<=127
        coeff=pack_values(values,source_width,codec)
        for xb in range(8):
            broadcast=one if ((xv%256)>>xb)&1 else zero
            masked=[machine.majority(machine.copy(v),machine.copy(broadcast),machine.copy(zero)) for v in coeff]
            partial=[zero]*xb+masked+[masked[-1]]*(accwidth-source_width-xb)
            if xb==7:
                partial=[machine.invert(v) for v in partial]
            accumulator=add(machine,accumulator,partial,accwidth,one if xb==7 else zero)
    return unpack_values(accumulator,accwidth,m,codec),accwidth
