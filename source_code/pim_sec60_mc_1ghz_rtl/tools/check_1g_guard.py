#!/usr/bin/env python3
"""Check the full-signed-input guard and the conditional low35 absolute value.

The guard is equivalent to -2^35 < S < 2^35. For negative accepted S,
all high bits are one and low35 is nonzero; the zero low word is the excluded
boundary -2^35. This avoids waiting for a wide absolute-value carry chain.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]


def check(value,width,cut):
    bits=value&((1<<width)-1)
    high=bits>>cut
    low=bits&((1<<cut)-1)
    negative=value<0
    reject=(high!=(1<<(width-cut))-1 or low==0) if negative else high!=0
    assert reject==(abs(value)>=1<<cut),(value,width,cut)
    if not reject:
        magnitude=((low^(((1<<cut)-1) if negative else 0))+negative)&((1<<cut)-1)
        assert magnitude==abs(value),(value,width,cut)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    exhaustive=0
    for width in range(3,13):
        for cut in range(1,width):
            for value in range(-(1<<(width-1)),1<<(width-1)):
                check(value,width,cut)
                exhaustive+=1
    rng=random.Random(20261111)
    values=[-(1<<40),(1<<40)-1,-(1<<35),(1<<35),-(1<<35)+1,(1<<35)-1,-1,0,1]
    values.extend(rng.randrange(-(1<<40),1<<40) for _ in range(100000))
    for value in values:
        check(value,41,35)
    source=ROOT/'rtl/sec60_1g_corrector.sv'
    report={'status':'PASS','guard':'abs(S)>=2^35 from original signed41 bits',
            'accepted_interval_open':[-(1<<35),1<<35],
            'reduced_width_exhaustive_checks':exhaustive,'signed41_checks':len(values),
            'guard_has_no_carry_dependency':True,'accepted_magnitude_bits':35,
            'error_representation':'unsigned32 magnitude and sign; signed33 mathematical range',
            'patch_arithmetic':'raw + (negative_error ? magnitude : ~magnitude) + !negative_error, signed34',
            'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'scope':'integer/bit identities, not full RTL or timing evidence'}
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x') as f: json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
