from server import Room,GAMES,Handler,ROOMS,LOCK
from http.server import ThreadingHTTPServer
from threading import Thread
from games.common import Error
import json,random
from urllib.request import urlopen,Request
from urllib.error import HTTPError

def assert_game_engines():
 for k,m in GAMES.items():
  r=Room('TEST'); r.join('A');r.join('B');r.start(k);g=r.game
  json.dumps(g.view(0));json.dumps(g.view(1))
  if k=='battleship':
   assert not g.view(0)['enemyFleet'] and '_fleets' not in g.view(0); assert g.view(0)['fleet']==g._fleets[0]
  if k=='pants':
   letter=g.letters[0]; assert 'letters' not in g.view(0); a=[letter+x for x in ['place','animal','name','thing']]; b=[a[0],letter+'other', '', a[3]]
   g.move(1,{'type':'draft','round':0,'answers':b});assert g.view(0)['mine']==['']*4
   g.move(0,{'type':'stop','round':0,'answers':a}); assert g.results[0]['points']==[5,10,10,5];assert g.results[1]['points']==[5,10,0,5]
   try: g.move(1,{'type':'draft','round':0,'answers':a});raise AssertionError('lock failed')
   except Error: pass
   g.move(0,{'type':'next'});assert g.scores==[30,20]
  if k=='tic_tac_toe':
   for p,i in [(0,0),(1,3),(0,1),(1,4),(0,2)]: g.move(p,{'cell':i})
   assert g.winners==[0]
  if k=='scrabble': assert len(g.view(0)['rack'])==7 and 'rack' not in g.view(0)['players'][1]
 print('18 engines initialized; privacy, PANTS, and tic-tac-toe assertions passed.',flush=True)

def http_test():
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler); Thread(target=server.serve_forever,daemon=True).start(); base='http://127.0.0.1:'+str(server.server_port)
 def post(d):
  try: res=urlopen(Request(base+'/api/action',data=json.dumps(d).encode(),headers={'Content-Type':'application/json'}))
  except HTTPError as e: res=e
  return json.load(res)
 a=post({'action':'create','name':'Alice'});code=a['room'];b=post({'action':'join','name':'Bob','room':code}); assert a['ok'] and b['ok']
 def act(p,action,**kwargs): return post({'room':code,'token':p['token'],'action':action,**kwargs})
 assert not act(a,'start')['ok']
 for k in GAMES:
  assert act(a,'join_game',game=k)['ok'];assert act(b,'join_game',game=k)['ok']; r=act(a,'start'); assert r['ok'] and r['state']['game_id']==k
  assert urlopen(base+'/games/'+k+'.js').status==200
  from urllib.parse import urlencode
  x=json.load(urlopen(base+'/api/state?'+urlencode({'room':code,'token':b['token']})));assert x['state']['game_id']==k and x['state']['me']==1
  if k=='tic_tac_toe':
   m=r['state']['match'];assert not act(b,'move',match=m,move={'cell':1})['ok']
   for p,i in [(a,0),(b,3),(a,1),(b,4),(a,2)]: assert act(p,'move',match=m,move={'cell':i})['ok']
   assert act(a,'replay')['state']['phase']=='playing'
  assert act(a,'lobby')['ok'];assert act(a,'shelf')['ok'];assert act(b,'shelf')['ok']
 print('HTTP create/join/game lobby/start/state/lobby for all 18 games, turn validation and replay passed.',flush=True);server.shutdown()
if __name__=='__main__': assert_game_engines();http_test()
