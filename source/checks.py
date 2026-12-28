"""Geometry, light, parking and shading checks. Exits non-zero on failure."""
import math,sys
from core import *
bad=[];rep=[]
def ck(ok,t): rep.append(('PASS ' if ok else 'FAIL ')+t); ok or bad.append(t)
W,D=B['building']['w'],B['building']['d']
def union(rs):
    xs=sorted({v for r in rs for v in(r[0],r[2])});ys=sorted({v for r in rs for v in(r[1],r[3])});t=0
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            m=((a+b)/2,(c+d)/2)
            if any(r[0]<m[0]<r[2] and r[1]<m[1]<r[3] for r in rs):t+=(b-a)*(d-c)
    return t
def geometry():
    s=B['site'];ck(abs(s['plot_w']-2*s['open']-W)<1e-9 and abs(s['plot_d']-2*s['open']-D)<1e-9 and W*D==874,'plot minus open space = 23 x 38 = 874 sq ft')
    for f in FL:
        rm=B['rooms'][f];rm=B['rooms'][rm] if isinstance(rm,str) else rm
        rs=[(q['n'],r) for q in rm for r in q['r']]; ws=get('walls',f)
        if f=='GF': rs+=[(f'bike{i}',r) for i,r in enumerate(B['two_wheelers'])]
        o=[(a,b) for i,(a,p) in enumerate(rs) for b,q in rs[i+1:] if hit(p,q)]; ck(not o,f'{f}: rooms do not overlap {o or ""}')
        o=[a for a,p in rs for w in ws if hit(p,w)]; ck(not o,f'{f}: rooms do not overlap walls {o or ""}')
        ck(all(r[0]>=0 and r[1]>=0 and r[2]<=W and r[3]<=D for _,r in rs),f'{f}: everything incl. balconies inside footprint, so inside plot')
        if f!='GF':
            t=area([r for _,r in rs])+union(ws); ck(abs(t-874)<1e-6,f'{f}: rooms + walls + shaft + stair = {t:.2f} sq ft')
        ci=[(n,round(min(min(c[2],r[2])-max(c[0],r[0]),min(c[3],r[3])-max(c[1],r[1])),2)) for n,r in rs for c in B['columns'] if hit(c,r)]
        ci=[(n,v) for n,v in ci if v>(.76 if 'Balcony' in n else .25 if 'bay' in n or 'bike' in n else .38 if 'stair' in n else .76)]
        ck(not ci,f'{f}: columns stay at walls and corners, clear of car bay and two-wheelers {ci or ""}')
        for q in rm:
            if q['k'] in('habitable','kitchen','wet'):
                g=0
                for p in get('openings',f):
                    if p['type']!='window':continue
                    e=[p['r'][0]-.1,p['r'][1]-.1,p['r'][2]+.1,p['r'][3]+.1]
                    if any(hit(e,r) for r in q['r']): g+=max(p['r'][2]-p['r'][0],p['r'][3]-p['r'][1])*(p['head']-p['sill'])
                need={'habitable':area(q['r'])/10,'kitchen':max(10.76,area(q['r'])/10),'wet':3.23}[q['k']]
                ck(g>=need,f"{f} {q['u']} {q['n']}: window {g:.1f} >= {need:.1f} sq ft")
        items=[(i['t'],i['r']) for i in get('items',f)]
        o=[a for a,p in items for w in ws if hit(p,w)]; ck(not o,f'{f}: furniture clear of walls {o or ""}')
        # doorway clear zones 2 ft each side
        o=[]
        for p in get('openings',f):
            if p['type'] in('door','open'):
                r=p['r'];h=(r[2]-r[0])>(r[3]-r[1]);e=[r[0],r[1]-1.8,r[2],r[3]+1.8] if h else [r[0]-1.8,r[1],r[2]+1.8,r[3]]
                o+=[(p['id'],a) for a,q in items if a not in('shower',) and hit(e,q,.05)]
                o+=[(p['id'],'column') for c in B['columns'] if hit(r,c,.02)]
        ck(not o,f'{f}: doorways clear {o or ""}')
    h=B['shaft'];hm=L['T']*.3048;ck(hm<=12 and area([h])*.092903>=2.4 and min(h[2]-h[0],h[3]-h[1])*.3048>=1.2,f'shaft {area([h])*.092903:.2f} sq m >= 2.4, side >= 1.2 m, height {hm:.2f} m <= 12')
    for f in FL:
        st,r,zm=stairs(f);ck(r*.3048<=.19 and B['stair']['tread']*.3048>=.25,f'{f} stair: riser {r*304.8:.0f} mm, tread {B["stair"]["tread"]*304.8:.0f} mm')
        lh=(Z[NEXT[f]]-L['slab']-Z[f])*.3048;ck(lh>=(3.0 if f=='GF' else 2.75),f'{f} clear height {lh:.3f} m')
        ck(all(max(x[0][0] for x in st if x[3]=='step')<=B['stair']['x1'] for _ in[0]),f'{f} flight fits')
# car: bicycle-model swept path, candidates evaluated with numpy
def car_sim(Lc,Wc,wb,ro,R,road):
    """Lc length, Wc width, wb wheelbase, ro rear overhang, R rear-axle turning radius, metres. Best path = largest minimum gap."""
    import numpy as np
    F=.3048;o=B['site']['open']*F;pl=-o;pw=B['site']['plot_w']*F
    obs=[[v*F for v in c] for c in B['columns']+B['walls']['GF']]
    obs+=[[-20,pl,-o,5],[pw-o,pl,30,5],[-o,0,(-1+.33)*F,12],[pw-o-.33*F,0,pw-o,12]]  # neighbours at the road line, compound walls
    body=np.array([(a,b) for a in np.linspace(-ro,Lc-ro,17) for b in(-Wc/2,Wc/2)]+[(a,b) for a in(-ro,Lc-ro) for b in np.linspace(-Wc/2,Wc/2,7)])
    ob=np.array(obs);best=None
    for mode,f,t0 in(('reverse in',1,-np.pi/2),('forward in',-1,np.pi/2)):
        # path is traced leaving the bay, i.e. parking in reverse time; f=+1 leaves nose first
        yend=16.2*F-ro if f==1 else 16.2*F-(Lc-ro)
        for side in(1,-1):
            th=t0+side*np.linspace(0,np.pi/2,31)
            ax=f*side*R*(np.sin(th)-np.sin(t0));ay=-f*side*R*(np.cos(th)-np.cos(t0))
            for cx in np.linspace(13.375*F+Wc/2+.1,22.25*F-Wc/2-.1,9):
                for ys in np.arange(yend,-6,-.2):
                    X=np.r_[np.full(8,cx),cx+ax];Y=np.r_[np.linspace(yend,ys,8),ys+ay];T=np.r_[np.full(8,t0),th]
                    px=X[:,None]+body[:,0]*np.cos(T)[:,None]-body[:,1]*np.sin(T)[:,None]
                    py=Y[:,None]+body[:,0]*np.sin(T)[:,None]+body[:,1]*np.cos(T)[:,None]
                    g=(py-(pl-road)).min()
                    if best and g<=best[0]:continue
                    dx=np.maximum(np.maximum(ob[:,0]-px[...,None],px[...,None]-ob[:,2]),0);dy=np.maximum(np.maximum(ob[:,1]-py[...,None],py[...,None]-ob[:,3]),0)
                    g=min(g,np.hypot(dx,dy).min())
                    if best is None or g>best[0]:best=(float(g),mode,side,float(cx),float(ys),[(float(p),float(q),float(r)) for p,q,r in zip(X,Y,T)])
    return best
def shade():
    """fraction of PV/heater area shaded, 9:00-15:00 solar time"""
    lat=math.radians(18.58);n=north();e=(n[1],-n[0]);out={}
    ob=[q['b'] for q in solids() if q['f']=='T' and q['m'] in('parapet','wall','slab','tank','plinth') and q['b'][5]>L['T']+.1]
    ob+=[q['b'] for q in solids() if q['m'] in('pv','swh')]
    for lab,dec in(('21 Dec',-23.44),('21 Mar',0),('21 Jun',23.44)):
        d=math.radians(dec)
        for key in('pv','swh'):
            tot=sh=0
            for hr in(9,10,11,12,13,14,15):
                H=math.radians(15*(hr-12));al=math.asin(math.sin(lat)*math.sin(d)+math.cos(lat)*math.cos(d)*math.cos(H))
                E=-math.cos(d)*math.sin(H);N=math.cos(lat)*math.sin(d)-math.sin(lat)*math.cos(d)*math.cos(H)
                v=(E*e[0]+N*n[0],E*e[1]+N*n[1],math.sin(al))
                for q in solids():
                    if q['m']!=key:continue
                    b=q['b']
                    for i in range(6):
                        for j in range(6):
                            u=(i+.5)/6;p=(b[0]+u*(b[3]-b[0]),b[1]+(j+.5)/6*(b[4]-b[1]),b[2]+u*(b[5]-b[2])+.03);tot+=1
                            for o in ob:
                                if o==b:continue
                                lo,hi=1e-3,1e9
                                for k in range(3):
                                    if abs(v[k])<1e-9:
                                        if not o[k]<=p[k]<=o[k+3]:hi=-1
                                    else:
                                        t1,t2=sorted(((o[k]-p[k])/v[k],(o[k+3]-p[k])/v[k]));lo=max(lo,t1);hi=min(hi,t2)
                                if hi>lo:sh+=1;break
            out[lab,key]=sh/tot
    return out
CARS={'Hatchback 3.85 x 1.74 m':(3.85,1.74,2.45,.65,3.7),'Compact SUV 4.00 x 1.79 m':(4.0,1.79,2.5,.68,3.9)}
def car():
    for n,c in CARS.items():
        b=car_sim(*c,B['site']['road_width_m']);ck(b[0]>=.15,f'{n}: {b[1]}, tightest gap {b[0]*1000:.0f} mm on a {B["site"]["road_width_m"]:g} m road')
def sun():
    for k,v in shade().items(): ck(v<=(.08 if k[1]=='pv' else .10),f'{k[1]} shaded {v*100:.1f}% on {k[0]}, 9:00-15:00')
if __name__=='__main__':   # python checks.py geometry|car|sun  (independent, can run in parallel)
    part=sys.argv[1];{'geometry':geometry,'car':car,'sun':sun}[part]()
    out='\n'.join(rep)+f'\n{len(rep)-len(bad)} of {len(rep)} passed\n';print(out)
    open(os.path.join(ROOT,'report',f'checks-{part}.txt'),'w',encoding='utf-8').write(out);sys.exit(bool(bad))
