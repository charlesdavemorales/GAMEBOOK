"""Two-minute shot clock regressions, including server-driven timeout."""
from unittest.mock import patch
from games.billiards import Engine,TURN_SECONDS
from games.common import Error
from games.pool_physics import valid_position
from server import Hub
with patch('games.billiards.time.monotonic',return_value=1000.):
    g=Engine(2);assert g.view(0)['turn_ms']==120000 and g.view(1)['clock_running']
    g.move(0,dict(type='place',x=.20,y=.6));assert g._deadline==1120
    assert not g.tick(1119.999)
    assert g.tick(1120) and g.turn==1 and g.breaking and g.ball_in_hand
    assert g._deadline==1240 and g.clock_id==1
    cue=next(b for b in g.balls if b[2]==0);assert cue[0]<=.25 and valid_position(*cue[:2],g.balls)
    assert not g.tick(1120)
with patch('games.billiards.time.monotonic',return_value=1121.):
    assert g.view(1)['turn_ms']==119000
    g.move(1,dict(angle=0,power=100));assert not g.view(1)['clock_running'] and g.view(1)['rolling']
    assert not g.tick(g._ready-.001)
    end=g._ready;assert g.tick(end) and g._deadline==end+120 and g.clock_id==2
    assert not g.frames
with patch('games.billiards.time.monotonic',return_value=end+120):
    try:g.move(g.turn,dict(angle=0,power=100));raise AssertionError('Expired shot accepted')
    except Error:pass
    assert g.tick(end+120)
# Independent game clocks via the actual lobby simulation.
h=Hub('ABC123');a=h.join('A');b=h.join('B')
for i in (0,1):h.action(i,dict(action='join_game',game='billiards'))
h.action(0,dict(action='start'));t=h.tables['billiards'];rev=h.rev;turn=t.game.turn;t.game._deadline=0
h.advance();assert h.rev==rev+1 and t.game.turn!=turn and h.state(1)['game']['turn_ms']>119000
print('Pool shot clock passed: 120 seconds, placement does not reset timer, expiry and ball in hand, paused rolling, next shot, late shot rejected, lobby tick.')
