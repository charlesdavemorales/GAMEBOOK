from .common import Game,random
class Engine(Game):
    def __init__(self,n,options=None):
        super().__init__(n); self.positions=[0]*n; self.jumps={3:22,8:30,20:41,28:55,44:65,71:92,26:6,39:17,51:33,67:48,89:53,97:76}; self.die=0; self.rolls=0; self.lastPlayer=0; self.fromPos=0; self.landed=0
    def move(self,p,d):
        self.check(p); self.rolls+=1; self.lastPlayer=p; self.fromPos=self.positions[p]; self.die=random.randint(1,6); x=self.positions[p]+self.die; self.message=f'Player {p+1} rolled {self.die}.'
        self.landed=min(x,100) if x<=100 else self.fromPos
        if x<=100:
            if x in self.jumps: self.message+=f' {x} → {self.jumps[x]}.'
            self.positions[p]=self.jumps.get(x,x); self.scores[p]=self.positions[p]
        if self.positions[p]==100: self.finish([p])
        else: self.next()
