"""Rebuild everything after editing building.json:  python source/build_all.py
Needs Python 3 with: pip install ezdxf reportlab matplotlib   (Chrome is used for the PNG views)"""
import subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__));run=lambda *a:subprocess.Popen([sys.executable,os.path.join(H,a[0]),*a[1:]],env={**os.environ,'PYTHONIOENCODING':'utf-8'},stdin=subprocess.DEVNULL)
a=[run('checks.py',q) for q in('geometry','car','sun')]+[run('draw.py'),run('build3d.py','shots')]
bad=sum(p.wait()!=0 for p in a[:3]);bad+=run('report.py').wait()!=0;bad+=sum(p.wait()!=0 for p in a[3:])
print('ALL OK' if not bad else f'{bad} step(s) failed');sys.exit(bad>0)
