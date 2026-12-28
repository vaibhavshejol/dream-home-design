"""Builds the offline 3D page from building.json. 'python build3d.py shots' also saves the PNG views."""
import base64,json,subprocess,sys,re,tempfile,html
from core import *
V=os.path.join(HERE,'vendor');rd=lambda n:open(os.path.join(V,n),encoding='utf-8').read()
uri=lambda s:'data:text/javascript;base64,'+base64.b64encode(s.encode()).decode()
OUT=os.path.join(ROOT,'3d','building-3d.html')
def build():
    lab=[]
    for f in FL:
        rm=B['rooms'][f];rm=B['rooms'][rm] if isinstance(rm,str) else rm
        for q in rm:
            r=q['r'][0]
            if q['k'] in('shaft',) or q['n'] in('Lobby','Rear passage','Dressing'):continue
            x,y=q.get('l') or((r[0]+r[2])/2,(r[1]+r[3])/2);w=q['n'].replace('Attached toilet + bath','Toilet + bath').replace('Stair entry walkway','Stair entry').replace('Dressing / store','Store').replace('Study / utility','Study')
            lab.append(dict(f=f,x=x,y=y,z=Z[f]+(7.5 if f!='GF' else 6),t=w.replace('Common ','Common\n') if len(w)>14 else w))
    lab+= [dict(f='T',x=4,y=20,z=Z['T']+16,t='Water tanks'),dict(f='T',x=11,y=4,z=Z['T']+6.5,t='Solar PV'),dict(f='T',x=11,y=34,z=Z['T']+6.5,t='Solar heaters')]
    d={'East':('East','West','South','North'),'West':('West','East','North','South'),'North':('North','South','East','West'),'South':('South','North','West','East')}[B['site']['road_side']]
    data=dict(solids=solids(),labels=lab,levels=B['levels'],dirs=dict(zip(('front','rear','left','right'),d)))
    t=open(os.path.join(HERE,'view.template.html'),encoding='utf-8').read()
    m=rd('three.module.js');assert './three.core.js' in m;m=m.replace('./three.core.js','three-core')
    for k,v in(('THREE',uri(m)),('CORE',uri(rd('three.core.js'))),('ORBIT',uri(rd('OrbitControls.js'))),('DATA',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))):t=t.replace(f'@@{k}@@',v)
    open(OUT,'w',encoding='utf-8').write(t);print('3D page',round(len(t)/1e6,1),'MB,',len(data['solids']),'solids')
def shots():
    import pathlib
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        p=subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new',f'--user-data-dir={tmp}','--no-first-run','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--virtual-time-budget=5000','--window-size=1600,1200','--dump-dom',pathlib.Path(OUT).as_uri()+'#shots'],capture_output=True,timeout=75,stdin=subprocess.DEVNULL)
    m=re.search(r'<pre id="out">(.*?)</pre>',p.stdout.decode('utf-8','replace'),re.S)
    if not m:sys.exit('no views rendered: '+p.stderr.decode('utf-8','replace')[-800:])
    for n,u in json.loads(html.unescape(m[1])):open(os.path.join(ROOT,'3d','views',n+'.png'),'wb').write(base64.b64decode(u.split(',')[1]))
    print('views saved')
if __name__=='__main__':
    build();'shots' in sys.argv and shots()
