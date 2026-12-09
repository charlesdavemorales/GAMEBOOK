from .common import Game,random
import string
class Engine(Game):
    def __init__(self,n,options=None):
        super().__init__(n); rounds=26
        self.letters=random.sample(list(string.ascii_uppercase),rounds); self.round=0; self.categories=['Place','Animal','Name','Thing']; self.stage='answer'; self._answers=[['']*4 for _ in range(n)]; self.history=[]; self.results=[]; self.turn=-1; self.stopper=None
    def view(self,p): return {**{k:v for k,v in super().view(p).items() if k!='letters'},'roundCount':len(self.letters),'mine':self._answers[p],'letter':self.letters[self.round]}
    def tally(self):
        normalized=[[' '.join(x.casefold().split()) for x in row] for row in self._answers]; self.results=[]
        for p,row in enumerate(normalized):
            points=[0 if not x or not x.startswith(self.letters[self.round].lower()) else 5 if sum(other[c]==x for other in normalized)>1 else 10 for c,x in enumerate(row)]
            self.results.append({'answers':self._answers[p][:],'points':points,'total':sum(points)})
    def save(self,p,d):
        a=d.get('answers'); self.require(isinstance(a,list) and len(a)==4 and all(isinstance(x,str) for x in a)); self._answers[p]=[x.strip()[:80] for x in a]
    def move(self,p,d):
        self.require(not self.done); action=d.get('type')
        if action in ('draft','stop'):
            self.require(self.stage=='answer' and d.get('round')==self.round,'Round already locked.'); self.save(p,d)
            if action=='stop':
                self.require(all(x and x.upper().startswith(self.letters[self.round]) for x in self._answers[p]),'Fill all four categories with the current letter.'); self.stopper=p; self.stage='review'; self.tally()
        elif action=='next':
            self.require(p==0 and self.stage=='review','Host confirms scores.'); self.history.append({'letter':self.letters[self.round],'results':self.results})
            for i,r in enumerate(self.results): self.scores[i]+=r['total']
            if self.round+1==len(self.letters): self.finish(); self.stage='finished'
            else: self.round+=1; self.stage='answer'; self._answers=[['']*4 for _ in range(self.n)]; self.results=[]; self.stopper=None
        else: raise ValueError('Unknown PANTS action.')
