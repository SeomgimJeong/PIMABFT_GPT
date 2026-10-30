"""Exact integer systematic symbol codes; small support decoder, no oracle input.

Primary C[a,i]=(i+1)**a. Every square data minor is generalized Vandermonde
at positive distinct locators, hence strictly positive (up to row/column order).
Expanding identity columns shows every r columns of [C|-I] independent.
The runtime solver is intentionally bounded to G<=8 for t>=2. Large moment
QEC is not silently handled by unbounded support enumeration.
"""
from functools import lru_cache
from itertools import combinations
from math import factorial


def determinant(matrix):
    """Independent fraction-free Bareiss determinant, including pivot swaps."""
    a=[list(map(int,row)) for row in matrix]
    n=len(a)
    if not n:
        return 1
    if any(len(row)!=n for row in a):
        raise ValueError("square matrix required")
    previous=1
    sign=1
    for k in range(n-1):
        if not a[k][k]:
            pivot=next((i for i in range(k+1,n) if a[i][k]),None)
            if pivot is None:
                return 0
            a[k],a[pivot]=a[pivot],a[k]
            sign=-sign
        pivot=a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                numerator=a[i][j]*pivot-a[i][k]*a[k][j]
                quotient,remainder=divmod(numerator,previous)
                if remainder:
                    raise ArithmeticError("Bareiss exact division")
                a[i][j]=quotient
            a[i][k]=0
        previous=pivot
    return sign*a[-1][-1]


@lru_cache(None)
def columns(G,r):
    if G<1 or r<1:
        raise ValueError("positive G/r")
    return tuple(tuple((i+1)**a for a in range(r)) for i in range(G))+tuple(
        tuple(-int(a==j) for a in range(r)) for j in range(r))


def encode(data,r):
    G=len(data)
    return list(data)+[sum((i+1)**a*value for i,value in enumerate(data)) for a in range(r)]


def syndrome(received,G,r):
    if len(received)!=G+r:
        raise ValueError("whole augmented codeword required")
    return tuple(sum((i+1)**a*received[i] for i in range(G))-received[G+a] for a in range(r))


def _inverse_numerators(matrix):
    n=len(matrix)
    d=determinant(matrix)
    if not d:
        return None
    # adj(A)[i,j] = cofactor(A)[j,i].
    adj=tuple(tuple((-1)**(i+j)*determinant([
        [matrix[ii][jj] for jj in range(n) if jj!=i] for ii in range(n) if ii!=j])
        for j in range(n)) for i in range(n))
    return adj,d


@lru_cache(maxsize=16)
def support_solvers(G,r,t):
    if t<1 or t>4 or r<2*t:
        raise ValueError("t=1..4 and r>=2t required")
    if G>8 and t>1:
        raise ValueError("MOMENT_LARGE_G_DECODER_BLOCKED: small support decoder is bounded to G<=8")
    h=columns(G,r)
    result=[]
    for size in range(1,t+1):
        for support in combinations(range(G+r),size):
            for pivot_rows in combinations(range(r),size):
                inverse=_inverse_numerators([[h[j][a] for j in support] for a in pivot_rows])
                if inverse is not None:
                    adj,d=inverse
                    result.append((support,pivot_rows,adj,d))
                    break
            else:
                raise AssertionError("dependent supported columns")
    return tuple(result)


def decode(received,G,r,t):
    """Return status/published/changed_indices; no gold/fault labels accepted."""
    values=list(map(int,received))
    s=syndrome(values,G,r)
    if not any(s):
        return "PASS",values,()
    h=columns(G,r)
    for support,pivots,adj,d in support_solvers(G,r,t):
        error=[]
        for row in adj:
            q,rem=divmod(sum(a*s[b] for a,b in zip(row,pivots)),d)
            if rem or not q:
                break
            error.append(q)
        else:
            if all(sum(h[j][a]*e for j,e in zip(support,error))==s[a] for a in range(r)):
                restored=values[:]
                for j,e in zip(support,error):
                    restored[j]-=e
                assert not any(syndrome(restored,G,r))
                return "CORRECTED",restored,support
    return "DUE",None,()


def source_widths(G,r,weight_bits=8):
    minimum=-(1<<(weight_bits-1))
    maximum=(1<<(weight_bits-1))-1
    widths=[weight_bits]*G
    bounds=[(minimum,maximum)]*G
    for a in range(r):
        low=sum(minimum*(i+1)**a for i in range(G))
        high=sum(maximum*(i+1)**a for i in range(G))
        bits=1
        while low<-(1<<(bits-1)) or high>=(1<<(bits-1)):
            bits+=1
        widths.append(bits)
        bounds.append((low,high))
    return widths,bounds


def proof_receipt(G,r,t,exhaustive=True):
    h=columns(G,r)
    checks=0
    if exhaustive:
        for selected in combinations(range(G+r),2*t):
            # H has r rows; full square only when r=2t. For r>2t, find a
            # nonzero minor rather than falsely requiring first rows invertible.
            if r==2*t:
                assert determinant([[h[j][a] for j in selected] for a in range(r)])
            else:
                assert any(determinant([[h[j][a] for j in selected] for a in rows])
                           for rows in combinations(range(r),2*t))
            checks+=1
    widths,bounds=source_widths(G,r)
    return dict(G=G,r=r,t=t,C="positive_integer_moments",H="[C|-I]",
                proof="identity expansion reduces all maximal minors to generalized Vandermonde at distinct positive integer nodes",
                exact_minors_checked=checks,source_signed_bits=widths,source_bounds=bounds,
                decoder="cached exact support solvers; bounded G<=8 for t>=2",
                large_G_status="BLOCKED for moment DEC/TEC/QEC; SEC has direct singleton solver")

