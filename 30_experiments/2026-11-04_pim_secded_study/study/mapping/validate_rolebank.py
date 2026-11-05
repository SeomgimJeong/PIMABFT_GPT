#!/usr/bin/env python3
"""Static role-bank interleaving proof controls for g13+3,16banks×4lanes.
Neither native command concurrency nor a new bank-fault requirement is claimed.
"""
import json
from pathlib import Path


def mapping(kind):
    out=[]
    for group in range(4):
        for role in range(16):
            if kind=='role_bank':bank,lane=role,group
            else:bank,lane=4*group+role//4,role%4
            out.append(dict(group=group,role=role,bank=bank,lane=lane,physical_lane=4*bank+lane))
    assert len({(x['bank'],x['lane']) for x in out})==64
    return out


def main():
    result={}
    for kind in ['group_cohort','role_bank']:
        m=mapping(kind);laneq=[];bankq=[]
        for fault in range(64):
            roles={}
            for v in m:
                if v['physical_lane']==fault:roles.setdefault(v['group'],set()).add(v['role'])
            assert max(map(len,roles.values()),default=0)<=1
            laneq.append(dict(failed_lane=fault,max_q=max(map(len,roles.values()),default=0),affected_groups=len(roles)))
        for fault in range(16):
            roles={}
            for v in m:
                if v['bank']==fault:roles.setdefault(v['group'],set()).add(v['role'])
            bankq.append(dict(failed_bank=fault,max_q=max(map(len,roles.values()),default=0),affected_groups=len(roles)))
        if kind=='role_bank':
            assert all(v['max_q']==1 and v['affected_groups']==4 for v in bankq)
            assert all(len({v['role']>=13 for v in m if v['bank']==b})==1 for b in range(16))
        else:assert all(v['max_q']==4 and v['affected_groups']==1 for v in bankq)
        result[kind]=dict(mapping=m,single_lane=laneq,bank_contained=bankq,DATA_outputs_per_wave=52,CHECK_roles_per_wave=12)
    output=dict(schema='pim_g13_role_bank_interleaving_static_v1',status='PASS_STATIC_MODEL_ONLY',native_PIM=False,
                required_fault_scope='one permanent physical lane only',bank_fault_case='additional analytical comparison, not adopted fault requirement',variants=result)
    p=Path(__file__).with_name('rolebank_validation.json');p.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({'status':output['status'],'variants':list(result),'single_lane_locations_tested_per_variant':64,'bank_locations_tested_per_variant':16}))

if __name__=='__main__':main()
