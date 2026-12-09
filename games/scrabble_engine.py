"""Offline local-network word game. Python 3.9+, standard library only."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from collections import Counter, defaultdict
from threading import RLock
from urllib.parse import urlparse, parse_qs
import json, random, secrets, socket, argparse, re
ROOT=Path(__file__).resolve().parent.parent
WORDS=set((ROOT/'words.txt').read_text().split()); BYLEN=defaultdict(list)
for w in sorted(WORDS): BYLEN[len(w)].append(w)
VALUES=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ?',[1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10,0]))
COUNTS=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ?',[9,2,2,4,12,2,3,2,9,1,1,4,2,6,8,2,1,6,4,6,4,2,2,1,2,1,2]))
PREM={}
for kind, coords in {'TW':[(0,0),(0,7),(0,14),(7,0),(7,14),(14,0),(14,7),(14,14)],'DW':[(i,i) for i in (1,2,3,4,7,10,11,12,13)]+[(i,14-i) for i in (1,2,3,4,10,11,12,13)],'TL':[(1,5),(1,9),(5,1),(5,5),(5,9),(5,13),(9,1),(9,5),(9,9),(9,13),(13,5),(13,9)],'DL':[(0,3),(0,11),(2,6),(2,8),(3,0),(3,7),(3,14),(6,2),(6,6),(6,8),(6,12),(7,3),(7,11),(8,2),(8,6),(8,8),(8,12),(11,0),(11,7),(11,14),(12,6),(12,8),(14,3),(14,11)]}.items():
 for c in coords: PREM[c]=kind
class GameError(Exception): pass
class Game:
 def __init__(self):
  self.players=[]; self.phase='lobby'; self.board={}; self.bag=[]; self.turn=0; self.log=[]; self.stalls=0; self.rev=0; self.end_reason=''
 def player(self,token):
  for p in self.players:
   if p['id']==token: return p
  raise GameError('Join the game first.')
 def join(self,name,token=''):
  if token and any(p['id']==token for p in self.players): return token
  if self.phase!='lobby': raise GameError('A game is already in progress. Ask the host to start a new game.')
  if len(self.players)>=4: raise GameError('This room is full (4 players).')
  name=str(name).strip()[:24]
  if not name: raise GameError('Enter your name.')
  if any(p['name'].casefold()==name.casefold() for p in self.players): raise GameError('That name is already taken.')
  token=secrets.token_urlsafe(24); self.players.append(dict(id=token,name=name,rack=[],score=0)); self.rev+=1; return token
 def state(self,token):
  p=self.player(token)
  return dict(phase=self.phase,board=[dict(r=r,c=c,letter=v[0],blank=v[1]) for (r,c),v in self.board.items()],players=[dict(name=x['name'],score=x['score'],tiles=len(x['rack']),you=x is p,host=i==0) for i,x in enumerate(self.players)],rack=p['rack'],turn=self.turn,bag=len(self.bag),log=self.log[-30:],rev=self.rev,reason=self.end_reason,host=p is self.players[0],yourTurn=self.phase=='playing' and p is self.players[self.turn])
 def fill(self,p):
  while self.bag and len(p['rack'])<7: p['rack'].append(self.bag.pop())
 def start(self,p):
  if p is not self.players[0]: raise GameError('Only the host can start a game.')
  if self.phase=='playing': raise GameError('A game is already in progress.')
  if len(self.players)<2: raise GameError('At least two players are needed.')
  self.board={}; self.bag=[x for x,n in COUNTS.items() for _ in range(n)]; random.shuffle(self.bag); self.turn=random.randrange(len(self.players)); self.log=[]; self.stalls=0; self.phase='playing'; self.end_reason=''
  for q in self.players: q['score']=0; q['rack']=[]; self.fill(q)
  self.log.append(self.players[self.turn]['name']+' starts the game.'); self.rev+=1
 def reset(self,p):
  if p is not self.players[0]: raise GameError('Only the host can reset the room.')
  rev=self.rev; self.__init__(); self.players=[dict(id=p['id'],name=p['name'],score=0,rack=[])]; self.rev=rev+1
 def check_turn(self,p):
  if self.phase!='playing' or p is not self.players[self.turn]: raise GameError('It is not your turn.')
 def parse(self,p,items):
  if not isinstance(items,list) or not 1<=len(items)<=7: raise GameError('Place at least one tile.')
  new={}; used=set()
  for t in items:
   try: r,c,i=t['r'],t['c'],t['i']; letter=t['letter']
   except (KeyError,TypeError): raise GameError('Invalid tile.')
   if any(type(x)!=int for x in (r,c,i)) or not(0<=r<15 and 0<=c<15 and 0<=i<len(p['rack'])) or i in used or (r,c) in self.board or (r,c) in new: raise GameError('Invalid tile placement.')
   tile=p['rack'][i]
   if not isinstance(letter,str) or not re.fullmatch('[A-Z]',letter) or (tile!='?' and tile!=letter): raise GameError('That letter is not on your rack.')
   used.add(i); new[(r,c)]=(letter,tile=='?',i)
  return new
 def inspect(self,new):
  positions=list(new); alltiles={**self.board,**new}
  rows={r for r,c in positions}; cols={c for r,c in positions}
  if len(rows)>1 and len(cols)>1: raise GameError('Place tiles in one straight row or column.')
  if len(positions)>1:
   if len(rows)==1: line=[(positions[0][0],c) for c in range(min(cols),max(cols)+1)]
   else: line=[(r,positions[0][1]) for r in range(min(rows),max(rows)+1)]
   if any(c not in alltiles for c in line): raise GameError('There cannot be gaps between tiles.')
  if not self.board:
   if (7,7) not in new or len(new)<2: raise GameError('The first word needs at least two tiles and must cover the center star.')
  elif not any((r+dr,c+dc) in self.board for r,c in new for dr,dc in ((1,0),(-1,0),(0,1),(0,-1))): raise GameError('Connect your word to an existing tile.')
  found={}
  for r,c in new:
   for dr,dc in ((0,1),(1,0)):
    a,b=r,c
    while (a-dr,b-dc) in alltiles: a-=dr; b-=dc
    line=[]
    while (a,b) in alltiles: line.append((a,b)); a+=dr; b+=dc
    if len(line)<2: continue
    line=tuple(line)
    if line in found: continue
    word=''.join(alltiles[k][0] for k in line); points=0; mult=1
    for k in line:
     letter,blank=alltiles[k][:2]; v=0 if blank else VALUES[letter]; premium=PREM.get(k) if k in new else None
     if premium in ('DL','TL'): v*=2 if premium=='DL' else 3
     if premium in ('DW','TW'): mult*=2 if premium=='DW' else 3
     points+=v
    found[line]=(word,points*mult)
  if not found: raise GameError('Make a word of at least two letters.')
  return found,sum(v[1] for v in found.values())+(50 if len(new)==7 else 0)
 def suggestions(self,p,new,found):
  bad=[(line,w) for line,(w,s) in found.items() if w not in WORDS]; playable=[]; hints={}; seen=set()
  for line,w in bad:
   candidates=[]; fixed={j:self.board[k][0] for j,k in enumerate(line) if k in self.board}; mutable=[k for k in line if k in new]
   for candidate in BYLEN[len(w)]:
    diff=sum(a!=b for a,b in zip(w,candidate))
    if not diff or diff>3: continue
    # adjacent swap gets a lower edit cost than two substitutions
    cost=1 if diff==2 and any(w[:j]+w[j+1]+w[j]+w[j+2:]==candidate for j in range(len(w)-1)) else diff
    candidates.append((cost,candidate))
   candidates.sort(); hints[w]=[c for _,c in candidates[:5]]
   for cost,candidate in candidates:
    if any(candidate[j]!=v for j,v in fixed.items()): continue
    desired={k:candidate[j] for j,k in enumerate(line) if k in new}
    desired.update({k:v[0] for k,v in new.items() if k not in desired})
    # Allocate exact tiles first, then blanks; reuse original tile indices when possible.
    remaining=set(range(len(p['rack']))); trial={}
    for k,letter in desired.items():
     i=next((i for i in sorted(remaining) if p['rack'][i]==letter),None)
     if i is not None: remaining.remove(i); trial[k]=(letter,False,i)
    for k,letter in desired.items():
     if k in trial: continue
     i=next((i for i in sorted(remaining) if p['rack'][i]=='?'),None)
     if i is None: break
     remaining.remove(i); trial[k]=(letter,True,i)
    if len(trial)!=len(new): continue
    result,score=self.inspect(trial)
    if any(v[0] not in WORDS for v in result.values()): continue
    key=tuple(sorted((k,v[0]) for k,v in trial.items()))
    if key in seen: continue
    seen.add(key); playable.append(dict(cost=cost,word=candidate,score=score,tiles=[dict(r=k[0],c=k[1],letter=v[0],i=v[2]) for k,v in trial.items()]))
  playable.sort(key=lambda a:(a['cost'],-a['score'],a['word']))
  return playable[:5],hints
 def play(self,p,items,commit=True):
  self.check_turn(p); new=self.parse(p,items); found,score=self.inspect(new)
  invalid=[w for w,s in found.values() if w not in WORDS]
  if invalid:
   suggestions,hints=self.suggestions(p,new,found)
   return dict(ok=False,invalid=invalid,suggestions=suggestions,hints=hints,error='Spelling check: '+', '.join(invalid)+' not in the dictionary.')
  if not commit: return dict(ok=True,score=score,words=[w for w,s in found.values()])
  self.board.update({k:v[:2] for k,v in new.items()}); used={v[2] for v in new.values()}; p['rack']=[x for i,x in enumerate(p['rack']) if i not in used]; p['score']+=score; self.fill(p); self.log.append(f"{p['name']} played {', '.join(w for w,s in found.values())} (+{score})."); self.stalls=0 if score else self.stalls+1
  self.advance(p if not self.bag and not p['rack'] else None); return dict(ok=True,score=score)
 def advance(self,finisher=None):
  if finisher is not None or self.stalls>=6:
   total=0
   for p in self.players:
    left=sum(VALUES[t] for t in p['rack']); p['score']-=left; total+=left
   if finisher is not None: finisher['score']+=total
   self.phase='ended'; self.end_reason='A player used all tiles.' if finisher is not None else 'Six consecutive scoreless turns.'; high=max(p['score'] for p in self.players); self.log.append('Game over: '+', '.join(p['name'] for p in self.players if p['score']==high)+' wins!')
  else: self.turn=(self.turn+1)%len(self.players)
  self.rev+=1
 def skip(self,p):
  self.check_turn(p); self.log.append(p['name']+' passed.'); self.stalls+=1; self.advance()
 def exchange(self,p,indices):
  self.check_turn(p)
  if len(self.bag)<7: raise GameError('At least seven tiles must remain in the bag to exchange.')
  if not isinstance(indices,list) or not indices or any(type(i)!=int or not 0<=i<len(p['rack']) for i in indices) or len(set(indices))!=len(indices): raise GameError('Choose tiles to exchange.')
  returned=[p['rack'][i] for i in indices]; p['rack']=[x for i,x in enumerate(p['rack']) if i not in indices]; self.fill(p); self.bag.extend(returned); random.shuffle(self.bag); self.log.append(f"{p['name']} exchanged {len(indices)} tile(s)."); self.stalls+=1; self.advance()
