# FANGCHENG FCH1050 molded inductor, datasheet dims: A 11.5 (terminal axis, X), B 10.5 (Y), C 5.0 (Z), electrodes D 2.3 x E 3.0
from build123d import *
A,B,C,D,E,t=11.5,10.5,5.0,2.3,3.0,0.12
body=Pos(0,0,C/2+0.05)*Box(A-2*t,B,C-0.05)
body.color=Color(0.22,0.22,0.24)
parts=[body]
for s in (-1,1):
    bottom=Pos(s*(A/2-D/2),0,0.025)*Box(D,E,0.05)          # electrode under the body
    end=Pos(s*(A/2-t/2),0,1.0)*Box(t,E,2.0)                 # electrode folded up the end face
    for p in (bottom,end): p.color=Color(0.85,0.85,0.85); parts.append(p)
asm=Compound(children=parts, label="L_FANGCHENG_FCH1050")
export_step(asm,'/Users/rootmout/Projects/stix/led-bar-v2.3dshapes/L_FANGCHENG_FCH1050.step')
bb=asm.bounding_box(); print('bbox',round(bb.min.X,2),round(bb.max.X,2),round(bb.min.Y,2),round(bb.max.Y,2),round(bb.min.Z,2),round(bb.max.Z,2))
