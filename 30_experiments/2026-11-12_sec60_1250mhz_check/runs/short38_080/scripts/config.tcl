# UMC28 identical PVT and IO assumptions to the original MC-buffer core.
# ns/fF values are converted using report_units by script.tcl.
set cell_library /media/0/LogicLibraries/UMC/28nm/35hs/hsl/lvt/latest/liberty/logic_synth/um28nchllogl35hsl140f_ssgwc0p9v125c.db
set design_name sec60_fast_top
set clock_period_ns 2.0
set setup_uncertainty_ns 0.0
set input_delay_ns 0.1
set output_delay_ns 0.1
set input_transition_ns 0.02
set output_load_ff 2.0
set nand2_reference_cell STQ_ND2_1
set cores 4
if {[info exists env(SEC60FAST_PERIOD_NS)]} {set clock_period_ns $env(SEC60FAST_PERIOD_NS)}
if {[info exists env(SEC60FAST_CORES)]} {set cores $env(SEC60FAST_CORES)}
if {![string is double -strict $clock_period_ns] || $clock_period_ns <= 0} {
    error "clock_period_ns must be positive"
}
if {![string is integer -strict $cores] || $cores < 1 || $cores > 63} {
    error "cores must be between 1 and 63"
}
