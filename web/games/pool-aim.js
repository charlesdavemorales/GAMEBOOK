// Local aiming geometry. Uses the same 2:1 cloth, radii and restitution as pool_physics.py.
export const R=.024,D=2*R,CAPTURE=.061;
const EPS=1e-8, POCKETS=[[0,0],[1,0],[2,0],[0,1],[1,1],[2,1]];
export function targetGroup(group,balls){return group&&!balls.some(b=>group==='solids'?b[2]>=1&&b[2]<=7:b[2]>=9&&b[2]<=15)?'eight':group}
export function isLegal(n,target,breaking=false){return n>0&&(breaking||(!target?n!==8:target==='eight'?n===8:target==='solids'?n>=1&&n<=7:n>=9&&n<=15))}
export function isOwned(n,group,balls){return !!group&&isLegal(n,targetGroup(group,balls))}
function circleEntry(x,y,dx,dy,cx,cy,r){
 const a=cx-x,b=cy-y,p=a*dx+b*dy,q=a*a+b*b-p*p;
 if(p<=EPS||q>=r*r)return Infinity;
 const t=p-Math.sqrt(Math.max(0,r*r-q));return t>=-EPS?Math.max(0,t):Infinity;
}
// Stop a straight segment at its first ball, pocket capture or cushion.
export function trace(x,y,dx,dy,balls,exclude=[]){
 let distance=Math.max(0,Math.min(dx>EPS?(2-R-x)/dx:dx< -EPS?(R-x)/dx:Infinity,dy>EPS?(1-R-y)/dy:dy< -EPS?(R-y)/dy:Infinity)),kind='rail',ball=null;
 for(const [px,py] of POCKETS){const t=circleEntry(x,y,dx,dy,px,py,CAPTURE);if(t<distance){distance=t;kind='pocket'}}
 for(const b of balls){if(exclude.includes(b[2]))continue;const t=circleEntry(x,y,dx,dy,b[0]*2,b[1],D);if(t<distance){distance=t;kind='ball';ball=b}}
 return {distance,kind,ball,x:x+dx*distance,y:y+dy*distance};
}
export function predictAim(balls,angle,tipX=0,tipY=0){
 const cue=balls.find(b=>b[2]===0);if(!cue)return null;
 const r=angle*Math.PI/180,dx=Math.cos(r),dy=Math.sin(r),x=cue[0]*2,y=cue[1];
 const hit=trace(x,y,dx,dy,balls,[0]);
 const out={start:[x,y],hit,object:null,deflect:null};if(!hit.ball)return out;
 const [bx,by,n]=hit.ball,ox=bx*2,oy=by;
 const len=Math.hypot(ox-hit.x,oy-hit.y),nx=(ox-hit.x)/len,ny=(oy-hit.y)/len;
 const p=Math.max(0,dx*nx+dy*ny),transfer=.98*p;
 const obj=trace(ox,oy,nx,ny,balls,[0,n]);
 out.object={start:[ox,oy],end:[obj.x,obj.y],kind:obj.kind};
 // Approximate the initial follow/draw drift from the retained rotation.
 // Side english primarily changes later cushion rebounds, not this first segment.
 const drift=.45*tipY;
 const vx=dx-transfer*nx+drift*dx,vy=dy-transfer*ny+drift*dy,mag=Math.hypot(vx,vy);
 if(mag>.035){const ux=vx/mag,uy=vy/mag,t=trace(hit.x,hit.y,ux,uy,balls,[0,n]),d=Math.min(t.distance,.44);out.deflect={start:[hit.x,hit.y],end:[hit.x+ux*d,hit.y+uy*d]}}
 return out;
}
