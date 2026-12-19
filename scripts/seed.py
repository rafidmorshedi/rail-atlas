"""Manual seed transcriptions. Source links point to the original publication, not redistributed PDFs."""
import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
CAT='https://rails.arcelormittal.com/ckeditor_assets/attachments/1154/general_rail_catalog_-_catalogo_general_carril_-arcelormittal.pdf'
AM='https://rails.arcelormittal.com/profiles/transport-rails/'
VO='https://www.yumpu.com/en/document/view/12574856/rail-section-programme-voestalpine'
BR='https://www.britishsteel.co.uk/wp-content/uploads/2026/03/British-Steel-product-brochure-03.03.26-4.pdf#page=105'
CNR='https://www.uglregionallinx.com.au/api/getdocument?document=%7B8026D2F3-33F4-4E81-B0D2-970AF2A43945%7D#page=87'
ARTC='https://extranet.artc.com.au/docs/eng/track-civil/procedures/rail/ETS-01-00.pdf#page=5'
BEMO='https://bemorail.com/rail-technology/rails/'
IR='https://www.iricen.gov.in/iricen/Track_Manuals/IRS%20Track%20Manual%20Revised-2024.pdf'
IRP='https://ecr.indianrailways.gov.in/uploads/files/1603954153593-indian%20Railway%20permanent%20way%20manual.pdf#page=52'
JFE='https://www.jfe-steel.co.jp/products/katakou/rail/rail_a.html'
JFO='https://www.jfe-steel.co.jp/en/products/shapes/catalog/d1e-001.pdf#page=14'
SAR='https://www.etenders.gov.za/home/Download/?blobName=c420d821-2e65-4a85-9a15-9a8c27519699.pdf&downloadedFileName=Manual+for+Track+Maintenance+2000.pdf#page=133'
PRO='https://www.voestalpine.com/track-solutions-netherlands/static/sites/track-solutions-netherlands/.downloads/nl/productflyers/productflyers_spoor/Toepassingen_spoorstaafprofielen_en_staalkwaliteiten.pdf#page=1'
DB='https://www.bahn-fachverlag.de/wp-content/uploads/2016/05/FB_AiOberbau_EN_EXTRACT_LP3_s.pdf#page=9'
ML='https://assets.metrolinx.com/image/upload/v1790687797/Documents/Engineering/Rail_Specification_34_11_13_R00.pdf#page=7'
JAP='https://www.ejrcf.or.jp/jrtr/jrtr15/f38_tec.html'
ps=[]
def source(title,url,locator='',type='Manufacturer',roles=['Dimensions','Section properties']):
    return dict(title=title,url=url,locator=locator,type=type,roles=roles,rights='External link only; original publication retains its rights.')
def use(name,country,context,url,kind='Documented specification',axle_type=None):
    return dict(railway=name,country=country,context=context,source_url=url,evidence=kind,axle_type=axle_type)
def record(id,name,aliases,region,standard,dim,props,model,sources,usage=None,notes=None,family='Flat bottom'):
    H,B,C,W=dim; p=dict(id=id,name=name,aliases=aliases.split('|') if aliases else [],region=region,standard=standard,family=family,height=H,foot=B,head=C,web=W,properties=dict(zip(['mass','area','ixx','iyy','zhead','zbase','zy'],props)),model=model,sources=sources,usage=usage or [],notes=notes or '',geometry_status='Approximate reconstruction',geometry_method='Dimension-constrained schematic reconstruction with inferred curved transitions (not a digitized or standards-exact profile).',geometry_points=None)
    p['properties']={k:v for k,v in p['properties'].items() if v is not None}
    if family!='Flat bottom':p['geometry_method']='No outline reconstructed; inspect linked drawing.'
    ps.append(p);return p
def am(id,name,aliases,region,standard,page,dim,props,model,usage=None,notes=None):
    return record(id,name,aliases,region,standard,dim,props,model,[source('ArcelorMittal · General rail catalogue (2013)',CAT+f'#page={page}',f'Page {page}',roles=['Dimensions','Section properties','Dimensioned drawing'])],usage,notes)
EU='Europe'; AS='Australia'; NA='North America'; RU='Russia / CIS'; CN='China'; IN='India'; JP='Japan'; SA='South Africa'
# ArcelorMittal 2013 catalogue, transcribed individual section drawing + property block.
# dimensions: height, foot width, head width, web thickness (mm).
# props: kg/m, cm², cm⁴, cm⁴, top Z, base Z, lateral Z (cm³).
# model: head reference depth, foot reference height, outer foot thickness, crown/reference width (mm).
am('39e1','39E1','BS80A|80 lb','Europe','EN 13674-4',6,[133.4,117.5,63.5,13.1],[39.77,50.66,1204.9,219.6,177.5,184.2,37.4],[42.5,19,8,40.1])
am('45e3','45E3','RN45',EU,'EN 13674-4',7,[142,130,66,15],[44.79,57.05,1549.9,282.4,207.3,230.5,43.5],[40.5,21,9,44.2])
am('45e1','45E1','BS90A|90 lb',EU,'EN 13674-4',8,[142.9,127,66.7,13.9],[45.11,57.46,1564.1,284.8,214.8,223.2,44.9],[46,23,9.5,43.1])
am('46e2','46E2','U33',EU,'EN 13674-1',9,[145,134,62,15],[46.27,58.94,1642.7,321.8,213,244.1,48],[47,25,11,40.6])
am('49e1','49E1','S49|DIN S49',EU,'EN 13674-1',10,[149,125,67,14],[49.39,62.92,1816,319.1,240.3,247.5,51.0],[51.5,26,10,46.8])
am('49e5','49E5','',EU,'EN 13674-1',11,[149,125,67,14],[49.13,62.59,1799.7,316.7,237,246.4,50.7],[51.5,26,10,41.3],[use('Deutsche Bahn','Germany','49E5 identified as a common rail form in the 2012 technical textbook.',DB,'Historical technical publication')])
am('50e6','50E6','U50',EU,'EN 13674-1',12,[153,140,65,15.5],[50.9,64.84,2017.8,396.8,248.3,281.3,56.7],[49,28,11.2,43.8])
am('54e1','54E1','UIC54|UIC 54',EU,'EN 13674-1',13,[159,140,70,16],[54.77,69.77,2337.9,419.2,278.7,311.2,59.9],[49.4,30.2,11,49.7],[use('ProRail','Netherlands','54E1 listed for new track and replacement, subject to alignment and steel grade.',PRO)])
am('54e2','54E2','UIC54E',EU,'EN 13674-1',14,[161,125,67,16],[53.82,68.56,2307,341.5,276.4,297.6,54.6],[51.4,30.2,11,46.3])
am('54e3','54E3','DIN S54|S54',EU,'EN 13674-1',15,[154,125,67,16],[54.57,69.52,2074,355.3,262.8,276.2,56.8],[55,30,11,46.8],notes='2013 catalogue height is 154 mm; other online tables disagree. Check current standard and revision.')
am('54e4','54E4','',EU,'EN 13674-1',16,[154,125,67,16],[54.31,69.19,2056.2,352.7,259.4,275.5,56.4],[55,30,11,41.3],[use('Deutsche Bahn','Germany','54E4 identified as a common rail form in the 2012 technical textbook.',DB,'Historical technical publication')])
am('60e1','60E1','UIC60|UIC 60 (modern)',EU,'EN 13674-1',17,[172,150,72,16.5],[60.21,76.7,3038.3,512.3,333.6,375.5,68.3],[51,31.5,11.5,52.1],[use('Indian Railways','India','Adopted broad-gauge running section; legacy UIC 60 is separately dimensioned.',IR+'#page=10'),use('ProRail','Netherlands','60E1 identified for specific new track and replacement applications.',PRO)],'Do not conflate legacy UIC 60 with 60E1: Indian Railways documents a small rail-head geometry revision.')
am('60e2','60E2','',EU,'EN 13674-1',18,[172,150,72,16.5],[60.03,76.48,3021.5,510.5,330.8,374.5,68.1],[51,31.5,11.5,48.9],[use('Deutsche Bahn','Germany','60E2 identified as a common rail form in the 2012 technical textbook.',DB,'Historical technical publication')])
am('as60','AS60','60 kg/m AS|D2',AS,'AS 1085.1',19,[170,146,70,16.5],[60.6,77.25,2926.3,479.6,322.4,370,65.7],[49,28,12,46],[use('ARTC','Australia','60 kg rail recommended for heavy haul and new interstate lines in ETS-01-00.',ARTC)],'UGL CRN CM 221 reports a slightly different area and Ixx; this entry uses the manufacturer drawing.')
am('as68','AS68','68 kg/m AS|D1',AS,'AS 1085.1',20,[185.7,152.4,74.6,17.5],[67.5,86.02,3927.1,602.5,389.5,465.5,79.1],[49.2,30.2,14.3,35.6])
am('bs100a','BS100A','100 lb BS',EU,'BS rail section',21,[152.4,133.4,69.9,15.1],[49.76,63.39,1988.6,324.3,252.7,269.8,48.6],[46,25.4,9.5,46.9])
am('r50','R50','P50|Р50',RU,'GOST',22,[152,132,72,16],[51.8,65.99,2011.6,373.7,256.8,274,56.6],[42,25,10.5,27.2])
am('r65','R65','P65|Р65',RU,'GOST',23,[180,150,73,18],[64.88,82.65,3540,570.3,358,437,76],[45,30,11.2,20])
am('china50','China 50','50 kg/m GB|CHN50',CN,'Chinese standard (GB)',24,[152,132,70,15.5],[51.67,65.82,2037.2,377,251.8,286.9,57.1],[42,27,10.5,46])
am('china60','China 60','60 kg/m GB|CHN60',CN,'Chinese standard (GB)',25,[176,150,73,16.5],[60.64,77.25,3217,524.1,339.4,396.2,69.9],[48.5,30.5,12,50.7])
am('90ara-a','90ARA-A','TR45|90 lb ARA-A',NA,'AREMA / ARA',26,[142.9,130.2,65.1,14.3],[44.65,56.9,1563.3,293.5,209.1,229.5,45.1],[37.3,23,10,39.9])
am('100re','100RE','100 lb RE',NA,'AREMA',27,[152.4,136.5,68.3,14.3],[50.35,64.19,2028.2,361.7,252.5,280.3,53],[42.1,26.2,11.1,43])
am('115re-r8','115RE R8','115RE|TR57|115 lb',NA,'AREMA',28,[168.3,139.7,69.1,15.9],[56.73,72.58,2725.8,445.3,295,358.9,64],[42.9,28.6,12,28.7],[use('Metrolinx','Canada','New running rails specified as 115RE or 136RE. The specification does not establish this exact head-radius variant.',ML,'Section family specified')])
am('115re-r10','115RE R10','115RE|TR57|115 lb',NA,'AREMA',29,[168.3,139.7,69.1,15.9],[56.81,72.37,2730.7,445.7,296.4,357.4,63.8],[42.9,28.6,12,31.8],[use('Metrolinx','Canada','115RE family specified; exact R10 variant not confirmed.',ML,'Section family specified')])
am('119re','119RE','119 lb RE',NA,'AREMA',30,[171.5,139.7,69.8,16.7],[59.02,75.19,2874.2,456.3,310.7,365.4,65.3],[44.4,28.6,12,31.7])
am('132re','132RE','132 lb RE',NA,'AREMA',31,[181,152.4,76.2,16.7],[65.37,83.27,3662.8,598.7,367.3,451,78.6],[47.6,30.2,14,38.1])
am('136re-r8','136RE R8','136RE|136 lb|TR68',NA,'AREMA',32,[185.7,152.4,74.6,17.5],[67.4,85.93,3920.1,601.7,388.7,462.2,79],[49.2,30.2,14.3,28],[use('Metrolinx','Canada','136RE family specified, without confirming head-radius variant.',ML,'Section family specified')])
am('136re-r10','136RE R10','136RE|136 lb|TR68',NA,'AREMA',33,[185.7,152.4,74.6,17.5],[67.29,85.79,3905.8,600.2,386.6,462.7,78.8],[49.2,30.2,14.3,31.7],[use('Metrolinx','Canada','136RE family specified; exact R10 variant not confirmed.',ML,'Section family specified')])
# Other regional sources
def vrec(id,name,aliases,dim,props,model,standard='EN 13674-1',region=EU,usage=None,notes=''):
    p=record(id,name,aliases,region,standard,dim,props,model,[source('voestalpine · Rail Section Programme (archived catalogue)',VO,'Main dimensions flat-bottom rails','Manufacturer catalogue (third-party mirror)')],usage,notes)
    if 'zhead' in p['properties']:p['properties']['z_reported']=p['properties'].pop('zhead')
    return p
vrec('33e1','33E1','S33',[134,105,58,11],[33.47,None,1040.3,None,154.5,None,None],[41,24,9,39],'EN 13674-4')
vrec('35e1','35E1','Xa',[125,110,58,12],[35.76,None,936.3,None,146.9,None,None],[37,23,9,38],'EN 13674-4')
vrec('46e1','46E1','SBB I',[145,125,65,14],[46.17,58.82,1641.1,None,217,None,None],[45,26,11,44])
vrec('50e2','50E2','50EB-T',[151,140,72,15],[49.97,63.65,1988.8,408.4,248.5,None,None],[44,27,10,52]).get('sources').append(source('British Steel · Product range & specifications (2026)',BR,'Rail profiles and grades'))
vrec('50e3','50E3','BV50',[155,133,70,14],[50.02,63.71,2057.8,None,259.5,None,None],[48,27,11,50])
vrec('50e4','50E4','UIC50',[152,125,70,15],[50.15,None,1934,None,252.3,None,None],[46,27,10,49.7])
vrec('54e5','54E5','54E1AHC',[159,140,70.2,16],[54.42,69.32,2308.1,None,273.5,None,None],[49.4,30.2,11,52],'EN 13674-1',usage=[use('ProRail','Netherlands','54E5 specified on particular curves.',PRO)])
vrec('56e1','56E1','BS113A|113 lb',[158.75,140,69.85,20],[56.3,71.69,2321,421.6,275.5,None,None],[49.21,29,11,48]).get('sources').append(source('British Steel · Product range & specifications (2026)',BR,'Rail profiles and grades'))
vrec('sar48','SAR 48','48 kg/m',[150,127,68,14],[48.07,None,1854.9,None,235.8,None,None],[44,26,11,43],'SAR rail section',SA,[use('South African Railways','South Africa','48 kg rail profile appears in June 2000 maintenance manual.',SAR,'Historical manual')])
vrec('sar51','SAR 51','51 kg/m',[150,127,68,19],[51.51,None,1884.4,None,238.4,None,None],[44,26,11,43],'SAR rail section',SA,[use('South African Railways','South Africa','51 kg section listed in historical maintenance manual.',SAR,'Historical manual')])
vrec('sar57','SAR 57','57 kg/m',[165,140,71.12,16],[57.38,None,2644.7,None,306.7,None,None],[47.5,26.5,11,46],'SAR rail section',SA,[use('South African Railways','South Africa','57 kg rail profile appears in June 2000 maintenance manual.',SAR,'Historical manual')])
for id,n,d,pr,mo in [('as47','AS47',[141.3,127,70,14.3],[46.5,59.28,1590,None,217.8,233.7,None],[43,24,10,43]),('as50','AS50',[154,127,70,15],[50.7,64.57,2020,None,254.1,269.3,None],[47,26,10,46])]:
    record(id,n,n[2:]+' kg',AS,'AS 1085.1',d,pr,mo,[source('UGL Regional Linx · Rail installation and repair CRN CM 221',CNR,'Table 16','Railway engineering manual',['Section properties']),source('Bemo Rail · Australian rail sections',BEMO,'Australian rail profiles','Supplier catalogue',['Dimensions','Dimensioned drawing'])],[use('ARTC','Australia','Rail sizes listed for existing / new track based on traffic classification.',ARTC)])
# Target Indian Railways profile data and exact legacy distinction.
record('irs52','IRS 52 kg','52 kg|IRS52',IN,'IRS-T-12', [156,136,67,15.5],[51.89,66.15,2158,363,268.5,285.5,None],[51,29,11,44],[source('Indian Railways · Permanent Way Manual',IRP,'Section 203','Railway standard',['Dimensions','Dimensioned drawing']),source('IRS Track Manual (2024)',IR+'#page=10','RF1 sheet 3','Railway standard',['Section properties'])],[use('Indian Railways','India','52 kg flat-bottom broad gauge running profile.',IRP)])
record('uic60-legacy','UIC 60 (legacy)','IRS UIC60|60 kg UIC',IN,'IRS-T-12 / UIC 861-3',[172,150,74.3,16.5],[60.34,76.86,3055,512.9,335.5,377.4,None],[51,31.5,11.5,51],[source('Indian Railways · Permanent Way Manual',IRP,'Section 203','Railway standard',['Dimensions','Dimensioned drawing']),source('IRS Track Manual (2024)',IR+'#page=12','RF1 sheet 5','Railway standard',['Section properties'])],[use('Indian Railways','India','Legacy UIC 60 is described alongside new 60E1.',IRP)],'Historical profile: distinct rail-head geometry from 60E1.')
# Japanese manufacturer's reported Z has no extreme-fibre designation.
for id,n,d,pr,mo in [('jis37','JIS 37 kg',[122.24,122.24,62.71,13.49],[37.2,47.3,952,None,149,None,None],[36.12,21.43,9,40]),('jis40n','JIS 40N',[140,122,64,14],[40.9,52,1378,None,186,None,None],[41,25.5,11,42]),('jis50n','JIS 50N',[153,127,65,15],[50.4,64.2,1960,None,242,None,None],[49,30,11,44]),('jis60','JIS 60 kg',[174,145,65,16.5],[60.8,77.5,3090,None,321,None,None],[49,30.1,15,42])]:
    u=[]
    if id=='jis60':u=[use('Shinkansen networks','Japan','60 kg rail identified for high-speed lines by Japan Railway & Transport Review (historical article; exact latest variant not asserted).',JAP,'Section family documented')]
    if id=='jis50n':u=[use('Japanese conventional railways','Japan','50 kg rail family noted in JRTR (specific 50N variant not confirmed).',JAP,'Section family documented')]
    p=record(id,n,n.replace('JIS ',''),JP,'JIS E1101 (2001 reference)',d,pr,mo,[source('JFE Steel · Ordinary rails',JFE,'Dimensions table'),source('JFE Steel · Rail catalogue',JFO,'JIS profiles','Manufacturer',['Dimensioned drawing'])],u)
    p['properties']['z_reported']=p['properties'].pop('zhead')
record('bs95rbh','BS 95RBH','Bullhead|95 lb',EU,'British rail profile',[145.26,69.85,69.85,19.05],[47.07,None,1458,171,None,None,None],None,[source('British Steel · Product range & specifications (2026)',BR,'Special rail sections')],family='Bullhead',notes='Bullhead profile retained as a documented record; no reconstructed contour.')
# Independent cross-checks. All facts remain cited at record level.
for p in ps:
    if p['id'] in ('60e1','54e2','49e1'):
        p['sources'].append(source('Buildings 2023, 13, 2296 · bridge-track interaction study', 'https://repository.ukim.mk/server/api/core/bitstreams/21177122-058a-4d90-9e72-f0f54932edae/content#page=7','Table 1','Peer-reviewed paper',['Section properties']))
    if p['id']=='50e6':
        p['sources'].append(source('voestalpine · 50E6 technical sheet','https://www.voestalpine.com/highperformancemetals/argentina/app/uploads/sites/264/2024/09/voestalpine-50E6.pdf#page=1','VI-3800, March 2004','Manufacturer',['Dimensions','Section properties','Dimensioned drawing']))
    if p['id']=='49e5':
        p['sources'].append(source('ArcelorMittal · Catalogue mirror','https://constructalia.arcelormittal.com/files/general_rail_catalog_-_catalogo_general_carril_-arcelormittal--3d7a75d6fe6e3cf600e4f95e3215e814.pdf#page=11','Page 11','Manufacturer',['Section properties','Dimensioned drawing']))
    if p['id']=='54e1':
        p['sources'].append(source('TU Delft · doctoral thesis','https://pure.tudelft.nl/ws/portalfiles/portal/241380308/Doctoral_Thesis.pdf#page=23','Table 1.1','Academic thesis',['Section properties']))
(ROOT/'data'/'profiles.json').write_text(json.dumps(ps,indent=2,ensure_ascii=False)+'\n')
print(len(ps))
