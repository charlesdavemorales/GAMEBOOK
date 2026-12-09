from .common import Game,random
class Engine(Game):
    lengths=[5,4,3,2]
    def __init__(self,n,options=None):
        super().__init__(n); self.size=10; self.stage='setup'; self.turn=-1; self._ships=[[],[]]; self._fleets=[[],[]]; self.ready=[False,False]; self.shots=[[],[]]; self.hits=[[],[]]; self._randomize(0); self._randomize(1)
    def cells(self,start,length,vertical):
        r,c=divmod(start,10)
        if (vertical and r+length>10) or (not vertical and c+length>10): return []
        return [start+k*(10 if vertical else 1) for k in range(length)]
    def _randomize(self,p):
        ships=[]; used=[]
        for length in self.lengths:
            choices=[v for i in range(100) for vertical in (False,True) if (v:=self.cells(i,length,vertical)) and not set(v)&set(used)]
            ship=random.choice(choices); ships.append(ship); used+=ship
        self._ships[p]=ships;self._fleets[p]=used
    def view(self,p):
        return {**super().view(p),'fleet':self._fleets[p],'ships':self._ships[p],'enemyFleet':self._fleets[1-p] if self.done else [],'sunk':[ship for ship in self._ships[1-p] if set(ship)<=set(self.hits[p])],'lengths':self.lengths}
    def move(self,p,d):
        if self.stage=='setup':
            self.require(not self.ready[p],'Fleet already locked.'); a=d.get('type')
            if a=='random': self._randomize(p)
            elif a=='place':
                k=d.get('ship'); self.require(type(k)==int and 0<=k<4); i=self.cell(d,100); ship=self.cells(i,self.lengths[k],d.get('vertical') is True)
                self.require(ship and not set(ship)&{x for j,v in enumerate(self._ships[p]) if j!=k for x in v},'Ship must fit without overlap.'); self._ships[p][k]=ship; self._fleets[p]=sum(self._ships[p],[])
            elif a=='ready':
                self.ready[p]=True
                if all(self.ready): self.stage='battle'; self.turn=0; self.message='Fleets ready. Battle begins!'
            else: self.require(False)
            return
        self.check(p); i=self.cell(d,100); self.require(i not in self.shots[p],'Already targeted.'); self.shots[p].append(i)
        if i in self._fleets[1-p]:
            self.hits[p].append(i); self.scores[p]+=1; self.message='Ship sunk!' if any(i in v and set(v)<=set(self.hits[p]) for v in self._ships[1-p]) else 'Direct hit!'
        else: self.message='Miss — splash!'
        if self.scores[p]==14: self.finish([p])
        else: self.next()
