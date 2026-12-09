from .common import Game
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.size=8 if n<=2 else 9 if n<=4 else 10 if n<=6 else 12; self.board=[[-1,0] for _ in range(self.size**2)]; self.played=[]; self.moves=0; self.bursts=[]
    def neighbors(self,i): return [j for j in [i-self.size,i+self.size,i-1,i+1] if 0<=j<len(self.board) and abs(j//self.size-i//self.size)+abs(j%self.size-i%self.size)==1]
    def move(self,p,d):
        self.check(p); i=self.cell(d,len(self.board)); self.require(self.board[i][0] in [-1,p],'Choose your own or an empty cell.'); self.played=list(set(self.played+[p])); self.moves+=1; self.bursts=[]; queue=[i]; steps=0
        while queue:
            j=queue.pop(0); self.board[j]=[p,self.board[j][1]+1]; adj=self.neighbors(j); steps+=1
            if self.board[j][1]>=len(adj): self.board[j]=[-1,0]; queue.extend(adj); self.bursts.append(j)
            if steps>self.size**2*20: self.scores[p]=sum(v[1] for v in self.board if v[0]==p); self.finish([p]); return
            if len(self.played)==self.n and not any(v[0] not in [-1,p] for v in self.board): self.scores=[sum(v[1] for v in self.board if v[0]==k) for k in range(self.n)]; self.finish([p]); return
        self.scores=[sum(v[1] for v in self.board if v[0]==k) for k in range(self.n)]
        self.next()
        while len(self.played)==self.n and self.scores[self.turn]==0: self.next()
