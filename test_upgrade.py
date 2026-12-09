from server import Room
from games.common import Error
from games import maze_runner,bomberman,pacman,stickman_fight,battleship,guess_drawing,billiards
import time
r=Room('X'); [r.join(n) for n in ['A','B','C']];r.votes={0:'pants',1:'pants',2:'pants'};r.leave(1);assert r.votes=={0:'pants',1:'pants'} and r.state(0)['voted']==2;r.join('D');assert len(r.votes)==2;r.leave(0);assert r.state(0)['host'] and r.votes=={0:'pants'};r.players[1]['seen']-=50;r.advance();assert len(r.players)==1
b=battleship.Engine(2);assert [len(x) for x in b.view(0)['ships']]==[5,4,3,2] and not b.view(1)['enemyFleet'];b.move(0,{'type':'random'});b.move(0,{'type':'ready'});b.move(1,{'type':'ready'});assert b.turn==0;b.move(0,{'cell':b._fleets[1][0]});assert b.turn==1 and b.scores[0]==1
m=maze_runner.Engine(2);assert m.board!=maze_runner.Engine(2).board;start=m.positions[0];d=next(d for d in ['up','down','left','right'] if m.neighbor(start,d) not in m.walls and m.neighbor(start,d)!=start);m._start=m._next=time.monotonic()-1;m.move(0,{'type':'input','dir':d});m.move(1,{'type':'input','dir':d});m.tick(time.monotonic());assert m.positions[0]==m.positions[1]!=start
b=bomberman.Engine(2);b._start=b._next=time.monotonic()-1;b.move(0,{'type':'bomb'});b.move(1,{'type':'bomb'});assert len(b.bombs)==2;now=time.monotonic()+3;b.tick(now);assert not b.bombs and b.blast and b.hp==[1,1]
p=pacman.Engine(2);p._start=p._next=time.monotonic()-1;p.chasers=[p.positions[0]];p.tick(time.monotonic());assert p.hp[0]==2
f=stickman_fight.Engine(2);f._start=f._next=time.monotonic()-1;f.x=[45,50];f.move(0,{'type':'punch'});assert f.hp[1]==90;f.move(1,{'type':'kick'});assert f.hp[0]==82
q=guess_drawing.Engine(2);q.move(0,{'type':'draw','round':1,'points':[[0,0],[1,1]],'color':'#ff0000','width':12});q.move(0,{'type':'fill','round':1,'point':[.5,.5],'color':'#0000ff'});assert q.strokes[0]['width']==12 and 'fill' in q.strokes[1]
try:q.move(1,{'type':'fill','round':1,'point':[.5,.5],'color':'#0000ff'});raise AssertionError('privacy')
except Error:pass
pool=billiards.Engine(2);assert len(pool.balls)==16;pool.move(0,{'angle':0,'power':80});assert len(pool.frames)>2
print('Upgrade tests passed: departure, host migration, private fleets, simultaneous maze, bombs, chaser damage, fighting, drawing and billiards frames.')
