# -----------------------------------------------------------------------------
# build.tcl - one isolated implementation run (Vivado non-project, batch mode)
#
#   vivado -mode batch -nojournal -log vivado.log -source build.tcl -tclargs point.tcl
#
# point.tcl (written by experiments/run.py) defines a Tcl dict CFG. Keys
# (every key except part/top/rtl is optional; defaults reproduce S01-S08):
#   part, top, rtl, mems, generics      design + device
#   synth_args           extra synth_design arguments (list)
#   clock_period         ns; >0 writes create_clock on port clk before synthesis
#   xdc_lines            extra XDC lines read before synthesis (list)
#   opt_skip             1 = no opt_design
#   opt_directive        opt_design -directive (empty = plain opt_design)
#   opt_args             extra opt_design arguments
#   power_opt            1 = power_opt_design before placement
#   pblock               dict, floorplan the whole design (see make_pblock)
#   place_directive      place_design -directive (default Default)
#   place_args           extra place_design arguments
#   post_place_power_opt 1 = power_opt_design after placement
#   phys_opt             phys_opt_design -directive after placement (empty = none)
#   route_directive      route_design -directive (default Default)
#   route_args           extra route_design arguments
#   post_route_phys_opt  phys_opt_design -directive after routing (empty = none)
#   tcl_post_synth       Tcl commands run (each in catch) after synthesis
#   metrics              1 (default) = timing, power, control sets, cell mix and
#                        placement/routing footprint written as m_* facts
#   route_footprint      1 (default) = also the routing footprint (slower)
#   drc_downgrade        DRC checks turned into warnings
#   variants             list of {name props}; props = dict PROPERTY value
#                        (a key starting with '?' is optional)
#   auto_bitstream_props 1 = add one variant for EVERY legal value of EVERY
#                        BITSTREAM.* / CONFIG_* property of this device
#   auto_compress_too    1 = each auto variant is also written with COMPRESS
#   auto_range           {first count}: only that slice of the auto variants
#   io_place             {mode near|far|scatter cr X0Y0}: pin locations (see place_ios)
#   pair_generics        generics of a second revision built after the first one
#   pair_incremental     1 = the second revision uses read_checkpoint -incremental
#   cct, cct_args        calc_config_time for every variant
#
# Every variant is written from a FRESH open_checkpoint of the routed design,
# so bitstream properties of one variant can never leak into the next one.
# Outputs (in the run directory): facts.txt, util.rpt, route.rpt, timing.rpt,
# power.rpt, stages.csv, outputs.csv, auto_variants.csv, v_<name>.bin, DONE/FAILED
# -----------------------------------------------------------------------------

set cfgfile [file normalize [lindex $argv 0]]
source $cfgfile
cd [file dirname $cfgfile]

proc cfg {key {default ""}} {
    global CFG
    if {[dict exists $CFG $key]} { return [dict get $CFG $key] }
    return $default
}

set stages [open stages.csv w]
puts $stages "stage,seconds"
set ::T0 [clock milliseconds]
proc stage_done {name} {
    global stages
    set now [clock milliseconds]
    puts $stages "$name,[format %.1f [expr {($now - $::T0) / 1000.0}]]"
    flush $stages
    set ::T0 $now
}

proc fact {fh key value} {
    regsub -all {[\r\n]+} $value { } value
    puts $fh "$key=$value"
    flush $fh
}

proc downgrade_drcs {} {
    foreach chk [cfg drc_downgrade {NSTD-1 UCIO-1}] {
        if {[catch {set_property SEVERITY {Warning} [get_drc_checks $chk]} err]} {
            puts "INFO: could not downgrade $chk: $err"
        }
    }
}

proc count_cells {filter} {
    if {[catch {set n [llength [get_cells -hierarchical -quiet -filter $filter]]}]} { return -1 }
    return $n
}

# ----------------------------------------------------------------------------- pblock
# Floorplan the whole design into one rectangle.
#   mode slices (default):
#     fill      target LUT/FF fill of the rectangle (0..1, default 0.7)
#     rows_cr   rectangle height in clock-region heights (1 = one CR = one
#               configuration-frame row; 0 = full device height)
#     cr_row    clock-region row the rectangle starts in (default 0)
#     y0_cr     extra vertical offset in CR heights (0.5 = misaligned by half)
#     x0_frac   left edge as a fraction of the SLICE columns (default 0)
#   mode cr:  regions {X0Y0 X1Y0 ...}  whole clock regions
#   contain_routing 1 = CONTAIN_ROUTING on the pblock
proc pb_get {spec key default} {
    if {[dict exists $spec $key]} { return [dict get $spec $key] }
    return $default
}

proc make_pblock {spec facts} {
    set mode [pb_get $spec mode slices]
    set pb [create_pblock pb_design]
    set cells [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL && PRIMITIVE_GROUP != IO && PRIMITIVE_GROUP != CLOCK && PRIMITIVE_GROUP != CONFIGURATION && PRIMITIVE_GROUP != OTHERS && PRIMITIVE_GROUP != I/O}]
    fact $facts pb_cells [llength $cells]
    if {$mode eq "cr"} {
        set ranges {}
        foreach r [pb_get $spec regions {X0Y0}] { lappend ranges "CLOCKREGION_$r:CLOCKREGION_$r" }
        resize_pblock $pb -add $ranges
        fact $facts pb_range [join $ranges { }]
    } else {
        set fill    [pb_get $spec fill 0.7]
        set rows_cr [pb_get $spec rows_cr 1.0]
        set cr_row  [pb_get $spec cr_row 0]
        set y0_cr   [pb_get $spec y0_cr 0.0]
        set x0_frac [pb_get $spec x0_frac 0.0]
        # demand
        set p [get_parts [cfg part]]
        set nsl [get_property SLICES $p]
        set lut_cap [expr {double([get_property LUT_ELEMENTS $p]) / $nsl}]
        set ff_cap  [expr {double([get_property FLIPFLOPS $p]) / $nsl}]
        # LUT / FF demand as Vivado reports it: counting cells double-counted the
        # sub-cells of LUTRAM macros (review B11; same fix as cafe_prepare.tcl)
        set nl [count_cells {REF_NAME =~ LUT*}]
        set nf [count_cells {REF_NAME =~ FD*}]
        set nm [count_cells {REF_NAME =~ RAM* && REF_NAME !~ RAMB*}]
        set nl [expr {$nl + 2 * $nm}]
        catch {
            set u [report_utilization -return_string]
            if {[regexp {\|\s*(?:Slice|CLB) LUTs\*?\s*\|\s*(\d+)} $u -> n]} { set nl $n }
            if {[regexp {\|\s*(?:Slice|CLB) Registers\s*\|\s*(\d+)} $u -> n]} { set nf $n }
        }
        set need_s [expr {int(ceil(max($nl / $lut_cap, $nf / $ff_cap) / $fill)) + 1}]
        # FIFOs use block-RAM sites; UltraScale+ DSP48E2 has 9 INTERNAL sub-cells each
        set need_b36 [expr {[count_cells {(REF_NAME =~ RAMB36* || REF_NAME =~ FIFO36*) && PRIMITIVE_LEVEL != INTERNAL}] + ([count_cells {(REF_NAME =~ RAMB18* || REF_NAME =~ FIFO18*) && PRIMITIVE_LEVEL != INTERNAL}] + 1) / 2}]
        set need_dsp [count_cells {REF_NAME =~ DSP* && PRIMITIVE_LEVEL != INTERNAL}]
        fact $facts pb_need_slices $need_s
        fact $facts pb_need_bram36 $need_b36
        fact $facts pb_need_dsp $need_dsp
        # SLICE grid with RPM coordinates
        set sl [get_sites -quiet -filter {SITE_TYPE =~ SLICE*}]
        set srx [get_property RPM_X $sl]
        set sry [get_property RPM_Y $sl]
        set xs {}; set ys {}
        array set cminx {}; array set cmaxx {}; array set rminy {}; array set rmaxy {}
        foreach s $sl px $srx py $sry {
            if {![regexp {^SLICE_X(\d+)Y(\d+)$} $s -> x y]} { continue }
            lappend xs $x; lappend ys $y
            if {![info exists cminx($x)] || $px < $cminx($x)} { set cminx($x) $px }
            if {![info exists cmaxx($x)] || $px > $cmaxx($x)} { set cmaxx($x) $px }
            if {![info exists rminy($y)] || $py < $rminy($y)} { set rminy($y) $py }
            if {![info exists rmaxy($y)] || $py > $rmaxy($y)} { set rmaxy($y) $py }
        }
        set ymax [tcl::mathfunc::max {*}$ys]
        set xmax [tcl::mathfunc::max {*}$xs]
        # clock-region height in SLICE rows (from the first clock region)
        set crh 0
        catch {
            set cr0 [lindex [lsort [get_clock_regions]] 0]
            set yy {}
            foreach s [get_sites -quiet -of_objects [get_clock_regions $cr0] -filter {SITE_TYPE =~ SLICE*}] {
                if {[regexp {^SLICE_X\d+Y(\d+)$} $s -> y]} { lappend yy $y }
            }
            set crh [expr {[tcl::mathfunc::max {*}$yy] - [tcl::mathfunc::min {*}$yy] + 1}]
        }
        if {$crh <= 0} {
            # fallback: 50 SLICE rows per clock region on 7-series, 60 on UltraScale(+)
            set crh [expr {[string match -nocase "*ULTRASCALE*" [get_property ARCHITECTURE [get_parts [cfg part]]]] ? 60 : 50}]
        }
        fact $facts pb_cr_height $crh
        if {$rows_cr <= 0} {
            set y0 0; set y1 $ymax
        } else {
            set y0 [expr {int(round(($cr_row + $y0_cr) * $crh))}]
            set y1 [expr {$y0 + int(round($rows_cr * $crh)) - 1}]
            if {$y1 > $ymax} { set d [expr {$y1 - $ymax}]; set y1 $ymax; set y0 [expr {max(0, $y0 - $d)}] }
        }
        # SLICE count per column inside [y0,y1]
        array set colcnt {}
        foreach x $xs y $ys {
            if {$y >= $y0 && $y <= $y1} {
                if {[info exists colcnt($x)]} { incr colcnt($x) } else { set colcnt($x) 1 }
            }
        }
        set cols [lsort -integer [array names colcnt]]
        set x0 [expr {int(floor($x0_frac * $xmax))}]
        # whole CLB tiles: a SLICE column starts a tile if the column left of it
        # lies in another tile (7-series: 2 SLICE columns per CLB, UltraScale+: 1).
        # Replaces "x0 even / x1 odd", which was wrong on UltraScale+ (review B10).
        array unset ::tcol
        array set ::tcol {}
        foreach st [get_sites -quiet -filter {SITE_TYPE =~ SLICE* && NAME =~ SLICE_X*Y0}] {
            if {[regexp {^SLICE_X(\d+)Y0$} $st -> xx]} { set ::tcol($xx) [get_property COLUMN [get_tiles -of_objects [get_sites $st]]] }
        }
        proc ::tile_start {x} { upvar #0 tcol t; return [expr {![info exists t($x)] || ![info exists t([expr {$x - 1}])] || $t($x) != $t([expr {$x - 1}])}] }
        proc ::tile_end {x}   { upvar #0 tcol t; return [expr {![info exists t($x)] || ![info exists t([expr {$x + 1}])] || $t($x) != $t([expr {$x + 1}])}] }
        while {$x0 > 0 && ![::tile_start $x0]} { incr x0 -1 }
        # hard blocks with their RPM coordinates
        set hard {}
        # by NAME: the upper RAMB18 of a 7-series tile is a FIFO18E1 site (review B11)
        foreach s [get_sites -quiet -filter {NAME =~ RAMB36_X* || NAME =~ RAMB18_X* || NAME =~ DSP*}] {
            lappend hard $s
        }
        set hrx {}; set hry {}
        if {[llength $hard]} { set hrx [get_property RPM_X $hard]; set hry [get_property RPM_Y $hard] }
        set by0 ""; set by1 ""
        foreach y [array names rminy] {
            if {$y < $y0 || $y > $y1} { continue }
            if {$by0 eq "" || $rminy($y) < $by0} { set by0 $rminy($y) }
            if {$by1 eq "" || $rmaxy($y) > $by1} { set by1 $rmaxy($y) }
        }
        set got 0; set x1 $x0; set ok 0; set bx0 ""; set inside {}
        foreach x $cols {
            if {$x < $x0} { continue }
            if {$bx0 eq ""} { set bx0 $cminx($x) }
            incr got $colcnt($x)
            set x1 $x
            if {$got < $need_s} { continue }
            if {![::tile_end $x1] && [lsearch -exact $cols [expr {$x1 + 1}]] >= 0} { continue }   ;# end on a whole CLB tile
            set bx1 $cmaxx($x1)
            # hard blocks inside the RPM box of the slice rectangle
            set inside {}
            set nb 0; set nd 0
            foreach s $hard hx $hrx hy $hry {
                if {$hx >= $bx0 && $hx <= $bx1 && $hy >= $by0 && $hy <= $by1} {
                    lappend inside $s
                    if {[string match RAMB36* $s]} { incr nb }
                    if {[string match DSP* $s]} { incr nd }
                }
            }
            if {$nb >= $need_b36 && $nd >= $need_dsp} { set ok 1; break }
        }
        if {!$ok} {
            # grow 1: add one clock-region row and try again (keeps the pblock aligned)
            if {[pb_get $spec grow 0] && $rows_cr > 0 && $y1 < $ymax} {
                delete_pblocks $pb
                dict set spec rows_cr [expr {$rows_cr + 1}]
                fact $facts pb_grown_to_rows [dict get $spec rows_cr]
                return [make_pblock $spec $facts]
            }
            error "pblock: device too small for fill=$fill rows_cr=$rows_cr x0_frac=$x0_frac"
        }
        set ranges [list "SLICE_X${x0}Y${y0}:SLICE_X${x1}Y${y1}"]
        # one range per hard-block site type (RAMB18, RAMB36, DSP48...)
        array set lo {}; array set hi {}
        foreach s $inside {
            if {[regexp {^(\w+?)_X(\d+)Y(\d+)$} $s -> pre x y]} {
                if {![info exists lo($pre)]} { set lo($pre) [list $x $y]; set hi($pre) [list $x $y] }
                set lo($pre) [list [expr {min($x, [lindex $lo($pre) 0])}] [expr {min($y, [lindex $lo($pre) 1])}]]
                set hi($pre) [list [expr {max($x, [lindex $hi($pre) 0])}] [expr {max($y, [lindex $hi($pre) 1])}]]
            }
        }
        foreach pre [array names lo] {
            lappend ranges "${pre}_X[lindex $lo($pre) 0]Y[lindex $lo($pre) 1]:${pre}_X[lindex $hi($pre) 0]Y[lindex $hi($pre) 1]"
        }
        resize_pblock $pb -add $ranges
        fact $facts pb_range [join $ranges { }]
        fact $facts pb_x0 $x0
        fact $facts pb_x1 $x1
        fact $facts pb_y0 $y0
        fact $facts pb_y1 $y1
        fact $facts pb_slices $got
    }
    add_cells_to_pblock $pb $cells
    if {[pb_get $spec contain_routing 0]} { set_property CONTAIN_ROUTING 1 $pb }
    if {[pb_get $spec exclude 0]} { set_property EXCLUDE_PLACEMENT 1 $pb }
}

# ----------------------------------------------------------------------------- metrics
# Group a list of tiles by configuration column: (tile COLUMN, clock region).
proc tile_groups {tiles prefix facts} {
    if {[llength $tiles] == 0} { fact $facts ${prefix}_tiles 0; return {} }
    set cols [get_property COLUMN $tiles]
    set crs {}
    if {[catch {set crs [get_property CLOCK_REGION $tiles]}] || [llength $crs] != [llength $tiles] || [lsearch -exact $crs ""] >= 0} {
        set crs {}
        foreach t $tiles {
            set c ""
            catch {set c [get_clock_regions -quiet -of_objects $t]}
            lappend crs $c
        }
    }
    set rows [get_property ROW $tiles]
    array set colcr {}; array set col {}; array set crset {}
    foreach c $cols r $crs {
        set colcr($c,$r) 1; set col($c) 1; set crset($r) 1
    }
    fact $facts ${prefix}_tiles [llength $tiles]
    fact $facts ${prefix}_cols [array size col]
    fact $facts ${prefix}_colcr [array size colcr]
    fact $facts ${prefix}_crs [array size crset]
    fact $facts ${prefix}_col_span [expr {[tcl::mathfunc::max {*}$cols] - [tcl::mathfunc::min {*}$cols] + 1}]
    fact $facts ${prefix}_row_span [expr {[tcl::mathfunc::max {*}$rows] - [tcl::mathfunc::min {*}$rows] + 1}]
    return [array names colcr]
}

proc metrics {facts} {
    # timing
    catch {
        set tp [get_timing_paths -quiet -max_paths 1 -setup]
        if {$tp ne ""} { fact $facts m_wns [get_property SLACK $tp] }
    }
    catch {
        set tp [get_timing_paths -quiet -max_paths 1 -hold]
        if {$tp ne ""} { fact $facts m_whs [get_property SLACK $tp] }
    }
    catch {
        report_timing_summary -quiet -no_header -no_detailed_paths -file timing.rpt
        set fh [open timing.rpt r]; set s [read $fh]; close $fh
        if {[regexp {WNS\(ns\)\s+TNS\(ns\).*?\n\s*-+.*?\n\s*(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)} $s -> wns tns nf nt whs ths]} {
            fact $facts m_tns $tns
            fact $facts m_failing_endpoints $nf
            fact $facts m_timing_endpoints $nt
        }
    }
    # power
    catch {
        report_power -file power.rpt
        set fh [open power.rpt r]; set s [read $fh]; close $fh
        if {[regexp {Total On-Chip Power \(W\)\s*\|\s*([0-9.]+)} $s -> v]} { fact $facts m_power_total_w $v }
        if {[regexp {Dynamic \(W\)\s*\|\s*([0-9.]+)} $s -> v]} { fact $facts m_power_dynamic_w $v }
        if {[regexp {Device Static \(W\)\s*\|\s*([0-9.]+)} $s -> v]} { fact $facts m_power_static_w $v }
    }
    # control sets
    catch {
        report_control_sets -file control_sets.rpt
        set fh [open control_sets.rpt r]; set s [read $fh]; close $fh
        if {[regexp {(?:Total control sets|Number of unique control sets)\s*\|\s*(\d+)} $s -> v]} { fact $facts m_control_sets $v }
    }
    # cell mix
    foreach {k f} {
        m_lut1 {REF_NAME == LUT1} m_lut2 {REF_NAME == LUT2} m_lut3 {REF_NAME == LUT3}
        m_lut4 {REF_NAME == LUT4} m_lut5 {REF_NAME == LUT5} m_lut6 {REF_NAME =~ LUT6*}
        m_ff {REF_NAME =~ FD*} m_carry {REF_NAME =~ CARRY*} m_muxf {REF_NAME =~ MUXF*}
        m_srl {REF_NAME =~ SRL*} m_lutram {REF_NAME =~ RAM* && REF_NAME !~ RAMB*}
        m_ramb36 {REF_NAME =~ RAMB36*} m_ramb18 {REF_NAME =~ RAMB18*} m_dsp {REF_NAME =~ DSP* && PRIMITIVE_LEVEL != INTERNAL}
        m_bufg {REF_NAME =~ BUFG*} m_mmcm {REF_NAME =~ MMCM* || REF_NAME =~ PLL*}
        m_ibuf {REF_NAME =~ IBUF*} m_obuf {REF_NAME =~ OBUF*}
    } {
        fact $facts $k [count_cells $f]
    }
    catch {fact $facts m_nets [llength [get_nets -hierarchical -quiet -filter {TYPE == SIGNAL}]]}
    catch {fact $facts m_ports [llength [get_ports -quiet]]}
    # placement footprint
    set lg {}
    catch {
        set cells [get_cells -hierarchical -quiet -filter {IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL}]
        set sites [get_sites -quiet -of_objects $cells]
        fact $facts m_sites [llength $sites]
        set types {}
        foreach t [get_property SITE_TYPE $sites] { dict incr types $t }
        dict for {t n} $types { fact $facts m_site_$t $n }
        set ss [filter $sites {SITE_TYPE =~ SLICE*}]
        set rx [get_property RPM_X $ss]; set ry [get_property RPM_Y $ss]
        fact $facts m_bbox_w [expr {[tcl::mathfunc::max {*}$rx] - [tcl::mathfunc::min {*}$rx]}]
        fact $facts m_bbox_h [expr {[tcl::mathfunc::max {*}$ry] - [tcl::mathfunc::min {*}$ry]}]
        set lg [tile_groups [get_tiles -quiet -of_objects $sites] m_place $facts]
    } e
    if {$e ne "" && $lg eq ""} { fact $facts m_place_error $e }
    # routing footprint
    if {[cfg route_footprint 1]} {
        set rg {}
        set t0 [clock milliseconds]
        set err [catch {
            set nets [get_nets -hierarchical -quiet -filter {TYPE == SIGNAL || TYPE == GLOBAL_CLOCK || TYPE == REGIONAL_CLOCK || TYPE == LOCAL_CLOCK}]
            set rt {}
            if {[catch {set rt [get_tiles -quiet -of_objects $nets]}] || [llength $rt] == 0} {
                set rt [get_tiles -quiet -of_objects [get_pips -quiet -of_objects $nets]]
            }
            set rg [tile_groups $rt m_route $facts]
        } e]
        if {$err} { fact $facts m_route_error $e }
        fact $facts m_route_fp_seconds [expr {([clock milliseconds] - $t0) / 1000.0}]
        array set all {}
        foreach g $lg { set all($g) 1 }
        foreach g $rg { set all($g) 1 }
        fact $facts m_all_colcr [array size all]
    }
}

# ----------------------------------------------------------------------------- auto variants
# One variant for every legal non-current value of every BITSTREAM.* / CONFIG_*
# property of the open design. Written to auto_variants.csv.
proc auto_variants {} {
    set out {}
    set d [current_design]
    set props [lsort -unique [concat [list_property $d BITSTREAM.*] [list_property $d CONFIG_*] [list_property $d CFGBVS]]]
    set fh [open auto_variants.csv w]
    puts $fh "variant,property,value,default,n_values"
    set i 0
    foreach p $props {
        set vals {}
        catch {set vals [list_property_value $p $d]}
        set cur ""
        catch {set cur [get_property $p $d]}
        if {[llength $vals] == 0} {
            puts $fh "-,$p,,[string map {, ;} $cur],0"
            continue
        }
        foreach v $vals {
            if {[string equal -nocase $v $cur]} { continue }
            set name [format "ap%03d" $i]
            incr i
            lappend out [list $name [dict create $p $v]]
            puts $fh "$name,$p,[string map {, ;} $v],[string map {, ;} $cur],[llength $vals]"
        }
    }
    close $fh
    return $out
}

# ----------------------------------------------------------------------------- I/O placement
# io_place {mode near|far|scatter cr X0Y0 iostd LVCMOS33}: pin every top-level port
# except clk on bonded IOBs - all in clock region `cr` (near), all in the clock
# region farthest from it (far), or round-robin over every clock region (scatter).
proc place_ios {spec facts} {
    set mode [pb_get $spec mode near]
    set cr0  [pb_get $spec cr X0Y0]
    set std  [pb_get $spec iostd LVCMOS33]
    set ports [lsort [get_ports -quiet -filter {NAME != clk && (DIRECTION == IN || DIRECTION == OUT)}]]
    set sites [get_sites -quiet -filter {SITE_TYPE =~ IOB* && IS_BONDED}]
    set bycr {}
    foreach st $sites c [get_property CLOCK_REGION $sites] {
        if {$c ne ""} { dict lappend bycr $c $st }
    }
    set crs [lsort [dict keys $bycr]]
    if {$mode eq "far"} {
        # the clock region with the largest Manhattan distance from cr0
        regexp {X(\d+)Y(\d+)} $cr0 -> x0 y0
        set best ""; set bd -1
        foreach c $crs {
            regexp {X(\d+)Y(\d+)} $c -> x y
            set d [expr {abs($x - $x0) + abs($y - $y0)}]
            if {$d > $bd} { set bd $d; set best $c }
        }
        set order [list $best]
    } elseif {$mode eq "scatter"} {
        set order $crs
    } else {
        set order [list $cr0]
        if {![dict exists $bycr $cr0]} {
            # no IOB in that region: nearest one in the same row
            regexp {X(\d+)Y(\d+)} $cr0 -> x0 y0
            set best ""; set bd 999
            foreach c $crs {
                regexp {X(\d+)Y(\d+)} $c -> x y
                set d [expr {abs($x - $x0) * 10 + abs($y - $y0)}]
                if {$d < $bd} { set bd $d; set best $c }
            }
            set order [list $best]
        }
    }
    set pools {}
    foreach c $order { if {[dict exists $bycr $c]} { lappend pools [lsort [dict get $bycr $c]] } }
    if {[llength $pools] == 0} { fact $facts io_error "no bonded IOB in $order"; return }
    set idx [lrepeat [llength $pools] 0]
    set used {}
    set i 0
    foreach pt $ports {
        set placed 0
        for {set tries 0} {$tries < 400 && !$placed} {incr tries} {
            set pi [expr {$i % [llength $pools]}]
            incr i
            set pool [lindex $pools $pi]
            set k [lindex $idx $pi]
            if {$k >= [llength $pool]} { continue }
            lset idx $pi [expr {$k + 1}]
            set st [lindex $pool $k]
            set pin [get_package_pins -quiet -of_objects [get_sites $st]]
            if {$pin eq ""} { continue }
            # keep clock-capable pins free for clk (scatter used them all: "IO Clock Placer failed")
            set cc 0
            catch {set cc [get_property IS_CLK_CAPABLE $pin]}
            if {$cc eq "1"} { continue }
            if {[catch {
                set_property PACKAGE_PIN $pin $pt
                set_property IOSTANDARD $std $pt
            }]} { continue }
            lappend used [get_property CLOCK_REGION [get_sites $st]]
            set placed 1
        }
    }
    # clk keeps a free (clock-capable) pin but must use the same I/O standard: once
    # every bank holds LVCMOS33 pins, a default-standard clk (LVCMOS18) has no bank left
    catch {set_property IOSTANDARD $std [get_ports -quiet clk]}
    fact $facts io_mode $mode
    fact $facts io_placed [llength $used]
    fact $facts io_regions [lsort -unique $used]
}

# ----------------------------------------------------------------------------- one implementation
# synth -> opt -> (pblock) -> (incremental) -> place -> route; used for the main design
# and, in pair mode, for the second revision of the design.
proc implement {generics facts tag incremental} {
    # ---------------- synthesis ----------------
    foreach f [cfg rtl] { read_verilog $f }
    foreach m [cfg mems] { read_mem $m }
    set sargs [list -top [cfg top top] -part [cfg part]]
    dict for {k v} $generics { lappend sargs -generic "$k=$v" }
    foreach a [cfg synth_args {}] { lappend sargs $a }
    synth_design {*}$sargs
    stage_done synth$tag
    if {[llength [cfg io_place {}]]} { place_ios [cfg io_place] $facts }
    foreach c [cfg tcl_post_synth {}] {
        if {[catch {uplevel #0 $c} e]} { puts "WARNING: tcl_post_synth '$c': $e" }
    }
    fact $facts s_lut  [count_cells {REF_NAME =~ LUT*}]
    fact $facts s_ff   [count_cells {REF_NAME =~ FD*}]
    fact $facts s_carry [count_cells {REF_NAME =~ CARRY*}]
    fact $facts s_srl  [count_cells {REF_NAME =~ SRL*}]
    fact $facts s_lutram [count_cells {REF_NAME =~ RAM* && REF_NAME !~ RAMB*}]
    fact $facts s_bram [count_cells {REF_NAME =~ RAMB*}]
    fact $facts s_dsp  [count_cells {REF_NAME =~ DSP* && PRIMITIVE_LEVEL != INTERNAL}]

    downgrade_drcs
    if {![cfg opt_skip 0]} {
        set oargs {}
        if {[cfg opt_directive ""] ne ""} { lappend oargs -directive [cfg opt_directive] }
        foreach a [cfg opt_args {}] { lappend oargs $a }
        opt_design {*}$oargs
    }
    if {[cfg power_opt 0]} { power_opt_design }
    stage_done opt$tag
    if {[llength [cfg pblock {}]]} {
        make_pblock [cfg pblock] $facts
    }
    if {$incremental ne ""} {
        read_checkpoint -incremental $incremental
        stage_done "read_incremental"
    }
    # "-directive" cannot be combined with other options (Vivado 2025.2)
    if {[llength [cfg place_args {}]] && [cfg place_directive Default] eq "Default"} {
        place_design {*}[cfg place_args {}]
    } else {
        place_design -directive [cfg place_directive Default] {*}[cfg place_args {}]
    }
    if {[cfg post_place_power_opt 0]} { power_opt_design }
    if {[cfg phys_opt ""] ne ""} { phys_opt_design -directive [cfg phys_opt] }
    stage_done place$tag
    if {[llength [cfg route_args {}]] && [cfg route_directive Default] eq "Default"} {
        route_design {*}[cfg route_args {}]
    } else {
        route_design -directive [cfg route_directive Default] {*}[cfg route_args {}]
    }
    if {[cfg post_route_phys_opt ""] ne ""} { phys_opt_design -directive [cfg post_route_phys_opt] }
    stage_done route$tag
}

set facts [open facts.txt w]
fact $facts vivado_version [version -short]
fact $facts part [cfg part]
fact $facts start_time [clock format [clock seconds] -format {%Y-%m-%dT%H:%M:%S}]

set status [catch {
    # ---------------- constraints ----------------
    set xdc {}
    if {[cfg clock_period 0] > 0} {
        lappend xdc "create_clock -period [cfg clock_period] -name clk \[get_ports clk\]"
    }
    foreach l [cfg xdc_lines {}] { lappend xdc $l }
    if {[llength $xdc]} {
        set fh [open constraints.xdc w]
        puts $fh [join $xdc "\n"]
        close $fh
        read_xdc constraints.xdc
    }
    implement [cfg generics {}] $facts "" ""

    report_utilization -file util.rpt
    report_route_status -file route.rpt
    fact $facts lut_cells   [count_cells {PRIMITIVE_GROUP == LUT}]
    fact $facts ff_cells    [count_cells {PRIMITIVE_GROUP == FLOP_LATCH}]
    fact $facts bram_cells  [count_cells {PRIMITIVE_GROUP == BLOCKRAM}]
    fact $facts dsp_cells   [count_cells {PRIMITIVE_GROUP == DSP || PRIMITIVE_GROUP == ARITHMETIC}]
    fact $facts carry_cells [count_cells {PRIMITIVE_GROUP == CARRY}]
    set p [get_parts [cfg part]]
    foreach prop {DEVICE PACKAGE SPEED FAMILY ARCHITECTURE LUT_ELEMENTS FLIPFLOPS BLOCK_RAMS DSP SLICES IO_PIN_COUNT TEMPERATURE_GRADE_LETTER} {
        if {[catch {fact $facts part_$prop [get_property $prop $p]}]} { fact $facts part_$prop "" }
    }
    if {[cfg metrics 1]} {
        if {[catch {metrics $facts} e]} { fact $facts m_error $e }
        stage_done metrics
    }
    write_checkpoint -force routed.dcp
    close_design
    stage_done checkpoint

    # ---------------- bitstream variants ----------------
    set variants [cfg variants {{base {}}}]
    if {[cfg auto_bitstream_props 0]} {
        open_checkpoint routed.dcp
        set av [auto_variants]
        close_design
        # auto_range {first count}: only this slice of the list in this run
        # (Vivado 2025.2 crashed after ~250 write_bitstream calls in one process)
        set rng [cfg auto_range {}]
        if {[llength $rng] == 2} {
            set av [lrange $av [lindex $rng 0] [expr {[lindex $rng 0] + [lindex $rng 1] - 1}]]
        }
        fact $facts auto_variants_in_run [llength $av]
        foreach v $av {
            lappend variants $v
            if {[cfg auto_compress_too 0]} {
                set pr [lindex $v 1]
                dict set pr BITSTREAM.GENERAL.COMPRESS TRUE
                lappend variants [list "[lindex $v 0]c" $pr]
            }
        }
        stage_done auto_variants
    }
    set outs [open outputs.csv w]
    puts $outs "variant,ok,error,binfile"
    set cct_help_done 0
    foreach v $variants {
        set vname [lindex $v 0]
        set props [lindex $v 1]
        set ok 1
        set err ""
        open_checkpoint routed.dcp
        downgrade_drcs
        dict for {k val} $props {
            # a leading '?' marks an optional property: a failure is logged but
            # the bitstream is still written
            set optional [string match {[?]*} $k]
            set key [string trimleft $k ?]
            if {[catch {set_property $key $val [current_design]} e]} {
                if {!$optional} { set ok 0 }
                append err "set_property $key: $e; "
            }
        }
        if {$ok} {
            if {[catch {write_bitstream -force -bin_file v_$vname.bit} e]} {
                set ok 0
                append err "write_bitstream: $e"
            }
        }
        if {[cfg cct 0]} {
            if {!$cct_help_done} {
                puts "@@CCT_HELP_BEGIN"
                catch {help calc_config_time} h
                puts $h
                puts "@@CCT_HELP_END"
                set cct_help_done 1
            }
            # calc_config_time refuses designs with COMPRESS=TRUE (Vivado 12-6896),
            # so it is run with COMPRESS=FALSE and the real size of this variant's
            # .bin passed explicitly through the @BITS@ placeholder.
            catch {set_property BITSTREAM.GENERAL.COMPRESS FALSE [current_design]}
            set bits 0
            if {[file exists v_$vname.bin]} { set bits [expr {[file size v_$vname.bin] * 8}] }
            set i 0
            foreach a [cfg cct_args {{}}] {
                set a [string map [list @BITS@ $bits] $a]
                puts "@@CCT_BEGIN $vname $i [join $a { }]"
                if {[catch {set r [calc_config_time {*}$a]} e]} {
                    puts "@@CCT_ERROR $e"
                } else {
                    puts "@@CCT_RESULT $r"
                }
                puts "@@CCT_END $vname $i"
                incr i
            }
        }
        regsub -all {[,\r\n]+} $err { } err
        puts $outs "$vname,$ok,$err,v_$vname.bin"
        flush $outs
        close_design
        # keep only the .bin of auto variants (the .bit is a copy with a header)
        if {[string match ap* $vname]} { catch {file delete -force v_$vname.bit} }
        stage_done "bitstream_$vname"
    }
    close $outs

    # ---------------- pair mode: a second revision of the design ----------------
    # Same flow with pair_generics, optionally starting from the first design's
    # routed checkpoint (incremental implementation). collect() compares the two
    # uncompressed bitstreams frame by frame (= difference-based partial bitstream).
    if {[llength [cfg pair_generics {}]]} {
        catch {remove_files [get_files -quiet]}
        if {[file exists constraints.xdc]} { read_xdc constraints.xdc }
        set f2 [open facts2.txt w]
        set inc ""
        if {[cfg pair_incremental 0]} { set inc [file normalize routed.dcp] }
        implement [cfg pair_generics] $f2 "_p2" $inc
        report_utilization -file util2.rpt
        catch {report_incremental_reuse -file reuse2.rpt}
        if {[cfg metrics 1]} { catch {metrics $f2} }
        close $f2
        set outs [open outputs.csv a]
        downgrade_drcs
        foreach {vn comp} {p2u FALSE p2c TRUE} {
            set ok 1; set err ""
            if {[catch {
                set_property BITSTREAM.GENERAL.COMPRESS $comp [current_design]
                write_bitstream -force -bin_file v_$vn.bit
            } e]} { set ok 0; set err $e }
            regsub -all {[,\r\n]+} $err { } err
            puts $outs "$vn,$ok,$err,v_$vn.bin"
            flush $outs
            catch {file delete -force v_$vn.bit}
        }
        close $outs
        close_design
        stage_done pair
    }
} msg]

fact $facts end_time [clock format [clock seconds] -format {%Y-%m-%dT%H:%M:%S}]
close $facts
close $stages
if {$status} {
    set f [open FAILED w]
    puts $f $msg
    puts $f $::errorInfo
    close $f
    puts "ERROR: run failed: $msg"
    exit 1
}
close [open DONE w]
exit 0
