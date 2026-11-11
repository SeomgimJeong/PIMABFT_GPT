#!/usr/bin/env python3
"""Prove minimum leaf widths from canonical signed32 input intervals.

The bounds are exact because each linear term uses a distinct independent
DATA input. Randomized modulo-compressor checks are additional sanity tests;
the interval arithmetic establishes the finite-width contract independently.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]
LO,HI=-(1<<31),(1<<31)-1


def bounds(coefficients):
    return [sum(c*(LO if c>=0 else HI) for c in coefficients),
            sum(c*(HI if c>=0 else LO) for c in coefficients)]


def width(interval):
    for n in range(1,65):
        if -(1<<(n-1))<=interval[0]<=interval[1]<(1<<(n-1)): return n
    raise AssertionError(interval)


def terms(value,coefficient,mask):
    first=value<<({1:0,2:1,3:1,4:2,5:2,6:2,7:3,8:3}[coefficient])
    second=value if coefficient in (3,5) else value<<1 if coefficient==6 else ~value if coefficient==7 else 0
    return first&mask,second&mask,int(coefficient==7)


def reduce5(values,mask):
    x0,x1,x2,x3,x4=values
    a0=(x0^x1^x2)&mask
    a1=(((x0&x1)|(x0&x2)|(x1&x2))<<1)&mask
    b0=(a0^a1^x3)&mask
    b1=(((a0&a1)|(a0&x3)|(a1&x3))<<1)&mask
    u=(b0^b1^x4)&mask
    v=(((b0&b1)|(b0&x4)|(b1&x4))<<1)&mask
    return (u+v)&mask


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--seed',type=int,default=20261111)
    args=parser.parse_args()
    anchors=json.loads((ROOT/'coefficients.json').read_text())['anchors']
    rng=random.Random(args.seed)
    report=[];checks=0
    for k in range(15):
        a0,b0=anchors[2*k];a1,b1=anchors[2*k+1]
        for axis,c0,c1 in ((0,a0,a1),(1,b0,b1)):
            coefficients=[c0,c0,c1,c1] if axis==0 else [c0,-c0,c1,-c1]
            interval=bounds(coefficients)
            # ceil(log2(2*(c0+c1))) for a positive integer.
            rtl_width=32+(2*(c0+c1)-1).bit_length()
            assert rtl_width==width(interval),(k,axis,rtl_width,interval)
            mask=(1<<rtl_width)-1
            trials=list(itertools.product((LO,HI),repeat=4))
            trials += [tuple(rng.randint(LO,HI) for _ in range(4)) for _ in range(1000)]
            for words in trials:
                p0=words[0]+words[1] if axis==0 else words[0]-words[1]
                p1=words[2]+words[3] if axis==0 else words[2]-words[3]
                assert -(1<<32)<=p0<(1<<32) and -(1<<32)<=p1<(1<<32)
                t00,t01,correction0=terms(p0,c0,mask)
                t10,t11,correction1=terms(p1,c1,mask)
                compressed=reduce5([t00,t01,t10,t11,correction0+correction1],mask)
                exact=c0*p0+c1*p1
                assert compressed==(exact&mask)
                signed=compressed if compressed<(1<<(rtl_width-1)) else compressed-(1<<rtl_width)
                assert signed==exact
                checks+=1
            report.append(dict(leaf=k,axis=axis,coefficients=coefficients,
                               minimum=interval[0],maximum=interval[1],
                               exact_minimum_signed_bits=rtl_width,declared_rtl_signed_bits=41))
    columns=[(a,sign*b) for a,b in anchors for sign in (1,-1)]
    syndromes=[bounds([c[axis] for c in columns]+[-1,-256]) for axis in (0,1)]
    assert all(width(interval)==41 for interval in syndromes)
    result=dict(status='PASS',coefficient_sha256=hashlib.sha256((ROOT/'coefficients.json').read_bytes()).hexdigest(),
                seed=args.seed,pair_signed_bits=33,syndrome_signed_bits=41,
                leaves=report,minimum_leaf_information_bits=sum(x['exact_minimum_signed_bits'] for x in report),
                declared_leaf_register_bits=30*41,
                uniform41_leaf_information_bits=30*41,
                weighted_csa_modulo_sanity_cases=checks,syndrome_bounds=syndromes,
                scope='Exact independent signed32 interval proof plus modulo arithmetic checks; not RTL/STA evidence')
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x') as handle:json.dump(result,handle,indent=2);handle.write('\n')
    print(json.dumps({k:result[k] for k in ('status','pair_signed_bits','syndrome_signed_bits',
                                           'minimum_leaf_information_bits','declared_leaf_register_bits','weighted_csa_modulo_sanity_cases')},indent=2))

if __name__=='__main__':main()
