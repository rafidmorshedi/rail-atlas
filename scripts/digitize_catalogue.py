"""Extract scaled, polygonal cross-sections from the public 2013 catalogue.
Optional research dependency: pymupdf. Does not distribute the source PDF.
Usage: python scripts/digitize_catalogue.py /path/to/general_rail_catalog.pdf
"""
import sys, re, json, hashlib
import fitz
from build import DATA, load, properties
URL='https://rails.arcelormittal.com/ckeditor_assets/attachments/1154/general_rail_catalog_-_catalogo_general_carril_-arcelormittal.pdf'
TITLE='ArcelorMittal · General rail catalogue (2013)'
extra={'asce85':36,'60e1t2':48,'49e1a3':50,'asce60':68,'a100':75,'a120':76,'a150':77,'cr104':78,'cr105':79,'cr135':80,'cr171':81,'mrs125':86}
new={
34:('141ab','141AB','Flat bottom','North America','American standard',188.91,152.4,74.32,17.46,[]),
35:('100b','100B','Flat bottom','North America','American standard',None,None,None,None,[]),
43:('54r2-2013','54R2 (2013 catalogue)','Grooved tram','Europe','2013 catalogue designation',None,None,None,None,['41GPU']),
44:('t58','T58','Grooved tram','Europe','2013 catalogue · under review',None,None,None,None,[]),
45:('t62','T62','Grooved tram','Europe','2013 catalogue · under review',None,None,None,None,[]),
46:('lk1-2013','LK1 (2013 catalogue)','Block tram','Europe','2013 catalogue designation',None,None,None,None,['LK1']),
49:('136tw','136TW','Crossing / full web','North America','American standard',None,None,None,None,[]),
82:('cr175','CR175','Crane / industrial','North America','American standard',None,None,None,None,['MRS 87B']),
83:('mrs73','MRS73','Crane / industrial','Europe','Special standard / manufacturer',None,None,None,None,[]),
84:('mrs86','MRS86','Crane / industrial','Europe','Special standard / manufacturer',None,None,None,None,[]),
85:('mrs87a','MRS87A','Crane / industrial','Europe','Special standard / manufacturer',None,None,None,None,[]),
87:('mrs192','MRS192','Crane / industrial','Europe','Special standard / manufacturer',None,None,None,None,[]),
88:('mrs221','MRS221','Crane / industrial','Europe','Special standard / manufacturer',None,None,None,None,[]),
89:('as86','AS86','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
90:('cr73','CR73','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
91:('cr100','CR100','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
92:('crs140','CRS140','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
93:('jkl55','JKL55','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
94:('sp100','SP100','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
95:('sp120','SP120','Crane / industrial','Global / other','Special standard / manufacturer',None,None,None,None,[]),
}
def published(t):
    patterns={'mass':r'Mass / Masa','area':r'Area / Área','ixx':r'(?m)^X-X','iyy':r'(?m)^Y-Y','zhead':r'X-X Head / Cabeza','zbase':r'X-X Base / Pie','zleft':r'Y-Y Left / Izquierda','zright':r'Y-Y Right / Derecha','zy':r'Y-Y Axis / Eje'}
    o={}
    for k,v in patterns.items():
        m=re.search(v+r'\s*\n\s*([\d.,]+)\s*(?:kg/m|cm[234])',t)
        if m: o[k]=float(m[1].replace('.','').replace(',','.')) if ',' in m[1] else float(m[1])
    # An asymmetric axis value must not be misrepresented as minimum lateral modulus.
    if 'zright' in o and 'zy' in o: o['z_reported']=o.pop('zy')
    return o
def src(n):
    return dict(title=TITLE,url=URL+f'#page={n}',locator=f'PDF page {n}',type='Manufacturer',roles=['Scale drawing','Digitized outline','Section properties'],rights='Original publication linked; numerical outline traced independently; not an official CAD file.')
def main():
    ps=load(); d=fitz.open(sys.argv[1]); sha=hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()
    ids={p['id']:p for p in ps}
    mapping={p['id']:int(s['url'].split('#page=')[-1]) for p in ps for s in p['sources'] if s['url'].startswith(URL+'#page=')}
    mapping.update(extra)
    for n,(id,name,family,region,standard,h,b,c,w,aliases) in new.items():
        if id not in ids:
            p=dict(id=id,name=name,family=family,region=region,standard=standard,height=h,foot=b,head=c,web=w,aliases=aliases,properties={},model=None,sources=[src(n)],usage=[],notes='Historical manufacturer catalogue record; current availability and network use not established.',history_status='Historical / legacy',geometry_points=None)
            if id=='141ab':p['notes']+=' Nominal envelope 188.91 × 152.4 mm; catalogue printed scale conflicts with nominal height.'
            if n in (43,46):p['notes']+=' Kept separate from modern 54G1 / 57K2 catalogue records respectively because dimension/identity equivalence is not established.'
            ps.append(p);ids[id]=p
        mapping[id]=n
    for id,n in mapping.items():
        p=ids[id];page=d[n-1];t=page.get_text();
        if n==53:
            t=t[t.index('Rail for crossovers / Carril de cruzamiento'):]; p['properties'].pop('z_reported',None) # unrelated placeholder table on page
        o=published(t)
        ds=[v for v in page.get_drawings() if v['fill'] and len(v['fill'])==3 and all(.87<x<.94 for x in v['fill']) and len(v['items'])>30]
        if not ds:continue
        items=max(ds,key=lambda x:len(x['items']))['items']
        assert all(it[0]=='l' for it in items) and all(abs(a[2]-b[1])<.01 for a,b in zip(items,items[1:]))
        raw=[tuple(i[1]) for i in items];low=min(y for x,y in raw);high=max(y for x,y in raw)
        scale_num=float(re.search(r'Scale / Escala\s*1\s*:\s*([\d.,]+)',t)[1].replace(',','.'))
        known=p['height'] if n not in new or n==34 else None
        scale=known/(high-low) if known else 25.4/72*scale_num
        H=round((high-low)*scale,4)
        bx=[x for x,y in raw if y>=high-3/scale];center=(min(bx)+max(bx))/2
        pts=[]
        for x,y in raw:
            q=[round((x-center)*scale,4),round((high-y)*scale,4)]
            if not pts or pts[-1]!=q:pts.append(q)
        if pts[-1]==pts[0]:pts.pop()
        fwidth=(max(bx)-min(bx))*scale
        calc=properties(pts)
        aerr=round(100*(calc['area']/o['area']-1),2) if o.get('area') else None
        if not known and aerr is not None and abs(aerr)>6:
            print('SKIP printed-scale area check',id,n,aerr);continue
        if p.get('foot') and abs(p['foot']-fwidth)>max(7,.07*p['foot']):
            print('SKIP foot mismatch',id,n,p['foot'],fwidth);continue
        p['height']=H
        if not p.get('foot'):p['foot']=round(fwidth,2)
        if not known:p['dimension_provenance']='Height and bottom-band width estimated from drawing scale; head and web not independently measured.'
        else:p['dimension_provenance']='Nominal height used for calibration; geometry traced from the drawing, not exact standard radii.'
        p['geometry_points']=pts;p['geometry_kind']='Vector drawing digitization'
        p['geometry_method']='Extracted continuous filled cross-section from the PDF vector paths; '+('uniform scale calibrated to documented nominal height.' if known else f'uniform scale from printed 1:{scale_num:g} drawing.')+' No area or modulus fitting. Polylines approximate source outline; not original measured or manufacturing coordinates.'
        p['geometry_source']={'url':src(n)['url'],'locator':f'PDF page {n}','source_sha256':sha,'method':'PDF vector boundary; ordered line-segment starts','scale_mm_per_pdf_point':round(scale,8),'scale_basis':'nominal height' if known else f'printed 1:{scale_num:g}','area_difference_percent':aerr}
        p.pop('geometry_calibration',None)
        p['source_observations']=[dict(url=src(n)['url'],locator=f'PDF page {n}',properties=o,description='Published values in the 2013 catalogue, independently compared to the digitized polygon. Other sources may describe variants; original reported numbers are retained.')]
        if not any(s['url']==src(n)['url'] for s in p['sources']):p['sources'].append(src(n))
        else:
            for s in p['sources']:
                if s['url']==src(n)['url'] and 'Digitized outline' not in s['roles']:s['roles'].append('Digitized outline')
        # Earlier reported values remain primary. Fill previously missing values only if geometry fits them.
        for k,v in o.items():
            if v>0 and k not in p['properties']:
                if k=='z_reported' or k not in calc or abs(calc[k]/v-1)<=.08:
                    p['properties'][k]=v
        print(id,n,len(pts),'area Δ',aerr)
    ps=[p for p in ps if p['id'] not in {v[0] for v in new.values()} or p.get('geometry_points')]
    (DATA/'profiles.json').write_text(json.dumps(ps,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
