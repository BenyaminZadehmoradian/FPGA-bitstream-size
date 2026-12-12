# -----------------------------------------------------------------------------
# ideas_impl.tcl - cafe_impl.tcl plus hooks around place_design for the idea
# studies (docs/ideas_report.md). cafe_impl.tcl is NOT changed: this file wraps
# place_design, then sources cafe_impl.tcl with the same job file, so every
# measurement (routing, WNS/WHS, power, column x clock-region footprint,
# compressed size) is exactly cafe's own.
#
#   vivado -mode batch -source ideas_impl.tcl -tclargs job.tcl
#
# Extra job keys (all optional):
#   idea_pre   list of hooks run before the first place_design:
#                brampack            idea 4: RAMB cells into the fewest BRAM columns
#   idea_post  list of hooks run after the first place_design (before routing):
#                usage               write usage.csv (slices used per column x clock region)
#                cleanup <T>         idea 1: empty every (column, clock region) bucket that has
#                                    1..T used slices: PROHIBIT its slice sites, unplace its
#                                    cells, place them again (rest of the placement kept)
#                trim <F>            idea 2: remove from the pblock every slice column whose use
#                                    inside the pblock is <= F (fraction 0..1), then place
#                                    the whole design again inside the non-rectangular pblock
# Hooks report what they did as result.txt keys (idea_*).
# -----------------------------------------------------------------------------
set ::IDEA_DIR [file dirname [file normalize [info script]]]
set ::IDEA_FIRST 1

proc idea_job {key {default ""}} {
    global JOB
    if {[info exists JOB] && [dict exists $JOB $key]} { return [dict get $JOB $key] }
    return $default
}

proc idea_r {k v} { if {[llength [info commands r]]} { r $k $v } }

# slice sites -> dict "col,cr" -> number of used slice sites
proc idea_usage {{sites ""}} {
    if {$sites eq ""} {
        set sites [get_sites -quiet -filter {(SITE_TYPE =~ SLICE*) && IS_USED}]
    }
    set u {}
    foreach s $sites {
        set t [get_tiles -of_objects $s]
        dict incr u "[get_property COLUMN $t],[get_property CLOCK_REGION $t]"
    }
    return $u
}

proc idea_write_usage {} {
    set u [idea_usage]
    set fh [open usage.csv w]
    puts $fh "column,clock_region,used_slices"
    dict for {k v} $u { lassign [split $k ,] c cr; puts $fh "$c,$cr,$v" }
    close $fh
    idea_r idea_buckets_used [dict size $u]
}

proc idea_cleanup {T} {
    set u [idea_usage]
    set light {}
    dict for {k v} $u { if {$v >= 1 && $v <= $T} { lappend light $k } }
    set ncells 0
    set nb 0
    foreach k $light {
        lassign [split $k ,] col cr
        set tiles [get_tiles -quiet -filter "COLUMN == $col && CLOCK_REGION == $cr"]
        set sites [get_sites -quiet -of_objects $tiles -filter {SITE_TYPE =~ SLICE*}]
        if {[llength $sites] == 0} { continue }
        set cells [get_cells -quiet -of_objects $sites -filter {IS_PRIMITIVE}]
        if {[llength [get_cells -quiet $cells -filter {IS_LOC_FIXED || IS_BEL_FIXED}]]} { continue }
        set_property PROHIBIT TRUE $sites
        if {[llength $cells]} { unplace_cell $cells }
        incr ncells [llength $cells]
        incr nb
    }
    idea_r idea_cleanup_T $T
    idea_r idea_cleanup_buckets $nb
    idea_r idea_cleanup_cells $ncells
    if {$nb} { ::_idea_place_design -directive [idea_job place_directive Default] }
}

proc idea_trim {F} {
    set pbs [get_pblocks -quiet]
    if {[llength $pbs] == 0} { idea_r idea_trim_cols 0; idea_r idea_trim_note "no pblock"; return }
    set removed 0
    foreach pb $pbs {
        set ranges [get_property GRID_RANGES $pb]
        set sx {}
        set ncols 0
        foreach rg $ranges {
            if {[regexp {^SLICE_X(\d+)Y(\d+):SLICE_X(\d+)Y(\d+)$} $rg -> x0 y0 x1 y1]} {
                for {set x $x0} {$x <= $x1} {incr x} {
                    set all [get_sites -quiet -filter "NAME =~ SLICE_X${x}Y*"]
                    set in {}
                    foreach s $all {
                        regexp {Y(\d+)$} $s -> y
                        if {$y >= $y0 && $y <= $y1} { lappend in $s }
                    }
                    if {[llength $in] == 0} { continue }
                    incr ncols
                    set used [llength [get_sites -quiet $in -filter {IS_USED}]]
                    if {$used <= $F * [llength $in]} { dict set sx $x [list $y0 $y1] }
                }
            }
        }
        if {[dict size $sx] >= $ncols} { idea_r idea_trim_note "every column light - pblock kept"; continue }
        dict for {x yy} $sx {
            lassign $yy y0 y1
            if {![catch {resize_pblock $pb -remove "SLICE_X${x}Y${y0}:SLICE_X${x}Y${y1}"}]} { incr removed }
        }
    }
    idea_r idea_trim_F $F
    idea_r idea_trim_cols $removed
    if {$removed} {
        place_design -unplace
        ::_idea_place_design -directive [idea_job place_directive Default]
    }
}

proc idea_brampack {} {
    set rams [get_cells -quiet -hierarchical -filter {IS_PRIMITIVE && (REF_NAME =~ RAMB36* || REF_NAME =~ RAMB18* || REF_NAME =~ FIFO36* || REF_NAME =~ FIFO18*)}]
    if {[llength $rams] == 0} { idea_r idea_brampack_note "no block RAM"; return }
    set n36 [llength [get_cells -quiet $rams -filter {REF_NAME =~ RAMB36* || REF_NAME =~ FIFO36*}]]
    set n18 [expr {[llength $rams] - $n36}]
    set need [expr {$n36 + ($n18 + 1) / 2}]
    # allowed clock regions: those of the floorplan pblock, else the whole device
    set pbs [get_pblocks -quiet]
    set crs {}
    set cols {}
    foreach pb $pbs {
        foreach rg [get_property GRID_RANGES $pb] {
            if {[regexp {^SLICE_X(\d+)Y(\d+):SLICE_X(\d+)Y(\d+)$} $rg -> x0 y0 x1 y1]} {
                foreach s [list "SLICE_X${x0}Y${y0}" "SLICE_X${x1}Y${y1}"] {
                    set t [get_tiles -of_objects [get_sites $s]]
                    lappend cols [get_property COLUMN $t]
                }
                foreach s [get_sites -quiet -filter "NAME =~ SLICE_X${x0}Y*"] {
                    regexp {Y(\d+)$} $s -> y
                    if {$y >= $y0 && $y <= $y1} { lappend crs [get_property CLOCK_REGION [get_tiles -of_objects $s]] }
                }
            }
        }
    }
    set crs [lsort -unique $crs]
    set b36 [get_sites -quiet -filter {SITE_TYPE =~ RAMB36*}]
    set bycol {}
    foreach s $b36 {
        set t [get_tiles -of_objects $s]
        set cr [get_property CLOCK_REGION $t]
        if {[llength $crs] && [lsearch -exact $crs $cr] < 0} { continue }
        dict lappend bycol [get_property COLUMN $t] $s
    }
    if {[llength $cols]} {
        set centre [expr {([tcl::mathfunc::min {*}$cols] + [tcl::mathfunc::max {*}$cols]) / 2.0}]
    } else {
        set k [lsort -integer [dict keys $bycol]]
        set centre [expr {([lindex $k 0] + [lindex $k end]) / 2.0}]
    }
    set order {}
    dict for {c ss} $bycol { lappend order [list [expr {abs($c - $centre)}] $c [llength $ss]] }
    set chosen {}
    set cap 0
    foreach e [lsort -real -index 0 $order] {
        if {$cap >= $need} { break }
        lappend chosen [lindex $e 1]
        incr cap [lindex $e 2]
    }
    if {$cap < $need} { idea_r idea_brampack_note "not enough BRAM in the allowed clock regions"; return }
    set sites {}
    foreach c $chosen {
        foreach s [dict get $bycol $c] {
            lappend sites $s
            set t [get_tiles -of_objects $s]
            foreach s18 [get_sites -quiet -of_objects $t -filter {SITE_TYPE =~ RAMB18*}] { lappend sites $s18 }
        }
    }
    foreach pb $pbs {
        set inpb [get_cells -quiet $rams -filter "PBLOCK == $pb"]
        if {[llength $inpb]} { remove_cells_from_pblock $pb $inpb }
    }
    set pbr [create_pblock idea_bram]
    resize_pblock $pbr -add [get_sites $sites]
    add_cells_to_pblock $pbr $rams
    catch {set_property IS_SOFT FALSE $pbr}
    idea_r idea_brampack_need36 $need
    idea_r idea_brampack_cols [llength $chosen]
    idea_r idea_brampack_cols_available [dict size $bycol]
}

proc idea_bram_cols_used {} {
    set used [get_sites -quiet -filter {(SITE_TYPE =~ RAMB36* || SITE_TYPE =~ RAMB18*) && IS_USED}]
    set c {}
    foreach s $used { dict set c [get_property COLUMN [get_tiles -of_objects $s]] 1 }
    idea_r idea_bram_cols_used [dict size $c]
    idea_r idea_bram_sites_used [llength $used]
}

rename place_design ::_idea_place_design
proc place_design {args} {
    if {!$::IDEA_FIRST} { return [::_idea_place_design {*}$args] }
    set ::IDEA_FIRST 0
    foreach h [idea_job idea_pre {}] {
        switch -- [lindex $h 0] {
            brampack { idea_brampack }
            default  { error "unknown pre-place hook $h" }
        }
    }
    set rc [::_idea_place_design {*}$args]
    idea_write_usage
    foreach h [idea_job idea_post {}] {
        switch -- [lindex $h 0] {
            usage   { }
            cleanup { idea_cleanup [lindex $h 1] }
            trim    { idea_trim [lindex $h 1] }
            default { error "unknown post-place hook $h" }
        }
    }
    if {[llength [idea_job idea_post {}]]} {
        set u [idea_usage]
        idea_r idea_buckets_after [dict size $u]
    }
    idea_bram_cols_used
    return $rc
}

source [file join $::IDEA_DIR cafe_impl.tcl]
