# hw_program.tcl - OPTIONAL hardware study (S09): time JTAG programming of a
# set of .bit files on a connected board.
#   vivado -mode batch -nojournal -log vivado.log -source hw_program.tcl -tclargs point.tcl
# CFG keys: bits {{label path} ...}, repeats, device_filter (e.g. xc7a35t*),
#           hw_server (default localhost:3121)
# Output: program_times.csv  label,repeat,ms,done,jtag_hz
set cfgfile [file normalize [lindex $argv 0]]
source $cfgfile
cd [file dirname $cfgfile]
proc cfg {key {default ""}} {
    global CFG
    if {[dict exists $CFG $key]} { return [dict get $CFG $key] }
    return $default
}
set out [open program_times.csv w]
puts $out "label,repeat,ms,done,jtag_hz"
set status [catch {
    open_hw_manager
    connect_hw_server -url [cfg hw_server localhost:3121]
    open_hw_target
    set dev [lindex [get_hw_devices -quiet [cfg device_filter *]] 0]
    if {$dev eq ""} { error "no hardware device matching [cfg device_filter *]" }
    current_hw_device $dev
    set hz ""
    catch {set hz [get_property PARAM.FREQUENCY [current_hw_target]]}
    for {set r 0} {$r < [cfg repeats 5]} {incr r} {
        foreach b [cfg bits] {
            set label [lindex $b 0]
            set path  [lindex $b 1]
            set_property PROGRAM.FILE $path $dev
            set t0 [clock milliseconds]
            program_hw_devices $dev
            set t1 [clock milliseconds]
            set done ""
            catch {set done [get_property REGISTER.IR.BIT5_DONE $dev]}
            puts $out "$label,$r,[expr {$t1 - $t0}],$done,$hz"
            flush $out
        }
    }
    close_hw_target
    disconnect_hw_server
} msg]
close $out
if {$status} {
    set f [open FAILED w]; puts $f $msg; close $f
    puts "ERROR: $msg"
    exit 1
}
close [open DONE w]
exit 0
