from .realtime import RealTime
class Engine(RealTime):
    interval=.08
    def __init__(self,n,options=None):
        super().__init__(n,options);self.x=[25.,75.];self.y=[0.,0.];self._vy=[0.,0.];self.hp=[100,100];self.scores=self.hp[:];self.pose=['idle','idle'];self._cool=[0.,0.];self._attack_until=[0.,0.];self.facing=[1,-1]
    def command(self,p,a,now):
        self.require(a in ('punch','kick','block','jump') and now>=self._start);q=1-p
        if a=='jump':
            if self.y[p]==0:self._vy[p]=4.7
            return
        if now<self._cool[p]:return
        self.pose[p]=a;self._attack_until[p]=now+.35;self._cool[p]=now+(.6 if a=='kick' else .32)
        if a!='block' and abs(self.x[p]-self.x[q])<(13 if a=='kick' else 9) and abs(self.y[p]-self.y[q])<8:
            damage=18 if a=='kick' else 10
            if self.pose[q]=='block':damage//=4
            self.hp[q]=max(0,self.hp[q]-damage);self.scores=self.hp[:]
            if not self.hp[q]:self.finish([p])
    def step(self,now):
        for p in range(2):
            d=self.direction(p,now);self.facing[p]=1 if self.x[p]<self.x[1-p] else -1
            if d in ('left','right'):self.x[p]=max(5,min(95,self.x[p]+(-1.8 if d=='left' else 1.8)))
            if d=='up' and not self.y[p]:self._vy[p]=4.7
            self.y[p]=max(0,self.y[p]+self._vy[p]);self._vy[p]=self._vy[p]-.65 if self.y[p]>0 else 0
            if now>=self._attack_until[p]:self.pose[p]='run' if d in ('left','right') else 'idle'
