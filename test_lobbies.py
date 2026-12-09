"""Integration tests for the 50-player hub and isolated per-game lobbies."""
from server import Handler,ROOMS,Hub,GAMES
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from urllib.parse import urlencode
import json

def run():
    ROOMS.clear(); server=ThreadingHTTPServer(('127.0.0.1',0),Handler);Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)
    def post(**d):
        try:r=urlopen(Request(base+'/api/action',data=json.dumps(d).encode(),headers={'Content-Type':'application/json'}))
        except HTTPError as e:r=e
        return json.load(r)
    def act(p,action,**d):return post(room=p['room'],token=p['token'],action=action,**d)
    def get(p):return json.load(urlopen(base+'/api/state?'+urlencode(dict(room=p['room'],token=p['token']))))['state']
    def rooms():return json.load(urlopen(base+'/api/rooms'))['rooms']
    try:
        a=post(action='create',name='Alice',roomName='Library',capacity=50,public=True); b=post(action='create',name='Bob',roomName='Private',public=False)
        assert a['ok'] and b['ok'] and {r['code'] for r in rooms()}=={a['room']}
        users=[a]+[post(action='join',room=a['room'],name=f'Guest {i}') for i in range(1,50)]
        assert all(u['ok'] for u in users) and len(get(a)['mainPlayers'])==50
        assert not post(action='join',room=a['room'],name='Overflow')['ok']
        assert not post(action='join_game',room=b['room'],token=a['token'],game='pants')['ok']
        for x in users[:2]:assert act(x,'join_game',game='tic_tac_toe')['ok']
        for x in users[2:5]:assert act(x,'join_game',game='pants')['ok']
        assert get(a)['voted']==5 and get(a)['phase']=='game_lobby' and len(get(a)['players'])==2
        assert not act(users[5],'join_game',game='tic_tac_toe')['ok']
        assert not act(users[1],'start')['ok']
        x=act(a,'start')['state'];y=act(users[2],'start')['state'];assert x['game_id']=='tic_tac_toe' and y['game_id']=='pants' and x['match']!=y['match']
        assert act(a,'move',match=x['match'],move={'cell':0})['ok'] and get(users[1])['game']['board'][0]==0
        assert not act(users[2],'move',match=x['match'],move={'cell':1})['ok']
        assert get(users[3])['game']['letter']==y['game']['letter']
        assert not act(users[5],'join_game',game='pants')['ok']
        assert act(a,'lobby')['state']['phase']=='game_lobby'
        assert act(a,'shelf')['state']['phase']=='lobby';assert get(users[1])['host'] and get(users[1])['voted']==4
        assert act(users[2],'leave')['ok'];assert get(users[3])['host'] and get(users[3])['phase']=='game_lobby' and get(users[3])['voted']==3
        assert act(users[1],'shelf')['ok'];assert 'tic_tac_toe' not in get(a)['tables'];assert len(get(a)['mainPlayers'])==49
        assert act(b,'leave')['ok'] and b['room'] not in ROOMS
        print('50-player hub, isolated simultaneous games, capacity, privacy, host transfer, leave and shelf tests passed.')
    finally:server.shutdown();server.server_close();ROOMS.clear()
if __name__=='__main__':run()
