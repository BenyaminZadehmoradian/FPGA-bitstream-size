# -----------------------------------------------------------------------------
# cafe_prepare.tcl - synthesise (or open) the design once and export what the
# candidate generator needs.
#
#   vivado -mode batch -nojournal -log prepare.log -source cafe_prepare.tcl -tclargs job.tcl
#
# job.tcl defines a dict JOB:
#   dcp         post-synthesis checkpoint (if set, no synthesis is run)
#   part, top   device and top module (synthesis only)
#   sources     HDL files (.v .sv .vhd .vhdl), mem files (.mem .coe are read_mem'ed)
#   xdc         constraint files
#   generics    dict of top-level generics
#   synth_args  extra synth_design arguments
#   include_dirs
#   device_csv  where to write sites.csv (skipped if the file exists)
# Writes in the job directory: synth.dcp, demand.txt, ports.csv, DONE / FAILED
# -----------------------------------------------------------------------------
set jobfile [file normalize [lindex $argv 0]]
source $jobfile
cd [file dirname $jobfile]

proc j {key {default ""}} {
    global JOB
    if {[dict exists $JOB $key]} { return [dict get $JOB $key] }
    return $default
}
proc ncells {filter} {
    if {[catch {set n [llength [get_cells -hierarchical -quiet -filter $filter]]}]} { return 0 }
    return $n
}

proc export_sites {fname} {
    set tmp $fname.tmp
    set fh [open $tmp w]
    puts $fh "site,type,x,y,rpm_x,rpm_y,tile_col,cr"
    # by NAME: on 7-series the block-RAM site types are RAMBFIFO36E1 / FIFO18E1,
    # so a SITE_TYPE filter (RAMB36*) silently dropped all RAMB36 and half the RAMB18
    set filter {SITE_TYPE =~ SLICE* || NAME =~ RAMB36_X* || NAME =~ RAMB18_X* || NAME =~ DSP*}
    # per tile: its COLUMN applies to every site in it
    foreach t [get_tiles -quiet -of_objects [get_sites -quiet -filter $filter]] {
        set col [get_property COLUMN $t]
        set ss [get_sites -quiet -of_objects $t -filter $filter]
        if {[llength $ss] == 0} { continue }
        foreach s $ss ty [get_property SITE_TYPE $ss] rx [get_property RPM_X $ss] ry [get_property RPM_Y $ss] cr [get_property CLOCK_REGION $ss] {
            if {![regexp {_X(\d+)Y(\d+)$} $s -> x y]} { continue }
            puts $fh "$s,$ty,$x,$y,$rx,$ry,$col,$cr"
        }
    }
    close $fh
    file rename -force $tmp $fname
}

set status [catch {
    if {[j dcp] ne ""} {
        open_checkpoint [j dcp]
        foreach x [j xdc] { read_xdc $x }
        write_checkpoint -force synth.dcp
    } else {
        foreach f [j sources] {
            switch -nocase -- [file extension $f] {
                .vhd - .vhdl { read_vhdl $f }
                .sv          { read_verilog -sv $f }
                .mem - .coe  { read_mem $f }
                default      { read_verilog $f }
            }
        }
        foreach x [j xdc] { read_xdc $x }
        set sargs [list -top [j top] -part [j part]]
        dict for {k v} [j generics {}] { lappend sargs -generic "$k=$v" }
        foreach d [j include_dirs {}] { lappend sargs -include_dirs $d }
        foreach a [j synth_args {}] { lappend sargs $a }
        synth_design {*}$sargs
        write_checkpoint -force synth.dcp
    }
    set part [get_property PART [current_design]]
    set p [get_parts $part]
    set fh [open demand.txt w]
    puts $fh "part=$part"
    puts $fh "slices=[get_property SLICES $p]"
    puts $fh "lut_elements=[get_property LUT_ELEMENTS $p]"
    puts $fh "flipflops=[get_property FLIPFLOPS $p]"
    puts $fh "luts=[ncells {REF_NAME =~ LUT*}]"
    puts $fh "lutram=[ncells {REF_NAME =~ RAM* && REF_NAME !~ RAMB*}]"
    puts $fh "srl=[ncells {REF_NAME =~ SRL*}]"
    puts $fh "ffs=[ncells {REF_NAME =~ FD*}]"
    # FIFO18/36 primitives occupy block-RAM sites too (review B9)
    puts $fh "ramb36=[ncells {(REF_NAME =~ RAMB36* || REF_NAME =~ FIFO36*) && PRIMITIVE_LEVEL != INTERNAL}]"
    puts $fh "ramb18=[ncells {(REF_NAME =~ RAMB18* || REF_NAME =~ FIFO18*) && PRIMITIVE_LEVEL != INTERNAL}]"
    # UltraScale+ expands every DSP48E2 into 9 INTERNAL sub-cells (DSP_ALU, DSP_M_DATA ...)
    puts $fh "dsp=[ncells {REF_NAME =~ DSP* && PRIMITIVE_LEVEL != INTERNAL}]"
    puts $fh "uram=[ncells {REF_NAME =~ URAM*}]"
    # LUT / register demand as Vivado itself reports it (handles LUTRAM and SRL macros,
    # whose sub-cells made the cell counts above over-estimate the demand by up to 56 %)
    catch {
        set u [report_utilization -return_string]
        if {[regexp {\|\s*(?:Slice|CLB) LUTs\*?\s*\|\s*(\d+)} $u -> n]} { puts $fh "lut_util=$n" }
        if {[regexp {\|\s*(?:Slice|CLB) Registers\s*\|\s*(\d+)} $u -> n]} { puts $fh "ff_util=$n" }
        # LUTs used as memory (LUTRAM + SRL) can only go into SLICEM
        if {[regexp {\|\s*LUT as Memory\s*\|\s*(\d+)} $u -> n]} { puts $fh "lut_mem=$n" }
    }
    puts $fh "clocks=[llength [get_clocks -quiet]]"
    set per ""
    catch {set per [get_property PERIOD [lindex [get_clocks -quiet] 0]]}
    puts $fh "clock_period=$per"
    close $fh
    # top-level ports and, if already fixed, their clock region
    set clkports {}
    foreach c [get_clocks -quiet] {
        foreach sp [get_property SOURCE_PINS $c] { if {[llength [get_ports -quiet $sp]]} { lappend clkports $sp } }
    }
    set fh [open ports.csv w]
    puts $fh "port,direction,pin,cr,is_clock"
    foreach pt [get_ports -quiet] {
        set pin [get_property PACKAGE_PIN $pt]
        set cr ""
        if {$pin ne ""} {
            catch {set cr [get_property CLOCK_REGION [get_sites -of_objects [get_package_pins $pin]]]}
        }
        puts $fh "$pt,[get_property DIRECTION $pt],$pin,$cr,[expr {[lsearch -exact $clkports $pt] >= 0}]"
    }
    close $fh
    set dcsv [j device_csv sites.csv]
    if {![file exists $dcsv]} {
        file mkdir [file dirname $dcsv]
        export_sites $dcsv
    }
    # bonded general-purpose I/O pins of the package (for --synthetic-pins)
    # v2: clock-capable detection also from the pin function; IS_CLK_CAPABLE
    # is empty on UltraScale+ package pins, so v1 marked no pin there (GC/HDGC)
    set pcsv [file join [file dirname $dcsv] iopins_v2.csv]
    if {![file exists $pcsv]} {
        set fh [open $pcsv.tmp w]
        puts $fh "pin,site,bank,cr,clock_capable,func"
        set sites [get_sites -quiet -filter {(SITE_TYPE =~ IOB* || SITE_TYPE =~ HPIOB* || SITE_TYPE =~ HDIOB* || SITE_TYPE =~ HRIOB*) && IS_BONDED}]
        foreach st $sites {
            set pin [get_package_pins -quiet -of_objects $st]
            if {$pin eq ""} { continue }
            set bank ""; set cr ""; set cc 0; set gc 0; set fn ""
            catch {set bank [get_property BANK $pin]}
            catch {set cr [get_property CLOCK_REGION $st]}
            catch {set cc [get_property IS_CLK_CAPABLE $pin]}
            catch {set gc [get_property IS_GLOBAL_CLK $pin]}
            catch {set fn [get_property PIN_FUNC $pin]}
            set iscc [expr {[string tolower $cc] in {1 true} || [string tolower $gc] in {1 true}
                            || [regexp {_(GC|HDGC|MRCC|SRCC|CC)(_|$)} $fn]}]
            puts $fh "$pin,$st,$bank,$cr,$iscc,$fn"
        }
        close $fh
        file rename -force $pcsv.tmp $pcsv
    }
} msg]
if {$status} {
    set f [open FAILED w]; puts $f $msg; puts $f $::errorInfo; close $f
    puts "ERROR: $msg"
    exit 1
}
close [open DONE w]
exit 0
