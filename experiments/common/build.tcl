# -----------------------------------------------------------------------------
# build.tcl - one isolated implementation run (Vivado non-project, batch mode)
#
#   vivado -mode batch -nojournal -log vivado.log -source build.tcl -tclargs point.tcl
#
# point.tcl (written by experiments/run.py) defines a Tcl dict CFG with:
#   part             full part name, e.g. xc7a35tcpg236-1
#   top              top module name
#   rtl              list of Verilog files (absolute paths)
#   mems             list of .mem files (absolute paths), may be empty
#   generics         dict NAME VALUE for synth_design -generic
#   synth_args       extra synth_design arguments (list)
#   place_directive  place_design -directive value
#   route_directive  route_design -directive value
#   drc_downgrade    list of DRC check names turned into warnings
#   variants         list of {name props}  (props = dict BITSTREAM.xxx value)
#   cct              1 = also run calc_config_time for every variant
#   cct_args         list of argument lists to try with calc_config_time
#
# Every variant is written from a FRESH open_checkpoint of the routed design,
# so bitstream properties of one variant can never leak into the next one.
# Output files (all inside the run directory = current directory):
#   facts.txt      key=value facts (Vivado version, cell counts, part resources)
#   util.rpt       report_utilization
#   route.rpt      report_route_status
#   stages.csv     stage,seconds
#   outputs.csv    variant,ok,error,binfile
#   v_<name>.bin   raw configuration data for each variant
#   DONE / FAILED  completion marker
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

set facts [open facts.txt w]
fact $facts vivado_version [version -short]
fact $facts part [cfg part]
fact $facts start_time [clock format [clock seconds] -format {%Y-%m-%dT%H:%M:%S}]

set status [catch {
    # ---------------- synthesis ----------------
    foreach f [cfg rtl] { read_verilog $f }
    foreach m [cfg mems] { read_mem $m }
    set sargs [list -top [cfg top top] -part [cfg part]]
    dict for {k v} [cfg generics {}] { lappend sargs -generic "$k=$v" }
    foreach a [cfg synth_args {}] { lappend sargs $a }
    synth_design {*}$sargs
    stage_done synth

    downgrade_drcs
    opt_design
    stage_done opt
    place_design -directive [cfg place_directive Default]
    stage_done place
    route_design -directive [cfg route_directive Default]
    stage_done route

    report_utilization -file util.rpt
    report_route_status -file route.rpt
    fact $facts lut_cells   [count_cells {PRIMITIVE_GROUP == LUT}]
    fact $facts ff_cells    [count_cells {PRIMITIVE_GROUP == FLOP_LATCH}]
    fact $facts bram_cells  [count_cells {PRIMITIVE_GROUP == BLOCKRAM}]
    fact $facts dsp_cells   [count_cells {PRIMITIVE_GROUP == DSP || PRIMITIVE_GROUP == ARITHMETIC}]
    fact $facts carry_cells [count_cells {PRIMITIVE_GROUP == CARRY}]
    set p [get_parts [cfg part]]
    foreach prop {DEVICE PACKAGE SPEED FAMILY ARCHITECTURE LUT_ELEMENTS FLIPFLOPS BLOCK_RAMS DSP SLICES IO_PIN_COUNT} {
        if {[catch {fact $facts part_$prop [get_property $prop $p]}]} { fact $facts part_$prop "" }
    }
    write_checkpoint -force routed.dcp
    close_design
    stage_done checkpoint

    # ---------------- bitstream variants ----------------
    set outs [open outputs.csv w]
    puts $outs "variant,ok,error,binfile"
    set cct_help_done 0
    foreach v [cfg variants {{base {}}}] {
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
        stage_done "bitstream_$vname"
    }
    close $outs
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
