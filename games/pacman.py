from .realtime import RealTime,random
class Engine(RealTime):
    interval=.14
    def __init__(self,n,options=None):
        super().__init__(n,options);self.size=15;self.positions=[16,208,28,196,22,202,106,118][:n];self._spawns=self.positions[:];self.hp=[3]*n;self.walls=[r*15+c for r in range(15) for c in range(15) if r in (0,14) or c in (0,14) or (r in (3,6,9,12) and c in (3,4,5,9,10,11)) or (c==7 and r in (4,5,9,10))];self.chasers=[112,97];self.pellets=[i for i in range(225) if i not in self.walls+self.positions+self.chasers];self._safe=[0]*n
    def step(self,now):
        for p in range(self.n):
            if not self.hp[p]:continue
            self.walk(p,now,self.walls);x=self.positions[p]
            if x in self.pellets:self.pellets.remove(x);self.scores[p]+=1
        if self.frame%2==0:
            for k,x in enumerate(self.chasers):
                targets={self.positions[p] for p in range(self.n) if self.hp[p]};q=[x];parent={x:None};goal=None
                for i in q:
                    if i in targets:goal=i;break
                    for j in self.neighbors(i):
                        if j not in parent:parent[j]=i;q.append(j)
                if goal is not None and goal!=x:
                    while parent[goal]!=x:goal=parent[goal]
                    self.chasers[k]=goal
        for p,x in enumerate(self.positions):
            if self.hp[p] and x in self.chasers and now>=self._safe[p]:self.hp[p]-=1;self.positions[p]=self._spawns[p];self._safe[p]=now+2
        if not any(self.hp) or not self.pellets:self.finish()
