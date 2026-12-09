import {el,text,move,active} from '../app.js';
import {sampleShot} from './pool-playback.js';
import {predictAim,isLegal,isOwned,targetGroup} from './pool-aim.js';
const palette=['#efc333','#225bb9','#c72f39','#794ba6','#ed8b2c','#23904e','#9c3838','#17191e'];
const pockets=[[0,0],[50,0],[100,0],[0,100],[50,100],[100,100]];
const pocketNames=['Top left','Top middle','Top right','Bottom left','Bottom middle','Bottom right'];
let angle=0,power=85,key='',stamp='',shot=-1,raf=0,latest=null,animating=false,placement=false,called=null,tipX=0,tipY=0;
let clockTimer=0,clockState=null,clockCards=[],clockKey='',clockPaint=null;
export function syncClock(g,s){if(!g||!clockPaint||clockKey!==s.code+':'+s.match||clockState&&g.clock_id<clockState.id)return;clockState={id:g.clock_id,turn:g.turn,running:g.clock_running,done:g.done,ms:g.turn_ms??120000,limit:g.turn_limit_ms??120000,at:performance.now()};clockPaint()}
function clearClock(){clearInterval(clockTimer);clockTimer=0;clockState=null;clockCards=[];clockKey='';clockPaint=null}
export function dispose(){clearClock();cancelAnimationFrame(raf);raf=0;animating=false;key='';stamp='';latest=null;shot=-1;called=null}
export function render(root,g,s,force=false){
 const k=s.code+':'+s.match, fresh=key!==k||force, previous=shot, previousTurn=latest?.g.turn;
 latest={g,s};if(!fresh)syncClock(g,s);if(!fresh&&animating&&g.shots===shot)return;
 if(animating){cancelAnimationFrame(raf);raf=0;animating=false}
 const sig=JSON.stringify([g.shots,g.turn,g.ball_in_hand,g.breaking,g.rolling,g.done,g.clock_id,g.balls]);
 if(!fresh&&stamp===sig)return;
 if(fresh){dispose();latest={g,s};angle=0;power=g.breaking?100:85;placement=false;called=null;tipX=tipY=0}
 if(fresh||previous!==g.shots||previousTurn!==g.turn){called=null;tipX=tipY=0;placement=g.ball_in_hand&&!g.breaking&&active(g)}
 key=k;stamp=sig;shot=g.shots;root.replaceChildren();clearClock();clockKey=k;
 const canAct=()=>active(g)&&!g.rolling&&!animating;
 const group=g.groups[s.me],target=targetGroup(group,g.balls),eight=target==='eight';
 const hud=el('div',{class:'pool-hud'});
 for(let i=0;i<2;i++){
  let grp=g.groups[i],card=el('div',{class:'pool-player '+(g.turn===i?'pool-active':'')},[el('strong',{text:s.players[i]+(i===s.me?' (you)':'')}),el('small',{text:grp?grp.toUpperCase():'OPEN TABLE'})]);
  const rack=el('div',{class:'pool-mini-rack'});if(grp){for(let j=grp==='solids'?1:9;j<=(grp==='solids'?7:15);j++){let b=el('span',{text:j,class:'mini-ball'+(g.pocketed.includes(j)?' pocketed':'')});b.style.background=j>8?`linear-gradient(#fff1d8 25%,${palette[(j-1)%8]} 25% 75%,#fff1d8 75%)`:palette[(j-1)%8];rack.append(b)}}const clock=el('span',{class:'pool-clock',text:'2:00'}),bar=el('span',{class:'pool-clock-fill'});card.append(rack,el('div',{class:'pool-clock-row'},[el('span',{text:'SHOT CLOCK'}),clock]),el('div',{class:'pool-clock-track'},[bar]));clockCards.push({card,clock,bar});hud.append(card)
 }
 root.append(hud);
 clockPaint=()=>{if(!clockState)return;const c=clockState;for(let i=0;i<clockCards.length;i++){const {card,clock,bar}=clockCards[i],current=i===c.turn,ms=current&&c.running?Math.max(0,c.ms-(performance.now()-c.at)):c.limit,sec=Math.ceil(ms/1000);const label=c.done?'—':current&&!c.running?'PAUSED':`${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}`;if(clock.textContent!==label)clock.textContent=label;bar.style.width=(c.done?0:ms/c.limit*100)+'%';card.classList.toggle('pool-clock-urgent',current&&c.running&&ms<=15000);card.classList.toggle('pool-clock-live',current&&c.running)}};
 syncClock(g,s);clockTimer=setInterval(clockPaint,100);
 const legend=el('p',{class:'pool-legend',text:group?(eight?'Gold ring: your black eight. Select a pocket.':`Gold rings: your ${group} (${group==='solids'?'1–7':'9–15'}).`):'Open table — no group assigned yet. Both solids and stripes are available.'});root.append(legend);
 const status=el('p',{class:'pool-status','aria-live':'polite'});root.append(status);
 const table=el('div',{class:'pool realistic-pool eight-pool'});const pocketEls=[];
 pockets.forEach(([x,y],i)=>{let p=el('button',{class:'pocket pool-pocket',type:'button','aria-label':pocketNames[i],title:pocketNames[i],style:{left:x+'%',top:y+'%'},onclick:e=>{e.stopPropagation();if(canAct()&&eight){called=i;update()}}});p.onpointerdown=e=>e.stopPropagation();table.append(p);pocketEls.push(p)});
 for(let x of [12.5,25,37.5,62.5,75,87.5])for(let y of [-5,105])table.append(el('span',{class:'rail-diamond',style:{left:x+'%',top:y+'%'}}));
 const head=el('div',{class:'pool-headstring'});head.hidden=!g.breaking;table.append(head);
 const layer=el('div',{class:'pool-balls'});table.append(layer);root.append(table);
 const nodes=new Map();function balls(values){let seen=new Set();for(let [x,y,n] of values){seen.add(n);let b=nodes.get(n);if(!b){b=el('span',{class:'ball'+(!n?' cue-ball':''),style:{background:n===0?'#fffdf0':n>8?`linear-gradient(#f6efdf 24%,${palette[(n-1)%8]} 24% 76%,#f6efdf 76%)`:palette[(n-1)%8]}},[el('span',{text:n||''})]);nodes.set(n,b);layer.append(b)}b.classList.toggle('pool-owned',!g.rolling&&!animating&&!g.done&&isOwned(n,group,g.balls));b.style.left=x*100+'%';b.style.top=y*100+'%'}for(let [n,b] of nodes)if(!seen.has(n)){b.remove();nodes.delete(n)}}
 let cue=g.balls.find(b=>!b[2]),line=el('div',{class:'cue-aim'});table.append(line);
 // SVG uses table-height coordinates rather than screen pixels, so the guide stays
 // attached to the actual ball centers at any viewport size.
 const svg=(tag,attrs={})=>{let e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);return e};
 const overlay=svg('svg',{class:'pool-trajectory',viewBox:'0 0 2 1',preserveAspectRatio:'none','aria-hidden':'true'});
 const incoming=svg('line',{class:'pool-incoming'}),objectPath=svg('line',{class:'pool-object-path'}),cuePath=svg('line',{class:'pool-cue-path'}),ghost=svg('circle',{class:'pool-impact',r:.024}),arrow=svg('path',{class:'pool-object-arrow'});
 overlay.append(incoming,objectPath,cuePath,ghost,arrow);table.append(overlay);
 const aimHint=el('div',{class:'pool-aim-hint','aria-live':'polite'});root.append(aimHint);
 let drag=null,submitting=false;
 function segment(node,start,end){node.setAttribute('x1',start[0]);node.setAttribute('y1',start[1]);node.setAttribute('x2',end[0]);node.setAttribute('y2',end[1])}
 function visible(node,on){node.style.display=on?'':'none'}
 function aim(){
  const show=!!cue&&canAct()&&!submitting;line.hidden=!show||placement;visible(overlay,show);
  for(const node of nodes.values())node.classList.remove('pool-target-legal','pool-target-illegal');
  aimHint.textContent='';aimHint.classList.remove('illegal');if(!show)return;
  line.style.left=cue[0]*100+'%';line.style.top=cue[1]*100+'%';line.style.transform=`rotate(${angle}deg)`;line.style.setProperty('--pull',`${12+power*.22}px`);
  const aimBalls=drag?.placing&&drag.last?g.balls.map(b=>b[2]?b:[...drag.last,0]):g.balls;
  const pred=predictAim(aimBalls,angle,tipX,tipY);if(!pred)return;
  const {hit,object,deflect}=pred,n=hit.ball?.[2],wrong=n!==undefined&&!isLegal(n,target,g.breaking);
  overlay.classList.toggle('illegal',wrong);
  segment(incoming,pred.start,[hit.x,hit.y]);ghost.setAttribute('cx',hit.x);ghost.setAttribute('cy',hit.y);visible(ghost,!!hit.ball);
  visible(objectPath,!!object);visible(arrow,!!object);visible(cuePath,!!deflect);
  if(object){segment(objectPath,object.start,object.end);const [x,y]=object.end,dx=x-object.start[0],dy=y-object.start[1],len=Math.hypot(dx,dy);if(len>.022){const ux=dx/len,uy=dy/len;arrow.setAttribute('d',`M ${x-ux*.024-uy*.012} ${y-uy*.024+ux*.012} L ${x} ${y} L ${x-ux*.024+uy*.012} ${y-uy*.024-ux*.012}`)}else visible(arrow,false)}
  if(deflect)segment(cuePath,deflect.start,deflect.end);
  if(n!==undefined){nodes.get(n)?.classList.add(wrong?'pool-target-illegal':'pool-target-legal');aimHint.textContent=wrong?`⚠ Ball ${n} is not a legal first target — foul if hit first.`:`Ball ${n} · legal first contact`+(object?.kind==='pocket'?' · toward pocket':'');aimHint.classList.toggle('illegal',wrong)}
  else{aimHint.textContent=hit.kind==='pocket'?'Cue ball aimed into a pocket — scratch risk.':'No direct ball contact — guide stops at the cushion.';aimHint.classList.toggle('illegal',hit.kind==='pocket')}
 }
 const powerInput=el('input',{type:'range',min:1,max:100,value:power,'aria-label':'Shot power'}),powerLabel=el('strong');
 const fire=el('button',{class:'primary pool-shoot',text:'SHOOT',onclick:async()=>{if(!canAct()||submitting||placement||eight&&called===null)return;submitting=true;update();let r=await move({angle,power,pocket:called,tip_x:tipX,tip_y:tipY});if(!r.ok&&root.contains(fire)){submitting=false;update()}}});
 const place=el('button',{class:'pool-place',text:'Move cue ball',onclick:()=>{placement=!placement;update()}});
 const select=el('select',{'aria-label':'Called pocket for eight ball'});select.append(el('option',{value:'',text:'Choose eight-ball pocket'}));pocketNames.forEach((n,i)=>select.append(el('option',{value:i,text:n})));select.onchange=()=>{called=select.value===''?null:Number(select.value);update()};
 const tip=el('button',{class:'pool-tip-ball',type:'button','aria-label':'Cue tip strike position. Use arrow keys or drag.','aria-describedby':'pool-tip-help'},[el('span',{class:'pool-tip-zone'}),el('span',{class:'pool-tip-cross'}),el('span',{class:'pool-tip-dot'})]);
 const tipDot=tip.querySelector('.pool-tip-dot'),tipLabel=el('strong',{text:'Center hit'}),tipReset=el('button',{text:'Reset to center',onclick:()=>{tipX=tipY=0;update()}});
 const tipHelp=el('small',{id:'pool-tip-help',text:'Drag or tap the white ball. Top = follow, bottom = draw, sides = english. Arrow keys also work.'});
 root.append(el('div',{class:'pool-tip-panel'},[tip,el('div',{class:'pool-tip-copy'},[el('strong',{text:'CUE TIP / SPIN'}),tipLabel,tipHelp,tipReset])]));
 function setTip(x,y){const mag=Math.hypot(x,y);if(mag>.82){x*=.82/mag;y*=.82/mag}tipX=x;tipY=y;update()}
 function tipPoint(e){let r=tip.getBoundingClientRect();setTip((e.clientX-r.left-r.width/2)/(r.width/2),(r.top+r.height/2-e.clientY)/(r.height/2))}
 tip.onpointerdown=e=>{if(tip.disabled||e.button!==0)return;e.preventDefault();tip.setPointerCapture(e.pointerId);tipPoint(e)};
 tip.onpointermove=e=>{if(!tip.disabled&&tip.hasPointerCapture(e.pointerId))tipPoint(e)};
 tip.onpointerup=e=>{if(tip.hasPointerCapture(e.pointerId)){tipPoint(e);tip.releasePointerCapture(e.pointerId)}};
 tip.onkeydown=e=>{const d={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,.1],ArrowDown:[0,-.1],Home:[0,0]}[e.key];if(!d||tip.disabled)return;e.preventDefault();setTip(e.key==='Home'?0:tipX+d[0],e.key==='Home'?0:tipY+d[1])};
 root.append(el('div',{class:'pool-power'},[powerLabel,powerInput,fire,place,select]));
 function update(){
  tip.disabled=tipReset.disabled=!canAct()||submitting;tipDot.style.left=(50+tipX*50)+'%';tipDot.style.top=(50-tipY*50)+'%';tipLabel.textContent=[tipY>.06?'Topspin / follow':tipY<-.06?'Backspin / draw':'',tipX>.06?'Right english':tipX<-.06?'Left english':''].filter(Boolean).join(' + ')||'Center hit';
  powerLabel.textContent='Power '+power+'%';fire.disabled=!canAct()||submitting||placement||eight&&called===null;powerInput.disabled=!canAct()||submitting||placement;
  place.hidden=!g.ball_in_hand||!active(g);place.disabled=!canAct()||submitting;place.textContent=placement?'Done placing · Aim shot':'Move cue ball';
  select.hidden=!eight||!active(g);select.disabled=!canAct()||submitting;select.value=called===null?'':String(called);
  pocketEls.forEach((p,i)=>{p.disabled=!canAct()||!eight||submitting;p.classList.toggle('called',eight&&called===i);p.classList.toggle('callable',eight&&canAct())});
  status.textContent=animating||g.rolling?'Balls rolling…':g.done?g.message:!active(g)?(g.ball_in_hand?'Opponent has ball in hand.':'Opponent’s turn.'):
   placement?(g.breaking?'BREAK — drag the white ball behind the head string.':'BALL IN HAND — drag or tap to position the white ball. Move it as often as needed, then select Aim shot.'):
   eight?'BLACK EIGHT — choose a pocket, aim, and shoot.':g.breaking?'BREAK — aim at the rack and use high power. You may move the cue ball behind the line.':g.ball_in_hand?'BALL IN HAND — aim and shoot, or reposition the cue ball again.':'YOUR TURN — drag or tap the felt to aim. Adjust power, then shoot.';
  table.classList.toggle('placing',placement&&canAct());aim()
 }
 function pos(e){let r=table.getBoundingClientRect();return [(e.clientX-r.left-table.clientLeft)/table.clientWidth,(e.clientY-r.top-table.clientTop)/table.clientHeight]}
 function valid(x,y){return x>=.012&&x<=.988&&y>=.024&&y<=.976&&(!g.breaking||x<=.25)&&pockets.every(([a,b])=>Math.hypot(2*(x-a/100),y-b/100)>.065)&&g.balls.every(b=>!b[2]||Math.hypot(2*(x-b[0]),y-b[1])>=.049)}
 function point(e){if(!canAct()||submitting)return;let [x,y]=pos(e);if(drag?.placing){x=Math.max(.012,Math.min(g.breaking ? .25 : .988,x));y=Math.max(.024,Math.min(.976,y));if(valid(x,y)){drag.last=[x,y];balls(g.balls.map(b=>b[2]?b:[x,y,0]));aim()}return}if(cue){angle=Math.atan2(y-cue[1],(x-cue[0])*2)*180/Math.PI;update()}}
 table.onpointerdown=e=>{if(!canAct()||submitting||e.button!==0)return;const [x,y]=pos(e);let moving=g.ball_in_hand&&(placement||cue&&Math.hypot(2*(x-cue[0]),y-cue[1])<.05);if(moving)placement=true;drag={placing:moving,last:null};table.setPointerCapture(e.pointerId);point(e);update()};
 table.onpointermove=e=>{if(drag&&table.hasPointerCapture(e.pointerId))point(e)};
 table.onpointerup=async e=>{if(!drag)return;point(e);let last=drag.last;drag=null;if(table.hasPointerCapture(e.pointerId))table.releasePointerCapture(e.pointerId);if(!last){balls(g.balls);update();return}submitting=true;update();const r=await move({type:'place',x:last[0],y:last[1]});if(root.contains(fire)){submitting=false;balls(r.ok?(latest?.g.balls||g.balls):g.balls);update()}};
 table.onpointercancel=()=>{drag=null;balls(g.balls);update()};
 powerInput.oninput=()=>{power=+powerInput.value;update()};
 // Interpolate timestamped server frames, so a 60/120 Hz display does not jump
 // between 30 Hz snapshots. A late join/refresh starts at the current shot time.
 if(g.rolling&&g.frames?.length>1){
  animating=true;const frames=g.frames,ms=g.frame_ms||1000/30,total=(frames.length-1)*ms;
  const start=performance.now()-Math.max(0,total-(g.remaining_ms??total));
  function frame(now){const sample=sampleShot(frames,now-start,ms);balls(sample.balls);if(!sample.done){raf=requestAnimationFrame(frame)}else{raf=0;animating=false;balls(g.balls);if(latest&&!latest.g.rolling){stamp='';render(root,latest.g,latest.s)}else update()}}
  // Paint a valid frame synchronously: never leave a freshly built table empty.
  frame(performance.now());update()
 }else{balls(g.balls);update()}
}
