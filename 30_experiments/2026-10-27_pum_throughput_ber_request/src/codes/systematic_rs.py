"""Optional scalable integer RS code, explicitly DIFFERENT from moment C.

Data are polynomial evaluations at 1..G, checks at G+1..G+r. Integer Lagrange
coefficients hold because all these nodes are consecutive integers. The code's
GRS parity-check weights are (-1)**(n-1-i)*binom(n-1,i). Exact rational
Berlekamp-Massey locates up to t errors; amplitudes are solved in Q, required
integral in the original raw coordinates, then all actual integer checks rerun.

No finite-field residue is substituted for original integer correction. This
alternative often costs MORE coefficient width than moment C, and is not a
claim that the large moment decoder or native timing has been implemented.
"""
from fractions import Fraction
from functools import lru_cache
from math import comb


@lru_cache(None)
def coefficients(G,r):
    return tuple(tuple((-1)**(G-i)*comb(x-1,i-1)*comb(x-i-1,G-i) for i in range(1,G+1))
                 for x in range(G+1,G+r+1))


def encode(data,r):
    return list(data)+[sum(a*b for a,b in zip(row,data)) for row in coefficients(len(data),r)]


@lru_cache(None)
def weights(n):
    return tuple((-1)**(n-1-i)*comb(n-1,i) for i in range(n))


def syndrome(received,G,r):
    if len(received)!=G+r:
        raise ValueError("complete codeword required")
    weighted=[w*v for w,v in zip(weights(G+r),received)]
    return tuple(sum(v*(i+1)**a for i,v in enumerate(weighted)) for a in range(r))


def _recurrence(sequence):
    C=[Fraction(1)]
    B=[Fraction(1)]
    length=0
    shift=1
    previous=Fraction(1)
    for n,value in enumerate(sequence):
        discrepancy=Fraction(value)+sum(C[i]*sequence[n-i] for i in range(1,length+1))
        if discrepancy==0:
            shift+=1
            continue
        before=C[:]
        ratio=discrepancy/previous
        C += [Fraction(0)]*max(0,len(B)+shift-len(C))
        for i,v in enumerate(B):
            C[i+shift]-=ratio*v
        if 2*length<=n:
            length=n+1-length
            B=before
            previous=discrepancy
            shift=1
        else:
            shift+=1
    return length,C[:length+1]


def _solve(locations,s):
    n=len(locations)
    a=[[Fraction((j+1)**k) for j in locations]+[Fraction(s[k])] for k in range(n)]
    for column in range(n):
        pivot=next((i for i in range(column,n) if a[i][column]),None)
        if pivot is None:
            return None
        a[column],a[pivot]=a[pivot],a[column]
        scale=a[column][column]
        a[column]=[v/scale for v in a[column]]
        for i in range(n):
            if i!=column:
                scale=a[i][column]
                a[i]=[v-scale*w for v,w in zip(a[i],a[column])]
    return [a[i][-1] for i in range(n)]


def decode(received,G,r,t):
    values=list(map(int,received))
    if r<2*t or not 1<=t<=4:
        raise ValueError("r>=2t and t1..4 required")
    s=syndrome(values,G,r)
    if not any(s):
        return "PASS",values,()
    length,C=_recurrence(s)
    if not 1<=length<=t:
        return "DUE",None,()
    roots=[]
    for j in range(G+r):
        x=j+1
        value=Fraction(0)
        for c in C:
            value=value*x+c
        if not value:
            roots.append(j)
    if len(roots)!=length:
        return "DUE",None,()
    amplitudes=_solve(roots,s)
    restored=values[:]
    for j,amplitude in zip(roots,amplitudes):
        error=amplitude/weights(G+r)[j]
        if error.denominator!=1 or error==0:
            return "DUE",None,()
        restored[j]-=int(error)
    if any(syndrome(restored,G,r)) or encode(restored[:G],r)!=restored:
        return "DUE",None,()
    return "CORRECTED",restored,tuple(roots)


def source_widths(G,r,weight_bits=8):
    minimum=-(1<<(weight_bits-1))
    maximum=(1<<(weight_bits-1))-1
    widths=[weight_bits]*G
    bounds=[(minimum,maximum)]*G
    for row in coefficients(G,r):
        low=sum(min(a*minimum,a*maximum) for a in row)
        high=sum(max(a*minimum,a*maximum) for a in row)
        bits=1
        while low<-(1<<(bits-1)) or high>=(1<<(bits-1)):
            bits+=1
        widths.append(bits)
        bounds.append((low,high))
    return widths,bounds
