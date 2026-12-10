#!/usr/bin/env python3
"""Reopen one actual DDC and analyze a new period, without changing its cells.

This separates a tighter synthesis target from the 500MHz reporting condition.
It does not infer a new timing result by subtracting clock periods.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


SCRIPT = r'''
proc save_text {path text} {set h [open $path w]; puts $h $text; close $h}
proc run_flow {} {
    global env target_library link_library
    set target_library [list $env(SEC60FAST_LIBRARY)]
    set link_library [concat [list *] $target_library]
    set_svf -off
    read_ddc $env(SEC60FAST_DDC)
    current_design sec60_fast_top
    if {![link]} {error "DDC link failed"}
    redirect -variable units {report_units}
    if {![regexp {Time_unit\s*:\s*([0-9.eE+-]+)} $units -> time_unit_s]} {error "No time unit"}
    set scale [expr {1e-9/$time_unit_s}]
    create_clock -name core -period [expr {$env(SEC60FAST_RECHECK_PERIOD_NS)*$scale}] [get_ports clk]
    report_clock -attributes > clocks.rpt
    report_timing -delay_type max -nworst 10 -max_paths 10 -significant_digits 9 > timing.rpt
    report_timing -from [get_ports req_data*] -max_paths 3 -significant_digits 9 > input_stage.timing.rpt
    report_timing -to [get_ports {rsp_valid rsp_status*}] -max_paths 5 -significant_digits 9 > normal_response.timing.rpt
    report_timing -to [get_ports {raw_req_valid raw_req_index*}] -max_paths 5 -significant_digits 9 > raw_address.timing.rpt
    report_area -hierarchy > area.rpt
    report_qor > qor.rpt
    check_timing > check_timing.rpt
    report_constraint -all_violators -verbose -significant_digits 10 > all_viol.rpt
    write_sdc analysis.sdc
    set p [index_collection [get_timing_paths -delay_type max -max_paths 1] 0]
    save_text metrics.json "{\"clock_period_ns\":[expr {[get_attribute [get_clocks core] period]/$scale}],\"worst_reported_setup_slack_ns\":[expr {[get_attribute $p slack]/$scale}],\"critical_path_arrival_ns\":[expr {[get_attribute $p arrival]/$scale}]}"
    save_text STATUS.txt STA_COMPLETED
}
if {[catch {run_flow} message options]} {
    puts stderr "SEC60FAST_RECHECK_FAILED: $message"
    if {[dict exists $options -errorinfo]} {puts stderr [dict get $options -errorinfo]}
    save_text STATUS.txt FAILED
    exit 1
}
exit 0
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dc-run',required=True,type=Path)
    parser.add_argument('--period',type=float,default=2.0)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    if args.period<=0: parser.error('period must be positive')
    dc_run=args.dc_run.resolve()
    source=json.loads((dc_run/'manifest.json').read_text())
    original_metrics=json.loads((dc_run/'metrics.json').read_text())
    assert source['status']=='SYNTHESIS_COMPLETED'
    library=Path(source['library'])
    assert digest(library)==source['library_sha256']
    ddc=dc_run/'sec60_fast_top.ddc'
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()): parser.error('choose a fresh output directory')
    script=out/'recheck.tcl'; script.write_text(SCRIPT)
    env=os.environ.copy()
    env.update(SEC60FAST_LIBRARY=str(library),SEC60FAST_DDC=str(ddc),
               SEC60FAST_RECHECK_PERIOD_NS=str(args.period))
    command=[shutil.which(os.environ.get('DC_CMD','dc_shell-xg-t')),'-f',str(script)]
    receipt=dict(status='STARTING',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 source_run=str(dc_run),source_variant=source['variant'],command=command,
                 optimization_period_ns=original_metrics['clock_period_ns'],analysis_period_ns=args.period,
                 source_ddc_sha256=digest(ddc),source_netlist_sha256=digest(dc_run/'sec60_fast_top.netlist.v'),
                 library_sha256=source['library_sha256'],source_sha256=source['source_sha256'],
                 scope='Actual saved DDC reanalysis, no optimization/no P&R, setup only',wall_time_limit=None)
    with (out/'dc_shell.log').open('w') as log:
        result=subprocess.run(command,cwd=out,env=env,stdout=log,stderr=subprocess.STDOUT)
    receipt['returncode']=result.returncode
    receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    receipt['status']='FAILED'
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if result.returncode==0 and (out/'STATUS.txt').read_text().strip()=='STA_COMPLETED':
        metrics=json.loads((out/'metrics.json').read_text())
        metrics['total_cell_area_library_units']=float(re.search(
            r'^Total cell area:\s*([\d.]+)',(out/'area.rpt').read_text(),re.M)[1])
        assert metrics['clock_period_ns']==args.period
        assert abs(metrics['total_cell_area_library_units']-original_metrics['total_cell_area_library_units'])<1e-4
        assert digest(ddc)==receipt['source_ddc_sha256']
        metrics.update(nand2_area_library_units=original_metrics['nand2_area_library_units'],
                       nand2_equivalents=original_metrics['nand2_equivalents'],kGE=original_metrics['kGE'],
                       setup_timing_met=metrics['worst_reported_setup_slack_ns']>=0)
        (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
        receipt['status']='PASS'
        print(json.dumps(metrics,indent=2))
    else: receipt['status']='FAILED'
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if receipt['status']!='PASS': raise SystemExit(f'Reanalysis failed; see {out}')

if __name__=='__main__':
    main()
