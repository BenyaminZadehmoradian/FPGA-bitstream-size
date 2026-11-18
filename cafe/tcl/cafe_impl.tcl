# -----------------------------------------------------------------------------
# cafe_impl.tcl - implement one candidate floorplan from the synthesis checkpoint
# and measure it.
#
#   vivado -mode batch -nojournal -log impl.log -source cafe_impl.tcl -tclargs job.tcl
#
# job.tcl defines a dict JOB:
#   dcp              synthesis checkpoint (from cafe_prepare.tcl)
#   ranges           pblock ranges; empty = no floorplan (Vivado default placement)
#   contain_routing  1 = CONTAIN_ROUTING on the pblock
#   io_near_cr       if set: every top-level port without a PACKAGE_PIN (except
#                    clocks) is pinned in this clock region (or the nearest one)
#   io_std           I/O standard for those pins (default LVCMOS18: valid in 7-series
#                    HR/HP and UltraScale+ HP/HD banks alike)
#   opt_directive, place_directive, phys_opt, route_directive
#   bit_props        dict PROPERTY value applied before write_bitstream
#                    (COMPRESS is always TRUE for the measured bitstream)
#   uncompressed     1 = also write the uncompressed bitstream
#   clock_period     override the period of the primary clocks (ns)
#   keep_dcp         1 = keep routed.dcp
# Writes result.txt (key=value), cafe.bit/.bin, DONE / FAILED
# -----------------------------------------------------------------------------
set jobfile [file normalize [lindex $argv 0]]
source $jobfile
cd [file dirname $jobfile]

proc j {key {default ""}} {
    global JOB
    if {[dict exists $JOB $key]} { return [dict get $JOB $key] }
    return $default
}
set R [open result.txt w]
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
    foreach pt $ports {
        if {[lsearch -exact $clkports $pt] >= 0} { continue }
        while {$i < [llength $pool]} {
            set st [lindex $pool $i]; incr i
            set pin [get_package_pins -quiet -of_objects [get_sites $st]]
            if {$pin eq ""} { continue }
            set cc 0; catch {set cc [get_property IS_CLK_CAPABLE $pin]}
            if {$cc eq "1"} { continue }
            if {[catch {set_property PACKAGE_PIN $pin $pt; set_property IOSTANDARD $std $pt}]} { continue }
            incr n
            break
        }
    }
    foreach c $clkports { catch {set_property IOSTANDARD $std $c} }
    r io_pinned $n
    r io_cr $cr0
}

set status [catch {
    open_checkpoint [j dcp]
    r part [get_property PART [current_design]]
    r vivado_version [version -short]
    foreach chk {NSTD-1 UCIO-1} { catch {set_property SEVERITY {Warning} [get_drc_checks $chk]} }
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
    set oargs {}
    if {[j opt_directive] ne ""} { lappend oargs -directive [j opt_directive] }
    opt_design {*}$oargs
    lap opt
    if {[llength [j ranges]]} {
        set pb [create_pblock cafe_pb]
        resize_pblock $pb -add [j ranges]
        set cells [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL && PRIMITIVE_GROUP != IO && PRIMITIVE_GROUP != CLOCK && PRIMITIVE_GROUP != CONFIGURATION && PRIMITIVE_GROUP != OTHERS && PRIMITIVE_GROUP != I/O}]
        add_cells_to_pblock $pb $cells
        if {[j contain_routing 0]} { set_property CONTAIN_ROUTING 1 $pb }
        r pb_cells [llength $cells]
    }
    place_design -directive [j place_directive Default]
    if {[j phys_opt] ne ""} { phys_opt_design -directive [j phys_opt] }
    lap place
    route_design -directive [j route_directive Default]
    lap route
    # ---- measurements
    set s [report_route_status -return_string]
    if {[regexp {routing errors[ .]*:\s*(\d+)} $s -> n]} { r route_errors $n }
    if {[regexp {unrouted nets[ .]*:\s*(\d+)} $s -> n]} { r unrouted $n }
    catch { set tp [get_timing_paths -quiet -max_paths 1 -setup]; if {$tp ne ""} { r wns [get_property SLACK $tp] } }
    catch { set tp [get_timing_paths -quiet -max_paths 1 -hold];  if {$tp ne ""} { r whs [get_property SLACK $tp] } }
    catch {
        report_timing_summary -quiet -no_header -no_detailed_paths -file timing.rpt
        set fh [open timing.rpt r]; set s [read $fh]; close $fh
        if {[regexp {WNS\(ns\)\s+TNS\(ns\).*?\n\s*-+.*?\n\s*(\S+)\s+(\S+)\s+(\d+)} $s -> w tns nf]} { r tns $tns; r failing_endpoints $nf }
    }
    catch {
        set s [report_power -return_string]
        if {[regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9.]+)} $s -> v]} { r power_w $v }
    }
    catch {
        set cells [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL}]
        set pg [colcr_of [get_tiles -quiet -of_objects [get_sites -quiet -of_objects $cells]]]
        r place_colcr [llength $pg]
        set nets [get_nets -hierarchical -quiet -filter {TYPE == SIGNAL || TYPE == GLOBAL_CLOCK || TYPE == REGIONAL_CLOCK || TYPE == LOCAL_CLOCK}]
        set rt {}
        if {[catch {set rt [get_tiles -quiet -of_objects $nets]}] || [llength $rt] == 0} {
            set rt [get_tiles -quiet -of_objects [get_pips -quiet -of_objects $nets]]
        }
        set rg [colcr_of $rt]
        r route_colcr [llength $rg]
        r all_colcr [llength [lsort -unique [concat $pg $rg]]]
    }
    lap measure
    if {[j keep_dcp 0]} { write_checkpoint -force routed.dcp }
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
