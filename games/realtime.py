from .common import Game,random
import time
DIR={'up':(-1,0),'down':(1,0),'left':(0,-1),'right':(0,1)}
class RealTime(Game):
    interval=.16
    def __init__(self,n,options=None):
        super().__init__(n,options);self.turn=-1;self._input=['']*n;self._until=[0]*n;self._next=time.monotonic()+3;self._start=self._next;self.seconds=180;self.countdown=3;self.frame=0
    def move(self,p,d):
        self.require(not self.done);a=d.get('type'); now=time.monotonic()
        if a=='input':
            direction=d.get('dir',''); self.require(direction in DIR or direction=='');self._input[p]=direction;self._until[p]=now+.65
        else:self.command(p,a,now)
    def command(self,p,a,now):self.require(False)
    def direction(self,p,now):return self._input[p] if now<self._until[p] else ''
    def tick(self,now):
        if self.done:return False
        if now<self._start:
            c=max(1,int(self._start-now+.999)); changed=c!=self.countdown;self.countdown=c;return changed
        if now<self._next:return False
        self._next=now+self.interval;self.countdown=0;self.frame+=1;self.seconds=max(0,180-int(now-self._start));self.step(now)
        if not self.seconds and not self.done:self.finish()
        return True
    def neighbor(self,i,d):
        r,c=divmod(i,self.size); dr,dc=DIR.get(d,(0,0));r+=dr;c+=dc
        return r*self.size+c if 0<=r<self.size and 0<=c<self.size else i
    def neighbors(self,i):return [j for d in DIR if (j:=self.neighbor(i,d))!=i and j not in self.walls]
    def walk(self,p,now,blocked):
        j=self.neighbor(self.positions[p],self.direction(p,now))
        if j not in blocked:self.positions[p]=j
