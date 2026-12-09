from .common import Game,random
from .scrabble_engine import WORDS,VALUES
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.board=[self.tile() for _ in range(36)]; self.moves=0
    def tile(self): return random.choice('AAAAAEEEEEEIIIIOOOOUUUBCDFGHJKLMNPQRSTVWXYZ')
    def move(self,p,d):
        if d.get("type")=="pass":
            self.check(p); self.moves+=1
            if self.moves>=5*self.n: self.finish()
            else: self.next()
            return
        self.check(p); path=d.get('path'); self.require(isinstance(path,list) and 3<=len(path)<=36 and all(type(i)==int and 0<=i<36 for i in path) and len(set(path))==len(path)); self.require(all(max(abs(a//6-b//6),abs(a%6-b%6))==1 for a,b in zip(path,path[1:])),'Choose adjacent tiles.'); word=''.join(self.board[i] for i in path); self.require(word in WORDS,'Not in the offline dictionary.'); points=sum(VALUES[c] for c in word)+len(word); self.scores[p]+=points; self.message=f'{word} +{points}'
        for i in path: self.board[i]=self.tile()
        self.moves+=1
        if self.moves>=5*self.n: self.finish()
        else: self.next()
