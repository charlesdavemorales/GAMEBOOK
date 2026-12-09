from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import os,random,secrets,string,json,threading,importlib,mimetypes,socket,argparse,time,traceback
from games.common import Error
ROOT=Path(__file__).parent; WEB=ROOT/'web'; LOCK=threading.RLock(); ROOMS={}
CATALOG=[('scrabble','Scrabble','🔤',2,4,'Words'),('sungka','Sungka','🐚',2,2,'Board'),('tic_tac_toe','Tic-tac-toe','❎',2,2,'Board'),('snakes_ladders','Snakes & Ladders','🎲',2,8,'Board'),('battleship','Battleship','🚢',2,2,'Strategy'),('billiards','Billiards','🎱',2,2,'Arcade'),('rock_paper_scissors','Rock Paper Scissors','✊',2,8,'Party'),('maze_runner','Maze Runner','🌀',2,8,'Arcade'),('chain_reaction','Chain Reaction','⚛️',2,8,'Strategy'),('bomberman','Bomber Arena','💣',2,8,'Arcade'),('minesweeper','Minesweeper','💎',2,8,'Strategy'),('guess_drawing','Guess the Drawing','🎨',2,8,'Party'),('pacman','Pac-Man: Maze Chase','👻',2,8,'Arcade'),('bookworm','Bookworm','📚',2,8,'Words'),('pants','PANTS','📝',2,8,'Party'),('hangman','Hangman','🔎',2,8,'Words'),('stickman_fight','Stickman Fight','🥊',2,2,'Arcade'),('connect_four','Connect Four','🔴',2,2,'Board')]
GAMES={k:dict(id=k,name=name,icon=icon,min=lo,max=hi,category=cat) for k,name,icon,lo,hi,cat in CATALOG}
class Room:
    def __init__(self,code,name='Game room',public=True,capacity=8): self.code=code; self.name=name; self.public=public; self.capacity=capacity; self.players=[]; self.votes={}; self.game=None; self.game_id=None; self.phase='lobby'; self.rev=0; self.match=0; self.options={}; self.updated=time.time()
    def join(self,name):
        if self.phase!='lobby': raise Error('Match underway. Join after the host returns to the lobby.')
        if len(self.players)>=self.capacity: raise Error('Room is full.')
        name=str(name).strip()[:24]
        if not name or any(x['name'].casefold()==name.casefold() for x in self.players): raise Error('Enter a unique name.')
        token=secrets.token_urlsafe(24); self.players.append({'name':name,'token':token,'seen':time.monotonic()}); self.clean_votes(); self.rev+=1; return token
    def player(self,token):
        for i,p in enumerate(self.players):
            if secrets.compare_digest(p['token'],str(token)): return i
        raise Error('Session not found. Join a room.')
    def clean_votes(self):
        self.votes={i:k for i,k in self.votes.items() if GAMES[k]['min']<=len(self.players)<=GAMES[k]['max']}
    def leave(self,p):
        self.players.pop(p)
        self.votes={i-(i>p):k for i,k in self.votes.items() if i!=p}
        if self.phase!='lobby':
            self.game=None; self.game_id=None; self.phase='lobby'; self.votes={}
        self.clean_votes(); self.rev+=1
    def advance(self):
        for i in range(len(self.players)-1,-1,-1):
            if time.monotonic()-self.players[i]['seen']>45: self.leave(i)
        if self.phase=='playing' and hasattr(self.game,'tick') and self.game.tick(time.monotonic()):
            self.rev+=1
            if self.game.done: self.phase='ended'
    def counts(self): return {k:sum(v==k for v in self.votes.values()) for k in GAMES}
    def state(self,p):
        return dict(code=self.code,roomName=self.name,capacity=self.capacity,public=self.public,me=p,host=p==0,players=[x['name'] for x in self.players],phase=self.phase,votes=self.counts(),myVote=self.votes.get(p),voted=len(self.votes),games=list(GAMES.values()),game_id=self.game_id,match=self.match,rev=self.rev,options=self.options,game=self.game.view(p) if self.game else None)
    def start(self,k):
        meta=GAMES[k]
        if not meta['min']<=len(self.players)<=meta['max']: raise Error('This game does not support the current player count.')
        self.game=importlib.import_module('games.'+k).Engine(len(self.players),self.options); self.game_id=k; self.phase='playing'; self.match+=1
    def action(self,p,d):
        a=d.get('action'); result={}
        if a=='vote':
            k=d.get('game'); meta=GAMES.get(k)
            if self.phase!='lobby' or not meta or not meta['min']<=len(self.players)<=meta['max']: raise Error('Game unavailable for this room size.')
            self.votes[p]=k
        elif a=='options':
            if p!=0 or self.phase!='lobby': raise Error('Host only.')
            self.options={'rounds':d.get('rounds',26)}
        elif a=='start':
            if p!=0 or self.phase!='lobby': raise Error('Host only.')
            if len(self.players)<2 or len(self.votes)!=len(self.players): raise Error('Everyone must vote first.')
            counts=self.counts(); top=max(counts.values()); tied=[k for k,v in counts.items() if v==top]; self.start(random.choice(tied))
        elif a=='lobby':
            if p!=0: raise Error('Only the host can return the room to the lobby.')
            self.game=None; self.game_id=None; self.votes={}; self.phase='lobby'
        elif a=='replay':
            if p!=0 or self.phase!='ended': raise Error('Host can replay after the match.')
            self.start(self.game_id)
        elif a=='move':
            if self.phase!='playing' or d.get('match')!=self.match: raise Error('Match is no longer active.')
            result=self.game.move(p,d.get('move',{})) or {}
            if self.game.done: self.phase='ended'
        elif a=='kick':
            q=d.get('player')
            if p!=0 or self.phase!='lobby' or type(q)!=int or not 0<q<len(self.players): raise Error('Host can remove other players in the lobby only.')
            self.leave(q)
        else: raise Error('Unknown action.')
        self.rev+=1; self.updated=time.time(); return result
class Hub(Room):
    """A main lobby owns independent, game-specific tables. A player occupies at most one."""
    def __init__(self,code,name='Game room',public=True,capacity=50):
        super().__init__(code,name,public,capacity); self.tables={}; self.serial=0
    def clean_votes(self): pass
    def table_for(self,token):
        return next(((k,t) for k,t in self.tables.items() if any(x['token']==token for x in t.players)),(None,None))
    def exit_table(self,token):
        k,t=self.table_for(token)
        if t:
            t.leave(t.player(token))
            if not t.players: self.tables.pop(k,None)
    def leave(self,p):
        self.exit_table(self.players[p]['token']); self.players.pop(p); self.rev+=1
    def advance(self):
        for i in range(len(self.players)-1,-1,-1):
            if time.monotonic()-self.players[i]['seen']>45: self.leave(i)
        for t in self.tables.values():
            if t.phase=='playing' and hasattr(t.game,'tick') and t.game.tick(time.monotonic()):
                self.rev+=1; t.rev+=1
                if t.game.done: t.phase='ended'
    def state(self,p):
        token=self.players[p]['token']; k,t=self.table_for(token)
        tables={key:dict(players=len(tab.players),phase=tab.phase,host=tab.players[0]['name']) for key,tab in self.tables.items() if tab.players}
        counts={key:tables.get(key,{}).get('players',0) for key in GAMES}
        out=dict(code=self.code,roomName=self.name,capacity=self.capacity,public=self.public,mainPlayers=[x['name'] for x in self.players],mainMe=p,mainHost=p==0,me=p,host=p==0,players=[x['name'] for x in self.players],phase='lobby',votes=counts,myVote=k,voted=sum(counts.values()),games=list(GAMES.values()),game_id=None,match=0,rev=self.rev,options={},game=None,tables=tables,tableId=k)
        if t:
            q=t.player(token); out.update(me=q,host=q==0,players=[x['name'] for x in t.players],phase='game_lobby' if t.phase=='lobby' else t.phase,game_id=k,match=t.match,game=t.game.view(q) if t.game else None,tableCapacity=GAMES[k]['max'],gameRev=t.rev)
        return out
    def action(self,p,d):
        a=d.get('action'); token=self.players[p]['token']; k,t=self.table_for(token); result={}
        if a=='join_game':
            target=d.get('game'); meta=GAMES.get(target)
            if not meta: raise Error('Unknown game.')
            if k==target: return {}
            other=self.tables.get(target)
            if other and (other.phase!='lobby' or len(other.players)>=meta['max']): raise Error('Game lobby is full or a match is in progress.')
            if t: raise Error('Return to the shelf before joining another game.')
            if not other: other=Room(self.code,meta['name'],False,meta['max']); self.tables[target]=other
            other.players.append(self.players[p]); other.rev+=1
        elif a=='shelf': self.exit_table(token)
        elif a=='kick_main':
            q=d.get('player')
            if p!=0 or type(q)!=int or not 0<q<len(self.players): raise Error('Main host only.')
            self.leave(q)
        elif a=='vote': raise Error('Choose a book to join its game lobby.')
        else:
            if not t: raise Error('Join a game lobby first.')
            q=t.player(token)
            if a in ('start','replay'):
                if q!=0 or t.phase!=('lobby' if a=='start' else 'ended'): raise Error('Game lobby host only.')
                t.start(k); self.serial+=1; t.match=self.serial; t.rev+=1
            elif a=='options': raise Error('PANTS uses all 26 letters.')
            else: result=t.action(q,d)
        self.rev+=1; self.updated=time.time(); return result

class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,ctype='application/json; charset=utf-8'):
        if isinstance(data,dict): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers()
        try: self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError): pass
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/rooms':
            with LOCK:
                rooms=[dict(code=r.code,name=r.name,host=r.players[0]['name'],players=len(r.players),capacity=r.capacity,phase=r.phase,game=GAMES[r.game_id]['name'] if r.game_id else None) for r in ROOMS.values() if r.public and r.players]
            return self.send(200,{'ok':True,'rooms':rooms})
        if u.path=='/api/state':
            try:
                q=parse_qs(u.query); code=q.get('room',[''])[0].upper(); token=q.get('token',[''])[0]
                with LOCK:
                    room=ROOMS.get(code)
                    if not room: raise Error('Room expired or not found.')
                    p=room.player(token); room.players[p]['seen']=time.monotonic(); room.updated=time.time(); room.advance(); p=room.player(token); data=room.state(p); return self.send(200,{'ok':True,'state':data})
            except Error as e: return self.send(403,{'ok':False,'error':str(e)})
        path=(WEB/('index.html' if u.path=='/' else u.path.lstrip('/'))).resolve()
        if WEB.resolve() not in path.parents or not path.is_file(): return self.send(404,{'ok':False,'error':'Not found.'})
        return self.send(200,path.read_bytes(),mimetypes.guess_type(path)[0] or 'application/octet-stream')
    def do_POST(self):
        if self.path!='/api/action': return self.send(404,{'ok':False,'error':'Not found.'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=64000: raise Error('Invalid request size.')
            d=json.loads(self.rfile.read(n)); a=d.get('action')
            with LOCK:
                for code in list(ROOMS):
                    if time.time()-ROOMS[code].updated>86400: del ROOMS[code]
                if a=='create':
                    if len(ROOMS)>=200: raise Error('Server room limit reached.')
                    while True:
                        code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
                        if code not in ROOMS: break
                    name=str(d.get('roomName','')).strip()[:48] or (str(d.get('name','')).strip()[:24]+"'s lobby")
                    capacity=d.get('capacity',50); public=d.get('public',True)
                    if type(capacity)!=int or not 2<=capacity<=50 or type(public)!=bool: raise Error('Invalid lobby settings.')
                    room=Hub(code,name,public,capacity); token=room.join(d.get('name','')); ROOMS[code]=room; out={'token':token,'room':code,'state':room.state(0)}
                else:
                    code=str(d.get('room','')).upper(); room=ROOMS.get(code)
                    if not room: raise Error('Room not found.')
                    if a=='join':
                        token=room.join(d.get('name','')); out={'token':token,'room':code,'state':room.state(room.player(token))}
                    else:
                        p=room.player(d.get('token','')); room.players[p]['seen']=time.monotonic(); room.advance(); p=room.player(d.get('token',''))
                        if a=='leave':
                            room.leave(p); out={}
                            if not room.players: ROOMS.pop(code,None)
                        else:
                            result=room.action(p,d); out={**result,'state':room.state(p)}
                return self.send(200,{'ok':True,**out})
        except (Error,ValueError,TypeError,KeyError,AttributeError,IndexError) as e: return self.send(400,{'ok':False,'error':str(e)})
        except Exception: traceback.print_exc(); return self.send(500,{'ok':False,'error':'Server error.'})
    def log_message(self,*args): pass
def simulation():
    while True:
        with LOCK:
            for code,room in list(ROOMS.items()):
                try: room.advance()
                except Exception: traceback.print_exc()
                if not room.players: ROOMS.pop(code,None)
        time.sleep(.05)
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=int(os.getenv('PORT','8765'))); args=parser.parse_args(); ips=set()
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s: s.connect(('192.0.2.1',9)); ips.add(s.getsockname()[0])
    except OSError: pass
    try: ips.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError: pass
    print(f'GAMEBOOK | http://localhost:{args.port}',flush=True)
    for ip in ips:
        if not ip.startswith('127.'): print(f'LAN: http://{ip}:{args.port}',flush=True)
    threading.Thread(target=simulation,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',args.port),Handler).serve_forever()
