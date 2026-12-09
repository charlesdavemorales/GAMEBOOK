from games.pool_physics import simulate
from games.billiards import Engine
from games.common import Error
from math import isfinite
import random

def cue(r):return next(b for b in r['balls'] if b[2]==0)
p=[[.3,.5,0],[.5,.5,1]]
center=cue(simulate(p,0,45));follow=cue(simulate(p,0,45,0,.8));draw=cue(simulate(p,0,45,0,-.8))
assert follow[0]>center[0]+.03 and draw[0]<center[0]-.03,(center,follow,draw)
left=cue(simulate([[.75,.5,0]],0,50,-.8,0));right=cue(simulate([[.75,.5,0]],0,50,.8,0));assert left[1]>.55 and right[1]<.45
for x,y in [(1,0),(.8,.8),(float('nan'),0),('bad',0)]:
 g=Engine(2)
 try:g.move(0,dict(angle=0,power=100,tip_x=x,tip_y=y));raise AssertionError('Invalid tip accepted')
 except Error:pass
 assert g.breaking and g.shots==0 and len(g.balls)==16
for seed in range(8):
 random.seed(seed);g=Engine(2);g.move(0,dict(angle=0,power=100,tip_x=0,tip_y=0));assert len(g.frames[0])==16
 assert all(len(f)>0 and all(isfinite(x) and isfinite(y) for x,y,k in f) for f in g.frames)
 assert len(g.balls)>0
print('Spin passed: draw, follow, opposite cushion english, invalid tip validation, eight full-power breaks.')
