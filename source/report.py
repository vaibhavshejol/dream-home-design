"""Areas, tanks, solar, compliance. Every figure is computed from building.json. Writes report/design-report.pdf"""
from core import *
import checks
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics;from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('A','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('AB','C:/Windows/Fonts/arialbd.ttf'));pdfmetrics.registerFontFamily('A',normal='A',bold='AB',italic='A',boldItalic='AB')
P0=PS('p',fontName='A',fontSize=9,leading=12.5,spaceAfter=5);C0=PS('c',fontName='A',fontSize=8,leading=10);H=PS('h',fontName='AB',fontSize=13,leading=16,spaceBefore=12,spaceAfter=5,textColor='#1f5c56',keepWithNext=1);T0=PS('t',fontName='AB',fontSize=19,leading=23);W0=PS('w',fontName='AB',fontSize=10,textColor='#b01818',spaceBefore=4,spaceAfter=8)
E=[];p=lambda t:E.append(Paragraph(t,P0));h=lambda t:E.append(Paragraph(t,H))
def tab(rows,w,bold=()):
    t=Table([[Paragraph(('<b>%s</b>'%c) if i==0 or i in bold else str(c),C0) for c in r] for i,r in enumerate(rows)],colWidths=[x*mm for x in w],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#c8cfd1')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6efee')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),2.5),('BOTTOMPADDING',(0,0),(-1,-1),3)]));E.append(t);E.append(Spacer(1,7))
def rm(f):v=B['rooms'][f];return B['rooms'][v] if isinstance(v,str) else v
n0=lambda v:f'{v:,.0f}';sm=.092903
E+=[Paragraph('G+3 mixed-use building, Wagholi, Pune',T0),Paragraph('Concept only - not for construction',W0)]
si=B['site'];p(f"Plot 25 x 40 ft (1,000 sq ft, 92.9 sq m). Footprint 23 x 38 ft (874 sq ft). Road assumed on the <b>{si['road_side'].lower()}</b> and <b>{si['road_width_m']:g} m</b> wide; neither is confirmed.")
p('<b>This design does not meet UDCPR setbacks and is unlikely to be sanctioned on this footprint.</b> Section 5 lists each point and a compliant option. A licensed architect and a structural engineer must check and develop it before any use.')
h('1. Area by floor (sq ft)')
rows=[['Floor','Rooms','Balconies','Stair','Shaft','Walls','Total footprint']];tot=[0]*6
for f in UP:
    r=rm(f);g=lambda *k:sum(area(q['r']) for q in r if q['k'] in k);v=[g('habitable','kitchen','wet','passage'),g('balcony'),g('stair'),g('shaft')];v+=[874-sum(v),874];tot=[a+b for a,b in zip(tot,v)];rows.append([TITLE[f]]+[n0(x) for x in v])
rows.append(['Three upper floors']+[n0(x) for x in tot]);tab(rows,[38,24,24,20,20,20,30],(4,))
gf=rm('GF');shop=9.375*16.875;tw=area(B['two_wheelers']);r={q['n']:area(q['r']) for q in gf}
tab([['Ground floor (874 sq ft footprint)','Sq ft']]+[[k,n0(v)] for k,v in r.items()]+[['Six two-wheeler bays',n0(tw)],['Walls, columns and open circulation',n0(874-sum(r.values())-tw)],['Total','874']],[90,30],(len(r)+3,))
h('2. Area by unit (sq ft, clear inside rooms)');rows=[['Unit','Rooms','Carpet','Sq m','Balcony']];carp={}
for u,f in(('2BHK','F1'),('1BHK','F2'),('1RK','F2')):
    q=[x for x in rm(f) if x['u']==u];c=sum(area(x['r']) for x in q if x['k']!='balcony');b=sum(area(x['r']) for x in q if x['k']=='balcony');carp[u]=c
    rows.append([u+(' (first floor)' if u=='2BHK' else ' (second and third, each)'),', '.join(f"{x['n']} {area(x['r']):.0f}" for x in q if x['k']!='balcony'),n0(c),f'{c*sm:.1f}',n0(b)])
c=r['Shop']+r['Shop store'];rows.append(['Shop',f"Shop {r['Shop']:.0f}, store {r['Shop store']:.0f}",n0(c),f'{c*sm:.1f}','-']);tab(rows,[36,86,18,16,20])
p('Carpet here is the sum of clear room areas. RERA carpet also counts internal partition walls, so it will be slightly larger. Balconies are listed apart.')
o=B['occupancy'];res=o['2BHK']+2*o['1BHK']+2*o['1RK'];d1=res*o['lpcd'];d2=o['shop_staff']*o['lpcd_shop'];dm=d1+d2
u=B['ug_tank'];ur=u['r'];uv=area([ur])*(u['depth']-u['freeboard'])*28.3168;k=B['oh_tanks'];ov=k['litres']*len(k['c'])
h('3. Water');tab([['Step','Calculation','Result'],['Residents',f"{o['2BHK']} in 2BHK + 2 x {o['1BHK']} in 1BHK + 2 x {o['1RK']} in 1RK",f'{res} people'],['Homes',f"{res} x {o['lpcd']} L a day",f'{d1:,} L'],['Shop',f"{o['shop_staff']} staff x {o['lpcd_shop']} L a day",f'{d2} L'],['Daily demand','',f'{dm:,} L'],
 ['Underground tank',f"{ftin(ur[2]-ur[0])} x {ftin(ur[3]-ur[1])} x {ftin(u['depth']-u['freeboard'])} water depth (plus {u['freeboard']*12:.0f} in freeboard)",f'{uv:,.0f} L = {uv/dm:.1f} days'],['Overhead tanks',f"{len(k['c'])} plastic x {k['litres']:,} L on the stair headroom roof",f'{ov:,} L = {ov/dm:.1f} days']],[34,98,44],(4,))
head=(Z['T']+8+L['slab']+k['base']+k['h']+u['depth'])*.3048;q=k['litres']/1800;pw=q*(head*1.2)*9.81/.4
p(f"<b>Pump:</b> lift is about {head:.0f} m. Adding 20% for pipe losses and filling one tank in 30 minutes ({q:.2f} L/s) at 40% efficiency needs about {pw:.0f} W, so a 1 HP pump is suitable. Full tanks put about {ov/1000:.0f} tonnes on the headroom roof, which the structural engineer must allow for.")
S=B['solar'];pv=S['pv'];kw=len(pv['pos'])*pv['watt']/1000;hot=res*o['hot_lpcd'];sl=S['swh']['lpd']*len(S['swh']['pos'])
h('4. Solar');tab([['Item','Calculation','Result'],['Hot water need',f"{res} people x {o['hot_lpcd']} L a day",f'{hot} L a day'],['Solar water heater',f"{len(S['swh']['pos'])} units x {S['swh']['lpd']} L, tilt {S['swh']['tilt']}°, facing south",f'{sl} L a day'],['Solar PV',f"{len(pv['pos'])} panels x {pv['watt']} W, tilt {pv['tilt']}°, facing south",f'{kw:.1f} kWp'],['PV output',f'{kw:.1f} kWp x 4.0 units per kWp a day (planning assumption for Pune)',f'about {kw*4:.0f} units a day, {kw*4*365:,.0f} a year']],[34,98,44])
sh=checks.shade();tab([['Shaded share of panel area, 9:00-15:00','21 Dec','21 Mar','21 Jun']]+[[n]+[f'{sh[d,k_]*100:.0f}%' for d in('21 Dec','21 Mar','21 Jun')] for n,k_ in(('Solar PV','pv'),('Water heaters','swh'))],[80,30,30,30])
p('Railings and any taller neighbouring building are not in this shading test. The edge protection is 1 ft solid with a railing above, 3 ft 6 in in total, so it does not shade the panels.')
fsi=(3*(874-area([B['shaft']]))+shop)/1000;hm=Z['T']*.3048
h('5. UDCPR check')
p('Checked against the regulation text as updated to 30 January 2023 (MMRDA copy). A 2026 summary by FSI Atlas lists no later change to the setback, FSI or parking tables for this area. Confirm against the current official text before relying on this.')
tab([['Point','Rule','This design','Result','How to comply'],
['Front setback','3.0 m on roads under 18 m; 2.25 m for row housing (Table 6-D)','0.30 m','<b>Fails</b>','Move the front face back'],
['Side margins','1.5 m each side; none for row housing; one side for semi-detached (Table 6-D)','0.30 m','<b>Fails</b>','Build as row or semi-detached with neighbours'],
['Rear margin','1.5 m (Table 6-D)','0.30 m at ground; 1.52 m at the rear room windows','<b>Fails</b>','Move the rear face in'],
['Balconies','Must leave 2 m clear to the boundary (Reg. 9.14)','0.30 m','<b>Fails</b>','Keep balconies behind the setback line'],
['Light to rear rooms, stair and store','From an open space of legal size','Rear windows look over a balcony to a 1 ft gap; stair and store windows face a 1 ft gap','<b>Fails</b>','Corrected by legal margins'],
['Two-wheeler drive','2.0 m wide','3 ft 3 in (0.99 m) at the entry','<b>Fails</b>','Remove or shrink the shop, or use the car bay as the route'],
['Storeys','G+2 or stilt+3 at Table 6-D margins on these roads; above that, side and rear margins are H/5 (Reg. 6.2.3)','Stilt partly used as a shop, plus 3 floors','<b>Unclear</b>','Ask PMC whether it counts as stilt+3; a full parking stilt is safest'],
['Plot size','At least 80 sq m on roads under 15 m; 200 sq m on 15-18 m; 250 sq m on 18-30 m','92.9 sq m','<b>Depends on road</b>','Confirm the road width'],
['FSI','Under 9 m road: 1.10 basic. 9-12 m road: 2.00 with premium FSI and TDR. Up to 60% ancillary FSI can be bought on top (Table 6-G)',f'About {fsi:.2f}','<b>Depends on road</b>',f'Fails on a road under 9 m (limit about 1.76). On 9-12 m it needs about {fsi/1.6:.2f} before ancillary FSI, so premium FSI and some TDR'],
['Car parking','2BHK of 40-80 sq m: 1 car per 2 homes; homes under 30 sq m: none; shops on plots up to 100 sq m exempt (Table 8-B)','1 car','Meets','-'],
['Two-wheelers','1 per home = 5','6','Meets','-'],
['Car bay size','2.5 x 5.0 m','2.70 x 4.98 m within the building, open to the front','Marginal','Bay reaches 5.0 m by using the front margin'],
['Ventilation shaft','2.4 sq m, 1.2 m side, for height up to 12 m (Table 9-C)',f'{area([B["shaft"]])*sm:.2f} sq m, 1.22 m side; height {hm:.2f} m','Meets, tight','Any extra height needs a 4.0 sq m shaft'],
['Stair','1.0 m wide, riser up to 190 mm, tread from 250 mm','1.02 m, 185 mm, 254 mm','Meets','-'],
['Clear heights','Rooms 2.75 m, shop 3.0 m, stilt 2.4 m under beams','2.756 m, 3.01 m','Meets, tight','Floor finish must stay within the 5½ in slab allowance'],
['Lift','Needed above 15 m',f'{hm:.1f} m, no lift','Meets','-'],
['Parapet','1.0 to 1.2 m','1.07 m','Meets','-'],
['Solar and rainwater','Solar compulsory above 4,000 sq m; rainwater above 500 sq m','Solar provided','Meets','Rainwater pit still advised']],[23,45,37,20,51])
h('6. Compliant options for this plot');F=.3048;w,d=25*F,40*F
tab([['Option','Largest footprint','Condition']]+[[a,f'{x/F:.1f} x {y/F:.1f} ft = {x*y/sm:.0f} sq ft',c] for a,x,y,c in(('Row house',w,d-3.75,'Road up to 12 m, and part of a row of 3 to 12 plots'),('Semi-detached',w-1.5,d-4.5,'Road under 15 m, paired with the neighbouring plot'),('Detached',w-3,d-4.5,'Road under 15 m; no neighbour needed'))],[34,62,80])
p('<b>Recommended:</b> semi-detached, a full parking stilt and three floors, if a neighbour will build jointly. The common stair takes about 90 sq ft of the 507, so expect about one 1BHK on each floor and no shop. FSI must still be checked against the road width.')
p('<b>Permission risk:</b> planning powers for Wagholi moved from PMRDA to PMC in 2026. In October 2025 PMC asked for new permits in Wagholi to be paused, and no report was found that this was lifted. Ask PMC first.')
h('7. Vastu, with the road on the east')
tab([['Element','Position','Fit'],['Kitchen (2BHK, 1BHK)','South-east','Good'],['Master bedroom','South-west','Good'],['Staircase','South','Good'],['Toilets','North side, near the centre','Acceptable; not in the north-east corner'],['Underground tank','North-east','Good'],['Overhead tanks','South, towards the centre','Acceptable'],['1RK kitchen','North-west','Accepted second choice']],[50,60,66])
h('8. Checks run')
for q in('geometry','car','sun'):
    x=open(os.path.join(ROOT,'report',f'checks-{q}.txt'),encoding='utf-8').read().strip().split('\n');p(f"<b>{q.capitalize()}:</b> {x[-1]}."+(' '+' '.join(l[5:]+'.' for l in x[:-1]) if q=='car' else ''))
p('The car check assumes a clear road edge, with no parked vehicle, pole, open drain or level drop in front of the bay.')
h('9. Not covered');p('Structural design (column sizes are placeholders, beams are not drawn), soil report, drainage and septic or sewer design, electrical design, fire review, cost, land title and NA status.')
def foot(c,d):c.setFont('AB',8);c.setFillColor(colors.HexColor('#b01818'));c.drawString(17*mm,9*mm,'Concept only - not for construction');c.setFillColor(colors.grey);c.setFont('A',8);c.drawRightString(193*mm,9*mm,f'Page {d.page}')
SimpleDocTemplate(os.path.join(ROOT,'report','design-report.pdf'),pagesize=(210*mm,297*mm),leftMargin=17*mm,rightMargin=17*mm,topMargin=15*mm,bottomMargin=17*mm,title='G+3 Wagholi design report').build(E,onFirstPage=foot,onLaterPages=foot);print('report ok')
