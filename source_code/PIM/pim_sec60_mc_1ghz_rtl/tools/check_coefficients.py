#!/usr/bin/env python3
"""Check the canonical coefficient mapping and exact parallel-decoder widths.

Proof premises use integer bounds, gcd and pairwise determinant checks; no
Monte Carlo result is promoted to a hardware correctness/timing guarantee.
An additional exhaustive small-width test checks the handoff's CSA zero test.
"""
import argparse
import hashlib
import json
from math import gcd
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def interval(coefficients):
    lo, hi = -(1 << 31), (1 << 31)-1
    return [sum(c*(lo if c >= 0 else hi) for c in coefficients),
            sum(c*(hi if c >= 0 else lo) for c in coefficients)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    coefficients=ROOT/'coefficients.json'
    anchors=json.loads(coefficients.read_text())['anchors']
    assert len(anchors)==30
    assert all(1<=a<=8 and 1<=b<=8 and gcd(a,b)==1 and
               (a in (1,2,4,8) or b in (1,2,4,8)) for a,b in anchors)
    columns=[(a,sign*b) for a,b in anchors for sign in (1,-1)]
    assert len(set(map(tuple,anchors)))==30
    assert all(a*d != b*c for i,(a,b) in enumerate(columns)
               for c,d in columns[i+1:])
    # Independent JSON/header correspondence check, including logical index.
    header=(ROOT/'generated/sec60_coeffs.vh').read_text()
    for axis in (0,1):
        suffix='a' if axis==0 else 'b'
        body=header.split(f'function integer sec60_anchor_{suffix};',1)[1].split('endfunction',1)[0]
        entries={int(i):int(v) for i,v in re.findall(
            rf'(\d+): sec60_anchor_{suffix} = (\d+);',body)}
        assert [entries[i] for i in range(30)]==[x[axis] for x in anchors]
    digest=hashlib.sha256(coefficients.read_bytes()).hexdigest()
    assert f'coefficients.json SHA256: {digest}' in header
    intervals=[]
    for axis in (0,1):
        inputs=[column[axis] for column in columns]+[-1,-256]
        bounds=interval(inputs)
        assert -(1<<40)<=bounds[0]<=bounds[1]<(1<<40)
        assert 8*max(map(abs,bounds))<(1<<43)
        intervals.append(bounds)
    maximum_error=(1<<32)-1
    # For signed32 raw and patch, e=raw-patch and therefore |e|<=2^32-1.
    # Every a,b<=8: valid |S|<=8*|e|<2^35.  Thus the early guard is safe.
    assert 8*maximum_error < (1<<35)
    assert 8*((1<<35)-1) < (1<<38)
    assert (-(1<<31))-maximum_error >= -(1<<33)
    assert ((1<<31)-1)+maximum_error < (1<<33)
    # Width-independent identity: U+V = 2*(U|V) - (U^V).
    # Hence modulo2^w zero iff (U^V)==((U|V)<<1) modulo2^w.
    # Small exhaustive test is a sanity check; integer identity is the proof.
    csa_cases=0
    for width in range(1,9):
        mask=(1<<width)-1
        for u in range(1<<width):
            for v in range(1<<width):
                assert u+v == 2*(u|v)-(u^v)
                assert (((u+v)&mask)==0) == ((u^v)==(((u|v)<<1)&mask))
                csa_cases+=1
    report={'status':'PASS','coefficient_sha256':digest,
            'coefficient_set':'canonical max8 from baseline310d1fd',
            'logical_data_mapping':'DATA[2*k]=(a,+b), DATA[2*k+1]=(a,-b)',
            'anchors':anchors,'primitive_unique_signed_directions':60,
            'power2_recoverable_anchors':30,
            'a_power2_anchors':sum(a in (1,2,4,8) for a,b in anchors),
            'syndrome_intervals':intervals,
            'conservative_product_unsigned_bits':43,
            'narrow_magnitude_unsigned_bits':35,
            'narrow_product_unsigned_bits':38,
            'signed_error_required_bits':33,'narrow_patch_signed_bits':34,
            'maximum_abs_signed32_to_signed32_error':maximum_error,
            'maximum_abs_correctable_syndrome':8*maximum_error,
            'shared_arithmetic_operators':6,
            'csa_zero_identity':'U+V = 2*(U|V) - (U^V); modulo-width test',
            'csa_zero_small_exhaustive_cases':csa_cases,
            'scope':'arithmetic mapping and width proof; no timing/PPA evidence'}
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x') as handle:
            json.dump(report,handle,indent=2)
            handle.write('\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
