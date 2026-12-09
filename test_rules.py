"""Checks for eight-ball rules, variable Chain Reaction boards, maze loops and fixed PANTS scoring."""
from games import billiards,maze_runner,chain_reaction,pants
from games.common import Error
for legal in (False,True):
    g=billiards.Engine(2);g.shots=2;g.breaking=False;g.ball_in_hand=False;g.groups=['solids','stripes'];g.balls=[[.13,.26,0],[.04,.08,8],[.7,.7,9]]+([] if legal else [[.8,.8,1]])
    g.move(0,{'angle':-135,'power':60,'pocket':0});assert g.winners==([0] if legal else [1])
g=billiards.Engine(2);g.breaking=False;g.move(0,{'angle':180,'power':10});assert g.ball_in_hand and g.turn==1;g._ready=0;g.move(1,{'type':'place','x':.3,'y':.5});assert g.ball_in_hand;g.move(1,{'type':'place','x':.35,'y':.5});assert g.ball_in_hand and [ .35,.5,0] in g.balls
for n in range(2,9):
    g=chain_reaction.Engine(n);assert len(g.board)==g.size**2 and len(g.neighbors(0))==2 and len(g.neighbors(g.size+1))==4
mazes=[maze_runner.Engine(2) for _ in range(10)];assert len({tuple(x.board) for x in mazes})==10
for g in mazes:
    cells=sum(x==0 for x in g.board);edges=sum(len(g.neighbors(i)) for i,v in enumerate(g.board) if not v)//2;assert edges-cells+1==24;assert g._initial>40
p=pants.Engine(2,{'rounds':5});assert len(p.letters)==26
try:p.move(0,{'type':'toggle','player':1,'category':0});raise AssertionError('host rejection allowed')
except (Error,ValueError):pass
print('Eight-ball win/loss, ball in hand, adaptive board, maze loops and PANTS rule tests passed.')
