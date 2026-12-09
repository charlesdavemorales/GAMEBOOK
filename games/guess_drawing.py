from .common import Game,random
WORDS='cat dog house tree car sun flower bicycle boat fish star airplane umbrella chair apple guitar clock robot castle moon'.split()
class Engine(Game):
    def __init__(self,n,options=None): super().__init__(n); self.drawer=0; self.round=1; self._word=random.choice(WORDS); self.strokes=[]; self.guesses=[]; self.turn=-1; self.last=''
    def view(self,p): return {**super().view(p),'word':self._word if p==self.drawer or self.done else '_'*len(self._word)}
    def advance(self):
        self.last=self._word
        if self.round==self.n*2: self.finish(); return
        self.round+=1; self.drawer=(self.drawer+1)%self.n; self._word=random.choice([w for w in WORDS if w!=self.last]); self.strokes=[]; self.guesses=[]
    def move(self,p,d):
        self.require(not self.done and d.get('round')==self.round,'Round changed.'); a=d.get('type')
        if a in ('draw','clear','skip','fill'):
            self.require(p==self.drawer,'Only the artist can draw.')
            if a=='clear': self.strokes=[]
            elif a=='skip': self.advance()
            elif a=='fill':
                color=d.get('color',''); self.require(isinstance(color,str) and len(color)==7 and color[0]=='#' and all(c in '0123456789abcdefABCDEF' for c in color[1:])); point=d.get('point'); self.require(isinstance(point,list) and len(point)==2 and all(type(x) in (int,float) and 0<=x<=1 for x in point) and len(self.strokes)<400); self.strokes.append({'fill':point,'color':color})
            else:
                color=d.get('color','#222222'); width=d.get('width',4); self.require(isinstance(color,str) and len(color)==7 and color[0]=='#' and all(c in '0123456789abcdefABCDEF' for c in color[1:]) and type(width)==int and 1<=width<=40); v=d.get('points'); self.require(isinstance(v,list) and 2<=len(v)<=300 and len(self.strokes)<400 and all(isinstance(q,list) and len(q)==2 and all(type(x) in (int,float) and 0<=x<=1 for x in q) for q in v)); self.strokes.append({'points':v,'color':color,'width':width})
        elif a=='guess':
            self.require(p!=self.drawer,'Artist cannot guess.'); guess=str(d.get('guess','')).strip().lower()[:80]
            if guess==self._word: self.scores[p]+=10; self.scores[self.drawer]+=5; self.message=f'Player {p+1} guessed correctly!'; self.advance()
            elif len(self.guesses)<100: self.guesses.append([p,guess])
        else: self.require(False)
