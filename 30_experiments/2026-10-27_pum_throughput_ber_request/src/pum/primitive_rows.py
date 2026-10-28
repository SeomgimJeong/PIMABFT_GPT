"""Literal destructive one-column row interpreter used as a small oracle."""
from collections import Counter


class DestructiveRows:
    def __init__(self,fault_sites=(),keep_trace=False):
        self.rows={}
        self.next_id=0
        self.counts=Counter()
        self.fault_sites=set(fault_sites)
        self.trace=[] if keep_trace else None

    def put(self,value):
        key=self.next_id
        self.next_id+=1
        self.rows[key]=int(value)&1
        self.counts["INIT"]+=1
        return key

    def copy(self,key):
        self.counts["COPY"]+=1
        result=self.put(self.rows[key])
        return result

    def invert(self,key):
        self.counts["NOT"]+=1
        return self.put(1-self.rows[key])

    def majority(self,a,b,c):
        site=self.counts["MAJ"]
        self.counts["MAJ"]+=1
        before=(self.rows[a],self.rows[b],self.rows[c])
        sensed=int(sum(before)>=2)
        faulty=site in self.fault_sites
        sensed^=int(faulty)
        for key in (a,b,c):
            self.rows[key]=sensed
        if self.trace is not None:
            self.trace.append(dict(site=site,rows=(a,b,c),before=before,faulty=faulty,after=sensed))
        return a

    def full_adder(self,a,b,c):
        nc=self.invert(c)
        carry=self.majority(self.copy(a),self.copy(b),self.copy(c))
        temp=self.majority(self.copy(a),self.copy(b),self.copy(nc))
        result=self.majority(self.invert(carry),self.copy(temp),self.copy(c))
        return result,carry

    def dot(self,coefficients,x,bits):
        if not coefficients or len(coefficients)!=len(x):
            raise ValueError("nonempty aligned dot")
        width=bits+8+(len(x)-1).bit_length()
        zero=self.put(0)
        accumulator=[self.put(0) for _ in range(width)]
        for coefficient,value in zip(coefficients,x):
            if not -(1<<(bits-1))<=coefficient<(1<<(bits-1)) or not -128<=value<=127:
                raise ValueError("source signed representation")
            source=[self.put((coefficient>>i)&1) for i in range(bits)]
            xb=[self.put((value>>i)&1) for i in range(8)]
            for shift,mask in enumerate(xb):
                masked=[self.majority(self.copy(bit),self.copy(mask),self.copy(zero)) for bit in source]
                term=[zero]*shift+[masked[min(i,bits-1)] for i in range(width-shift)]
                if shift==7:
                    term=[self.invert(bit) for bit in term]
                carry=self.put(int(shift==7))
                fresh=[]
                for left,right in zip(accumulator,term):
                    result,carry=self.full_adder(left,right,carry)
                    fresh.append(result)
                accumulator=fresh
        raw=sum(self.rows[key]<<i for i,key in enumerate(accumulator))
        return raw-(1<<width) if raw&(1<<(width-1)) else raw


def dot_counts(bits,terms):
    width=bits+8+(terms-1).bit_length()
    return dict(MAJ=terms*8*(bits+3*width),NOT=terms*(16*width+width),
                COPY=terms*8*(3*bits+8*width),accumulator_bits=width,
                source_bits=bits,product_bits=bits+8,
                scratch_peak_bits_bound=4*width+2*bits+32)
