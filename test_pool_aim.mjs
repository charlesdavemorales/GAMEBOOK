import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('./web/games/pool-aim.js',import.meta.url),'utf8');
const {predictAim,isLegal,isOwned,targetGroup,trace,D}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let balls=[[.2,.5,0],[.5,.5,1],[.8,.5,9],[.6,.8,8]];
let p=predictAim(balls,0);assert.equal(p.hit.ball[2],1);assert.ok(Math.abs(p.hit.x-(1-D))<1e-9);assert.equal(p.object.kind,'ball');assert.equal(p.deflect,null);
assert.equal(isLegal(1,'solids'),true);assert.equal(isLegal(9,'solids'),false);assert.equal(isLegal(8,'solids'),false);assert.equal(isLegal(8,null),false);assert.equal(isLegal(8,null,true),true);assert.equal(isLegal(9,null),true);
assert.equal(isOwned(1,'solids',balls),true);assert.equal(isOwned(9,'solids',balls),false);assert.equal(isOwned(8,'solids',balls),false);assert.equal(isOwned(1,null,balls),false);
balls=balls.filter(b=>b[2]!==1);assert.equal(targetGroup('solids',balls),'eight');assert.equal(isOwned(8,'solids',balls),true);assert.equal(isLegal(9,'eight'),false);
p=predictAim([[.2,.5,0],[.5,.525,1]],0);assert.equal(p.hit.ball[2],1);assert.ok(p.object.end[1]>.525);assert.ok(p.deflect.end[1]<p.deflect.start[1]);
p=predictAim([[.2,.5,0],[.5,.55,1]],0);assert.equal(p.hit.kind,'rail');assert.equal(p.object,null);
p=predictAim([[.25,.5,0],[.5,.1,1]],Math.atan2(-.4,.5)*180/Math.PI);assert.equal(p.hit.ball[2],1);
p=predictAim([[.5,.5,0]],-90);assert.equal(p.hit.kind,'pocket');
assert.equal(trace(.4,.5,1,0,[[.224,.5,1]]).distance,0);
console.log('Pool aiming tests passed: nearest hit, cut angle, cue deflection, rail, pocket, open table, group and eight-ball eligibility.');
const rackPreview=[[.23,.5,0],[.65,.5,1],[.67,.525,9]];
for(const [tx,ty] of [[0,.7],[0,-.7],[.7,0],[-.4,.5]]){
 const a=predictAim(rackPreview,0,tx,ty);assert.equal(a.hit.ball[2],1);assert.ok(a.object);assert.ok(Number.isFinite(a.object.end[0]));if(ty)assert.ok(a.deflect);
}
assert.ok(predictAim(rackPreview,0,0,.7).deflect.end[0]>predictAim(rackPreview,0,0,.7).deflect.start[0]);
assert.ok(predictAim(rackPreview,0,0,-.7).deflect.end[0]<predictAim(rackPreview,0,0,-.7).deflect.start[0]);
console.log('Spin-aware aiming tests passed: guides preserved at the rack with follow, draw, side spin and combination spin.');
