#!/usr/bin/env python3
"""Check persisted source images, owner graphs and analytical byte ledgers."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import reference as ref


def check(folder):
    checks=0
    for row in json.loads((folder/"input_blobs.json").read_text()):
        g=29 if row["layout"]=="R29" else 32
        w,x=ref.fixture(row["fixture"],65)
        assert row["W"]==w and row["x"]==x
        h=ref.columns(row["code"],g)
        raw=bytearray(v%256 for column in w for v in column)
        for start in range(0,65,g):
            for a in range(3):
                for k in range(4):
                    value=sum(h[i][a]*w[start+i][k] for i in range(min(g,65-start)))
                    raw.extend(value.to_bytes(row["check_byte_widths"][a],"little",signed=True))
        assert bytes.fromhex(row["serialized_source_hex"])==raw
        assert row["serialized_source_sha256"]==hashlib.sha256(raw).hexdigest()
        checks+=1
    for graph in json.loads((folder/"full_operation_capture_limb_graph.json").read_text()):
        nodes=graph["nodes"]
        assert len(nodes)==graph["G_actual"]+3
        owners=[node["owner"] for node in nodes]
        assert len(set(owners))==len(nodes)
        assert all(int(v)<=1 for v in graph["complete_q_per_owner"].values())
        for node in nodes:
            assert len(node["operations"])==6
            assert node["operations"][0]=="RESET" and node["operations"][-1]=="RETURN_RAW64"
        checks+=1
    for row in json.loads((folder/"verifier_range_receipt.json").read_text()):
        h=ref.columns(row["code"],row["G"])
        assert row["weighted_L1"]==[sum(abs(v[a]) for v in h[:-3]) for a in range(3)]
        assert all(v<(1<<127) for v in row["syndrome_bounds"])
        assert row["full_recheck_bound"]<(1<<127) and row["generic_cross_product_bound"]<(1<<127)
        checks+=1
    with (folder/"physical_packing_and_weighted_work.csv").open() as stream:
        for row in csv.DictReader(stream):
            widths=list(map(int,row["minimum_bits"].split(";")))
            chosen=widths if row["allocation"]=="mixed_min" else [int(row["allocation"])]*3
            groups=(int(row["M"])+int(row["G"])-1)//int(row["G"])
            assert int(row["byte_R_bytes"])==groups*int(row["K"])*sum((v+7)//8 for v in chosen)
            assert (row["encoding_eligible"]=="True")==all(a<=b for a,b in zip(widths,chosen))
            checks+=1
    with (folder/"access_geometry.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==56
    for row in rows:
        g,u,offset=(int(row[k]) for k in ("G","unit_bytes","base_offset"))
        br=4 if g<=16 else 5
        rbytes=[k*(g+br)+g+j if row["layout"]=="P" else 32*g+k*br+j for k in range(32) for j in range(br)]
        observed={u*int(unit)+bit-offset for unit,mask in json.loads(row["R_masks"]).items()
                  for bit in range(u) if int(mask)&(1<<bit)}
        assert observed==set(rbytes)
        assert int(row["R_cover_units"])==len({(offset+b)//u for b in rbytes})
        checks+=1
    with (folder/"fair_skip_spare_cost_and_break_even.csv").open() as stream:
        for row in csv.DictReader(stream):
            assert int(row["saved_bits_vs_same"])==int(row["same_skip_read_bits"])-int(row["coefficient_read_bits"])
            if row["policy"]=="SAME":
                assert int(row["saved_bits_vs_same"])==0
            if row["policy"]=="SPARE":
                assert int(row["saved_bits_vs_same"])<=0
            checks+=1
    (folder/"metadata_validator_receipt.json").write_text(json.dumps(dict(status="PASS",checked_records=checks,
        boundary="Source/graph/analytical bytes only; no native timing or physical containment proof"),indent=2)+"\n")
    print(f"metadata PASS {checks} records")


if __name__=="__main__":
    check(Path(sys.argv[1]))
