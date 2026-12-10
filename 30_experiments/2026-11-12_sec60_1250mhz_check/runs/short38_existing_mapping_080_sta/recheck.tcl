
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
