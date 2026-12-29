# Run after klt's generated per-corner session has linked and constrained the netlist.
proc slacks_ns {clock} {
    set slacks {}
    foreach {side role} {max setup min hold} {
        set path [find_timing_paths -path_group $clock -path_delay $side]
        if {[llength $path] != 1 || [$path check_role] ne $role} {
            error "missing $role path for $clock"
        }
        lappend slacks [expr {1e9 * [$path slack]}]
    }

    # Each ideal port clock directly drives all its register clock pins.
    # Include met checks. An empty report may mean the Liberty has no arc.
    set pins [all_registers -clock $clock -clock_pins]
    sta::redirect_string_begin
    report_check_types -min_pulse_width -net [get_nets $clock] \
        -max_count [expr {2 * [llength $pins]}] -digits 9
    set table [sta::redirect_string_end]
    set widths [dict create]
    foreach line [split $table "\n"] {
        if {[regexp {^(\S+) \((low|high)\)\s+\S+\s+\S+\s+(-?[0-9]+\.[0-9]+) \((?:MET|VIOLATED)\)$} \
                 [string trim $line] -> pin edge slack]} {
            dict set widths $pin $edge $slack
        }
    }
    set worst Inf
    foreach pin $pins {
        foreach edge {high low} {
            set name [get_full_name $pin]
            if {![dict exists $widths $name $edge]} {
                error "$clock: minimum $edge pulse-width check unavailable at $name"
            }
            set worst [expr {min($worst, [dict get $widths $name $edge])}]
        }
    }
    lappend slacks $worst
    return $slacks
}

proc divider_slacks {mhz} {
    create_clock -name dco_clk -period [expr {1000.0 / $mhz}] [get_ports dco_clk]
    set_clock_groups -name sweep -asynchronous -group ref_clk -group dco_clk
    return [slacks_ns dco_clk]
}

proc passes {slacks} {
    lassign $slacks setup hold width
    return [expr {min($setup, $hold, $width) >= 0}]
}

puts "SCREEN opensta [sta::version]"
foreach clock {ref_clk dco_clk} {
    puts "SCREEN $clock [slacks_ns $clock]"
}

# Bracket and bisect on the whole-MHz grid, retaining observations on both sides.
set low 1
set high 2000
set passing [divider_slacks $low]
set failing [divider_slacks $high]
if {![passes $passing] || [passes $failing]} {
    error "no divider frequency limit bracketed in $low..$high MHz"
}
while {$high - $low > 1} {
    set mid [expr {($low + $high) / 2}]
    set slacks [divider_slacks $mid]
    if {[passes $slacks]} {
        set low $mid
        set passing $slacks
    } else {
        set high $mid
        set failing $slacks
    }
}
puts "SCREEN pass_mhz $low $passing"
puts "SCREEN fail_mhz $high $failing"
