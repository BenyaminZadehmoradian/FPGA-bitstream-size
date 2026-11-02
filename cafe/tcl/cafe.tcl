# -----------------------------------------------------------------------------
# cafe.tcl - use cafe from an open Vivado session (project or non-project).
#
#   source <repo>/cafe/tcl/cafe.tcl
#   open_run synth_1                      ;# or any open post-synthesis design
#   cafe::optimize -k 6 -j 4 -out ./cafe_out
#   cafe::apply ./cafe_out                ;# adds best_pblock.xdc to the design
#
# cafe::optimize writes the open design as a checkpoint and runs the Python
# flow (python3 -m cafe optimize --dcp ...) with the same Vivado; every extra
# argument is passed through (see python3 -m cafe optimize -h).
# -----------------------------------------------------------------------------
namespace eval cafe {
    variable root [file normalize [file join [file dirname [info script]] .. ..]]

    proc optimize {args} {
        variable root
        set out cafe_out
        set pass {}
        foreach {k v} $args {
            if {$k eq "-out"} { set out $v } else { lappend pass $k $v }
        }
        set out [file normalize $out]
        file mkdir $out
        set dcp [file join $out synth_in.dcp]
        write_checkpoint -force $dcp
        set viv vivado
        if {[info exists ::env(XILINX_VIVADO)]} { set viv [file join $::env(XILINX_VIVADO) bin vivado] }
        set py python3
        if {[info exists ::env(CAFE_PYTHON)]} { set py $::env(CAFE_PYTHON) }
        set cmd [list $py -m cafe optimize --dcp $dcp --vivado $viv -o $out {*}$pass]
        puts "cafe: [join $cmd { }]"
        set ::env(PYTHONPATH) $root[expr {[info exists ::env(PYTHONPATH)] ? ":$::env(PYTHONPATH)" : ""}]
        if {[catch {exec {*}$cmd >@ stdout 2>@ stderr} e]} { puts "cafe: $e" }
        if {[file exists [file join $out summary.json]]} {
            set fh [open [file join $out summary.json]]; puts [read $fh]; close $fh
        }
        puts "cafe: report in [file join $out report.md]"
    }

    proc apply {{out cafe_out}} {
        set x [file normalize [file join $out best_pblock.xdc]]
        if {![file exists $x]} { puts "cafe: no floorplan beat the default flow (no best_pblock.xdc)"; return }
        if {[llength [get_files -quiet $x]] == 0 && ![catch {current_project}]} {
            add_files -fileset constrs_1 -norecurse $x
            set_property USED_IN_SYNTHESIS false [get_files $x]
            puts "cafe: added $x to constrs_1 (implementation only)"
        } else {
            read_xdc $x
            puts "cafe: read $x into the open design"
        }
        catch {set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]}
    }
}
