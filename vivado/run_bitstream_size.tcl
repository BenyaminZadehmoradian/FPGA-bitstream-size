# Bitstream size experiment (Vivado non-project mode).
#
# For every (part, design, compression) combination:
#   synth -> opt -> place -> route -> write_bitstream -bin_file
# and record the .bin size (raw configuration data, no .bit header).
#
# Run from the repository root:
#   vivado -mode batch -source vivado/run_bitstream_size.tcl
#
# Output: results/vivado_sizes.csv
# Edit PARTS to the parts installed in your Vivado.

set PARTS {
    xc7a35tcpg236-1
    xc7a50tcsg324-1
    xc7a100tcsg324-1
    xc7a200tsbg484-1
}
set DESIGNS  {top_small.v top_large.v}
set COMPRESS {FALSE TRUE}

set root   [file normalize [file dirname [info script]]/..]
set outdir [file join $root results vivado_runs]
file mkdir $outdir
set csv [open [file join $root results vivado_sizes.csv] w]
puts $csv "part,design,compress,bin_bytes,bin_bits,lut_used,bram_used"

foreach part $PARTS {
    foreach design $DESIGNS {
        foreach comp $COMPRESS {
            set tag "${part}_[file rootname $design]_c${comp}"
            puts "=== $tag ==="
            read_verilog [file join $root vivado $design]
            synth_design -top top -part $part -quiet
            # No board constraints: allow unconstrained I/O for this size-only experiment
            set_property SEVERITY {Warning} [get_drc_checks {NSTD-1 UCIO-1}]
            set_property BITSTREAM.GENERAL.COMPRESS $comp [current_design]
            opt_design -quiet
            place_design -quiet
            route_design -quiet
            set bitfile [file join $outdir $tag.bit]
            write_bitstream -force -bin_file $bitfile
            set binfile [file rootname $bitfile].bin
            set bytes [file size $binfile]
            set luts [llength [get_cells -hier -filter {PRIMITIVE_GROUP == LUT}]]
            set bram [llength [get_cells -hier -filter {PRIMITIVE_GROUP == BLOCKRAM}]]
            puts $csv "$part,$design,$comp,$bytes,[expr {$bytes * 8}],$luts,$bram"
            flush $csv
            close_design
        }
    }
}
close $csv
puts "Done. See results/vivado_sizes.csv"
