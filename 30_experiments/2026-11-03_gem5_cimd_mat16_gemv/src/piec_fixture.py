"""Portable signed integer fixtures. Host generation/reference, never ROI work."""
from __future__ import annotations
import hashlib
import json
import mmap
from pathlib import Path
import struct

K=((1,-1,-1,-1),(1,2,-2,1),(3,-2,1,2),(2,2,-3,-1))
SOURCE_BITS=(8,8,8,8,10,11,11,11)
MASK64=(1<<64)-1

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def object_hash(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def signed(value):return value if value<128 else value-256

def splitmix64(value):
    z=(value+0x9e3779b97f4a7c15)&MASK64
    z=((z^(z>>30))*0xbf58476d1ce4e5b9)&MASK64
    z=((z^(z>>27))*0x94d049bb133111eb)&MASK64
    return z^(z>>31)

def generate(output,M=4096,N=4096,family='fullrange',seed=20261103):
    if M<1 or N<1 or family not in ('fullrange','cancellation','negative_edge','tail'):
        raise ValueError('positive dimensions and a declared fixture family required')
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    edges=(-128,-1,0,1,127)
    x=bytearray(N)
    for k in range(N):
        if family=='negative_edge':value=edges[k%len(edges)]
        elif family=='cancellation':value=signed(splitmix64(seed^0x58585858^(k//2))&255) if k+1<N or k%2 else 0
        else:value=signed(splitmix64(seed^0x58585858^k)&255)
        x[k]=value&255
    (out/'x.i8').write_bytes(x)
    with (out/'W.i8').open('wb') as stream,(out/'golden.i64le').open('wb') as gold:
        for i in range(M):
            row=bytearray(N)
            for k in range(N):
                if family=='negative_edge':value=edges[(i+2*k)%len(edges)]
                elif family=='cancellation':
                    value=signed(splitmix64(seed^0x57575757^(i*N+k//2))&255)
                    if value==-128:value=-127
                    if k%2:value=-value
                    if k==N-1 and N%2:value=0
                else:value=signed(splitmix64(seed^0x57575757^(i*N+k))&255)
                row[k]=value&255
            stream.write(row)
            value=sum(signed(w)*signed(v) for w,v in zip(row,x))
            gold.write(struct.pack('<q',value))
    extrema=[[None,None] for _ in range(4)]
    with (out/'W.i8').open('rb') as stream,(out/'R.i16le').open('wb') as result:
        W=mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ)
        try:
            for group in range((M+3)//4):
                for role,coefficients in enumerate(K):
                    for k in range(N):
                        value=sum(c*signed(W[(4*group+j)*N+k]) for j,c in enumerate(coefficients) if 4*group+j<M)
                        bits=SOURCE_BITS[role+4]
                        assert -(1<<(bits-1))<=value<(1<<(bits-1))
                        result.write(struct.pack('<h',value))
                        extrema[role][0]=value if extrema[role][0] is None else min(extrema[role][0],value)
                        extrema[role][1]=value if extrema[role][1] is None else max(extrema[role][1],value)
        finally:W.close()
    records={name:dict(bytes=(out/name).stat().st_size,sha256=sha(out/name))
             for name in ('W.i8','x.i8','R.i16le','golden.i64le')}
    manifest=dict(schema='piec_portable_fixture_v1',scope='HOST_INPUT_PREPROCESS_AND_INDEPENDENT_GOLD_ONLY',
        M=M,N=N,g=4,groups=(M+3)//4,family=family,seed=seed,
        RNG='splitmix64-counter-v1; uint64 masked arithmetic; low8bits two-complement signed',
        domains=dict(W='seed XOR0x57575757 XOR(row*N+column)',x='seed XOR0x58585858 XORcolumn'),
        endianness='little',W=dict(file='W.i8',dtype='int8',shape=[M,N],layout='row_major'),
        x=dict(file='x.i8',dtype='int8',shape=[N]),
        R=dict(file='R.i16le',dtype='signed_int16_little_endian',shape=[(M+3)//4,4,N],layout='group_check_column'),
        golden=dict(file='golden.i64le',dtype='signed_int64_little_endian',shape=[M]),
        K=K,matrix_sha256=object_hash(K),source_role_bits=SOURCE_BITS,observed_CHECK_extrema=extrema,
        source_useful_packed_bits=M*N*8+((M+3)//4)*N*sum(SOURCE_BITS[4:]),
        typed_backing_bytes=records['W.i8']['bytes']+records['R.i16le']['bytes'],
        valid_outputs=M,padded_group_roles=((M+3)//4)*4-M,files=records)
    (out/'fixture_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    validate(out)
    return manifest

def validate(output):
    out=Path(output);m=json.loads((out/'fixture_manifest.json').read_text());M,N=m['M'],m['N']
    assert m['matrix_sha256']==object_hash(K)
    for name,record in m['files'].items():assert (out/name).stat().st_size==record['bytes'] and sha(out/name)==record['sha256']
    assert (out/'W.i8').stat().st_size==M*N and (out/'x.i8').stat().st_size==N
    x=[signed(v) for v in (out/'x.i8').read_bytes()]
    with (out/'W.i8').open('rb') as wstream,(out/'R.i16le').open('rb') as rstream:
        W=mmap.mmap(wstream.fileno(),0,access=mmap.ACCESS_READ);R=mmap.mmap(rstream.fileno(),0,access=mmap.ACCESS_READ)
        try:
            golden=[]
            for i in range(M):golden.append(sum(signed(W[i*N+k])*x[k] for k in range(N)))
            expected=list(struct.unpack('<'+'q'*M,(out/'golden.i64le').read_bytes()))
            assert golden==expected,'independent row dot mismatch'
            for group in range((M+3)//4):
                checkdots=[]
                for role in range(4):
                    total=0
                    for k in range(N):
                        value=struct.unpack_from('<h',R,((group*4+role)*N+k)*2)[0]
                        intended=sum(K[role][j]*signed(W[(group*4+j)*N+k]) for j in range(4) if group*4+j<M)
                        assert value==intended,'stored R differs from KW'
                        total+=value*x[k]
                    checkdots.append(total)
                expectedchecks=[sum(K[a][j]*golden[group*4+j] for j in range(4) if group*4+j<M) for a in range(4)]
                assert checkdots==expectedchecks,'R*x versus K*(W*x) mismatch'
        finally:W.close();R.close()
    return dict(status='PASS_PORTABLE_INPUT_AND_INDEPENDENT_GOLD',M=M,N=N,files=len(m['files']),new_MC_samples=0,native_gem5=False)
