# -----------------------------------------------------------------------------
# cafe_impl.tcl - implement one candidate floorplan from the synthesis checkpoint
# and measure it.
#
#   vivado -mode batch -nojournal -log impl.log -source cafe_impl.tcl -tclargs job.tcl
#
# job.tcl defines a dict JOB:
#   dcp              synthesis checkpoint (from cafe_prepare.tcl)
#   xdc_files        constraint files read right after open_checkpoint, i.e. the
#                    floorplan is applied exactly as the delivered best_pblock.xdc
#                    is applied in the user's flow (no floorplan = no files)
#   io_near_cr       if set: every top-level port without a PACKAGE_PIN (except
#                    clocks) is pinned in this clock region (or the nearest one);
#                    the chosen pins are written to pins.xdc
#   allow_unplaced_io 1 = downgrade DRC NSTD-1 / UCIO-1 to warnings so that a design
#                    without pin constraints still gets a bitstream. Such a bitstream
#                    is for size measurement only - NOT safe to load on a board.
#   io_std           I/O standard for those pins (default LVCMOS18: valid in 7-series
#                    HR/HP and UltraScale+ HP/HD banks alike)
#   opt_directive, place_directive, phys_opt, route_directive
#   bit_props        dict PROPERTY value applied before write_bitstream
#                    (COMPRESS is always TRUE for the measured bitstream)
#   uncompressed     1 = also write the uncompressed bitstream
#   clock_period     override the period of the primary clocks (ns)
#   keep_dcp         1 = keep routed.dcp
#   netlist_check    1 = write the functional netlist after opt_design and after
#                    route_design (write_verilog -mode funcsim: netlist_opt.v,
#                    netlist_route.v); cafe hashes them to show that a floorplan
#                    did not change the implemented function
#   stop_after       "place" = stop after placement: measure the placed footprint,
#                    write placed.dcp and PLACED (no routing, no bitstream) - the
#                    screening stage of cafe --route-top
#   placed_dcp       continue from this placed checkpoint (written by stop_after
#                    place in the same folder): route, measure, write the bitstream.
#                    result.txt is appended to, so the placement numbers stay.
# Writes result.txt (key=value), cafe.bit/.bin, pins.xdc (if io_near_cr), DONE / FAILED
# -----------------------------------------------------------------------------
set jobfile [file normalize [lindex $argv 0]]
source $jobfile
cd [file dirname $jobfile]

proc j {key {default ""}} {
    global JOB
    if {[dict exists $JOB $key]} { return [dict get $JOB $key] }
    return $default
}
set R [open result.txt [expr {[j placed_dcp] ne "" ? "a" : "w"}]]
proc r {key value} {
    global R
    regsub -all {[\r\n]+} $value { } value
    puts $R "$key=$value"
    flush $R
}
set ::T0 [clock milliseconds]
proc lap {name} {
    set now [clock milliseconds]
    r t_$name [format %.1f [expr {($now - $::T0) / 1000.0}]]
    set ::T0 $now
}

proc colcr_of {tiles} {
    set out {}
    if {[llength $tiles] == 0} { return $out }
    set cols [get_property COLUMN $tiles]
    set crs {}
    if {[catch {set crs [get_property CLOCK_REGION $tiles]}] || [llength $crs] != [llength $tiles]} {
        set crs {}
        foreach t $tiles { set c ""; catch {set c [get_clock_regions -quiet -of_objects $t]}; lappend crs $c }
    }
    foreach c $cols k $crs { dict set out "$c,$k" 1 }
    return [dict keys $out]
}

proc place_footprint {} {
    set cells [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL}]
    return [colcr_of [get_tiles -quiet -of_objects [get_sites -quiet -of_objects $cells]]]
}

proc write_netlist {file} {
    if {[catch {write_verilog -force -mode funcsim $file} e]} { r netlist_error "$file: $e"; return }
    r [file rootname $file]_cells [llength [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE}]]
}

proc pin_ports_near {cr0 std} {
    set ports [get_ports -quiet -filter {(DIRECTION == IN || DIRECTION == OUT) && PACKAGE_PIN == ""}]
    # leave clock inputs to Vivado (they need clock-capable pins)
    set clkports [get_ports -quiet -filter {NAME =~ *clk* || NAME =~ *CLK*}]
    foreach c [get_clocks -quiet] {
        foreach sp [get_property SOURCE_PINS $c] {
            set p [get_ports -quiet $sp]
            if {$p ne ""} { lappend clkports $p }
        }
    }
    # 7-series: IOB33*/IOB18*; UltraScale+: HPIOB_*, HDIOB_*
    set sites [get_sites -quiet -filter {(SITE_TYPE =~ IOB* || SITE_TYPE =~ HPIOB* || SITE_TYPE =~ HDIOB* || SITE_TYPE =~ HRIOB*) && IS_BONDED}]
    if {[llength $sites] == 0} { r io_error "no bonded IOB sites found"; return }
    set bycr {}
    foreach st $sites c [get_property CLOCK_REGION $sites] { if {$c ne ""} { dict lappend bycr $c $st } }
    if {![dict exists $bycr $cr0]} {
        regexp {X(\d+)Y(\d+)} $cr0 -> x0 y0
        set best ""; set bd 1e9
        foreach c [dict keys $bycr] {
            regexp {X(\d+)Y(\d+)} $c -> x y
            set d [expr {abs($y - $y0) * 10 + abs($x - $x0)}]
            if {$d < $bd} { set bd $d; set best $c }
        }
        set cr0 $best
    }
    if {$cr0 eq ""} { r io_error "no bonded IOB"; return }
    # the pool: that region first, then the others by distance
    regexp {X(\d+)Y(\d+)} $cr0 -> x0 y0
    set order {}
    foreach c [dict keys $bycr] {
        regexp {X(\d+)Y(\d+)} $c -> x y
        lappend order [list [expr {abs($y - $y0) * 10 + abs($x - $x0)}] $c]
    }
    set pool {}
    foreach e [lsort -integer -index 0 $order] { lappend pool {*}[lsort [dict get $bycr [lindex $e 1]]] }
    set n 0; set i 0
    set px [open pins.xdc w]
    puts $px "# pins chosen by cafe (--io near) next to the floorplan - check them against your board"
    foreach pt $ports {
        if {[lsearch -exact $clkports $pt] >= 0} { continue }
        while {$i < [llength $pool]} {
            set st [lindex $pool $i]; incr i
            set pin [get_package_pins -quiet -of_objects [get_sites $st]]
            if {$pin eq ""} { continue }
            set cc 0; catch {set cc [get_property IS_CLK_CAPABLE $pin]}
            if {$cc eq "1"} { continue }
            if {[catch {set_property PACKAGE_PIN $pin $pt; set_property IOSTANDARD $std $pt}]} { continue }
            puts $px "set_property PACKAGE_PIN $pin \[get_ports {$pt}\]"
            puts $px "set_property IOSTANDARD $std \[get_ports {$pt}\]"
            incr n
            break
        }
    }
    foreach c [lsort -unique $clkports] {
        if {![catch {set_property IOSTANDARD $std $c}]} { puts $px "set_property IOSTANDARD $std \[get_ports {$c}\]" }
    }
    close $px
    r io_pinned $n
    r io_cr $cr0
}

set status [catch {
  if {[j placed_dcp] ne ""} {
    # second stage of cafe --route-top: the placement (incl. pins, floorplan and
    # clock period) is in the checkpoint
    open_checkpoint [j placed_dcp]
    if {[j allow_unplaced_io 0]} {
        foreach chk {NSTD-1 UCIO-1} { catch {set_property SEVERITY {Warning} [get_drc_checks $chk]} }
    }
    r routed_from placed.dcp
    lap load
  } else {
    open_checkpoint [j dcp]
    r part [get_property PART [current_design]]
    r vivado_version [version -short]
    if {[j allow_unplaced_io 0]} {
        foreach chk {NSTD-1 UCIO-1} { catch {set_property SEVERITY {Warning} [get_drc_checks $chk]} }
    }
    # clock_period: redefine every primary clock with this period (replicate runs
    # perturb it by a fraction of a percent - Vivado has no placer seed)
    if {[j clock_period] ne ""} {
        foreach c [get_clocks -quiet] {
            set src [get_property SOURCE_PINS $c]
            if {[llength [get_ports -quiet $src]]} {
                create_clock -name [get_property NAME $c] -period [j clock_period] [get_ports $src]
            }
        }
        r clock_period [j clock_period]
    }
    if {[j io_near_cr] ne ""} { pin_ports_near [j io_near_cr] [j io_std LVCMOS18] }
    # the floorplan and any other constraints, as the user's flow will read them
    foreach x [j xdc_files {}] { read_xdc $x }
    if {[llength [get_pblocks -quiet]]} {
        r pb_cells [llength [get_cells -quiet -of_objects [get_pblocks -quiet]]]
    }
    set nunc [llength [get_ports -quiet -filter {PACKAGE_PIN == "" && (DIRECTION == IN || DIRECTION == OUT || DIRECTION == INOUT)}]]
    r unconstrained_ports $nunc
    set oargs {}
    if {[j opt_directive] ne ""} { lappend oargs -directive [j opt_directive] }
    opt_design {*}$oargs
    lap opt
    if {[j netlist_check 0]} { write_netlist netlist_opt.v; lap netlist_opt }
    place_design -directive [j place_directive Default]
    if {[j phys_opt] ne ""} { phys_opt_design -directive [j phys_opt] }
    lap place
    if {[j stop_after] eq "place"} {
        if {[catch { r place_colcr [llength [place_footprint]] } e]} { r measure_error "place footprint: $e" }
        if {[catch { set tp [get_timing_paths -quiet -max_paths 1 -setup]; if {$tp ne ""} { r place_wns [get_property SLACK $tp] } } e]} { r measure_error "place wns: $e" }
        write_checkpoint -force placed.dcp
        lap checkpoint
        set ::PLACED_ONLY 1
        return
    }
  }
    route_design -directive [j route_directive Default]
    lap route
    if {[j netlist_check 0]} { write_netlist netlist_route.v; lap netlist_route }
    # ---- measurements
    # routing: report text first, net ROUTE_STATUS as cross-check; if neither can
    # be read the result stays unknown and the run is rejected (fail-closed)
    set s [report_route_status -return_string]
    if {[regexp {routing errors[ .]*:\s*(\d+)} $s -> n]} { r route_errors $n }
    if {[regexp {unrouted nets[ .]*:\s*(\d+)} $s -> n]} { r unrouted $n }
    if {[catch {
        set bad [get_nets -quiet -hierarchical -filter {ROUTE_STATUS == UNROUTED || ROUTE_STATUS == PARTIAL || ROUTE_STATUS == CONFLICTS}]
        r route_bad_nets [llength $bad]
    } e]} { r measure_error "route_status: $e" }
    if {[catch { set tp [get_timing_paths -quiet -max_paths 1 -setup]; if {$tp ne ""} { r wns [get_property SLACK $tp] } } e]} { r measure_error "wns: $e" }
    if {[catch { set tp [get_timing_paths -quiet -max_paths 1 -hold];  if {$tp ne ""} { r whs [get_property SLACK $tp] } } e]} { r measure_error "whs: $e" }
    if {[catch {
        report_timing_summary -quiet -no_header -no_detailed_paths -file timing.rpt
        set fh [open timing.rpt r]; set lines [split [read $fh] "\n"]; close $fh
        # Design Timing Summary: header line with WNS(ns) ... THS(ns), a dashed line, then the values
        for {set i 0} {$i < [llength $lines]} {incr i} {
            set h [lindex $lines $i]
            if {[string match "*WNS(ns)*TNS(ns)*WHS(ns)*THS(ns)*" $h]} {
                set v [regexp -all -inline {\S+} [lindex $lines [expr {$i + 2}]]]
                if {[llength $v] >= 8} {
                    r tns [lindex $v 1]; r failing_endpoints [lindex $v 2]
                    r ths [lindex $v 5]; r hold_failing_endpoints [lindex $v 6]
                }
                break
            }
        }
    } e]} { r measure_error "timing summary: $e" }
    if {[catch {
        set s [report_power -return_string]
        if {[regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9.]+)} $s -> v]} { r power_w $v }
    } e]} { r measure_error "power: $e" }
    if {[catch {
        set pg [place_footprint]
        r place_colcr [llength $pg]
        set nets [get_nets -hierarchical -quiet -filter {TYPE == SIGNAL || TYPE == GLOBAL_CLOCK || TYPE == REGIONAL_CLOCK || TYPE == LOCAL_CLOCK}]
        set rt {}
        if {[catch {set rt [get_tiles -quiet -of_objects $nets]}] || [llength $rt] == 0} {
            set rt [get_tiles -quiet -of_objects [get_pips -quiet -of_objects $nets]]
        }
        set rg [colcr_of $rt]
        r route_colcr [llength $rg]
        r all_colcr [llength [lsort -unique [concat $pg $rg]]]
    } e]} { r measure_error "footprint: $e" }
    lap measure
    if {[j keep_dcp 0]} { write_checkpoint -force routed.dcp }
    file delete -force placed.dcp
    # ---- bitstream(s)
    dict for {k v} [j bit_props {}] {
        if {[catch {set_property $k $v [current_design]} e]} { r bit_prop_error "$k: $e" }
    }
    set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]
    write_bitstream -force -bin_file cafe.bit
    r bytes_compressed [file size cafe.bin]
    if {[j uncompressed 0]} {
        set_property BITSTREAM.GENERAL.COMPRESS FALSE [current_design]
        write_bitstream -force -bin_file cafe_u.bit
        r bytes_uncompressed [file size cafe_u.bin]
        file delete -force cafe_u.bit cafe_u.bin
    }
    lap bitstream
} msg]
if {$status == 2 && [info exists ::PLACED_ONLY]} {
    close $R
    close [open PLACED w]
    exit 0
}
if {$status} {
    r error $msg
    close $R
    set f [open FAILED w]; puts $f $msg; puts $f $::errorInfo; close $f
    puts "ERROR: $msg"
    exit 1
}
close $R
close [open DONE w]
exit 0
