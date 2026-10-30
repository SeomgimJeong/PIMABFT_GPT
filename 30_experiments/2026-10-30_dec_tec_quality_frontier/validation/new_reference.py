"""Independent exact arithmetic references for EXP-20261030-03 validation.

This module intentionally does not import the production code, its solver table,
its golden-output evaluator, or its random generator.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import isqrt, lcm


def coefficients(g, r):
    return tuple(tuple((i+1)**j for i in range(g)) for j in range(r))


def encode(data, r):
    return tuple(data)+tuple(sum((i+1)**j*x for i,x in enumerate(data)) for j in range(r))


def parity_matrix(g, r):
    return tuple(tuple((i+1)**j for i in range(g))+tuple(-int(a==j) for a in range(r))
                 for j in range(r))


def syndrome(values, g, r):
    return tuple(sum((i+1)**j*values[i] for i in range(g))-values[g+j] for j in range(r))


def rational_rank(matrix):
    rows=[list(map(Fraction,row)) for row in matrix]
    rank=0
    for column in range(len(rows[0]) if rows else 0):
        pivot=next((k for k in range(rank,len(rows)) if rows[k][column]),None)
        if pivot is None:
            continue
        rows[rank],rows[pivot]=rows[pivot],rows[rank]
        factor=rows[rank][column]
        rows[rank]=[x/factor for x in rows[rank]]
        for k in range(rank+1,len(rows)):
            if rows[k][column]:
                factor=rows[k][column]
                rows[k]=[x-factor*y for x,y in zip(rows[k],rows[rank])]
        rank+=1
        if rank==len(rows):
            break
    return rank


@lru_cache(None)
def elimination_maps(g, r, t):
    """Eliminate every equation while carrying its original RHS coefficient map.

    Production uses an adjugate of one selected invertible minor. This reference
    instead RREF-reduces the full rectangular augmented matrix over Fraction.
    Integer denominator maps are derived only after exact elimination.
    """
    h=parity_matrix(g,r)
    result=[]
    for size in range(1,t+1):
        for support in combinations(range(g+r),size):
            rows=[[Fraction(h[j][i]) for i in support]+[Fraction(int(a==j)) for a in range(r)]
                  for j in range(r)]
            for col in range(size):
                pivot=next(k for k in range(col,r) if rows[k][col])
                rows[col],rows[pivot]=rows[pivot],rows[col]
                scale=rows[col][col]
                rows[col]=[v/scale for v in rows[col]]
                for k in range(r):
                    if k!=col and rows[k][col]:
                        factor=rows[k][col]
                        rows[k]=[a-factor*b for a,b in zip(rows[k],rows[col])]
            maps=[]
            for row in rows:
                coeff=row[size:]
                denominator=lcm(*(v.denominator for v in coeff))
                maps.append((tuple(int(v*denominator) for v in coeff),denominator))
            result.append((support,tuple(maps)))
    return tuple(result)


@lru_cache(maxsize=32768)
def decode(values, g, r, t):
    values=tuple(values)
    s=syndrome(values,g,r)
    if not any(s):
        return "PASS",values,()
    for support,maps in elimination_maps(g,r,t):
        errors=[]
        for k,(coeff,denominator) in enumerate(maps):
            numerator=sum(a*b for a,b in zip(coeff,s))
            if k>=len(support):
                if numerator:
                    break
            elif numerator%denominator or numerator==0:
                break
            else:
                errors.append(numerator//denominator)
        else:
            out=list(values)
            for i,e in zip(support,errors):
                out[i]-=e
            assert not any(syndrome(out,g,r))
            return "CORRECTED",tuple(out),support
    return "DUE",None,()


def metric(output, gold):
    error=[a-b for a,b in zip(output,gold)]
    ss=sum(x*x for x in error)
    norm=sum(x*x for x in gold)
    return dict(error=error,error_squared=ss,gold_squared=norm,
                success1=(ss==0 if norm==0 else 10000*ss<=norm),
                success2=(ss==0 if norm==0 else 2500*ss<=norm),
                success3=(ss==0 if norm==0 else 10000*ss<=9*norm),
                exact=ss==0,Einf=max(map(abs,error),default=0),zero_reference=norm==0)


class LiteralRows:
    """Literal destructive cells: one fault is one sense and one three-cell write.

    Fault indices use executed MAJ order for a single fixed probe, independent of
    production semantic RNG. Each copy has a distinct address and all changed
    cells persist until a subsequent explicit write.
    """
    def __init__(self, sites=()):
        self.rows={}
        self.next_id=0
        self.sites=set(sites)
        self.counts=Counter()

    def put(self,v):
        key=self.next_id;self.next_id+=1
        self.rows[key]=int(v)&1
        self.counts["INIT"]+=1
        return key

    def copy(self,key):
        self.counts["COPY"]+=1
        return self.put(self.rows[key])

    def invert(self,key):
        self.counts["NOT"]+=1
        return self.put(1-self.rows[key])

    def majority(self,a,b,c):
        index=self.counts["MAJ"]
        self.counts["MAJ"]+=1
        value=int(self.rows[a]+self.rows[b]+self.rows[c]>=2)^int(index in self.sites)
        for key in (a,b,c):
            self.rows[key]=value
        return a

    def full_adder(self,a,b,c):
        neg=self.invert(c)
        carry=self.majority(self.copy(a),self.copy(b),self.copy(c))
        part=self.majority(self.copy(a),self.copy(b),self.copy(neg))
        result=self.majority(self.invert(carry),self.copy(part),self.copy(c))
        return result,carry

    def masked(self,coefficient,width,bit):
        a=[self.put((coefficient>>i)&1) for i in range(width)]
        b=self.put(bit);zero=self.put(0)
        return [self.majority(self.copy(v),self.copy(b),self.copy(zero)) for v in a]

    def signed(self,word):
        raw=sum(self.rows[k]<<i for i,k in enumerate(word))
        return raw-(1<<len(word)) if self.rows[word[-1]] else raw

    def add(self,left,right,width):
        def extend(word):
            return word[:]+[word[-1]]*max(0,width-len(word))
        a,b=extend(left),extend(right)
        carry=self.put(0);out=[]
        for i in range(width):
            value,carry=self.full_adder(a[i],b[i],carry)
            out.append(value)
        return out

    def add_carry(self,left,right,width,initial_carry):
        def extend(word):
            return word[:]+[word[-1]]*max(0,width-len(word))
        a,b=extend(left),extend(right)
        carry=self.put(initial_carry);out=[]
        for i in range(width):
            value,carry=self.full_adder(a[i],b[i],carry)
            out.append(value)
        return out

    def mask_from_source(self,source,bit,zero):
        return [self.majority(self.copy(v),self.copy(bit),self.copy(zero)) for v in source]

    def copy_extend(self,word,width):
        return [self.copy(word[min(i,len(word)-1)]) for i in range(width)]


def field_probe(spec):
    """Literal independent A/B/C field producer with explicit addressed cells.

    A: eight signed masked partials, eight full product-width adds, then fresh
       L-term accumulator (first product copied, later full accumulations).
    B: eight independent masked terms, healthy external signed merge.
    C: one bit plane, first copied and later real full-width additions.
    """
    architecture=spec["architecture"]
    coefficients=spec["coefficients"]
    xs=spec["x"]
    bits=spec["bits"]
    assert len(coefficients)==len(xs)>0
    assert all(-(1<<(bits-1))<=c<(1<<(bits-1)) for c in coefficients)
    assert all(-128<=x<=127 for x in xs)
    extra=(len(xs)-1).bit_length()
    machine=LiteralRows(spec.get("fault_sites",()))
    zero=machine.put(0)
    accumulator=None
    external=0
    for coefficient,x in zip(coefficients,xs):
        source=[machine.put((coefficient>>i)&1) for i in range(bits)]
        xb=[machine.put((x>>i)&1) for i in range(8)]
        if architecture=="full_product_segment":
            width=bits+8
            product=[machine.put(0) for _ in range(width)]
            for h in range(8):
                masked=machine.mask_from_source(source,xb[h],zero)
                term=[zero]*h+[masked[min(i,bits-1)] for i in range(width-h)]
                if h==7:
                    term=[machine.invert(v) for v in term]
                product=machine.add_carry(product,term,width,int(h==7))
            aw=bits+8+extra
            accumulator=machine.copy_extend(product,aw) if accumulator is None else machine.add(accumulator,product,aw)
        elif architecture=="bitplane_segment":
            h=spec.get("h",0)
            masked=machine.mask_from_source(source,xb[h],zero)
            aw=bits+extra
            accumulator=machine.copy_extend(masked,aw) if accumulator is None else machine.add(accumulator,masked,aw)
        elif architecture=="bitplane_external_productmerge":
            for h in range(8):
                masked=machine.mask_from_source(source,xb[h],zero)
                external+=(-128 if h==7 else 1<<h)*machine.signed(masked)
        else:
            raise ValueError(architecture)
    return dict(output=external if architecture=="bitplane_external_productmerge" else machine.signed(accumulator),
                counts=dict(machine.counts),injected=len(set(spec.get("fault_sites",()))))


def reference_contract_checks():
    """Checks on the independent evaluator itself, prior to backend comparison."""
    assert metric([99],[100])["success1"]
    assert not metric([98],[100])["success1"]
    assert metric([101],[100])["success1"]
    assert not metric([102],[100])["success1"]
    assert metric([0,0],[0,0])["success1"]
    assert not metric([1,0],[0,0])["success1"]
    assert metric([10,-10],[10,-10])["exact"]
    # Signed cancellation happens inside a coordinate, never between coordinates.
    assert metric([10+7-7],[10])["success1"]
    assert not metric([17,3],[10,10])["success1"]
    # Arbitrarily wide squares stay exact (well beyond signed128).
    assert metric([1<<100],[0])["error_squared"]==1<<200
    cases=0
    for abc in __import__("itertools").product((0,1),repeat=3):
        machine=LiteralRows((0,))
        ids=[machine.put(x) for x in abc]
        machine.majority(*ids)
        expected=1-int(sum(abc)>=2)
        assert [machine.rows[i] for i in ids]==[expected]*3
        assert machine.counts["MAJ"]==1
        cases+=1
    for abc in __import__("itertools").product((0,1),repeat=3):
        machine=LiteralRows()
        out,carry=machine.full_adder(*[machine.put(x) for x in abc])
        assert machine.rows[out]+2*machine.rows[carry]==sum(abc)
        assert machine.counts==Counter(MAJ=3,COPY=8,NOT=2,INIT=13)
        cases+=1
    return dict(status="PASS",literal_gate_truth_cases=cases,metric_tests="exact integer thresholds, zero reference, cancellation, arbitrary-width squares")
