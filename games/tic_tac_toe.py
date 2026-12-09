from .common import Game
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.board=[-1]*9
    def move(self,p,d):
        self.check(p); i=self.cell(d,9); self.require(self.board[i]==-1); self.board[i]=p
        if any(all(self.board[j]==p for j in line) for line in [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]): self.scores[p]=1; self.finish([p])
        elif -1 not in self.board: self.finish(list(range(self.n)))
        else: self.next()
