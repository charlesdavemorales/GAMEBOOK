// RAF timestamps can be earlier than performance.now() on the same display frame.
export function sampleShot(frames, elapsed, ms){
 const t=Math.max(0,Math.min(frames.length-1,Number.isFinite(elapsed)?elapsed/ms:0));
 const i=Math.floor(t),f=t-i,a=frames[i],b=frames[Math.min(i+1,frames.length-1)];
 const next=new Map(b.map(v=>[v[2],v]));
 return {done:t>=frames.length-1,balls:a.map(v=>{const w=next.get(v[2]);return w?[v[0]+(w[0]-v[0])*f,v[1]+(w[1]-v[1])*f,v[2]]:v})};
}
