# preflight.tcl - record the Vivado version and every installed part.
#   vivado -mode batch -nojournal -log preflight.log -source preflight.tcl -tclargs <outdir>
set outdir [file normalize [lindex $argv 0]]
file mkdir $outdir

set f [open [file join $outdir vivado_version.txt] w]
puts $f [version -short]
puts $f [version]
close $f

set props {DEVICE PACKAGE SPEED FAMILY ARCHITECTURE LUT_ELEMENTS FLIPFLOPS BLOCK_RAMS DSP SLICES IO_PIN_COUNT}
set f [open [file join $outdir parts.csv] w]
puts $f "part,[string tolower [join $props ,]]"
foreach p [lsort [get_parts]] {
    set row [list $p]
    foreach prop $props {
        if {[catch {set v [get_property $prop $p]}]} { set v "" }
        regsub -all {,} $v {;} v
        lappend row $v
    }
    puts $f [join $row ,]
}
close $f

# Is calc_config_time available in this Vivado version?
set f [open [file join $outdir calc_config_time_help.txt] w]
if {[catch {help calc_config_time} h]} { puts $f "NOT AVAILABLE: $h" } else { puts $f $h }
close $f
puts "PREFLIGHT_OK"
exit 0
