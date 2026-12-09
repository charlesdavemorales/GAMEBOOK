from .realtime import RealTime,random,DIR
class Engine(RealTime):
    def __init__(self,n,options=None):
        super().__init__(n,options);self.size=13;self.positions=[0,168,12,156,6,162,78,90][:n];self.hp=[2]*n;self.walls=[r*13+c for r in range(1,13,2) for c in range(1,13,2)];self.crates=random.sample([i for i in range(169) if i not in self.walls and all(abs(i//13-j//13)+abs(i%13-j%13)>2 for j in self.positions)],35);self.bombs=[];self.blast=[];self._blast_until=0;self._safe=[0]*n
    def command(self,p,a,now):
        self.require(a=='bomb' and self.hp[p]>0 and now>=self._start,'Cannot plant now.');i=self.positions[p];self.require(not any(b[0]==i or b[2]==p for b in self.bombs),'One bomb at a time.');self.bombs.append([i,now+2.3,p])
    def step(self,now):
        if now>=self._blast_until:self.blast=[]
        for p in range(self.n):
            if self.hp[p]:self.walk(p,now,self.walls+self.crates+[b[0] for b in self.bombs])
        pending=[b for b in self.bombs if b[1]<=now];blast=set()
        while pending:
            b=pending.pop(0)
            if b not in self.bombs:continue
            self.bombs.remove(b);i,_,owner=b;area={i}
            for d in DIR:
                j=i
                for _ in range(3):
                    k=self.neighbor(j,d)
                    if k==j or k in self.walls:break
                    area.add(k);j=k
                    if k in self.crates:self.crates.remove(k);self.scores[owner]+=1;break
            blast|=area;pending.extend(b for b in self.bombs if b[0] in area and b not in pending)
        if blast:self.blast=list(blast);self._blast_until=now+.45
        for p,x in enumerate(self.positions):
            if self.hp[p] and x in self.blast and now>=self._safe[p]:self.hp[p]-=1;self._safe[p]=now+1
        alive=[p for p,h in enumerate(self.hp) if h]
        if len(alive)<=1:self.finish(alive)
        elif self.seconds==0:self.finish([p for p in alive if self.hp[p]==max(self.hp)])
