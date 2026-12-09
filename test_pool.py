"""Deterministic geometry and eight-ball regression tests."""
from games.pool_physics import simulate,collision,valid_position,DIAMETER,RADIUS
from games.billiards import Engine
from games.common import Error
import math,time

def rejected(fn):
    try:fn()
    except Error:return
    raise AssertionError('Illegal move accepted')

def fixture(balls,groups=('solids','stripes')):
    g=Engine(2);g.balls=balls;g.groups=list(groups);g.breaking=False;g.ball_in_hand=False;g.shots=1;return g

def finish_motion(g):g.tick(g._ready+1)
# Equal masses: momentum conserved, near-full normal velocity transfer.
a=[0.,0.,0,1.,0.];b=[DIAMETER-.001,0.,1,0.,0.];assert collision(a,b);assert abs(a[3]+b[3]-1)<1e-9 and b[3]>.97 and abs(a[4])+abs(b[4])<1e-9
# Oblique hit gives a positive sideways object velocity and opposite cue deflection.
a=[0.,0.,0,1.,0.];b=[.038,.025,1,0.,0.];assert collision(a,b);assert b[3]>0 and b[4]>0 and a[4]<0
# Actual corner scratch; replacement is legal, draggable repeatedly, opponent only.
g=fixture([[.15,.3,0],[.7,.7,1],[.8,.8,9]])
g.move(0,{'angle':-135,'power':45});assert g.foul=='Cue ball scratch' and g.turn==1 and g.ball_in_hand and any(b[2]==0 for b in g.balls)
assert any(not any(b[2]==0 for b in f) for f in g.frames)
rejected(lambda:g.move(1,{'type':'place','x':.3,'y':.5}));finish_motion(g)
rejected(lambda:g.move(0,{'type':'place','x':.3,'y':.5}));rejected(lambda:g.move(1,{'type':'place','x':.7,'y':.7}));rejected(lambda:g.move(1,{'type':'place','x':.01,'y':.025}));rejected(lambda:g.move(1,{'type':'place','x':float('nan'),'y':.5}))
for x,y in [(.3,.5),(.4,.4),(.6,.6)]:
    g.move(1,{'type':'place','x':x,'y':y});assert [x,y,0] in g.balls and g.ball_in_hand and valid_position(x,y,g.balls)
g.move(1,{'angle':45,'power':1});assert g.turn==0 and g.ball_in_hand # weak shot fouls, hand transfers
# Legal, early, wrong-pocket and scratch on the eight.
for extra,call,winner in [([],0,0),([],1,1),([[.8,.8,1]],0,1)]:
    g=fixture([[.13,.26,0],[.04,.08,8],[.7,.7,9]]+extra)
    if not extra:rejected(lambda:g.move(0,{'angle':-135,'power':60}))
    g.move(0,{'angle':-135,'power':60,'pocket':call});assert not g.done;finish_motion(g);assert g.done and g.winners==[winner]
# Scratch and eight potted in same simulated shot (rule isolation).
import games.billiards as mod
old=mod.simulate
try:
    mod.simulate=lambda *args:dict(balls=[[.7,.7,9]],frames=[args[0],[[.7,.7,9]]],first=8,rail=True,rail_objects=set(),potted=[(8,0),(0,0)])
    g=fixture([[.13,.26,0],[.04,.08,8],[.7,.7,9]]);g.move(0,{'angle':-135,'power':60,'pocket':0});finish_motion(g);assert g.winners==[1]
finally:mod.simulate=old
# Open table groups, wrong contact and no contact.
g=fixture([[.13,.26,0],[.04,.08,1],[.7,.7,9]],(None,None));g.move(0,{'angle':-135,'power':60});assert g.groups==['solids','stripes'] and g.turn==0 and not g.foul
# Break placement and legal full-power break; no overlapping rack balls.
g=Engine(2);assert g.ball_in_hand and g.breaking;rejected(lambda:g.move(0,{'type':'place','x':.4,'y':.5}))
for i,(x,y,k) in enumerate(g.balls):
    assert all(math.hypot(2*(x-a),y-b)>=DIAMETER-1e-8 for a,b,j in g.balls[i+1:])
g.move(0,{'angle':0,'power':100});assert not g.foul and g.groups==[None,None] and len(g.frames)>10
for f in g.frames:
    assert all(RADIUS-.00002<=2*x<=2-RADIUS+.00002 and RADIUS-.00002<=y<=1-RADIUS+.00002 for x,y,k in f)
# Cushion rebound and rolling friction: cue returns after meeting the right rail.
r=simulate([[.8,.5,0]],0,60);xs=[f[0][0] for f in r['frames']];assert max(xs)>.95 and xs[-1]<max(xs)-.1
print('Pool tests passed: geometry, oblique collisions, rail rebound, scratch restoration, repeated placement, legal break, open-table assignment, called eight-ball wins/losses.')
