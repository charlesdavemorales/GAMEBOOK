import random, math
class Error(Exception): pass
class Game:
    def __init__(self,n,options=None):
        self.n=n; self.turn=0; self.done=False; self.winners=[]; self.message=''; self.scores=[0]*n
    def require(self,ok,msg='Invalid move.'):
        if not ok: raise Error(msg)
    def check(self,p): self.require(not self.done and p==self.turn,'Wait for your turn.')
    def next(self): self.turn=(self.turn+1)%self.n
    def finish(self,winners=None):
        self.done=True; self.winners=([i for i,x in enumerate(self.scores) if x==max(self.scores)] if winners is None else winners)
    def view(self,p): return {k:v for k,v in vars(self).items() if not k.startswith('_')}
    def cell(self,d,size):
        i=d.get('cell'); self.require(type(i)==int and 0<=i<size); return i
    def move(self,p,d): raise Error('Unsupported move.')
