from .common import Game,random,math
from .pool_physics import simulate,valid_position,free_spot,DIAMETER,FRAME_MS
import time

TURN_SECONDS=120

class Engine(Game):
    """App-style 8-ball: call the eight, ball-in-hand on fouls, legal break required."""
    def __init__(self,n,options=None):
        super().__init__(n)
        self.balls=self.rack();self.shots=0;self.frames=[];self.groups=[None,None]
        self.ball_in_hand=True;self.breaking=True;self.pocketed=[];self.foul='';self._ready=0
        self._pending_winner=None;self.frame_ms=FRAME_MS
        self._deadline=time.monotonic()+TURN_SECONDS;self.clock_id=0
        self.message='Break the rack. Move the cue ball behind the head string, or aim and shoot.'
    @staticmethod
    def rack():
        ids=[i for i in range(1,16) if i!=8];random.shuffle(ids);ids.insert(4,8)
        if (ids[10]<8)==(ids[14]<8):
            j=next(i for i in range(15) if i not in (4,10,14) and (ids[i]<8)!=(ids[10]<8));ids[14],ids[j]=ids[j],ids[14]
        spacing=DIAMETER+.00015
        return [[.23,.5,0]]+[[.65+r*spacing*math.sqrt(3)/4,.5+(c-r/2)*spacing,ids[r*(r+1)//2+c]] for r in range(5) for c in range(r+1)]
    @staticmethod
    def group(k):return 'solids' if 1<=k<=7 else 'stripes' if 9<=k<=15 else None
    def target(self,p):
        group=self.groups[p]
        return 'eight' if group and not any(self.group(b[2])==group for b in self.balls) else group
    def view(self,p):
        now=time.monotonic();remaining=max(0,self._ready-now)
        running=not self.done and not self._ready
        return {**super().view(p),'rolling':bool(self._ready),'remaining_ms':round(remaining*1000),'frames':self.frames if self._ready else [],'turn_ms':max(0,round((self._deadline-now)*1000)) if running else TURN_SECONDS*1000 if not self.done else 0,'turn_limit_ms':TURN_SECONDS*1000,'clock_running':running}
    def tick(self,now):
        if self.done:return False
        if self._ready:
            if now<self._ready:return False
            self._ready=0;self.frames=[]
            if self._pending_winner is not None:
                self.finish([self._pending_winner]);self._pending_winner=None
            else:
                self._deadline=now+TURN_SECONDS;self.clock_id+=1
            return True
        if now>=self._deadline:
            self.foul='Time expired';self.next();self.restore_cue(behind=self.breaking)
            self.message='Time expired — opponent has ball in hand.'
            self._deadline=now+TURN_SECONDS;self.clock_id+=1
            return True
        return False
    def restore_cue(self,behind=False):
        self.balls=[b for b in self.balls if b[2]!=0]
        x,y=free_spot(self.balls,preferred=(.23,.5))
        if behind and x>.25:
            x,y=next((i/100,j/50) for i in range(2,26) for j in range(2,49) if valid_position(i/100,j/50,self.balls))
        self.balls.append([x,y,0]);self.ball_in_hand=True
    def move(self,p,d):
        self.check(p);self.require(not self._ready,'Wait until the balls stop rolling.');self.require(time.monotonic()<self._deadline,'Time expired. Wait for the next turn.')
        if d.get('type')=='place':
            self.require(self.ball_in_hand,'No ball in hand.');x,y=d.get('x'),d.get('y')
            self.require(type(x) in (int,float) and type(y) in (int,float) and valid_position(x,y,self.balls),'Place the cue ball on free cloth, away from other balls and pockets.')
            self.require(not self.breaking or x<=.25,'Place behind the break line.')
            self.balls=[b for b in self.balls if b[2]]+[[x,y,0]];self.message='Cue ball positioned. You may move it again before shooting.';return
        angle=d.get('angle');power=d.get('power');call=d.get('pocket');target=self.target(p)
        self.require(type(angle) in (int,float) and type(power) in (int,float) and -360<=angle<=360 and 1<=power<=100)
        self.require(target!='eight' or (type(call)==int and 0<=call<6),'Choose a pocket for the black eight first.')
        tip_x,tip_y=d.get('tip_x',0),d.get('tip_y',0)
        self.require(type(tip_x) in (int,float) and type(tip_y) in (int,float) and math.isfinite(tip_x) and math.isfinite(tip_y) and tip_x**2+tip_y**2<=.82**2+1e-8,'Cue tip must stay inside the safe striking area.')
        is_break=self.breaking;self.ball_in_hand=False;self.breaking=False
        result=simulate(self.balls,angle,power,tip_x,tip_y);self.frames=result['frames'];self.balls=result['balls'];self.shots+=1
        self._ready=time.monotonic()+(len(self.frames)-1)*FRAME_MS/1000
        first=result['first'];pots=dict(result['potted']);scratch=0 in pots;sunk=[k for k in pots if k];self.pocketed.extend(sunk)
        wrong=first is not None and not is_break and (first!=8 if target=='eight' else self.group(first)!=target if target else first==8)
        illegal_break=is_break and not sunk and len(result['rail_objects'])<4
        self.foul='Cue ball scratch' if scratch else 'No object ball contacted' if first is None else 'Wrong ball hit first' if wrong else 'Illegal break: four object balls must reach a cushion or a ball must be pocketed' if illegal_break else 'No cushion or pocket after contact' if not result['rail'] and not sunk else ''
        if is_break and 8 in sunk:
            # House rule: always respot the eight on the break, even on scratch.
            spot=free_spot(self.balls,number=8,preferred=(.65,.5));self.balls.append([*spot,8]);self.pocketed.remove(8);sunk.remove(8)
        elif 8 in sunk:
            winner=p if target=='eight' and not self.foul and pots[8]==call else 1-p
            self.message='Eight ball legally pocketed!' if winner==p else 'Illegal eight-ball pocket or foul — opponent wins.'
            if scratch:self.restore_cue()
            self._pending_winner=winner;self.winners=[winner];return
        if is_break and illegal_break and not scratch:
            # Fixed digital house rule rather than tournament re-break choices.
            self.balls=self.rack();self.pocketed=[];self.groups=[None,None];self.scores=[0,0];self.breaking=True;self.ball_in_hand=True;self.next();self.message=self.foul+' — opponent breaks a fresh rack.';return
        if not self.foul and not self.groups[p] and not is_break:
            selected=next((self.group(k) for k in sunk if self.group(k)),None)
            if selected:self.groups[p]=selected;self.groups[1-p]='stripes' if selected=='solids' else 'solids'
        self.scores=[sum(self.group(k)==g for k in self.pocketed) if g else 0 for g in self.groups]
        if self.foul:
            self.next();self.restore_cue();self.message=self.foul+' — opponent has ball in hand.'
        else:
            keep=any(self.group(k)==self.groups[p] for k in sunk) if self.groups[p] else bool(sunk)
            if is_break and 8 in pots:keep=True
            if not keep:self.next()
            self.message=(f'{len(sunk)} ball(s) pocketed. ' if sunk else 'No balls pocketed. ')+('Shoot again.' if keep else 'Opponent’s turn.')
