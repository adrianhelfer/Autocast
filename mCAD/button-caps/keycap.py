# Snap-fit cap for E-Switch TL2230EEF100 (mm). Z = actuator axis, z=0 at switch y=0.
from build123d import *

# cap outline
W_MID, W_END, L = 6.2, 5.6, 6.9          # bulged sides, like the heater slider knobs
Z_BOT, Z_TOP = 9.6, 15.1                 # actuator shoulder is at 9.5, body top at 7.0
# actuator (from STEP): tip 2.0 x 3.0, top 12.5; groove 1.6 x 2.6, z 10.5-11.5
SOCK_X, SOCK_Y = 2.10, 3.10              # 0.05 clearance per side
BEAD = 0.175                             # protrusion; 0.125 overlap per side on the tip
FINGER_T, FINGER_W, FLEX_GAP = 0.60, 2.40, 0.50
ROOT_Z, STOP_Z = 13.5, 12.5
STRIPE_W, STRIPE_D = 0.8, 0.4

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)

a, b, h = W_MID/2, W_END/2, L/2
outline = make_face([
    ThreePointArc((b, -h), (a, 0), (b, h)), Line((b, h), (-b, h)),
    ThreePointArc((-b, h), (-a, 0), (-b, -h)), Line((-b, -h), (b, -h))])
cap = Pos(0, 0, Z_BOT) * extrude(outline, Z_TOP - Z_BOT)
cap = fillet(cap.edges().group_by(Axis.Z)[-1], 0.7)

sx, sy = SOCK_X/2, SOCK_Y/2
outer = sx + FINGER_T + FLEX_GAP
cap -= box(-sx, sx, -sy, sy, Z_BOT, ROOT_Z)            # socket
cap -= box(-outer, outer, -sy, sy, Z_BOT, ROOT_Z)      # room for fingers to flex
cap += box(-0.6, 0.6, -sy, sy, STOP_Z, ROOT_Z)         # stop post: takes the press force

for s in (1, -1):
    finger = box(sx, sx+FINGER_T, -FINGER_W/2, FINGER_W/2, Z_BOT+0.1, ROOT_Z)
    tip = sx - BEAD
    pts = [(sx, 10.60), (tip, 10.80), (tip, 11.25), (sx, 11.42), (sx+0.1, 11.42), (sx+0.1, 10.60)]
    prof = make_face(Polyline(*[(x, 0, z) for x, z in pts], close=True))
    finger += extrude(prof, amount=FINGER_W/2, dir=(0, 1, 0), both=True)
    cap += finger if s == 1 else mirror(finger, Plane.YZ)

stripe = cap & box(-STRIPE_W/2, STRIPE_W/2, -h, h, Z_TOP-STRIPE_D, Z_TOP+1)
stripe = Part() + stripe
cap -= box(-STRIPE_W/2, STRIPE_W/2, -h, h, Z_TOP-STRIPE_D, Z_TOP+1)

if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    export_step(cap, "cap_body.step"); export_step(stripe, "cap_stripe.step")
    export_stl(cap, "cap_body.stl", 0.01, 0.1); export_stl(stripe, "cap_stripe.stl", 0.01, 0.1)
    export_stl(cap + stripe, "cap_one_piece.stl", 0.01, 0.1)
    export_step(cap + stripe, "cap_one_piece.step")
