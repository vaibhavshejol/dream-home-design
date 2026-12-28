"""Generates every drawing sheet as SVG, PDF and DXF from building.json. A3 portrait, 1:50."""
import math,sys
from core import *
MM=304.8/50  # mm on paper per foot at 1:50
import checks
LAY={'wall':(7,.35),'door':(3,.18),'window':(5,.18),'furn':(8,.13),'text':(7,.18),'dim':(1,.13),'site':(9,.18),'plumb':(4,.18),'frame':(7,.35),'note':(1,.25),'col':(7,.25)}
class Sheet:
    def __init__(s,name,title,W=297,H=420,scale='1:50'): s.name,s.title,s.W,s.H,s.scale,s.p=name,title,W,H,scale,[]
    def poly(s,pts,l,fill=None,stroke='#222',w=None,dash=0,closed=True): s.p.append(('poly',pts,l,fill,stroke,w or LAY[l][1],dash,closed))
    def rect(s,x1,y1,x2,y2,l,**k): s.poly([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],l,**k)
    def line(s,a,b,l,**k): s.poly([a,b],l,closed=False,**k)
    def circ(s,x,y,r,l,fill=None,stroke='#222',w=None): s.p.append(('circ',x,y,r,l,fill,stroke,w or LAY[l][1]))
    def arc(s,x,y,r,a0,a1,l,stroke='#222'):
        if a1<a0:a0,a1=a1,a0
        n=14;s.poly([(x+r*math.cos(a0+(a1-a0)*i/n),y+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)],l,closed=False,stroke=stroke)
    def text(s,x,y,t,h=2.5,l='text',a='middle',rot=0,bold=False,c='#111'): s.p.append(('text',x,y,t,h,l,a,rot,bold,c))
    def dim(s,p1,p2,off,txt,vert=False,h=2.1): s.p.append(('dim',p1,p2,off,txt,vert,h))
    def dimprims(s,d):
        _,p1,p2,off,t,v,h=d;c='#b02020';o=[]
        if v:a,b=(off,p1[1]),(off,p2[1])
        else:a,b=(p1[0],off),(p2[0],off)
        o.append([a,b])
        for q in(a,b):
            o.append([(q[0]-.8,q[1]-.8),(q[0]+.8,q[1]+.8)]);o.append([(q[0]-1.5,q[1]),(q[0]+1.5,q[1])] if v else [(q[0],q[1]-1.5),(q[0],q[1]+1.5)])
        m=((a[0]+b[0])/2-(.9 if v else 0),(a[1]+b[1])/2+(0 if v else .9))
        return o,('text',m[0],m[1],t,h,'dim','middle',90 if v else 0,False,c)
def svg(s,path):
    from xml.sax.saxutils import escape
    Y=lambda y:s.H-y;o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.W}mm" height="{s.H}mm" viewBox="0 0 {s.W} {s.H}" font-family="Arial, Helvetica, sans-serif"><title>{escape(s.title)}</title><rect width="100%" height="100%" fill="#fff"/>']
    def T(q):
        _,x,y,t,h,l,a,rot,b,c=q
        o.append(f'<text x="{x:.2f}" y="{Y(y):.2f}" font-size="{h*1.39:.2f}" text-anchor="{a}" fill="{c}"'+(' font-weight="bold"' if b else '')+(f' transform="rotate({-rot} {x:.2f} {Y(y):.2f})"' if rot else '')+f'>{escape(t)}</text>')
    def P(pts,f,st,w,d,cl): o.append(f'<path d="M'+'L'.join(f'{x:.2f} {Y(y):.2f}' for x,y in pts)+('Z' if cl else '')+f'" fill="{f or "none"}" stroke="{st}" stroke-width="{w}"'+(f' stroke-dasharray="{d} {d*.6}"' if d else '')+'/>')
    for q in s.p:
        if q[0]=='poly':P(q[1],q[3],q[4],q[5],q[6],q[7])
        elif q[0]=='circ':o.append(f'<circle cx="{q[1]:.2f}" cy="{Y(q[2]):.2f}" r="{q[3]:.2f}" fill="{q[5] or "none"}" stroke="{q[6]}" stroke-width="{q[7]}"/>')
        elif q[0]=='text':T(q)
        else:
            ls,t=s.dimprims(q);[P(l,None,'#b02020',.15,0,False) for l in ls];T(t)
    open(path,'w',encoding='utf-8').write('\n'.join(o)+'</svg>')
def pdf(s,c):
    from reportlab.lib.units import mm
    from reportlab.lib.colors import HexColor
    c.setPageSize((s.W*mm,s.H*mm));hx=lambda v:HexColor('#'+''.join(ch*2 for ch in v[1:]) if len(v)==4 else v)
    def P(pts,f,st,w,d,cl):
        p=c.beginPath();p.moveTo(pts[0][0]*mm,pts[0][1]*mm);[p.lineTo(x*mm,y*mm) for x,y in pts[1:]];cl and p.close()
        c.setLineWidth(w*mm);c.setStrokeColor(hx(st));c.setDash([d*mm,d*.6*mm] if d else []);f and c.setFillColor(hx(f));c.drawPath(p,stroke=1,fill=1 if f else 0)
    def T(q):
        _,x,y,t,h,l,a,rot,b,col=q;c.saveState();c.translate(x*mm,y*mm);c.rotate(rot);c.setFillColor(hx(col));c.setFont('ArialB' if b else 'Arial',h*1.39*mm)
        {'middle':c.drawCentredString,'start':c.drawString,'end':c.drawRightString}[a](0,0,t);c.restoreState()
    for q in s.p:
        if q[0]=='poly':P(q[1],q[3],q[4],q[5],q[6],q[7])
        elif q[0]=='circ':
            c.setDash([]);c.setLineWidth(q[7]*mm);c.setStrokeColor(hx(q[6]));q[5] and c.setFillColor(hx(q[5]));c.circle(q[1]*mm,q[2]*mm,q[3]*mm,1,1 if q[5] else 0)
        elif q[0]=='text':T(q)
        else:
            ls,t=s.dimprims(q);[P(l,None,'#b02020',.15,0,False) for l in ls];T(t)
    c.showPage()
def dxf(s,path):
    import ezdxf
    from ezdxf.enums import TextEntityAlignment as A
    d=ezdxf.new('R2010',setup=True);d.header['$INSUNITS']=1;d.header['$MEASUREMENT']=0;m=d.modelspace()
    k=int(s.scale[2:])/25.4 # paper mm -> real inches
    for n,(c,w) in LAY.items(): d.layers.add(n.upper(),color=c,lineweight=min((13,18,25,35),key=lambda v:abs(v-w*100)))
    d.styles.add('ARIAL',font='arial.ttf')
    ds=d.dimstyles.duplicate_entry('EZDXF','FTIN');ds.dxf.dimtxt=2.1*k;ds.dxf.dimtsz=.8*k;ds.dxf.dimexe=1.5*k;ds.dxf.dimexo=1*k;ds.dxf.dimgap=.6*k;ds.dxf.dimtad=1;ds.dxf.dimse1=1;ds.dxf.dimse2=1;ds.dxf.dimscale=1;ds.dxf.dimtxsty='ARIAL'
    from ezdxf.colors import rgb2int
    tc=lambda v:rgb2int(tuple(int((v[1:] if len(v)==7 else ''.join(ch*2 for ch in v[1:]))[i:i+2],16) for i in(0,2,4)))
    S=lambda p:(p[0]*k,p[1]*k)
    for q in s.p:
        if q[0]=='poly':
            L_=q[2].upper()
            if q[3] and q[3] not in('#fff','#ffffff'):
                h=m.add_hatch(color=LAY[q[2]][0],dxfattribs={'layer':L_,'true_color':tc(q[3])});h.paths.add_polyline_path([S(p) for p in q[1]],is_closed=True)
            m.add_lwpolyline([S(p) for p in q[1]],close=q[7],dxfattribs={'layer':L_,**({'linetype':'DASHED','ltscale':q[6]*k*.5} if q[6] else {})})
        elif q[0]=='circ':m.add_circle(S(q[1:3]),q[3]*k,dxfattribs={'layer':q[4].upper()})
        elif q[0]=='text':
            _,x,y,t,h,l,a,rot,b,c=q;m.add_text(t,height=h*k,rotation=rot,dxfattribs={'layer':l.upper(),'style':'ARIAL','true_color':tc(c)}).set_placement(S((x,y)),align={'middle':A.CENTER,'start':A.LEFT,'end':A.RIGHT}[a])
        else:
            _,p1,p2,off,t,v,h=q;b=(off,p1[1]) if v else (p1[0],off)
            m.add_linear_dim(base=S(b),p1=S((off,p1[1]) if v else (p1[0],off)),p2=S((off,p2[1]) if v else (p2[0],off)),angle=90 if v else 0,text=t,dimstyle='FTIN',dxfattribs={'layer':'DIM'}).render()
    d.saveas(path)
# ---------- common parts
def frame(s,no):
    W,H=s.W,s.H;s.rect(6,6,W-6,H-6,'frame',w=.5);s.line((6,34),(W-6,34),'frame');s.line((W-96,6),(W-96,34),'frame')
    s.text(12,26,B['project']['name'].upper(),4,a='start',bold=True);s.text(12,20,f"{B['project']['place']}  |  Plot 25'-0\" x 40'-0\" (1000 sq ft)",2.6,a='start')
    si=B['site'];s.text(12,15,f"Road side: {si['road_side']} (assumed, not confirmed)  |  Road width assumed {si['road_width_m']:g} m",2.6,a='start')
    s.text(12,9.5,'CONCEPT ONLY - NOT FOR CONSTRUCTION',3.4,'note',a='start',bold=True,c='#c01818')
    s.text(W-92,26,s.title,min(3.4,3.4*26/len(s.title)),a='start',bold=True);s.text(W-92,20,f"Scale {s.scale} at A3  |  Lengths in feet-inches",2.4,a='start');s.text(W-92,14.5,f'Sheet {no}',2.8,a='start');s.text(W-92,9.5,'All sheets come from source/building.json',2.1,a='start',c='#555')
def compass(s,x,y,r=8):
    n=north();a=math.atan2(n[1],n[0]);p=lambda k,b:(x+k*math.cos(a+b),y+k*math.sin(a+b))
    s.circ(x,y,r,'text');s.poly([p(r,0),p(r*.55,2.5),p(r*.2,math.pi),p(r*.55,-2.5)],'text',fill='#222');s.text(p(r+3.5,0)[0],p(r+3.5,0)[1]-1.2,'N',3.6,bold=True)
OX,OY=48,82
X=lambda x:OX+x*MM
Y=lambda y:OY+y*MM
def R(s,r,l,**k): s.rect(X(r[0]),Y(r[1]),X(r[2]),Y(r[3]),l,**k)
def furn(s,i):
    r=i['r'];t=i['t'];c='#777';w=r[2]-r[0];h=r[3]-r[1];k=dict(stroke=c);cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2
    if t=='wc': R(s,[r[2]-.6,r[1],r[2],r[3]],'plumb',**k);s.poly([(X(r[0]+.7+.65*math.cos(a/8*math.pi)),Y(cy+.55*math.sin(a/8*math.pi))) for a in range(16)],'plumb',**k);return
    R(s,r,'plumb' if t in('basin','sink','shower','washer') else 'furn',dash=1 if t=='shower' else 0,**k)
    if t in('basin','sink'):s.circ(X(cx),Y(cy),min(w,h)*.33*MM,'plumb',stroke=c)
    if t=='washer':s.circ(X(cx),Y(cy),.7*MM,'plumb',stroke=c);s.text(X(cx),Y(cy)-.8,'WM',2,c='#555')
    if t=='hob':
        for q in(.28,.72):s.circ(X(cx),Y(r[1]+h*q),.4*MM,'furn',stroke=c)
    if t=='bed':
        for q in(0,1):R(s,[r[2]-1.7,r[1]+.3+q*h/2,r[2]-.4,r[1]+h/2-.3+q*h/2] if r[0]>10 else [r[0]+.4,r[1]+.3+q*h/2,r[0]+1.7,r[1]+h/2-.3+q*h/2],'furn',**k)
    if t=='wardrobe':s.line((X(r[0]),Y(r[1])),(X(r[2]),Y(r[3])),'furn',stroke='#bbb')
    if t=='sofa':R(s,[r[0],r[1],r[0]+.7,r[3]],'furn',**k)
    if t=='car':
        for a,b in((3.2,4.6),(10.2,11.3)):s.poly([(X(r[0]+.5),Y(r[1]+a)),(X(r[2]-.5),Y(r[1]+a)),(X(r[2]-.9),Y(r[1]+b)),(X(r[0]+.9),Y(r[1]+b))],'furn',**k)
def opening(s,o,f):
    r=o['r'];h=o['h'];t=o['type'];q=(lambda u,v:(X(r[0]+u),Y(r[1]+v))) if h else (lambda u,v:(X(r[0]+v),Y(r[1]+u)));n=r[2]-r[0] if h else r[3]-r[1];d=r[3]-r[1] if h else r[2]-r[0]
    if t in('window','hatch'):
        c='#1764a8' if t=='window' else '#8a5a00'
        s.poly([q(0,0),q(n,0),q(n,d),q(0,d)],'window',fill='#fff',stroke=c);s.line(q(0,d/2),q(n,d/2),'window',stroke=c)
    elif t=='shutter':s.poly([q(0,0),q(n,0),q(n,d),q(0,d)],'door',dash=1.5,stroke='#444')
    elif t=='open':[s.line(q(u,0),q(u,d),'door',stroke='#444') for u in(0,n)]
    else:
        u=0 if o['hinge']=='lo' else n;sg=o['swing'];v=d if sg>0 else 0
        s.line(q(u,v),q(u,v+sg*n),'door',w=.3);p=q(u,v);A0=0 if u==0 else math.pi;A1=sg*math.pi/2
        if not h:A0,A1=math.pi/2-A0,math.pi/2-A1
        if abs(A1-A0)>math.pi:A1+=2*math.pi*(1 if A0>A1 else -1)
        s.arc(p[0],p[1],n*MM,A0,A1,'door',stroke='#666')
    if t in('door','window','shutter'):
        off=d/2;p=q(n/2,d/2);dx,dy=(0,0)
        lab=o['id'];sd=(2.6 if r[1]>1 else 2.6)
        if h:s.text(p[0],p[1]+(d/2*MM+.9),lab,1.7,c='#1764a8' if t=='window' else '#7a4a00')
        else:
            sx=1 if r[0]<.1 else (-1 if t=='door' and o['swing']>0 else 1)
            s.text(p[0]+sx*(d/2*MM+2.2),p[1]-.6,lab,1.7,c='#1764a8' if t=='window' else '#7a4a00')
def rooms(f):
    v=B['rooms'][f];return B['rooms'][v] if isinstance(v,str) else v
def dimsize(q):
    if len(q['r'])>1:
        xs=[v for r in q['r'] for v in(r[0],r[2])];ys=[v for r in q['r'] for v in(r[1],r[3])];return f"{ftin(max(xs)-min(xs))} x {ftin(max(ys)-min(ys))} (L)"
    r=q['r'][0];return f"{ftin(r[2]-r[0])} x {ftin(r[3]-r[1])}"
def plot(s,below=False):
    o=B['site']['open'];s.rect(X(-o),Y(-o),X(24),Y(39),'site',dash=3,stroke='#3a7d3a',w=.3)
    s.text(X(11.5),Y(-1)-23.5,f"ROAD  ({B['site']['road_side']} side, assumed)",3.2,bold=True,c='#3a7d3a')
def chain(s,pts,off,vert):
    pts=sorted(set(pts))
    for a,b in zip(pts,pts[1:]):
        if b-a<.2:continue
        t=ftin(b-a);small=(b-a)<1.3;h=1.6 if small or (b-a)<1.6 else 2.0
        if vert:s.dim((0,Y(a)),(0,Y(b)),off,t,True,h) if not small else s.p.append(('poly',[(off-.8,Y(b)-.8),(off+.8,Y(b)+.8)],'dim',None,'#b02020',.15,0,False))
        else:s.dim((X(a),0),(X(b),0),off,t,False,h) if not small else s.p.append(('poly',[(X(b)-.8,off-.8),(X(b)+.8,off+.8)],'dim',None,'#b02020',.15,0,False))
def dims(s,f):
    if f=='GF':bx=[0,.9,8.8,9.375,12.625,13.375,22.25,23];ly=[0,12,16.5,24.25,38];ry=[0,16,17.25,23.5,24.75,33.25,34.5,38]
    elif f=='T':bx=[0,13.375,18.125,23];ly=[0,16.5,24.25,38];ry=[0,16.5,24.25,38]
    else:bx=[0,.5,6.5,6.875,13,13.375,22.5,23];ly=[0,.5,8,8.375,16.5,16.875,23.875,24.25,33.625,34,38];ry=[0,.5,12,12.375,16.5,16.875,23.875,24.25,28.75,29.125,37.5,38]
    b=Y(-1)-5;chain(s,bx,b,False);s.dim((X(0),0),(X(23),0),b-6,ftin(23));s.dim((X(-1),0),(X(24),0),b-12,"PLOT "+ftin(25))
    l=X(-1)-5;chain(s,ly,l,True);s.dim((0,Y(0)),(0,Y(38)),l-7,ftin(38),True);s.dim((0,Y(-1)),(0,Y(39)),l-14,"PLOT "+ftin(40),True)
    r=X(24)+6;chain(s,ry,r,True)
    t=Y(39)+6
    if f in UP:chain(s,[0,.5,16.625,17,22.5,23] if f!='F1' else [0,.5,13,13.375,16.625,17,22.5,23],t,False)
    s.text(X(-.5),Y(39)+1.5,"1'-0\"",1.8,c='#b02020');s.text(X(23.5),Y(39)+1.5,"1'-0\"",1.8,c='#b02020')
def stairplan(s,f):
    st=B['stair'];sv=stairs(f)[0]
    for r,a,b,k in sv:R(s,r,'furn',stroke='#555',w=.15)
    ya=st['y0']+st['flight_w']/2;yb=st['y1']-st['flight_w']/2;x0,xm=9.4,2.2
    s.poly([(X(x0),Y(ya)),(X(xm),Y(ya)),(X(xm),Y(yb)),(X(9.2),Y(yb))],'text',closed=False,w=.2);s.poly([(X(9.2),Y(yb)),(X(8.6),Y(yb)+1),(X(8.6),Y(yb)-1)],'text',fill='#222')
    n=B['stair']['gf_risers' if f=='GF' else 'typ_risers'];s.text(X(7),Y(ya)+1.1,f'UP {sum(n)}R',2)
def cutmarks(s):
    for x,sx in((-1.0,1),(24.0,-1)):
        a,b=X(x),Y(18.5);s.line((a-3*sx,b),(a+2*sx,b),'note',w=.5);s.poly([(a-3*sx-1,b),(a-3*sx+1,b),(a-3*sx,b+2.6)],'note',fill='#222');s.text(a-3*sx,b-3.6,'A',2.8,bold=True)
def schedule(s,f,x=222,y=392):
    s.text(x,y,'ROOM SCHEDULE',3,a='start',bold=True);s.text(289,y,'sq ft',2.2,a='end');y-=5
    for q in rooms(f):
        s.text(x,y,q['n'],2.15,a='start');s.text(x,y-3.1,f"{q['u']}  {dimsize(q)}",1.8,a='start',c='#666');s.text(289,y-1,f"{area(q['r']):.0f}",2.3,a='end');y-=7.4
    if f=='GF':s.text(x,y,'Two-wheelers, 6 bays',2.15,a='start');s.text(x,y-3.1,"3'-3\" x 6'-7\" each",1.8,a='start',c='#666');s.text(289,y-1,f"{area(B['two_wheelers']):.0f}",2.3,a='end');y-=7.4
    return y-3
def plan(f,no):
    s=Sheet(f'{no:02d}-{ {"GF":"ground","F1":"first","F2":"second-third"}[f]}-floor-plan',{'GF':'GROUND FLOOR PLAN','F1':'FIRST FLOOR PLAN (2BHK)','F2':'SECOND / THIRD FLOOR PLAN (1BHK + 1RK)'}[f]);frame(s,no);plot(s)
    for q in rooms(f):
        c={'habitable':'#fdf6e6','kitchen':'#fdeedd','wet':'#e4f1f8','balcony':'#e8f4e4','shaft':'#eceff1','stair':'#f4f1f7','shop':'#fdeedd','store':'#fdf6e6'}.get(q['k'],'#ffffff')
        for r in q['r']:s.rect(X(r[0]),Y(r[1]),X(r[2]),Y(r[3]),'text',fill=c,stroke=c,w=.05)
    stairplan(s,f)
    for i in get('items',f):furn(s,i)
    if f=='GF':
        R(s,rooms('GF')[4]['r'][0],'furn',dash=2,stroke='#555');u=B['ug_tank']['r'];R(s,u,'plumb',dash=1.5,stroke='#1764a8',w=.3);s.text(X(18.5),Y(5.4),'UG tank below',2,c='#1764a8')
        for i,r in enumerate(B['two_wheelers']):R(s,r,'furn',stroke='#555');R(s,[r[0]+.4,r[1]+1.1,r[2]-.4,r[3]-1.1],'furn',stroke='#999');s.text(X((r[0]+r[2])/2),Y((r[1]+r[3])/2)-.9,f'2W-{i+1}',2.2)
        R(s,rooms('GF')[6]['r'][0],'furn',dash=1.5,stroke='#555')
        for a in((11,1),(11,13)):s.poly([(X(a[0]),Y(a[1])),(X(a[0]),Y(a[1]+2)),(X(a[0]-.3),Y(a[1]+1.4)),(X(a[0]),Y(a[1]+2)),(X(a[0]+.3),Y(a[1]+1.4))],'text',closed=False,stroke='#3a7d3a')
    ps,ops=pieces(f)
    for r in ps:R(s,r,'wall',fill='#5b5f63',stroke='#222',w=.12)
    for c in B['columns']:R(s,c,'col',fill='#111',stroke='#111')
    for o in ops:opening(s,o,f)
    for r in get('railings',f):R(s,r,'wall',fill='#fff',stroke='#333')
    sh=B['shaft'];s.line((X(sh[0]),Y(sh[1])),(X(sh[2]),Y(sh[3])),'plumb',stroke='#9ab',dash=1.5);s.line((X(sh[0]),Y(sh[3])),(X(sh[2]),Y(sh[1])),'plumb',stroke='#9ab',dash=1.5)
    for y in(17.4,18,22.8,23.4):s.circ(X(22.1),Y(y),.2*MM,'plumb',fill='#fff',stroke='#1764a8')
    for q in rooms(f):
        r=q['r'][0];cx,cy=q.get('l') or((r[0]+r[2])/2,(r[1]+r[3])/2);w=max(a[2]-a[0] for a in q['r']);h=1.9 if w<6.5 else 2.5
        if q['n']=='Common stair':s.text(X(11.35),Y(20.6),'STAIR',2,bold=True);s.text(X(11.35),Y(20.6)-3,'landing',1.7);continue
        if q['n']=='Kitchen':cx,cy=(cx+.95,cy) if cx<10 else (cx-1,cy)
        if q['n']=='Car bay':cy=9.7
        if q['n'].startswith('Bedroom'):cy=8.9
        if q['n']=='Master bedroom':cx,cy=10.1,29.8
        if q['n']=='1RK room':cx,cy=10.8,28.8
        if q['n']=='Shop':cy=7.4
        if q['k']=='wet':cx,cy=(18.85,cy+(.5 if r[1]<20 else .2))
        if q['n']=='Balcony 1':cx=11.0
        if q['k']=='wet':
            nm={'Common toilet':['COMMON','TOILET'],'Common bathroom':['COMMON','BATH']}.get(q['n'],['TOILET','+ BATH']);y=Y(14.55 if r[1]<20 else 26.95)
            for i,w_ in enumerate(nm):s.text(X(18.3),y-i*2.5,w_,1.7,bold=True)
            s.text(X(18.3),y-5,f"{area(q['r']):.0f} sq ft",1.6,c='#444');continue
        if q['n']=='Study / utility':cx=18.75
        if q['n']=='Dressing / store':cx=16.7
        if q['n']=='Meter + pump':cx=19.3
        if q['n']=='Living':cx,cy=8.6,10.1
        if q['n']=='Stair entry walkway':s.text(X(11.75),Y(7),'STAIR ENTRY (separate from shop)',1.9,rot=90);continue
        words=q['n'].upper();parts=[words]
        if w<6.6 and len(words)>9:
            sp=words.replace(' + ',' +|').replace(' / ',' /|');parts=sp.split('|') if '|' in sp else words.split(' ',1)
        parts=[p for t in parts for p in(t.split(' ',1) if w<4.8 and len(t)>9 and ' ' in t else [t])]
        y=Y(cy)+len(parts)*1.4+.8
        for p in parts:s.text(X(cx),y,p,h,bold=True);y-=h+1.1
        if w>=9:s.text(X(cx),y,dimsize(q),1.9);y-=3
        elif q['k']!='shaft':
            a=dimsize(q).replace(' (L)','');
            for p in((a,) if w>5.4 and q['k']!='wet' and q['n'] not in('Kitchen','Study / utility','Balcony 1') else a.split(' x ')):s.text(X(cx),y,('x ' if p!=a and p!=a.split(' x ')[0] else '')+p,1.65);y-=2.5
        if q['k']!='shaft':s.text(X(cx),y,f"{area(q['r']):.0f} sq ft",1.75,c='#444')
    dims(s,f);cutmarks(s);compass(s,268,60+10)
    y=schedule(s,f)
    N={'GF':['Car bay opens straight to the road.','Shop faces road; stair entry is separate.','UG tank under car bay needs a','vehicle-rated cover, sealed at rim.','Pipes in shaft base reached from parking.','Stilt open on right and rear sides.'],
       'F1':['One flat: front and rear zones join','through the lobby and passage.','Common toilet and common bathroom are','separate rooms, both off the shaft.','Bathroom has washing machine water + drain.'],
       'F2':['Third floor is identical.','1BHK and 1RK doors open off one landing.','Both toilets stack over the first-floor','toilet and bathroom, beside the shaft.','WM = washing point with water + drain.']}[f]
    s.text(222,y,'NOTES',2.8,a='start',bold=True);y-=4.5
    for t in N+['','D1 3\'-0" entry  D2 2\'-9" / 2\'-6"','D3 2\'-6" balcony  D4 2\'-6" toilet','W window  V ventilator to shaft','SH shaft access hatch  RS shutter']:s.text(222,y,t,1.9,a='start');y-=3.5
    return s
def terrace(no):
    s=Sheet(f'{no:02d}-terrace-plan','TERRACE PLAN');frame(s,no);plot(s);p=.375
    R(s,[0,0,23,38],'wall',fill='#5b5f63');R(s,[p,p,23-p,38-p],'wall',fill='#fbfaf6')
    ps,ops=pieces('T');h=B['shaft'];R(s,[h[0]-p,h[1]-p,23,h[3]+p],'wall',fill='#5b5f63');R(s,h,'plumb',fill='#eceff1');s.line((X(h[0]),Y(h[1])),(X(h[2]),Y(h[3])),'plumb',dash=1.5);s.line((X(h[0]),Y(h[3])),(X(h[2]),Y(h[1])),'plumb',dash=1.5)
    R(s,[.5,16.875,13,23.875],'text',fill='#f4f1f7',stroke='#f4f1f7');st=B['stair']
    for r,a,b,k in stairs('F3')[0]:R(s,r,'furn',stroke='#888',w=.15)
    for r in ps:R(s,r,'wall',fill='#5b5f63',w=.12)
    for o in ops:opening(s,o,'T')
    k=B['oh_tanks']
    for x,y in k['c']:s.circ(X(x),Y(y),k['dia']/2*MM,'plumb',fill='#dbeaf5',stroke='#1764a8');s.text(X(x),Y(y)+.4,f"{k['litres']} L",2.3,bold=True);s.text(X(x),Y(y)-3,'tank over',1.8)
    s.text(X(11.35),Y(17.6),'DN',2.2)
    for key,c,t in(('pv','#2b4a78','PV'),('swh','#7a4a20','SOLAR HEATER')):
        q=B['solar'][key]
        for i,b in enumerate([z['b'] for z in solids() if z['m']==key]):
            R(s,[b[0],b[1],b[3],b[4]],'furn',fill='#dde6f3' if key=='pv' else '#f5e4d3',stroke=c,w=.25);cx,cy=X((b[0]+b[3])/2),Y((b[1]+b[4])/2)
            if key=='pv':s.text(cx,cy+1,f'PV-{i+1}',2.3,bold=True);s.text(cx,cy-3,f"{q['watt']} W",2)
            else:
                R(s,[b[3]-.3,b[1],b[3]+1.5,b[4]],'plumb',fill='#fff',stroke=c);s.text(cx,cy+1.5,'SOLAR',2.1,bold=True);s.text(cx,cy-1.5,'HEATER',2.1,bold=True);s.text(cx,cy-4.8,f"{q['lpd']} L/day",2)
    s.text(X(15.7),Y(23)-1,'STAIR',1.9,bold=True);s.text(X(15.7),Y(23)-3.8,'ACCESS',1.9,bold=True)
    s.text(X(14.5),Y(12.4),'OPEN TERRACE',2.6,bold=True);s.text(X(14.5),Y(12.4)-4,'rain outlets to harvesting',2);s.text(X(11.5),Y(27.6),'OPEN TERRACE',2.6,bold=True)
    dims(s,'T');cutmarks(s);compass(s,268,70);y=388
    q=B['solar'];s.text(222,y,'TERRACE NOTES',3,a='start',bold=True);y-=6
    for t in[f"Terrace level +{ftin(L['T'])}",f"PV: {len(q['pv']['pos'])} x {q['pv']['watt']} W = {len(q['pv']['pos'])*q['pv']['watt']/1000:.1f} kWp",f"tilt {q['pv']['tilt']} deg, facing south",f"on frames {ftin(q['pv']['base'])} above terrace",'',f"Solar heater: 2 x {q['swh']['lpd']} L/day","tilt 25 deg, facing south",'',f"Overhead tanks: 2 x {k['litres']} L plastic",'on the stair headroom roof','',"Edge protection 3'-6\" high:","1'-0\" solid + 2'-6\" railing,",'so it does not shade the panels.','','Panel positions assume the road is on','the east. If that changes, the panels','must be turned to face south again.','','Shading tested 9:00-15:00 on 21 Dec,','21 Mar and 21 Jun (see report).']:s.text(222,y,t,2,a='start');y-=3.9
    return s
COL=dict(wall='#efe3cf',column='#d9c9ae',slab='#c9b79c',glass='#a9cfe4',door='#8a5a33',shutter='#a4a9ad',rail='#5f6b73',parapet='#d8c7aa',plinth='#b9b2a6',stair='#cfc6b6',tank='#3a3f45',pv='#27466f',swh='#4a5560',compound='#cfcac0',car='#c0443a',bike='#4a5a6a',ugtank='#9cc7e0')
def zmarks(s,ox,oy,x):
    lv=[('Ground 0\'-0"',0),('GF',Z['GF']),('First',Z['F1']),('Second',Z['F2']),('Third',Z['F3']),('Terrace',Z['T']),('Headroom roof',Z['T']+8+L['slab'])]
    for n,z in lv:
        if n=='GF':continue
        y=oy+z*MM;s.line((x-3,y),(x+4,y),'dim',stroke='#b02020');s.text(x+5,y-.8 if z else y+1,n if z==0 else f'{n} +{ftin(z)}',2.2,a='start',c='#b02020')
    for (a,b) in[(0,Z['F1']),(Z['F1'],Z['F2']),(Z['F2'],Z['F3']),(Z['F3'],Z['T'])]:s.dim((0,oy+a*MM),(0,oy+b*MM),x-6,ftin(b-a),True)
    s.dim((0,oy),(0,oy+Z['T']*MM),x-13,ftin(Z['T']),True)
def elevation(no):
    s=Sheet(f'{no:02d}-road-side-elevation','ROAD-SIDE ELEVATION');frame(s,no);ox,oy=82,66;U=lambda x,z:(ox+x*MM,oy+z*MM)
    s.line(U(-12,0),U(33,0),'wall',w=.6)
    S=[q for q in solids() if q['f']!='S' and q['m']!='ugtank' or q['m']=='compound']
    for q in sorted(S,key=lambda q:-q['b'][1]):
        b=q['b'];c=COL.get(q['m'],'#d5d0c8')
        if q['f'] in FL and q['b'][1]>16.4 and q['m'] not in('column','wall'):continue
        c0=c
        if q['b'][1]>.6 and q['m'] in('wall','column','slab'):c={'wall':'#ddd0ba','column':'#c6b699','slab':'#b8a88e'}[q['m']]
        p=[U(b[0],b[2]),U(b[3],b[2]),U(b[3],b[5]),U(b[0],b[5])]
        if q['m']=='car':
            w=b[3]-b[0];g=lambda u,v:U(b[0]+u*w,b[2]+v*(b[5]-b[2]))
            for u in(.06,.76):s.poly([g(u,0),g(u+.18,0),g(u+.18,.25),g(u,.25)],'furn',fill='#222222')
            s.poly([g(0,.15),g(1,.15),g(1,.55),g(.96,.6),g(.84,1),g(.16,1),g(.04,.6),g(0,.55)],'furn',fill=c,stroke='#5a1f1a');s.poly([g(.12,.62),g(.88,.62),g(.79,.93),g(.21,.93)],'furn',fill='#cfe3ee',stroke='#5a1f1a')
            for u in(.05,.79):s.poly([g(u,.38),g(u+.16,.38),g(u+.16,.5),g(u,.5)],'furn',fill='#fff6cf',stroke='#5a1f1a')
            continue
        if q['m']=='rail':
            s.poly(p,'furn',stroke='#444')
            n=int((b[3]-b[0])/.42)
            for i in range(1,n):x=b[0]+(b[3]-b[0])*i/n;s.line(U(x,b[2]),U(x,b[5]),'furn',stroke='#555')
            continue
        s.poly(p,'window' if q['m']=='glass' else 'wall',fill=c,stroke=c if q['m'] in('wall','column') else '#444',w=.12)
        if q['m']=='shutter':
            z=b[2]+.4
            while z<b[5]:s.line(U(b[0],z),U(b[3],z),'furn',stroke='#7d8286');z+=.4
        if q['m']=='glass':s.line(U((b[0]+b[3])/2,b[2]),U((b[0]+b[3])/2,b[5]),'window',stroke='#fff',w=.3)
    s.rect(*U(0,0),*U(23,Z['T']),'wall',w=.35);s.rect(*U(1.2,Z['GF']+8.4),*U(8.6,Z['GF']+9.7),'text',fill='#2f5d50');s.text(*U(4.9,Z['GF']+8.75),'GROCERY SHOP',2.8,bold=True,c='#ffffff')
    zmarks(s,ox,oy,ox+24*MM+16)
    s.dim((U(0,0)[0],0),(U(23,0)[0],0),oy-11,ftin(23));s.dim((U(-1,0)[0],0),(U(24,0)[0],0),oy-18,'PLOT '+ftin(25))
    for x,t in((4.9,'Shop'),(11,'Stair entry'),(18,'Car bay')):s.text(U(x,0)[0],oy-3.8,t,2.3)
    n={'East':('South','North'),'West':('North','South'),'North':('East','West'),'South':('West','East')}[B['site']['road_side']];s.text(ox-6*MM,oy-12,n[0],3,bold=True,c='#555');s.text(ox+30*MM,oy-12,n[1],3,bold=True,c='#555')
    s.text(14,404,'Seen from the road. Colours are for reading the drawing only.',2.3,a='start');return s
def section(no):
    s=Sheet(f'{no:02d}-section-through-staircase','SECTION A-A THROUGH STAIRCASE');frame(s,no);ox,oy=82,82;U=lambda x,z:(ox+x*MM,oy+z*MM);cut=18.5
    s.line(U(-12,0),U(33,0),'wall',w=.6)
    for q in sorted(solids(),key=lambda q:-q['b'][1]):
        b=q['b'];m=q['m']
        if q['f']=='S' and m!='compound' or m in('ugtank','car'):continue
        p=[U(b[0],b[2]),U(b[3],b[2]),U(b[3],b[5]),U(b[0],b[5])];on=b[1]<cut<b[4]
        if b[4]<=cut:continue
        if on:
            if m in('glass',):s.poly(p,'window',fill='#a9cfe4',stroke='#1764a8')
            elif m in('door',):s.poly(p,'door',fill='#8a5a33')
            elif m=='rail':s.poly(p,'furn',stroke='#555')
            elif m=='tank':s.poly(p,'plumb',fill='#dbeaf5',stroke='#1764a8')
            elif m=='wardrobe':continue
            else:s.poly(p,'wall',fill='#5b5f63' if m in('wall','compound','parapet') else '#3f4347',stroke='#222',w=.12)
        elif b[1]<=24.3:
            if m=='wall':s.poly(p,'furn',fill='#f3efe8',stroke='#f3efe8',w=.05)
            elif m=='stair':s.poly(p,'furn',fill='#ddd8ce',stroke='#888')
            elif m=='column':s.poly(p,'furn',fill='#e3ddd2',stroke='#aaa')
            elif m in('door','glass'):s.poly(p,'furn',fill='#e9ddcf' if m=='door' else '#dcecf5',stroke='#999')
            elif m=='rail':s.poly(p,'furn',stroke='#aaa')
        elif q['f']=='T' and m in('swh','pv','tank'):s.poly(p,'furn',fill='#eef1f4',stroke='#aaa')
    u=B['ug_tank'];s.rect(*U(u['r'][0],-u['depth']),*U(u['r'][2],-.02),'plumb',dash=1.5,stroke='#1764a8',w=.3);s.text(*U(18.5,-2.3),'UG tank, 5,000 L',2.3,c='#1764a8');s.text(*U(18.5,-3.1),'(in front of the section)',1.9,c='#1764a8')
    for f in UP:s.text(*U(20.5,Z[f]+4.6),'SHAFT',2.3,rot=90,c='#456');s.text(*U(15.75,Z[f]+4.4),'Passage' if f=='F1' else '1RK store',2.2);s.text(*U(11.4,Z[f]+.45),'Landing',1.8)
    s.text(*U(11.4,Z['GF']+.45),'Lobby',1.8);s.text(*U(16.5,Z['GF']+5),'Parking',2.4)
    lh=(Z['F2']-L['slab']-Z['F1']);s.dim((0,U(0,Z['F2'])[1]),(0,U(0,Z['F3']-L['slab'])[1]),U(17.6,0)[0],ftin(lh)+' clear',True,1.9)
    zmarks(s,ox,oy,ox+24*MM+16);s.dim((U(0,0)[0],0),(U(23,0)[0],0),oy-42,ftin(23))
    r0,r1=stairs('GF')[1],stairs('F1')[1]
    for i,u in enumerate([f"Cut {ftin(cut)} from the front face,",'looking to the rear.',f"Ground flight: 17 risers of {r0*304.8:.0f} mm.",f"Upper flights: 16 risers of {r1*304.8:.0f} mm.","Treads 10 in, flights 3'-4\" wide.",'Beams are not shown.']):s.text(212,404-i*4,u,2.3,a='start')
    return s
def carsheet(no):
    s=Sheet(f'{no:02d}-car-entry-check','CAR ENTRY CHECK',scale='1:100');frame(s,no);k=304.8/100;ox,oy=112,190;U=lambda x,y:(ox+x*k,oy+y*k);rw=B['site']['road_width_m']/.3048
    s.rect(*U(-28,-1-rw),*U(56,-1),'site',fill='#eeeeee',stroke='#999');s.text(*U(42,-1-rw/2-8),f"Road {B['site']['road_width_m']:g} m (assumed)",3);s.rect(*U(-1,-1),*U(24,39),'site',dash=3,stroke='#3a7d3a')
    for r in pieces('GF')[0]:s.rect(*U(r[0],r[1]),*U(r[2],r[3]),'wall',fill='#5b5f63')
    for r in B['columns']:s.rect(*U(r[0],r[1]),*U(r[2],r[3]),'col',fill='#111')
    n,c=list(checks.CARS.items())[1];b=checks.car_sim(*c,B['site']['road_width_m']);Lc,Wc,wb,ro,_=c;f=1/.3048
    path=b[5]
    for i,(x,y,t) in enumerate(path):
        if i%3 and i!=len(path)-1:continue
        P=[U((x+a*math.cos(t)-d*math.sin(t))*f,(y+a*math.sin(t)+d*math.cos(t))*f) for a,d in((-ro,-Wc/2),(Lc-ro,-Wc/2),(Lc-ro,Wc/2),(-ro,Wc/2))]
        e=i in(0,len(path)-1);s.poly(P,'furn',stroke='#b03028' if e else '#d89a94',w=.35 if e else .15)
    s.text(14,404,f"{n}: {b[1]}, in one movement.",3,a='start',bold=True);s.text(14,398,f"Smallest gap to any column, wall, neighbour or far road edge: {b[0]*1000:.0f} mm.",2.6,a='start')
    s.text(14,392.5,f"Rear-axle turning radius {c[4]:g} m. Assumes a clear road edge: no parked cars, pole, drain or level drop in front.",2.4,a='start');compass(s,268,60);return s
def main():
    import os
    from concurrent.futures import ThreadPoolExecutor
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics;from reportlab.pdfbase.ttfonts import TTFont
    pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialB','C:/Windows/Fonts/arialbd.ttf'))
    D=os.path.join(ROOT,'drawings');sh=[plan('GF',1),plan('F1',2),plan('F2',3),terrace(4),elevation(5),section(6),carsheet(7)]
    allc=canvas.Canvas(os.path.join(D,'00-all-sheets.pdf'))
    for s in sh:
        p=os.path.join(D,s.name);svg(s,p+'.svg');c=canvas.Canvas(p+'.pdf');pdf(s,c);c.setTitle(s.title);c.save();pdf(s,allc);dxf(s,p+'.dxf')
    allc.setTitle('G+3 Wagholi - concept drawings');allc.save();print(len(sh),'sheets')
if __name__=='__main__':main()
