from .common import Game,random
WORDS='banana computer mountain elephant bicycle garden orange butterfly library rainbow pineapple keyboard ocean satellite volcano guitar planet kangaroo coconut diamond'.split()
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self._word=random.choice(WORDS).upper(); self.guessed=[]; self.misses=0; self.round=1; self.last=''
    def view(self,p): return {**super().view(p),'word':' '.join(c if c in self.guessed or self.done else '_' for c in self._word)}
    def move(self,p,d):
        self.check(p); c=str(d.get('letter','')).upper(); self.require(len(c)==1 and c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' and c not in self.guessed); self.guessed.append(c)
        if c in self._word: self.scores[p]+=self._word.count(c)
        else: self.misses+=1
        if all(c in self.guessed for c in self._word) or self.misses>=6:
            self.last=self._word
            if self.round==5: self.finish(); return
            self.round+=1; self._word=random.choice([w.upper() for w in WORDS if w.upper()!=self.last]); self.guessed=[]; self.misses=0
        self.next()
