# Reopen a saved netlist; no synthesis. GUI use requires X11/display support.
source [file join $env(SEC60MC_VIEW_RUN) scripts config.tcl]
set target_library [list $cell_library]
set link_library [concat [list *] $target_library]
read_ddc [file join $env(SEC60MC_VIEW_RUN) sec60_mc_top.ddc]
current_design sec60_mc_top
link
