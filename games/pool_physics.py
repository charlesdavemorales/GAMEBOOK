"""Deterministic planar equal-mass pool simulation, in table-height units.
No external dependencies; a 2:1 playing surface, 480 Hz integration and 30 Hz frames.
"""
import math
RADIUS = .024
DIAMETER = 2 * RADIUS
POCKETS = [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)]
CAPTURE = .061
DT = 1/480
FRAME_STEPS = 16
FRAME_MS = 1000/30
BALL_RESTITUTION = .96
RAIL_RESTITUTION = .83

def valid_position(x,y,balls,number=0):
    return (math.isfinite(x) and math.isfinite(y)
        and RADIUS<=2*x<=2-RADIUS and RADIUS<=y<=1-RADIUS
        and all(math.hypot(2*x-a,y-b)>CAPTURE+.004 for a,b in POCKETS)
        and all(k==number or math.hypot(2*(x-bx),y-by)>=DIAMETER+.001 for bx,by,k in balls))

def free_spot(balls,number=0,preferred=(.23,.5)):
    # Search the entire cloth, nearest to the preferred spot first.
    if valid_position(*preferred,balls,number): return preferred
    candidates=[(i/100,j/50) for i in range(2,99,2) for j in range(2,49,2)]
    candidates.sort(key=lambda q: (2*(q[0]-preferred[0]))**2+(q[1]-preferred[1])**2)
    return next(q for q in candidates if valid_position(*q,balls,number))

def collision(a,b):
    dx=b[0]-a[0];dy=b[1]-a[1];d2=dx*dx+dy*dy
    if d2>=DIAMETER**2: return False
    if d2<1e-16: nx,ny,d=1.,0.,0.
    else:
        d=math.sqrt(d2);nx,ny=dx/d,dy/d
    overlap=(DIAMETER-d+.0000001)/2
    a[0]-=nx*overlap;a[1]-=ny*overlap;b[0]+=nx*overlap;b[1]+=ny*overlap
    approach=(a[3]-b[3])*nx+(a[4]-b[4])*ny
    if approach<=1e-8:return False
    j=approach*(1+BALL_RESTITUTION)/2
    a[3]-=j*nx;a[4]-=j*ny;b[3]+=j*nx;b[4]+=j*ny
    return True

def simulate(positions,angle,power,tip_x=0.,tip_y=0.):
    # Tip offsets: positive x = right english; positive y = above center.
    # Approximate retained cue rotation as a rolling-surface velocity in table units.
    balls=[[2*x,y,k,0.,0.] for x,y,k in positions]
    cue=next(b for b in balls if b[2]==0);theta=math.radians(angle)
    speed=3.75*(power/100)**1.05
    cue[3]=speed*math.cos(theta);cue[4]=speed*math.sin(theta)
    dx,dy=math.cos(theta),math.sin(theta)
    roll_x,roll_y=tip_y*speed*1.25*dx,tip_y*speed*1.25*dy
    english=tip_x*speed
    spin_active=abs(tip_x)+abs(tip_y)>1e-9
    cue_contact=False
    def frame():return [[round(b[0]/2,5),round(b[1],5),b[2]] for b in balls]
    frames=[frame()];first=None;after_rail=False;rail_objects=set();potted=[]
    # Resolve contacts after each short integration step. Travel per step is
    # less than 1/6 of a ball diameter even at full power.
    for step in range(1,480*13+1):
        if not any(b[3] or b[4] for b in balls) and not (spin_active and cue_contact and cue in balls and math.hypot(roll_x,roll_y)*2.1>.16):break
        for b in balls:
            b[0]+=b[3]*DT;b[1]+=b[4]*DT
        # Iterate contacts to handle tightly packed racks and clusters.
        for _ in range(4):
            changed=False
            for i,a in enumerate(balls):
                for b in balls[i+1:]:
                    if collision(a,b):
                        changed=True
                        if a[2]==0 or b[2]==0:
                            cue_contact=True
                            if first is None:first=b[2] if a[2]==0 else a[2]
            if not changed:break
        for b in balls[:]:
            # Only capture near a pocket mouth. Corner and middle pockets
            # share the same physical geometry with the displayed table.
            pocket=next((i for i,(px,py) in enumerate(POCKETS) if (b[0]-px)**2+(b[1]-py)**2<CAPTURE**2),None)
            if pocket is not None:
                potted.append((b[2],pocket));balls.remove(b);continue
            for axis,limit in ((0,2),(1,1)):
                if b[axis]<RADIUS or b[axis]>limit-RADIUS:
                    outward=b[axis+3]<0 if b[axis]<RADIUS else b[axis+3]>0
                    b[axis]=max(RADIUS,min(limit-RADIUS,b[axis]))
                    if outward:
                        b[axis+3]*=-RAIL_RESTITUTION
                        if b[2]==0 and spin_active:
                            # English changes the tangent velocity at the cushion.
                            # Sign follows the inward normal, preserving the four rail orientations.
                            normal=1 if b[axis]==RADIUS else -1
                            tangent=4 if axis==0 else 3
                            b[tangent]+=english*.22*normal*(1 if axis==0 else -1)
                            english*=.62
                        if first is not None:
                            after_rail=True
                            if b[2]:rail_objects.add(b[2])
            if b[2]==0 and spin_active:
                # After impact, retained rotation can pull the cue forward or back.
                # Cloth friction progressively dissipates the extra rotation.
                if cue_contact:
                    b[3]+=roll_x*2.1*DT;b[4]+=roll_y*2.1*DT
                roll_x*=math.exp(-DT*(2.8 if cue_contact else .85))
                roll_y*=math.exp(-DT*(2.8 if cue_contact else .85))
                english*=math.exp(-DT*1.15)
            # Rolling resistance plus speed-dependent loss; stop without jitter.
            speed=math.hypot(b[3],b[4]);new=max(0.,speed-(.16+.42*speed)*DT)
            if new<.008 and not (b[2]==0 and spin_active and cue_contact and math.hypot(roll_x,roll_y)*2.1>.16):b[3]=b[4]=0.
            elif speed:b[3]*=new/speed;b[4]*=new/speed
        if step%FRAME_STEPS==0:frames.append(frame())
    final=frame()
    if frames[-1]!=final:frames.append(final)
    if len(frames)==1:frames.append(final)
    return dict(balls=final,frames=frames,first=first,rail=after_rail,rail_objects=rail_objects,potted=potted)
