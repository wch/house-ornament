// Starter geometry only. Replace the example with the observed house.
// Street view coordinates in mm. X right, Y toward the yard, Z up from the bed.
// Fictional 11 m full width. Replace with a measured span and its matching
// distance in the reference design. Keep the cord hardware in finished mm.
reference_width = 108;
real_span_m = 11;
reference_span = reference_width;
// Set build_both=false for an explicit single scale or finished width.
scale_denominator = 220;
build_both = true;
assert(real_span_m > 0 && reference_span > 0 && scale_denominator > 0);
function scaled_width(denominator) =
    round(10 * real_span_m * 1000 * (reference_width / reference_span) / denominator) / 10;
width_mm = scaled_width(scale_denominator);
if (build_both && scale_denominator == 220)
    echo(companion_width_mm = scaled_width(160));
factor = width_mm/reference_width;
assert(width_mm > 0, "Choose a positive finished width in mm");
hanging_eye = true;
porch_test = false;
$fn = 48;

// Inside scale(factor), describe a feature in reference units and give its
// physical minimum in mm. Tune the examples for the nozzle and verify the slice.
function detail(nominal, minimum_mm) = max(nominal, minimum_mm/factor);

// A straight ridge parallel to the street, flush gable ends, sloped eave supports.
module wing(w, d, eaves, rise, lip=1.2) {
    half = d/2;
    peak = eaves+rise;
    rotate([90,0,90]) {
        linear_extrude(w)
            polygon([[-half,0],[half,0],[half,eaves],[0,peak],[-half,eaves]]);
        for(s=[-1,1]) scale([s,1,1])
            linear_extrude(w)
                polygon([[half-.2,eaves-2.3],[half+lip,eaves-.75],
                         [half+lip,eaves],[0,peak+.45],[0,peak-.65]]);
    }
}

// A house-specific hanger may use a real chimney or this low ridge tab.
// The tab, hole and suspension echo all use finished millimetres.
module cord_cut(diameter, length) {
    rotate([90,0,0]) linear_extrude(length,center=true)
        hull() {
            circle(d=diameter);
            translate([-.1,.70*diameter-.1]) square([.2,.1]);
        }
}
module ridge_tab(diameter=3.2) {
    difference() {
        hull() {
            translate([0,0,-3.3]) cube([8.4,3.6,1.6],center=true);
            rotate([90,0,0]) cylinder(h=3.6,r=diameter*.70+1.55,center=true);
        }
        cord_cut(diameter,6);
    }
}

// Simple relief facing the street. Reposition and rework for the real fenestration.
module sash(w,h) {
    bar = detail(.54,.48);
    rail = detail(.55,.42);
    relief = detail(.78,.45);
    // Omit the center bar when it crowds the two openings.
    posts = (w/2-bar)*factor >= .6 ? [-w/2,0,w/2] : [-w/2,w/2];
    // Carry the bottom rail into the wall on a sloping sill.
    hull() {
        translate([-(w+bar)/2,-.1,-relief]) cube([w+bar,.22,.08]);
        translate([-(w+bar)/2,-relief,0]) cube([w+bar,relief+.12,rail]);
    }
    translate([-w/2,-.3,0]) cube([w,.5,h]);
    for(x=posts) translate([x-bar/2,-relief,0]) cube([bar,relief+.12,h]);
    for(z=[h/2-rail/2,h-rail]) translate([-w/2-bar/2,-relief,z]) cube([w+bar,relief+.12,rail]);
}

depth=52;
wall=24;
rise=12;
bore=3.2;
// Place the tab at the scaled roof, then add its fixed clearance.
anchor=[reference_width/2,0,wall+rise]*factor+[0,0,3.1];

module house() {
    wing(reference_width,depth,wall,rise);
    for(x=[14,34,74,94]) translate([x,-depth/2,7]) sash(10,11);
    translate([49,-depth/2-.65,0]) cube([10,.95,16]);
}
if (hanging_eye && !porch_test) {
    translate(anchor) ridge_tab(bore);
    echo(suspension=anchor+[0,0,.70*bore], opening=bore);
}

scale(factor) {
    if(porch_test) intersection() {
        house();
        translate([37,-33,-1]) cube([34,15,60]);
    } else house();
}
