# -----------------------------------------------------------------------------
# cafe.tcl - use cafe from an open Vivado session (project or non-project).
#
#   source <repo>/cafe/tcl/cafe.tcl
#   open_run synth_1                      ;# or any open post-synthesis design
#   cafe::optimize -k 6 -j 4 -out ./cafe_out
#   cafe::apply ./cafe_out                ;# adds best_pblock.xdc to the design
#
# cafe::optimize writes the open design as a checkpoint and runs the Python
# flow (python3 -m cafe optimize --dcp ...) with the same Vivado. Every other
# argument is passed through unchanged, in order - flags without a value
# (--fresh, --uncompressed ...) and options with several values (--fills 0.85 0.7)
# included (see python3 -m cafe optimize -h).
# -----------------------------------------------------------------------------
namespace eval cafe {
    variable root [file normalize [file join [file dirname [info script]] .. ..]]

    # split the output directory from the arguments that go to Python
    proc split_args {argl} {
        set out cafe_out
        set pass {}
        set n [llength $argl]
        for {set i 0} {$i < $n} {incr i} {
            set a [lindex $argl $i]
            if {$a in {-out --out -o}} {
                if {$i + 1 >= $n} { error "cafe: $a needs a directory" }
                incr i
                set out [lindex $argl $i]
            } else {
                lappend pass $a
            }
        }
        return [list $out $pass]
    }

    proc optimize {args} {
        variable root
        lassign [split_args $args] out pass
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
        # PYTHONPATH only for this call, with the platform's separator
        set sep [expr {$::tcl_platform(platform) eq "windows" ? ";" : ":"}]
        set had [info exists ::env(PYTHONPATH)]
        if {$had} { set old $::env(PYTHONPATH) }
        set ::env(PYTHONPATH) [expr {$had ? "$root$sep$old" : $root}]
        set rc [catch {exec {*}$cmd >@ stdout 2>@ stderr} e]
        if {$had} { set ::env(PYTHONPATH) $old } else { unset ::env(PYTHONPATH) }
        if {$rc} { puts "cafe: $e" }
        if {[file exists [file join $out summary.json]]} {
            set fh [open [file join $out summary.json]]; puts [read $fh]; close $fh
        }
        puts "cafe: report in [file join $out report.md]"
    }

    # the winner according to summary.json of THIS run ("" if none or the baseline)
    proc best_of {out} {
        set f [file join $out summary.json]
        if {![file exists $f]} { return "" }
        set fh [open $f]; set s [read $fh]; close $fh
        if {[regexp {"best":\s*"([^"]+)"} $s -> b]} { return $b }
        return ""
    }

    proc apply {{out cafe_out}} {
        set best [best_of $out]
        set x [file normalize [file join $out best_pblock.xdc]]
        if {$best eq "" || $best eq "free" || ![file exists $x]} {
            puts "cafe: no floorplan beat the default flow in $out - nothing applied"
            return
        }
        set f [file join $out summary.json]
        set fh [open $f]; set s [read $fh]; close $fh
        if {[regexp {"board_safe":\s*false} $s]} {
            puts "cafe: WARNING - this result is not board-safe (pins chosen by cafe or unconstrained ports); check the pins in $x"
        }
        if {[llength [get_files -quiet $x]] == 0 && ![catch {current_project}]} {
            add_files -fileset constrs_1 -norecurse $x
            set_property USED_IN_SYNTHESIS false [get_files $x]
            puts "cafe: added $x ($best) to constrs_1 (implementation only); it also sets BITSTREAM.GENERAL.COMPRESS"
        } else {
            read_xdc $x
            puts "cafe: read $x ($best) into the open design"
        }
    }
}
