"""Loads building.json and turns it into floors, wall pieces and solids. Every output uses this."""
import json,math,os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
B=json.load(open(os.path.join(HERE,'building.json'),encoding='utf-8'))
L=B['levels']; Z={'GF':L['plinth'],'F1':L['F1'],'F2':L['F2'],'F3':L['F3'],'T':L['T']}
FL=['GF','F1','F2','F3']; UP=['F1','F2','F3']
TITLE={'GF':'Ground floor','F1':'First floor','F2':'Second floor','F3':'Third floor','T':'Terrace'}
NEXT={'GF':'F1','F1':'F2','F2':'F3','F3':'T'}
def get(sec,f):
    d=B[sec]; v=d.get(f,[]); v=d[v] if isinstance(v,str) else v
    return (d.get('upper',[]) if f in UP else [])+v
def area(rs): return sum((c-a)*(d-b) for a,b,c,d in rs)
def hit(a,b,e=1e-6): return min(a[2],b[2])-max(a[0],b[0])>e and min(a[3],b[3])-max(a[1],b[1])>e
def ftin(v,den=2):
    n=round(abs(v)*12*den); f,r=divmod(n,12*den); i,q=divmod(r,den)
    return f"{f}'-{i}"+({0:'',1:'½'}[q] if den==2 else '')+'"'
def pieces(f):
    """walls split at openings -> (solid rects, openings with orientation)"""
    ops=[o for o in get('openings',f)]; out=[]; used=set()
    for w in get('walls',f):
        horiz=(w[2]-w[0])>(w[3]-w[1]); a=0 if horiz else 1
        mine=[(i,o) for i,o in enumerate(ops) if hit(w,o['r'])]; pos=w[a]
        for i,o in sorted(mine,key=lambda t:t[1]['r'][a]):
            used.add(i); o['h']=horiz; r=list(w); r[a]=pos; r[a+2]=o['r'][a]
            if r[a+2]-r[a]>1e-6: out.append(r)
            pos=o['r'][a+2]
        r=list(w); r[a]=pos
        if r[a+2]-r[a]>1e-6: out.append(r)
    assert len(used)==len(ops),(f,[o['r'] for i,o in enumerate(ops) if i not in used])
    return out,ops
def slab_rects(top=False):
    W,D=B['building']['w'],B['building']['d']; s=B['stair']; h=B['shaft']
    return [[0,0,W,s['y0']],[0,s['y1'],W,D],[0,s['y0'],s['x0'],s['y1']],[s['x_land'],s['y0'],h[0],s['y1']],[h[2],s['y0'],W,s['y1']]]
def stairs(f):
    """list of (rect,zbottom,ztop,kind) for the flight pair starting on floor f"""
    s=B['stair']; z0=Z[f]; H=Z[NEXT[f]]-z0; n1,n2=s['gf_risers'] if f=='GF' else s['typ_risers']; r=H/(n1+n2); t=s['tread']; out=[]
    ya,yb=s['y0'],s['y0']+s['flight_w']; yc,yd=s['y1']-s['flight_w'],s['y1']; xm=s['x_mid']
    for i in range(n1-1):
        x2=xm+(n1-1-i)*t; top=z0+(i+1)*r; out.append(([x2-t,ya,x2,yb],max(z0,top-r-.45),top,'step'))
    zm=z0+n1*r; out.append(([s['x0'],ya,xm,yd],zm-.45,zm,'landing'))
    for i in range(n2-1):
        x1=xm+i*t; top=zm+(i+1)*r; out.append(([x1,yc,x1+t,yd],top-r-.45,top,'step'))
    return out,r,zm
def solids():
    S=[]; add=lambda f,r,a,b,m,**k: S.append(dict(f=f,b=[r[0],r[1],a,r[2],r[3],b],m=m,**k))
    si=B['site']; W,D=B['building']['w'],B['building']['d']; o=si['open']; sl=L['slab']
    add('S',[-o,-o,si['plot_w']-o,si['plot_d']-o],-.3,0,'ground'); add('S',[-9,-o-29.53,33,-o],-.35,-.05,'road')
    t=.33; P=[-o,-o,si['plot_w']-o,si['plot_d']-o]
    for r in ([P[0],0,P[0]+t,P[3]],[P[2]-t,0,P[2],P[3]],[P[0]+t,P[3]-t,P[2]-t,P[3]]): add('S',r,0,5,'compound')
    add('GF',[0,0,W,D],0,Z['GF'],'plinth')
    for f in FL+['T']:
        z=Z[f]; ceil=(Z[NEXT[f]]-sl) if f!='T' else z+L['headroom_h']
        if f!='GF':
            for r in slab_rects(): add(f,r,z-sl,z,'slab')
        if f!='T':
            for c in B['columns']: add(f,c,z,ceil,'column')
        ps,ops=pieces(f)
        for r in ps: add(f,r,z,ceil,'wall')
        for q in ops:
            r=q['r']
            if q['sill']>0: add(f,r,z,z+q['sill'],'wall')
            if z+q['head']<ceil: add(f,r,z+q['head'],ceil,'wall')
            m={'window':'glass','door':'door','shutter':'shutter','hatch':'door'}.get(q['type'])
            if m:
                rr=list(r); k=(1 if q['h'] else 0); mid=(r[k]+r[k+2])/2; rr[k],rr[k+2]=mid-.07,mid+.07
                add(f,rr,z+q['sill'],z+q['head'],m)
        for r in get('railings',f): add(f,r,z,z+3.5,'rail')
        if f!='T':
            for r,a,b,k in stairs(f)[0]: add(f,r,a,b,'stair')
        for i in get('items',f): add(f,i['r'],z+i.get('z',0),z+i.get('z',0)+i['h'],i['t'])
    for r in B['two_wheelers']: add('GF',[r[0]+.3,r[1]+.7,r[2]-.3,r[3]-.7],Z['GF'],Z['GF']+3.4,'bike')
    z=Z['T']; p=L['parapet']; t=.375; h=B['shaft']
    for r in ([0,0,W,t],[0,D-t,W,D],[0,t,t,16.5],[0,24.25,t,D-t],[W-t,t,W,D-t],[h[0]-t,h[1]-t,h[2],h[1]],[h[0]-t,h[3],h[2],h[3]+t],[h[0]-t,h[1],h[0],h[3]]):
        add('T',r,z,z+L['parapet_solid'],'parapet'); add('T',r,z+L['parapet_solid'],z+p,'rail')
    add('T',[-.3,16.2,13.675,24.55],z+L['headroom_h'],z+L['headroom_h']+sl,'slab')
    zt=z+L['headroom_h']+sl; k=B['oh_tanks']; R=k['dia']/2
    for x,y in k['c']:
        add('T',[x-R,y-R,x+R,y+R],zt,zt+k['base'],'plinth'); add('T',[x-R,y-R,x+R,y+R],zt+k['base'],zt+k['base']+k['h'],'tank',cyl=1)
    for key,m in (('pv','pv'),('swh','swh')):
        q=B['solar'][key]
        for x,y in q['pos']:
            wd,ln=(q['wid'],q['len']) if key=='pv' else q['size']; c=math.cos(math.radians(q['tilt'])); s=math.sin(math.radians(q['tilt']))
            S.append(dict(f='T',b=[x,y,z+q['base'],x+wd*c,y+ln,z+q['base']+wd*s],m=m,tilt=q['tilt'],wid=wd))
            if key=='swh': add('T',[x+wd*c-.3,y,x+wd*c+1.5,y+ln],z+q['base']+wd*s-.2,z+q['base']+wd*s+1.6,'tank')
    u=B['ug_tank']; S.append(dict(f='GF',b=[u['r'][0],u['r'][1],-u['depth'],u['r'][2],u['r'][3],-.02],m='ugtank'))
    return S
def north():
    """unit vector of north in plan (x right, y up/away from the road)"""
    return {'East':(1,0),'North':(0,-1),'West':(-1,0),'South':(0,1)}[B['site']['road_side']]
