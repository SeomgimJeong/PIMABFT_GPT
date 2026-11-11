# library -> parameterized RTL -> matched constraints -> compile -> STA -> DDC.
proc save_text {path text} {
    set h [open $path w]
    puts $h $text
    close $h
}

proc run_flow {} {
    global env search_path target_library link_library
    source $env(SEC60G_CONFIG_TCL)
    if {![file readable $cell_library]} {error "Cannot read cell library: $cell_library"}
    set_host_options -max_cores $cores
    set_svf -off
    set target_library [list $cell_library]
    set link_library [concat [list *] $target_library]
    set search_path [concat [list $env(SEC60G_RTL_DIR) $env(SEC60G_GENERATED_DIR)] $search_path]
    file mkdir WORK
    define_design_lib WORK -path ./WORK
    set files [glob -nocomplain [file join $env(SEC60G_RTL_DIR) *.sv]]
    if {[llength $files] == 0} {error "No RTL files"}
    if {![analyze -format sverilog $files]} {error "RTL analysis failed"}
    if {![elaborate $design_name -parameters $env(SEC60G_PARAMETERS)]} {error "RTL elaboration failed"}
    set elaborated_name [get_object_name [current_design]]
    if {$elaborated_name ne $design_name} {rename_design $elaborated_name $design_name}
    current_design $design_name
    if {![link]} {error "Design link failed"}
    uniquify

    set nand_cells [get_lib_cells "*/$nand2_reference_cell"]
    if {[sizeof_collection $nand_cells] != 1} {error "Expected one NAND2 reference cell"}
    save_text NAND2_AREA.txt [get_attribute $nand_cells area]
    save_text NAND2_CELL.txt [get_object_name $nand_cells]
    redirect -variable units_text {report_units}
    save_text "$design_name.units.rpt" $units_text
    if {![regexp {Time_unit\s*:\s*([0-9.eE+-]+)} $units_text -> time_unit_s]} {
        error "Cannot determine library time unit"
    }
    if {![regexp {Capacitive_load_unit\s*:\s*([0-9.eE+-]+)} $units_text -> cap_unit_f]} {
        error "Cannot determine library capacitance unit"
    }
    set ns_scale [expr {1.0e-9 / $time_unit_s}]
    if {![info exists optimization_period_ns]} {set optimization_period_ns $clock_period_ns}
    if {[info exists env(SEC60G_OPTIMIZE_PERIOD_NS)]} {
        set optimization_period_ns $env(SEC60G_OPTIMIZE_PERIOD_NS)
    }
    create_clock -name core -period [expr {$optimization_period_ns * $ns_scale}] [get_ports clk]
    set_clock_uncertainty -setup [expr {$setup_uncertainty_ns * $ns_scale}] [get_clocks core]
    set_drive 0 [get_ports clk]
    set_ideal_network [get_ports rst_n]
    set_false_path -from [get_ports rst_n]
    set data_inputs [remove_from_collection [all_inputs] [get_ports {clk rst_n}]]
    set_input_delay [expr {$input_delay_ns * $ns_scale}] $data_inputs -clock core
    set_input_transition [expr {$input_transition_ns * $ns_scale}] $data_inputs
    set_output_delay [expr {$output_delay_ns * $ns_scale}] [all_outputs] -clock core
    set_load [expr {$output_load_ff * 1.0e-15 / $cap_unit_f}] [all_outputs]
    set_max_area 0

    save_text resolved_config.txt "design_name=$design_name\nvariant=$env(SEC60G_VARIANT)\nparameters=$env(SEC60G_PARAMETERS)\narchitecture=mc_buffer_no_payload_copy_single_outstanding\nclock_period_ns=$clock_period_ns\noptimization_period_ns=$optimization_period_ns\nsetup_uncertainty_ns=$setup_uncertainty_ns\ninput_delay_ns=$input_delay_ns\noutput_delay_ns=$output_delay_ns\ninput_transition_ns=$input_transition_ns\noutput_load_ff=$output_load_ff\ncell_library=$cell_library\ncores=$cores\nmode=$env(SEC60G_MODE)"
    report_design > "$design_name.design.rpt"
    check_design > "$design_name.check_design.rpt"
    write_sdc "$design_name.sdc"
    if {$env(SEC60G_MODE) eq "check"} {
        save_text STATUS.txt CHECK_PASSED
        return
    }
    if {![compile -map_effort high]} {error "Compile failed"}
    # Preserve the optimized graph and evaluate it at the requested interface
    # frequency. No second compile or numerical slack extrapolation is used.
    if {$optimization_period_ns != $clock_period_ns} {
        create_clock -name core -period [expr {$clock_period_ns * $ns_scale}] [get_ports clk]
    }
    change_names -rules verilog -hierarchy
    check_design > "$design_name.check_design.rpt"
    check_timing > "$design_name.check_timing.rpt"
    report_constraint -all_violators -verbose -significant_digits 10 > "$design_name.all_viol.rpt"
    report_area -hierarchy > "$design_name.area.rpt"
    report_timing -delay_type max -nworst 10 -max_paths 10 -significant_digits 9 > "$design_name.timing.rpt"
    report_timing -from [get_ports req_data*] -delay_type max -max_paths 3 -significant_digits 9 > "$design_name.input_stage.timing.rpt"
    report_timing -to [get_ports {rsp_valid rsp_status*}] -delay_type max -max_paths 5 -significant_digits 9 > "$design_name.normal_response.timing.rpt"
    report_timing -to [get_ports {raw_req_valid raw_req_index*}] -delay_type max -max_paths 5 -significant_digits 9 > "$design_name.raw_address.timing.rpt"
    report_qor > "$design_name.qor.rpt"
    report_reference > "$design_name.reference.rpt"
    report_resources > "$design_name.resources.rpt"
    set paths [get_timing_paths -delay_type max -nworst 1 -max_paths 1]
    if {[sizeof_collection $paths] == 1} {
        set path [index_collection $paths 0]
        save_text critical_path.json "{\"slack_ns\":[expr {[get_attribute $path slack] / $ns_scale}],\"arrival_ns\":[expr {[get_attribute $path arrival] / $ns_scale}]}"
    }
    if {![write -hierarchy -format verilog -output "$design_name.netlist.v"]} {error "Netlist write failed"}
    if {![write -hierarchy -format ddc -output "$design_name.ddc"]} {error "DDC write failed"}
    write_sdc "$design_name.sdc"
    save_text STATUS.txt SYNTHESIS_COMPLETED
}
if {[catch {run_flow} message options]} {
    puts stderr "SEC60G_FLOW_FAILED: $message"
    if {[dict exists $options -errorinfo]} {puts stderr [dict get $options -errorinfo]}
    save_text STATUS.txt FAILED
    exit 1
}
exit 0
