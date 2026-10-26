"""Explicit analytical byte/role ledgers; never report native timing."""
import csv
import json


def csv_save(path,records):
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def geometry(folder):
    records=[]
    expected_p=(256,384,512,640,640,640,640)
    expected_s=(128,128,128,160,160,160,160)
    for index,g in enumerate((4,8,16,32,64,128,256)):
        br=4 if g<=16 else 5
        n=(g+br)*32
        for layout in ("P","S"):
            w_offsets=[[k*(g+br)+i if layout=="P" else k*g+i for k in range(32)] for i in range(g)]
            r_offsets=[k*(g+br)+g+j if layout=="P" else 32*g+k*br+j for k in range(32) for j in range(br)]
            flat=[b for row in w_offsets for b in row]+r_offsets
            assert sorted(flat)==list(range(n))
            for unit in (16,32):
                for base in (0,8):
                    masks={}
                    for b in r_offsets:
                        u=(base+b)//unit
                        masks[u]=masks.get(u,0)|(1<<((base+b)%unit))
                    fetched={u*unit+j-base for u in masks for j in range(unit)}
                    if unit==16 and base==0:
                        assert len(masks)*unit==(expected_p if layout=="P" else expected_s)[index]
                    if g==256:
                        assert 8*w_offsets[0][1]+1==(2089 if layout=="P" else 2049)
                    records.append(dict(G=g,K=32,layout=layout,unit_bytes=unit,base_offset=base,
                        logical_bytes=n,full_units=len({(base+b)//unit for b in range(n)}),
                        R_cover_units=len(masks),R_cover_bytes=len(masks)*unit,R_logical_bytes=len(r_offsets),
                        incidental_W_bytes=len(fetched.intersection(set(flat)-set(r_offsets))),
                        prefix_tail_padding=len([b for b in fetched if not 0<=b<n]),
                        row_gather_min_units=min(len({(base+b)//unit for b in row}) for row in w_offsets),
                        row_gather_max_units=max(len({(base+b)//unit for b in row}) for row in w_offsets),
                        R_masks=json.dumps(masks,sort_keys=True),native_command_mapping="OPEN"))
    assert len(records)==56
    csv_save(folder/"access_geometry.csv",records)
    return len(records)


def role_costs(folder,profiles):
    records=[]
    for code in ("P","M","C"):
        for layout,g,nowners in (("R29",29,32),("A32",32,35),("Pool32",32,40)):
            h=profiles[code,g]
            widths=[]
            for a in range(3):
                low=sum(min(-128*c[a],127*c[a]) for c in h[:g])
                high=sum(max(-128*c[a],127*c[a]) for c in h[:g])
                b=1
                while low<-(1<<(b-1)) or high>=1<<(b-1):
                    b+=1
                widths.append(8*((b+7)//8))
            for bad in range(nowners):
                policies=["SAME","CHECK0","CHECK1","CHECK2"]+(["SPARE"] if layout=="Pool32" else [])
                for policy in policies:
                    same_read=read=products=base_bits=idle_groups=retired_data=0
                    for group,start in enumerate(range(0,4096,g)):
                        actual=min(g,4096-start)
                        owners=list(range(actual))+[32+(3*group+a)%8 if layout=="Pool32" else g+a for a in range(3)]
                        bits=[8]*actual+widths
                        base_bits+=sum(bits)
                        if bad not in owners:
                            same_read+=sum(bits)
                            read+=sum(bits)
                            products+=actual+3
                            idle_groups+=1
                        else:
                            j=owners.index(bad)
                            retired_data+=int(j<actual)
                            same_read+=sum(bits)-bits[j]
                            if policy=="SPARE":
                                read+=sum(bits)
                                products+=actual+3
                            else:
                                erased=j if policy=="SAME" else actual+int(policy[-1])
                                read+=sum(bits)-bits[erased]
                                products+=actual+2
                    saving=(same_read-read)*4096
                    records.append(dict(code=code,layout=layout,M=4096,K=4096,retired_owner=bad,policy=policy,
                        original_bad_data_groups=retired_data,idle_retired_groups=idle_groups,
                        coefficient_read_bits=read*4096,same_skip_read_bits=same_read*4096,
                        saved_bits_vs_same=saving,products=products*4096,
                        resident_R_bytes=((4096+g-1)//g)*4096*sum(widths)//8,
                        protected_diagnosis="GIVEN_MODEL_INPUT_NOT_IMPLEMENTED_PHYSICAL_DIAGNOSIS",
                        native_routing_cost="UNKNOWN",
                        transition_break_even="transition_and_extra_cost_bits < reuse_count*saved_bits" if saving>0 else "no source-bit saving vs SAME",
                        native_cycles="UNKNOWN",native_area="UNKNOWN",native_energy="UNKNOWN"))
    csv_save(folder/"fair_skip_spare_cost_and_break_even.csv",records)
    return len(records)


def movement(folder):
    records=[]
    for width in (4,8):
        for b in (8,16,32):
            blocks=32//b
            records.append(dict(object_words=32,word_bytes=width,block_payload=b,outer_parity_words=3*blocks,
                W_transmitted_bytes=(32+3*blocks)*width,N_R_transmitted_bytes=32*width,
                R_retained_source_bytes=32*width,encode_GF_products=32*3*width,
                syndrome_GF_terms=(32+3*blocks)*3*width,
                coefficient_table_bytes=3*b,native_freeze_commit_cost="UNKNOWN",native_latency="UNKNOWN"))
    csv_save(folder/"source_retention_reload_and_rollback_ledger.csv",records)
    interleave=[]
    for d in (2,4,8):
        interleave.append(dict(D=d,G=8,r=3,words=11*d,bytes=11*d*4,
            materialized_transpose_extra_read_write_bytes=2*11*d*4,
            live_result_buffer_bytes=11*d*4,
            simultaneous_syndrome_int128_bytes=3*d*16,sequential_syndrome_int128_bytes=3*16,
            direct_scatter_gather_native="OPEN",source_rollback_retention="MODEL",native_cycles="UNKNOWN"))
    csv_save(folder/"movement_retention_and_rollback_cost.csv",interleave)


def write(folder,profiles):
    geometry(folder)
    role_costs(folder,profiles)
    movement(folder)
