from .common import Game
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.board=([7]*7+[0])*2
    def move(self,p,d):
        self.check(p); i=self.cell(d,16); self.require(p*8<=i<p*8+7 and self.board[i]>0,'Choose a nonempty pit on your side.'); own=p*8+7; enemy=(1-p)*8+7; seeds=self.board[i]; self.board[i]=0
        while True:
            while seeds:
                i=(i+1)%16
                if i==enemy: continue
                self.board[i]+=1; seeds-=1
            if i==own: break
            if self.board[i]>1: seeds=self.board[i]; self.board[i]=0; continue
            if p*8<=i<own and self.board[14-i]>0:
                self.board[own]+=self.board[14-i]+1; self.board[14-i]=0; self.board[i]=0
            self.next(); break
        self.scores=[self.board[7],self.board[15]]
        if not any(self.board[:7]) or not any(self.board[8:15]):
            for j in range(2):
                self.board[j*8+7]+=sum(self.board[j*8:j*8+7]); self.board[j*8:j*8+7]=[0]*7
            self.scores=[self.board[7],self.board[15]]; self.finish()
