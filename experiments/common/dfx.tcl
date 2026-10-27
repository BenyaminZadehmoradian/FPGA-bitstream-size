# -----------------------------------------------------------------------------
# dfx.tcl - Dynamic Function eXchange (partial reconfiguration) run, non-project
# flow after UG909. One run = one pblock size; inside it every RM is placed in
# the SAME locked static design, so the only thing that changes between the
# partial bitstreams of one run is the RM content.
#
#   vivado -mode batch -nojournal -log vivado.log -source dfx.tcl -tclargs point.tcl
#
# CFG keys: part, static_rtl, rm_rtl, rms {{name generics} ...},
#           clock_regions (candidates, first existing one is used),
#           col_fraction (0..1 share of the SLICE columns of that clock region),
#           row_fraction (0..1 share of the clock-region height, default 1),
#           row_offset (pblock bottom, in clock-region heights; 0.5 = misaligned),
#           bit_props (dict of bitstream properties for every write_bitstream),
#           reset_after_reconfig (1 = RESET_AFTER_RECONFIG on the pblock),
#           snapping (ON/OFF, default ON), drc_downgrade
# Outputs: facts.txt, stages.csv, outputs.csv (variant,ok,error,binfile)
#          cfg_<rm>.bin (full) and cfg_<rm>_*partial.bin (partial)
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
        catch {set_property SEVERITY {Warning} [get_drc_checks $chk]}
    }
}

# Pick the SLICE columns of one clock region and return a pblock range string.
proc slice_range {crname frac {rfrac 1.0} {roff 0.0}} {
    set cr [get_clock_regions -quiet $crname]
    if {$cr eq ""} { return "" }
    set xs {}
    set ys {}
    set sites [get_sites -quiet -of_objects $cr -filter {SITE_TYPE =~ SLICE*}]
    if {[llength $sites] == 0} {
        set sites [get_sites -quiet -filter "CLOCK_REGION == $crname && SITE_TYPE =~ SLICE*"]
    }
    foreach s $sites {
        if {[regexp {SLICE_X(\d+)Y(\d+)} $s -> x y]} {
            lappend xs $x
            lappend ys $y
        }
    }
    if {[llength $xs] == 0} { return "" }
    set xs [lsort -integer -unique $xs]
    set ys [lsort -integer -unique $ys]
    set n  [expr {max(2, int(ceil([llength $xs] * $frac)))}]
    if {$n > [llength $xs]} { set n [llength $xs] }
    # take a contiguous block of columns from the middle of the region
    set start [expr {([llength $xs] - $n) / 2}]
    set x0 [lindex $xs $start]
    set x1 [lindex $xs [expr {$start + $n - 1}]]
    # rows: a share of the clock-region height, optionally shifted (may cross
    # into the clock region above = not aligned to configuration-frame rows)
    set h  [llength $ys]
    set y0 [expr {[lindex $ys 0] + int(round($h * $roff))}]
    set y1 [expr {$y0 + max(1, int(round($h * $rfrac))) - 1}]
    return "SLICE_X${x0}Y${y0}:SLICE_X${x1}Y${y1}"
}

proc apply_bit_props {} {
    dict for {k v} [cfg bit_props {}] {
        if {[catch {set_property $k $v [current_design]} e]} { puts "WARNING: $k: $e" }
    }
}

set facts [open facts.txt w]
fact $facts vivado_version [version -short]
fact $facts part [cfg part]

set status [catch {
    set part [cfg part]
    # ---- static synthesis (rm is a black box) ----
    foreach f [cfg static_rtl] { read_verilog $f }
    synth_design -top top -part $part
    write_checkpoint -force static_synth.dcp
    close_design
    stage_done synth_static

    # ---- out-of-context synthesis of every RM ----
    foreach rm [cfg rms] {
        set name [lindex $rm 0]
        foreach f [cfg rm_rtl] { read_verilog $f }
        set sargs [list -mode out_of_context -top rm -part $part]
        dict for {k v} [lindex $rm 1] { lappend sargs -generic "$k=$v" }
        synth_design {*}$sargs
        write_checkpoint -force rm_$name.dcp
        close_design
        stage_done synth_rm_$name
    }

    set outs [open outputs.csv w]
    puts $outs "variant,ok,error,binfile"

    # ---- first configuration: defines the static design ----
    set first [lindex [lindex [cfg rms] 0] 0]
    open_checkpoint static_synth.dcp
    read_checkpoint -cell [get_cells u_rp] rm_$first.dcp
    set_property HD.RECONFIGURABLE true [get_cells u_rp]
    create_pblock pb_rp
    add_cells_to_pblock [get_pblocks pb_rp] [get_cells u_rp]
    set range ""
    foreach crn [cfg clock_regions {X1Y1 X0Y1 X1Y0 X0Y0}] {
        set range [slice_range $crn [cfg col_fraction 0.5] [cfg row_fraction 1.0] [cfg row_offset 0.0]]
        if {$range ne ""} { fact $facts clock_region $crn; break }
    }
    if {$range eq ""} { error "no usable clock region for the pblock" }
    fact $facts pblock_range $range
    resize_pblock [get_pblocks pb_rp] -add $range
    catch {set_property SNAPPING_MODE [cfg snapping ON] [get_pblocks pb_rp]}
    if {[cfg reset_after_reconfig 0]} { set_property RESET_AFTER_RECONFIG true [get_pblocks pb_rp] }
    downgrade_drcs
    opt_design
    place_design
    route_design
    catch {report_utilization -pblocks [get_pblocks pb_rp] -file util_pblock.rpt}
    catch {fact $facts pblock_grid_ranges [get_property GRID_RANGES [get_pblocks pb_rp]]}
    write_checkpoint -force cfg_${first}_routed.dcp
    apply_bit_props
    if {[catch {write_bitstream -force -bin_file cfg_$first.bit} e]} {
        regsub -all {[,\r\n]+} $e { } e
        puts $outs "$first,0,$e,cfg_$first.bin"
    } else {
        puts $outs "$first,1,,cfg_$first.bin"
    }
    flush $outs
    stage_done impl_$first

    update_design -cell [get_cells u_rp] -black_box
    lock_design -level routing
    write_checkpoint -force static_routed.dcp
    close_design

    # ---- remaining RMs in the locked static design ----
    foreach rm [lrange [cfg rms] 1 end] {
        set name [lindex $rm 0]
        open_checkpoint static_routed.dcp
        read_checkpoint -cell [get_cells u_rp] rm_$name.dcp
        downgrade_drcs
        opt_design
        place_design
        route_design
        apply_bit_props
    if {[catch {write_bitstream -force -bin_file cfg_$name.bit} e]} {
            regsub -all {[,\r\n]+} $e { } e
            puts $outs "$name,0,$e,cfg_$name.bin"
        } else {
            puts $outs "$name,1,,cfg_$name.bin"
        }
        flush $outs
        close_design
        stage_done impl_$name
    }

    # ---- blanking (greybox) partial: empty RP with buffered ports ----
    open_checkpoint static_routed.dcp
    update_design -cell [get_cells u_rp] -buffer_ports
    downgrade_drcs
    place_design
    route_design
    apply_bit_props
    if {[catch {write_bitstream -force -bin_file cfg_blank.bit} e]} {
        regsub -all {[,\r\n]+} $e { } e
        puts $outs "blank,0,$e,cfg_blank.bin"
    } else {
        puts $outs "blank,1,,cfg_blank.bin"
    }
    close_design
    stage_done impl_blank
    close $outs
} msg]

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
