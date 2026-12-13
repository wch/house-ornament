// Starter geometry only. Replace the example with the observed house.
// Street view coordinates in mm. X right, Y toward the yard, Z up from the bed.
width_mm = 108;
hanging_eye = true;
porch_test = false;
$fn = 48;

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
// Pass the apex XYZ to echo after scaling. The cord runs front to back.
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
    translate([-w/2,-.3,0]) cube([w,.5,h]);
    for(x=[-w/2,0,w/2]) translate([x-.27,-.78,0]) cube([.54,.9,h]);
    for(z=[0,h/2,h-.55]) translate([-w/2-.27,-.78,z]) cube([w+.54,.9,.55]);
}

reference_width=108;
factor=width_mm/reference_width;
depth=52;
wall=24;
rise=12;
bore=3.2;
anchor=[54,0,wall+rise+3.1];

module house() {
    wing(reference_width,depth,wall,rise);
    for(x=[14,34,74,94]) translate([x,-depth/2,7]) sash(10,11);
    translate([49,-depth/2-.65,0]) cube([10,.95,16]);
    if(hanging_eye) translate(anchor) ridge_tab(bore);
}
if (hanging_eye && !porch_test)
    echo(suspension=(anchor+[0,0,.70*bore])*factor, opening=bore*factor);

scale(factor) {
    if(porch_test) intersection() {
        house();
        translate([37,-33,-1]) cube([34,15,60]);
    } else house();
}
