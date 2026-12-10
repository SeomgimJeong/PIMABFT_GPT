# Fixed-top RTL comparison. Clock/IO values are in ns and fF externally.
proc save_text {path value} {set f [open $path w]; puts $f $value; close $f}
proc main {} {
    global env target_library link_library search_path
    set target_library [list $env(SEC60LAT_LIBRARY)]
    set link_library [concat [list *] $target_library]
    set search_path [concat [list $env(SEC60LAT_RTL)] $search_path]
    set_host_options -max_cores $env(SEC60LAT_CORES)
    set_svf -off
    file mkdir WORK
    define_design_lib WORK -path ./WORK
    set files [lsort [glob [file join $env(SEC60LAT_RTL) *.sv]]]
    if {![analyze -format sverilog $files]} {error "RTL analysis failed"}
    if {![elaborate sec60_fast_top]} {error "RTL elaboration failed"}
    current_design sec60_fast_top
    if {![link]} {error "Unresolved RTL dependency"}
    uniquify
    redirect -variable unit_text {report_units}
    save_text units.rpt $unit_text
    if {![regexp {Time_unit\s*:\s*([0-9.eE+-]+)} $unit_text -> time_unit]} {error "No time unit"}
    if {![regexp {Capacitive_load_unit\s*:\s*([0-9.eE+-]+)} $unit_text -> cap_unit]} {error "No cap unit"}
    set ns_scale [expr {1e-9/$time_unit}]
    set ff_scale [expr {1e-15/$cap_unit}]
    create_clock -name core -period [expr {$env(SEC60LAT_OPT_PERIOD)*$ns_scale}] [get_ports clk]
    set_clock_uncertainty -setup 0 [get_clocks core]
    set_drive 0 [get_ports clk]
    set_ideal_network [get_ports rst_n]
    set_false_path -from [get_ports rst_n]
    set data_inputs [remove_from_collection [all_inputs] [get_ports {clk rst_n}]]
    set_input_delay [expr {0.1*$ns_scale}] $data_inputs -clock core
    set_input_transition [expr {0.02*$ns_scale}] $data_inputs
    set_output_delay [expr {0.1*$ns_scale}] [all_outputs] -clock core
    set_load [expr {2.0*$ff_scale}] [all_outputs]
    set_max_area 0
    report_design > design.rpt
    check_design > check_design_before.rpt
    if {$env(SEC60LAT_CHECK) eq "1"} {
        save_text STATUS.txt CHECK_PASSED
        return
    }
    if {![compile -map_effort high]} {error "Synthesis failed"}
    create_clock -name core -period [expr {$env(SEC60LAT_PERIOD)*$ns_scale}] [get_ports clk]
    change_names -rules verilog -hierarchy
    check_design > check_design.rpt
    check_timing > check_timing.rpt
    report_clock -attributes > clocks.rpt
    report_area -hierarchy > area.rpt
    report_qor > qor.rpt
    report_constraint -all_violators -verbose -significant_digits 10 > violations.rpt
    report_timing -delay_type max -nworst 10 -max_paths 10 -significant_digits 9 > timing.rpt
    report_timing -from [get_ports req_data*] -delay_type max -max_paths 5 -significant_digits 9 > input.timing.rpt
    report_timing -from [all_registers -output_pins] -to [all_registers -data_pins] -delay_type max -max_paths 5 -significant_digits 9 > registers.timing.rpt
    report_timing -to [get_ports {rsp_valid rsp_status* patch_valid patch_value*}] -delay_type max -max_paths 8 -significant_digits 9 > response.timing.rpt
    report_timing -to [get_ports {raw_req_valid raw_req_index*}] -delay_type max -max_paths 5 -significant_digits 9 > raw_request.timing.rpt
    report_timing -from [get_ports raw_rsp_data*] -delay_type max -max_paths 5 -significant_digits 9 > raw_response.timing.rpt
    report_timing -delay_type min -max_paths 3 -significant_digits 9 > min_timing.rpt
    report_reference > references.rpt
    set nand [get_lib_cells */STQ_ND2_1]
    if {[sizeof_collection $nand]!=1} {error "NAND2 reference ambiguous"}
    save_text nand2_area.txt [get_attribute $nand area]
    set path [index_collection [get_timing_paths -delay_type max -max_paths 1] 0]
    save_text critical_path.json "{\"clock_period_ns\":[expr {[get_attribute [get_clocks core] period]/$ns_scale}],\"slack_ns\":[expr {[get_attribute $path slack]/$ns_scale}],\"arrival_ns\":[expr {[get_attribute $path arrival]/$ns_scale}]}"
    write_sdc sec60_fast_top.sdc
    if {![write -hierarchy -format verilog -output sec60_fast_top.netlist.v]} {error "Netlist write failed"}
    if {![write -hierarchy -format ddc -output sec60_fast_top.ddc]} {error "DDC write failed"}
    save_text STATUS.txt SYNTHESIS_COMPLETED
}
if {[catch {main} message options]} {
    puts stderr "SEC60LAT_FAILED: $message"
    if {[dict exists $options -errorinfo]} {puts stderr [dict get $options -errorinfo]}
    save_text STATUS.txt FAILED
    exit 1
}
exit 0
