source [file join $env(SEC60FAST_VIEW_RUN) scripts config.tcl]
set target_library [list $cell_library]
set link_library [concat [list *] $target_library]
read_ddc [file join $env(SEC60FAST_VIEW_RUN) sec60_fast_top.ddc]
current_design sec60_fast_top
link
