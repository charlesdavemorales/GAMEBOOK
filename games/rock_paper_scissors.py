from .common import Game
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.round=1; self._choices={}; self.last={}; self.turn=-1
    def view(self,p): return {**super().view(p),'ready':list(self._choices),'choice':self._choices.get(p)}
    def move(self,p,d):
        self.require(not self.done and p not in self._choices); c=d.get('choice'); self.require(c in ['rock','paper','scissors']); self._choices[p]=c
        if len(self._choices)==self.n:
            self.last=self._choices.copy(); choices=set(self.last.values()); beats={'rock':'scissors','scissors':'paper','paper':'rock'}
            if len(choices)==2:
                for i,v in self.last.items():
                    if beats[v] in choices: self.scores[i]+=1
            self._choices={}
            if self.round==5: self.finish()
            else: self.round+=1
