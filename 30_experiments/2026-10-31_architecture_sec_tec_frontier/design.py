"""Declared code/width/cost models and conservative IID candidate bounds.

These are not MC success probabilities or physical CS-1/CS-2 calibration.
"""
from decimal import Decimal, getcontext
from itertools import combinations
from math import comb, ceil
getcontext().prec=65

COMPACT={
2:[[1,1],[1,-1],[1,2],[1,-2],[2,1],[2,-1]],
4:[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1],[2,-3,-1,1],[2,1,2,-3]],
8:[[1,-1,-1,-1,-6,4,-6,2],[1,2,-2,1,3,-3,-5,6],[3,-2,1,2,4,6,-5,2],
   [2,2,-3,-1,1,5,2,3],[2,-3,-1,1,-5,2,4,-6],[2,1,2,-3,5,-1,-6,-5]]}

def coefficients(g,t):
    if g<2 or g%2 or t not in (1,3):raise ValueError('even g>=2; SEC or TEC')
    if t==1:return [[1]*g,list(range(-g//2,0))+list(range(1,g//2+1))]
    return COMPACT.get(g,[[i**a for i in range(1,g+1)] for a in range(6)])

def determinant(a):
    a=[list(map(int,r)) for r in a];n=len(a)
    if not n:return 1
    prior=1;sign=1
    for k in range(n-1):
        if not a[k][k]:
            p=next((i for i in range(k+1,n) if a[i][k]),None)
            if p is None:return 0
            a[k],a[p]=a[p],a[k];sign=-sign
        pivot=a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                q,r=divmod(a[i][j]*pivot-a[i][k]*a[k][j],prior)
                assert r==0;a[i][j]=q
            a[i][k]=0
        prior=pivot
    return sign*a[-1][-1]

def bits(lo,hi):
    b=1
    while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
    return b

def widths(g,t):
    K=coefficients(g,t)
    return [8]*g+[bits(sum(c*(-128 if c>0 else 127) for c in row),
                         sum(c*(127 if c>0 else -128) for c in row)) for row in K]

def tree_exposure(b,L):
    if L<1 or L&(L-1):raise ValueError('power-of-two L')
    return L*(29*b+21)+sum((L>>h)*3*(b+8+h) for h in range(1,L.bit_length()))

def exact_lower(g,t,L,p,M=4096,N=4096):
    """All roles with ANY MAJ fault are pessimistically deemed corrupted."""
    if M%g or N%L:raise ValueError('bound currently divisible geometry only')
    z=[Decimal(1)];p=Decimal(str(p))
    for b in widths(g,t):
        q=1-(1-p)**tree_exposure(b,L);n=[Decimal(0)]*(len(z)+1)
        for k,v in enumerate(z):n[k]+=v*(1-q);n[k+1]+=v*q
        z=n
    tail=sum(z[t+1:]);K=M*N//(g*L)
    return dict(tuple_exposure_tail=str(tail),whole_exact_sufficient_lower=str((1-tail)**K),
                scope='fresh full-Wx tree blocks; healthy external final merge; IID only')

def costs(g,t,L,B=128,M=4096,N=4096):
    if M%g or N%L or N%B:raise ValueError('divisible geometry required')
    bs=widths(g,t);r=2*t;calls=M*N//(g*L);level=(L-1).bit_length()
    result=dict(g=g,t=t,L=L,source_bits=bs,
      full_Wx_tree_MAJ=calls*sum(tree_exposure(b,L) for b in bs),
      full_Wx_capture_field_bytes=calls*sum((b+8+level+7)//8 for b in bs),
      checks=calls,normal_coefficient_terms=calls*g*r,
      checksum_source_packed_bytes=sum(bs[g:])*M*N//(g*8),
      full_Wx_external_data_merges=M*N//L)
    # MVDRAM style full-integer R=KW bit decomposition; reconstruct then decode.
    u=8+(B-1).bit_length();tiles=M*N//(g*B)
    result['mvdram_B_model']=dict(B=B,binary_partial_bits=u,
      logical_binary_columns=sum(bs)*(M//g),
      ideal_packed_capture_bytes=sum(bs)*u*tiles//8,
      rowwise_role_byte_rounded_bytes=sum((b+7)//8 for b in bs)*u*tiles,
      binary_partial_materialized_bytes=sum(bs)*((u+7)//8)*tiles,
      rowwise_external_weighted_terms=u*(g+r)*tiles,
      note='B fixes capture; L affects decisions only when L>=B and divisible by B; no native timing claim')
    return result

def validate_codes():
    out=[]
    for t in (1,3):
        for g in ([2,4,8,16,32] if t==1 else [2,4,8]):
            a=coefficients(g,t);r=2*t;n=0
            for k in range(1,min(g,r)+1):
                for rs in combinations(range(r),k):
                    for cs in combinations(range(g),k):
                        assert determinant([[a[i][j] for j in cs] for i in rs]);n+=1
            out.append(dict(g=g,t=t,all_square_data_minors=n,status='PASS',source_bits=widths(g,t)))
    return out

if __name__=='__main__':
    import json
    print(json.dumps(dict(codes=validate_codes(),
      costs=[costs(g,t,128) for g,t in [(4,1),(4,3),(16,1)]],
      notes=['TEC g16/g32 uses mathematical positive-moment code, runtime arithmetic/decoder still requires validation.',
             'Sufficient lower bounds below .99 are not failure predictions.']),indent=2))
