proc save_text {path value} {set h [open $path w]; puts $h $value; close $h}
proc jquote {s} {return "\"[string map [list "\\" "\\\\" "\"" "\\\"" "\n" "\\n"] $s]\""}
proc run_query {} {
    global env target_library link_library
    set target_library [list $env(SEC60_AUDIT_LIBRARY)]
    set link_library [concat [list *] $target_library]
    set_svf -off
    read_ddc $env(SEC60_AUDIT_DDC)
    current_design sec60_fast_top
    if {![link]} {error "Saved DDC did not link"}
    redirect -variable units {report_units}
    save_text units.rpt $units
    if {![regexp {Time_unit\s*:\s*([0-9.eE+-]+)} $units -> time_unit_s]} {error "No time unit"}
    set ns_scale [expr {1e-9/$time_unit_s}]
    report_clock -attributes > clocks.rpt
    report_design > design.rpt
    set clocks [get_clocks *]
    if {[sizeof_collection $clocks] != 1} {error "Expected exactly the saved core clock"}
    set period_ns [expr {[get_attribute [index_collection $clocks 0] period]/$ns_scale}]
    if {abs($period_ns-1.0)>1e-9} {error "Saved clock differs from 1ns"}
    set leaf_pins [filter_collection [all_registers -output_pins] {full_name =~ *leaf*}]
    if {[sizeof_collection $leaf_pins] == 0} {error "No leaf register output pins"}
    save_text leaf_output_pins.txt [join [get_object_name $leaf_pins] "\n"]
    save_text context.json "{\"analysis_period_ns\":$period_ns,\"time_unit_seconds\":$time_unit_s,\"leaf_output_pin_count\":[sizeof_collection $leaf_pins],\"clock_unchanged\":true,\"optimization_performed\":false}"
    foreach {group pattern} {
        valid {rsp_valid}
        status {rsp_status*}
        s0 {rsp_s0*}
        s1 {rsp_s1*}
        data {rsp_s0* rsp_s1*}
    } {
        set ports [get_ports $pattern]
        if {[sizeof_collection $ports] == 0} {error "No target ports for $group"}
        report_timing -from $leaf_pins -to $ports -delay_type max -max_paths 20 -nworst 1 -significant_digits 9 > "$group.timing.rpt"
        set paths [get_timing_paths -from $leaf_pins -to $ports -delay_type max -max_paths 1000 -nworst 1]
        if {[sizeof_collection $paths] == 0} {error "No direct combinational paths for $group"}
        set max_arrival -1e30
        foreach_in_collection path $paths {
            set arrival [expr {[get_attribute $path arrival]/$ns_scale}]
            if {$arrival > $max_arrival} {set max_arrival $arrival; set selected $path}
        }
        set slack [expr {[get_attribute $selected slack]/$ns_scale}]
        set required [expr {$max_arrival+$slack}]
        if {abs(($period_ns-$required)-0.1)>1e-6} {error "100ps output delay was not retained for $group"}
        set start [get_object_name [get_attribute $selected startpoint]]
        set end [get_object_name [get_attribute $selected endpoint]]
        set line "{\"group\":[jquote $group],\"target_port_count\":[sizeof_collection $ports],\"queried_path_count\":[sizeof_collection $paths],\"maximum_arrival_ns\":$max_arrival,\"setup_slack_ns\":$slack,\"required_time_ns\":$required,\"retained_output_delay_ns\":[expr {$period_ns-$required}],\"startpoint\":[jquote $start],\"endpoint\":[jquote $end]}"
        save_text "$group.metrics.json" $line
    }
    write_sdc observed_constraints.sdc
    save_text STATUS.txt QUERY_COMPLETED
}
if {[catch {run_query} message options]} {
    puts stderr "SEC60_READONLY_QUERY_FAILED: $message"
    if {[dict exists $options -errorinfo]} {puts stderr [dict get $options -errorinfo]}
    save_text STATUS.txt FAILED
    exit 1
}
exit 0

