from .common import Game,random
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self._mines=set(random.sample(range(81),12)); self.board=[None]*81; self.turn=0
    def adj(self,i): return [r*9+c for r in range(max(0,i//9-1),min(9,i//9+2)) for c in range(max(0,i%9-1),min(9,i%9+2)) if r*9+c!=i]
    def move(self,p,d):
        self.check(p); i=self.cell(d,81); self.require(self.board[i] is None)
        if i in self._mines: self.board[i]='💣'; self.scores[p]-=3
        else:
            q=[i]
            while q:
                j=q.pop();
                if self.board[j] is not None or j in self._mines: continue
                self.board[j]=sum(k in self._mines for k in self.adj(j)); self.scores[p]+=1
                if not self.board[j]: q.extend(self.adj(j))
        if all(x is not None or i in self._mines for i,x in enumerate(self.board)): self.finish()
        else: self.next()
