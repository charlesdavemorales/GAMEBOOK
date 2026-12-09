from .realtime import RealTime,random
class Engine(RealTime):
    interval=.115
    def __init__(self,n,options=None):
        super().__init__(n,options);self.size=39; N=self.size;self.board=[1]*(N*N);start=N+1;self.positions=[start]*n;self.board[start]=0;stack=[start]
        while stack:
            i=stack[-1];r,c=divmod(i,N);choices=[(r+dr)*N+c+dc for dr,dc in [(2,0),(-2,0),(0,2),(0,-2)] if 1<=r+dr<N-1 and 1<=c+dc<N-1 and self.board[(r+dr)*N+c+dc]]
            if not choices:stack.pop();continue
            j=random.choice(choices);self.board[j]=self.board[(i+j)//2]=0;stack.append(j)
        # Break selected internal walls to add loops and multiple routes, not just a perfect tree.
        candidates=[r*N+c for r in range(1,N-1) for c in range(1,N-1) if self.board[r*N+c] and ((r%2==1 and c%2==0 and not self.board[r*N+c-1] and not self.board[r*N+c+1]) or (r%2==0 and c%2==1 and not self.board[(r-1)*N+c] and not self.board[(r+1)*N+c]))]
        for i in random.sample(candidates,min(24,len(candidates))): self.board[i]=0
        self.walls=[i for i,v in enumerate(self.board) if v]
        # Choose the most distant reachable odd cell, avoiding a trivial shortcut to the finish.
        dist={start:0}; q=[start]
        for i in q:
            for j in self.neighbors(i):
                if j not in dist:dist[j]=dist[i]+1;q.append(j)
        self.goal=max((i for i in dist if i//N%2 and i%N%2),key=dist.get)
        dist={self.goal:0};q=[self.goal]
        for i in q:
            for j in self.neighbors(i):
                if j not in dist:dist[j]=dist[i]+1;q.append(j)
        self._dist=dist;self._initial=dist[start]
    def step(self,now):
        for p in range(self.n):
            self.walk(p,now,self.walls);self.scores[p]=max(0,self._initial-self._dist[self.positions[p]])
        winners=[p for p,x in enumerate(self.positions) if x==self.goal]
        if winners:self.finish(winners)
