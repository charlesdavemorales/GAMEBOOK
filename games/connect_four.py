from .common import Game
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.board=[-1]*42
    def move(self,p,d):
        self.check(p); c=self.cell(d,7); r=next((r for r in range(5,-1,-1) if self.board[r*7+c]<0),None); self.require(r is not None,'Column full.'); self.board[r*7+c]=p
        for dr,dc in [(1,0),(0,1),(1,1),(1,-1)]:
            count=1
            for s in [-1,1]:
                a,b=r+dr*s,c+dc*s
                while 0<=a<6 and 0<=b<7 and self.board[a*7+b]==p: count+=1; a+=dr*s; b+=dc*s
            if count>=4: self.scores[p]=1; self.finish([p]); return
        if -1 not in self.board: self.finish(list(range(self.n)))
        else: self.next()
