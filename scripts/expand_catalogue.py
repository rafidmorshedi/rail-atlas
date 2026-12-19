"""One-time v0.2 data migration. Run only against the original v0.1 catalogue."""
import json, pathlib
P=pathlib.Path(__file__).resolve().parents[1]/'data'/'profiles.json'
ps=json.loads(P.read_text()); by={p['id']:p for p in ps}
assert len(ps)==48, 'Migration already applied or incompatible data'
AM='https://rails.arcelormittal.com'
PDF=AM+'/ckeditor_assets/attachments/1154/general_rail_catalog_-_catalogo_general_carril_-arcelormittal.pdf'
G=AM+'/profiles/tram-rails/tram-grooved-rails/'
X=AM+'/profiles/rails-for-turnouts-crossovers/'
LIGHT=AM+'/profiles/light-rails/'
CRANE=AM+'/profiles/crane-rails/'
BLOCK=AM+'/profiles/tram-rails/block-rails/'
CONSTR=AM+'/profiles/tram-rails/316-construction-rail/'
COND=AM+'/profiles/transport-rails/conductor-rails/'
ARTC='https://extranet.artc.com.au/docs/eng/track-civil/procedures/rail/ETS-01-00.pdf#page=5'
FIN='https://aineistot.vayla.fi/api/file/ava/Julkaisut/Vaylavirasto/ohje_2021_ts_54e1_60e1_web.pdf#page=10'
FIN2='https://aineistot.vayla.fi/api/file/ava/Julkaisut/RHK/livi_54e1_60e1_techspec.pdf#page=2'
YARRA='https://yarratrams.com.au/media/2519/infrastructure-tram-track-design-220419.pdf#page=22'
BELL='https://hawthorntramdepot.org.au/downloads/bellcord/bc-039.pdf#page=4'
MOD='https://assets.publishing.service.gov.uk/media/5a74dc3e40f0b65f61322d18/MOD_UK_Railway_Permanent_Way_Design_and_Maintenance_-_issue_4.pdf#page=10'
NR='https://www.networkrail.co.uk/wp-content/uploads/2016/11/annual-return-2014.pdf#page=63'
DRAFT='https://www.ariso.org.au/secure-download.php?filename=2019%2F03%2FAS-1085.1-Steel-Rails-PC-Draft.pdf'
ED='https://edconsteel.com.au/wp-content/uploads/2020/10/edcon-steel-hotrolled.pdf#page=26'
IR='https://rdso.indianrailways.gov.in/works/uploads/File/p%29%20irpwm-2004.pdf#page=125'
IR2='https://ecr.indianrailways.gov.in/uploads/files/1357582155524-compendium%20copy.pdf#page=50'
def src(title,url,locator,roles=('Dimensions','Dimensioned drawing'),kind='Manufacturer'):
 return dict(title=title,url=url,locator=locator,type=kind,roles=list(roles),rights='External link only; original publication retains its rights.')
def cat(page):return src('ArcelorMittal · General rail catalogue (2013)',PDF+'#page='+str(page),'Page '+str(page),('Dimensions','Section properties','Dimensioned drawing'))
def prop(m,a=None,ix=None,iy=None,zh=None,zb=None,zl=None,zr=None,zy=None):
 return {k:v for k,v in zip(('mass','area','ixx','iyy','zhead','zbase','zleft','zright','zy'),(m,a,ix,iy,zh,zb,zl,zr,zy)) if v is not None}
def add(id,name,aliases,region,std,family,dims,props,sources,notes='',geom=None,model=None,hist=False,extra=None):
 p=dict(id=id,name=name,aliases=aliases,region=region,standard=std,family=family,height=dims[0],foot=dims[1],head=dims[2],web=dims[3],properties=props,model=model,sources=sources,usage=[],notes=notes,geometry_status='Approximate reconstruction' if geom or model else 'Drawing only',geometry_method='Dimension-constrained polygon, schematic inferred transitions; not an exact or validated rail outline.' if geom or model else 'Original source drawing or dimensional data linked; no verified coordinates extracted.',geometry_points=geom,history_status='Historical / legacy' if hist else 'Catalogue / standard',extra_dimensions=extra or {})
 ps.append(p);by[id]=p;return p
def use(id,railway,country,context,url,evidence='Documented specification',date=None,axle=None):
 p=by[id];u=dict(railway=railway,country=country,context=context,source_url=url,evidence=evidence,axle_type=axle or 'Not established')
 if date:u['date']=date
 p['usage'].append(u)
def mark(ids):
 for id in ids:by[id]['history_status']='Historical / legacy'
# Grooved geometry is deliberately faceted, not an attempt to infer precise radii.
# C1/C2 are source tabular spans measured at a specified datum, not flange clearance.
def groove(H,B,C,W,c1,c2):
 l=-c1/2-5;r=l+C;g=l+c1;g2=g+c2;d=min(35,H*.24);h=H-48;f=min(21,H*.17);b=B/2;w=W/2
 return [[-b,0],[b,0],[b,8],[w+9,f],[w,f+8],[w,h-7],[w+8,h],[r-10,H-37],[r,H-15],[r,H-8],[g2+3,H-7],[g2,H-d+8],[g2-5,H-d],[g+5,H-d],[g,H-10],[g-4,H-3],[l+10,H],[l+4,H-2],[l,H-7],[l,H-24],[l+7,H-36],[-w-6,h],[-w,h-7],[-w,f+8],[-w-9,f],[-b,8]]
grooved=[
('51R1','Ri52',130,150,113,55.83,42.35,12,51.37,None,None),
('53R1','Ri53',130,150,113,55.83,36.34,12,52.98,None,None),
('54G1 / 54R1','41GPU',152.5,141.5,116.82,56.16,41.09,13,54.26,None,None),
('54G2','Ri54G2',152.5,141.5,116.8,55.91,41.55,13,54.55,None,None),
('54G4','41GPi',152.52,141.5,116.82,56.22,40.83,13,50.09,None,None),
('55G3','41GP13',152.5,141.5,116.82,55.61,40.18,13,55.27,None,None),
('55R1','Ri55NK',150,150,113,56,36,12,55.45,40,(55.45,70.63,1976.4,760.4,248.8,280.1,91.7,113.3)),
('57R1','Ph37',182,150,127,51.92,60.46,11,56.54,None,None),
('59R1','Ri59',180,180,113,56,42,12,58.97,41,(58.97,75.12,3266.8,886.2,373.8,352.8,92.4,105.3)),
('59R2','Ri59N',180,180,113,55.8,42.5,12,58.20,42,(58.20,74.13,3213.8,877.4,363.7,350.7,91.9,None)),
('60R1','Ri60',180,180,113,55,36,12,60.59,38,(60.59,77.19,3352.9,928.5,391.4,355.4,95.6,112.0)),
('60R2','Ri60N',180,180,113,55.83,36.35,12,59.75,39,(59.75,76.11,3298.1,920.1,380.6,353.3,95.1,110.5)),
('62R1','NP4aM',180,180,116,56.03,34.44,12,62.37,None,None),
('62R2','NP4aS',180,180,116,56.86,36.98,12,61.91,None,None),
('67R1','Ph37A',180,180,135,60.03,58.66,13,66.76,None,None)]
for name,alias,H,B,C,c1,c2,W,m,page,pr in grooved:
 # some short foot / wider head sections extend past the foot; model only the sourced drawing profiles.
 sources=[src('ArcelorMittal · Grooved rails',G,'Profile table')]
 if page:sources.insert(0,cat(page))
 dims=[H,B,C,W]
 id=name.split()[0].lower()
 note='Grooved running rail for embedded tram tracks. Head width spans running head, groove and lip; C1/C2 follow manufacturer datum, not minimum flange clearance.'
 if id=='59r2':note+=' Manufacturer individual page and 2013 drawing state 58.20 kg/m; overview table states 58.14 kg/m.'
 add(id,name,[alias]+(['54R1'] if id=='54g1' else []),'Europe','EN 14811','Grooved tram',dims,prop(*pr) if pr else prop(m),sources,note,geom=groove(H,B,C,W,c1,c2) if page else None,extra={'C1 manufacturer span (mm)':c1,'C2 manufacturer span (mm)':c2})
# Melbourne-specific versions: evidence distinct, no equivalence inferred.
add('ri57a-r10','Ri57A/R10',['RI57A','57 kg tram rail'],'Australia / NZ','Yarra Trams CE-019-ST-0006','Grooved tram',[130,150,114,None],prop(57.37),[src('Yarra Trams · Tram Track Design (2020)',YARRA,'Appendix B17',('Designation','Mass','Network specification'),'Infrastructure manager'),src('Melbourne Tram Museum · Bellcord 39 (2018)',BELL,'Page 4',('Dimensions','Drawing','History'),'Museum')],'Voestalpine RI57A shown in museum article; operator specifies Ri57A/R10. Exact web and radii not established.')
add('bhp-melbourne-grooved','BHP Melbourne grooved',['BHP girder rail'],'Australia / NZ','Historic BHP section','Grooved tram',[165,165,102,None],{},[src('Melbourne Tram Museum · Bellcord 39 (2018)',BELL,'Page 4',('Dimensions','Drawing','History'),'Museum')],'Legacy BHP-produced Melbourne grooved rail from museum comparison; mass and web not established.',hist=True)
use('ri57a-r10','Yarra Trams / Melbourne','Australia','Embedded tram track, Appendix B17',YARRA,date='2020')
use('bhp-melbourne-grooved','Melbourne tramways','Australia','Historic BHP grooved section illustrated in museum publication',BELL,'Historical technical publication','2018')
# switch blanks and checks. No conflation with a machined longitudinal blade.
for nm,aliases,H,B,C,W,a,m in [
 ('60E1T2',['A74','UIC60A'],172,150,72,30,94.57,74.24),
 ('49E1A3',['I49'],116,145,66.8,40,80.49,63.18),
 ('54E1A1',['A69','UIC54B','ZuUIC54B'],129,147,70,40,87.83,68.95),
 ('60E1A1',['A73','UIC60B','Zu 1 60'],134,140,72,44,92.95,72.97),
 ('60E1A4',['60D'],142,150,71.91,32.5,88.95,69.83),
 ('60E1A6',['I60'],139,160,72,40,97.08,76.21),
 ('33C1',['U69','UIC33','RL 1-60'],93,40,80,20,42.02,32.99),
 ('SBB Radlenker',['SBB guard rail'],104,40,80,20,51.66,40.56)]:
 family='Check / guard' if nm.startswith(('33','SBB')) else ('Thick-web turnout' if nm=='60E1T2' else 'Switch / tongue')
 props=prop(m,a);sources=[src('ArcelorMittal · Rails for turnouts and crossovers',X,'Profile table',('Dimensions','Mass','Area','Drawing'))]
 if nm=='60E1A1':
  props=prop(m,a,1726.9,741.2,229.7,293.5,128.4,90.1);sources.insert(0,cat(52))
 if nm=='33C1':
  props=prop(m,a,297,218.8,83.7,51.8,71.2,44.4);sources.insert(0,cat(56))
 add(nm.lower().replace(' ','-'),nm,aliases,'Europe','EN 13674-3' if family=='Check / guard' else 'EN 13674-2',family,[H,B,C,W],props,sources,'Rolled section. Machining and installed longitudinal shape are not represented.' if family!='Check / guard' else 'Asymmetric guard section; top width may exceed base width. Not a running rail.')
# Catalogue-only additional turnout designations, dimensions not established.
for nm,fam,std in [('60E1A5','Switch / tongue','EN 13674-2'),('54E1F1','Crossing / full web','EN 13674-2'),('60E1F1','Crossing / full web','EN 13674-2'),('48C1','Check / guard','EN 13674-3')]:
 add(nm.lower(),nm,[],'Europe',std,fam,[None]*4,{},[src('Finnish Transport Infrastructure Agency · 54E1/60E1 turnout specifications (2021)',FIN,'Section 4.2',('Designation','Network specification'),'Infrastructure manager')],'Profile designation verified in turnout specification; dimensions and section properties not yet collected.')
for id,role in [('54e1a1','54E1 switch rails'),('60e1a1','60E1 switch rails'),('60e1a5','60E1 switch rails'),('54e1f1','54E1 crossings'),('60e1f1','60E1 crossings'),('33c1','Check rails'),('48c1','Checks in obtuse crossings'),('54e1','54E1 turnouts'),('60e1','60E1 turnouts')]:
 use(id,'Finnish Transport Infrastructure Agency (Väylävirasto)','Finland',role+'; turnout technical specification §4.2',FIN,date='2021')
for id in ['54e1','60e1']:use(id,'Finnish Transport Agency','Finland','New rail procurement, scope §1',FIN2,date='2018')
# Embedded block rails: table header discrepancy, don't assume B/E from overview.
for nm,alias,H,c1,c2,m in [('53K2','MSzTS52',116,56,45,53.34),('57K2','LK1',119,56,36,57.68),('58K2','112T',120,56.2,41.5,58.29)]:
 add(nm.lower(),nm,[alias],'Europe','EN 14811','Block tram',[H,None,None,None],prop(m),[src('ArcelorMittal · Block rails',BLOCK,'Profile table')],'Solid block tram section; overview table headings are ambiguous, so only unambiguous height and mass entered.',extra={'C1 manufacturer span (mm)':c1,'C2 manufacturer span (mm)':c2})
for nm,alias,H,B,C,W,m in [('73C1','VKRi60',180,180,113.1,12,72.73),('MRS125','',180,180,120,40,125)]:
 add(nm.lower(),nm,[alias] if alias else [],'Europe','EN 14811' if nm=='73C1' else 'Manufacturer specification','Construction rail',[H,B,C,W],prop(m),[src('ArcelorMittal · Construction rail',CONSTR,'Profile table')],'Construction rail blank for special trackwork; not a finished machined component.')
# crane rail and power rail
for nm,H,B,C,W,a,m in [('A45',55,125,45,24,28.2,22.1),('A55',65,150,55,31,40.5,31.8),('A65',75,175,65,38,54.9,43.1),('A75',85,200,75,45,71.6,56.2),('A75S',85,200,75,75,81.1,63.6),('A100',95,200,100,60,94.7,74.3),('A120',105,220,120,72,127.4,100),('A150',150,220,150,80,191.4,150.3)]:
 pr=prop(m,a);sources=[src('ArcelorMittal · DIN crane rails',CRANE+'european-standards/','Profile table',('Dimensions','Mass','Area','Drawing'))]
 if nm=='A45':pr=prop(m,a,90,170,27,41.5,zy=27.2);sources.insert(0,cat(71))
 if nm=='A65':pr.update(ixx=327,zhead=73.7);sources.insert(0,cat(73))
 # source only for crane, not mainline
 add(nm.lower(),nm,[],'Europe','DIN 536-1:1991','Crane / industrial',[H,B,C,W],pr,sources,'Rail for industrial crane runways, not a mainline track section.')
for nm,H,B,C,W,a,m in [('CR104',127,127,63.5,25.4,66.4,51.59),('CR105',131.8,131.8,65.1,23.8,66.4,52.09),('CR135',146.05,131.76,87.3,31.8,85.8,66.97),('CR171',152.4,152.4,109.2,31.8,108.38,84.83)]:
 add(nm.lower(),nm,[],'North America','Manufacturer / American crane rail','Crane / industrial',[H,B,C,W],prop(m,a),[src('ArcelorMittal · Crane rails',CRANE,'American crane rail table',('Dimensions','Mass','Area','Drawing'))],'Industrial crane rail.')
add('str40','STR 40',[],'Europe','Manufacturer specification','Conductor / third rail',[105,80,80,18],prop(40,51,597,209.7,102,106.9,zy=52.4),[cat(59)],'Steel electrical conductor rail, not a running rail.')
add('str74','STR 74',['150 LBS MMC'],'Europe','Manufacturer specification','Conductor / third rail',[103.2,123.8,104.8,69.8],prop(74.05,94.26,zh=182.3),[src('ArcelorMittal · Conductor rails',COND,'Profile table',('Dimensions','Mass','Area','Drawing')),cat(60)],'Steel electrical conductor rail; do not infer electrical capacity.')
# Historic and light sections: no assumed dimensions for named old types without drawings.
for nm,H,B,C,W,m in [('S18',93,82,43,10,18.3),('S20',100,82,44,10,19.8),('S24',115,90,53,10,24.4),('S30',108,108,60,12.3,30.03),('S31',125,106,56,12,31.57),('S39',133.35,117.47,65.53,13.1,39.8),('S41A',138,125,67,12,41.24),('AFNOR26',110,100,50,10,26.27),('AFNOR36',128,115,58.27,13,36.59),('ASCE60',107.95,107.95,60.32,12.3,29.76),('ASCE80',127,127,63.5,13.89,39.68),('ASCE85',131.76,131.76,65.1,14.29,42.2),('RG28',65,150,49,24,28.3)]:
 add(nm.lower(),nm,[],'North America' if nm.startswith('ASCE') else 'Europe','Light rail catalogue','Light / industrial' if nm!='RG28' else 'Check / guard',[H,B,C,W],prop(m),[src('ArcelorMittal · Light rails',LIGHT,'Profile table')],'Light, industrial or guiding section; older designations may remain in service. No network assignment inferred.')
# Australia sections (public consultation draft is explicitly identified).
add('as31','AS31',['31 kg','31.5 kg/m'],'Australia','AS 1085.1 public-comment draft (2018)','Flat bottom',[117.6,108,63.5,11.5],prop(31.5,40.09,768,None,130.4,130.4),[src('RISSB · AS 1085.1 public-comment draft',DRAFT+'#page=31','Figure D5',('Dimensions','Section properties','Drawing'),'Draft standard')],'Draft source, final standard must be checked. Lateral inertia omitted due to inconsistent source extraction.',model=[35.3,19,7,37],hist=True)
add('as41','AS41',['41 kg','RT23'],'Australia','AS 1085.1','Flat bottom',[136.5,127,63.5,13.1],prop(40.8,51.92,1327,267,184.4,204.5),[src('OneSteel · Hot rolled steel products',ED,'Table 31',('Dimensions','Section properties','Drawing')),src('RISSB · Public-comment draft AS 1085.1',DRAFT+'#page=30','Figure D4',('Section properties','Drawing'),'Draft standard')],model=[40.5,21.4,8,40])
add('as53','OneSteel 53',['53 kg','AS53','RT25'],'Australia','AS 1085.1 (legacy section)','Flat bottom',[157.1,146,70,14.7],prop(53.1,67.63,2280,None,271.7,313),[src('OneSteel · Hot rolled steel products',ED,'Table 31',('Dimensions','Section properties','Drawing')),src('ARTC · ETS-01-00 Rail',ARTC,'§1.2.2',('Legacy standard','Network specification'),'Infrastructure manager')],'ARTC specifies cross-section to superseded AS 1085.1 (1980), see source.',model=[46,24.6,9,44],hist=True)
for id,ctx in [('as41','New lightweight intrastate track'),('as53','Existing interstate and dual-gauge track; 1980 cross-section'),('as47','Existing interstate/intrastate track'),('as50','Main intrastate and standard/broad dual-gauge new construction'),('as60','New interstate and heavy haul')]:
 use(id,'ARTC','Australia',ctx+' (Table 1-1, 2025 revision)',ARTC,date='2025')
use('as41','Yarra Trams / Melbourne','Australia','41 kg T rail for ballast and running-shed pits; exact rolled section not identified beyond mass',YARRA,'Section family specified','2020')
for nm in ['BS110A','BR109','BR98','BS75R']:
 add(nm.lower(),nm,[],'United Kingdom','Historical UK designation','Flat bottom',[None]*4,{},[src('UK Ministry of Defence · Railway Permanent Way Design and Maintenance',MOD,'Table 1.1',('Designation','Historical status','Network usage'),'Infrastructure manager')],'Listed obsolete in the MOD manual. Geometry and properties not yet sourced.',hist=True)
 use(nm.lower(),'UK Ministry of Defence railways','United Kingdom','Obsolete rail type documented in MOD permanent-way manual',MOD,'Historical technical publication','2016')
for id,ctx in [('56e1','CEN56 modern MOD standard; formerly BS113A/RT113A'),('bs95rbh','Obsolete bullhead section documented in MOD manual')]:
 use(id,'UK Ministry of Defence railways','United Kingdom',ctx,MOD,'Historical technical publication','2016')
use('56e1','Network Rail','United Kingdom','113 lb flat-bottom family recorded in mid/lower-category and southern third-rail track in 2014',NR,'Section family documented','2014')
use('bs95rbh','Network Rail','United Kingdom','85–95 lb bullhead family recorded on lightly used rural routes; exact variant not identified',NR,'Section family documented','2014')
for nm,a in [('90R',56.95),('75R',47.37)]:
 add('irs-'+nm.lower(),'IRS '+nm,[nm],'India','Historic Indian Railways R-section','Flat bottom',[None]*4,prop(None,a),[src('Indian Railways · Track compendium',IR2,'Rail section table',('Area','Designation'),'Railway publication'),src('Indian Railways · Permanent Way Manual (2004)',IR,'Rail wear section',('Historic designation','Network documentation'),'Railway manual')],'Historical mass-class designation; dimensions and modulus not yet established.',hist=True)
 use('irs-'+nm.lower(),'Indian Railways','India','R-section included in permanent-way manual and compendium',IR,'Historical technical publication','2004')
# Project-level installations: no extrapolation to all track.
KZN='https://27vlsv816olphucd.kznrail.pl/en/realizations/'
for id,rail,slug,ctx in [
 ('60r2','Gorzów Wielkopolski tramway','alteration-of-kostrzynska-street-','Kostrzyńska Street renewal; Ri60N rail and 60R2/49E1 transition welds, 2018–19'),
 ('49e1','Gorzów Wielkopolski tramway','alteration-of-kostrzynska-street-','49E1 transition welds in project; not proof of network-wide usage'),
 ('60r2','Kraków tramway','renovation-of-the-stabling-yard-at-the-podgorze-tram-maintenance-depot-3-jana-brozka-street-krakow','Podgórze maintenance depot stabling track'),
 ('60r2','Łódź tramway','tracks-alteration-in-przybyszewskiego-street-in-lodz','Przybyszewskiego Street slab track renewal'),
 ('57k2','Łódź tramway','tracks-alteration-in-przybyszewskiego-street-in-lodz','Hungarian LK1 block rail on tramway viaduct'),
 ('60r2','Toruń tramway','alteration-of-the-tramway-track-to-improve-the-transport-accessibility-of-the-old-town-complex-in-torun-and-the-construction-of-an-interchange-at-torun-miasto-railway-station-','Old Town / Toruń Miasto interchange, embedded and sleeper track')]:
 use(id,rail,'Poland',ctx,KZN+slug,'Contractor-reported installation')
mark(['bs95rbh','bs100a','uic60-legacy','90ara-a','39e1','45e1','sar48','sar51','sar57'])
for p in ps:p.setdefault('history_status','Catalogue / standard')
P.write_text(json.dumps(ps,indent=2,ensure_ascii=False)+'\n')
print(len(ps),'profiles;',sum(len(p['usage']) for p in ps),'usage records;',sum(p['history_status']=='Historical / legacy' for p in ps),'legacy profiles')
