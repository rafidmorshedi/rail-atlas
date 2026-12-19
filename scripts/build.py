#!/usr/bin/env python3
"""Generate static catalogue and model files. Python standard library only."""
import csv, json, math, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
DATA=ROOT/'data'
def load():
    return json.loads((DATA/'profiles.json').read_text())
def bez(a,b,c,d,n=12):
    return [tuple((1-t)**3*a[j]+3*(1-t)**2*t*b[j]+3*(1-t)*t*t*c[j]+t**3*d[j] for j in (0,1)) for t in (i/n for i in range(1,n+1))]
def outline(p):
    # Dimensional reconstruction: no claim that the inferred spline radii are standard radii.
    H,B,C,W=p['height'],p['foot'],p['head'],p['web']; m=p['model']
    if p.get('geometry_points'): return p['geometry_points']
    if p.get('family')!='Flat bottom' or m is None: return None
    hd,fh,ed,tc=m
    b=B/2; c=C/2; w=W/2
    # base-to-head half section, with source dimensions and estimated tangency locations.
    # Optionally use a published outline point set in place of the model.
    if p.get('family')!='Flat bottom': return None
    y0=fh; y1=H-hd
    R=min(3,ed*.25); topc=tc/2
    crown= min(3.6, c*.10)
    pts=[(0,0),(b-R,0)]
    pts+=bez((b-R,0),(b-R*.35,0),(b,R*.35),(b,R),6)
    pts.append((b,ed-R))
    pts+=bez((b,ed-R),(b,ed),(b-R*.3,ed),(b-R,ed+R*.35),6)
    # rail-foot shoulder slopes, flowing into the web
    q=(b*.60,ed+(y0-ed)*.30); pts.append(q)
    z=(w*1.65,y0+(H*.027))
    pts.append((w*2.5,ed+(y0-ed)*.80))
    pts+=bez(pts[-1],(w*2.05,y0),(w*1.15,y0+H*.035),z,9)
    lo=y0+H*.105; hi=y1-H*.105
    if hi<=lo: lo=y0+(y1-y0)*.30; hi=y0+(y1-y0)*.70
    pts+=bez(z,(w*1.25,z[1]+H*.018),(w,lo-H*.015),(w,lo),10)
    pts.append((w,hi))
    # underside of head and fishing surface
    q=(w*1.45,y1-H*.025)
    pts+=bez((w,hi),(w,hi+H*.028),(w*1.15,q[1]-H*.012),q,10)
    head_outer_y=y1+hd*.39
    pts.append((w*2.4,y1+hd*.08))
    pts.append((c*.88,head_outer_y-hd*.11))
    pts+=bez(pts[-1],(c*.97,head_outer_y-hd*.08),(c,head_outer_y-hd*.035),(c,head_outer_y),8)
    side_y=H-hd*.30
    if side_y>head_outer_y: pts.append((c*.98,side_y))
    pts+=bez(pts[-1],(c*.96,H-hd*.14),(c*.82,H-crown),(max(topc,c*.55),H-crown*.57),10)
    pts+=bez(pts[-1],(max(topc,c*.55)*.75,H-crown*.18),(c*.22,H),(0,H),14)
    full=pts+[( -x,y) for x,y in reversed(pts[1:-1])]
    return [[round(x,4),round(y,4)] for x,y in full]
def properties(pts):
    cr=mx=my=ix=iy=ixy=0
    for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
        a=x*v-u*y; cr+=a; mx+=(x+u)*a; my+=(y+v)*a
        ix+=(y*y+y*v+v*v)*a; iy+=(x*x+x*u+u*u)*a
        ixy+=(2*x*y+x*v+u*y+2*u*v)*a
    sign=1 if cr>0 else -1
    A=sign*cr/2; cx=sign*mx/(6*A); cy=sign*my/(6*A)
    ixx=sign*ix/12-A*cy**2; iyy=sign*iy/12-A*cx**2
    l=min(x for x,y in pts); r=max(x for x,y in pts)
    bot=min(y for x,y in pts); top=max(y for x,y in pts)
    return dict(area=A/100,mass=A*.00785,ixx=ixx/1e4,iyy=iyy/1e4,zhead=ixx/(top-cy)/1000,zbase=ixx/(cy-bot)/1000,zy=iyy/max(r-cx,cx-l)/1000,zleft=iyy/(cx-l)/1000,zright=iyy/(r-cx)/1000,centroid=cy,centroid_x=cx,ixy=(sign*ixy/24-A*cx*cy)/1e4)
def dxf(pts,id):
    pairs=[(0,'SECTION'),(2,'HEADER'),(9,'$ACADVER'),(1,'AC1015'),(9,'$INSUNITS'),(70,4),(0,'ENDSEC'),(0,'SECTION'),(2,'ENTITIES'),(0,'LWPOLYLINE'),(100,'AcDbEntity'),(8,'REFERENCE_ONLY'),(100,'AcDbPolyline'),(90,len(pts)),(70,1)]
    for x,y in pts: pairs += [(10,x),(20,y)]
    pairs += [(0,'ENDSEC'),(0,'EOF')]
    return ''.join(f'{a}\n{b}\n' for a,b in pairs)
PROPERTY_KEYS=('mass','area','ixx','iyy','zhead','zbase','zy','zleft','zright','z_reported','centroid','centroid_x','ixy')

def build():
    ps=load(); out= DIST/'downloads'; out.mkdir(parents=True,exist_ok=True)
    for p in ps:
        pts=outline(p)
        p['geometry_status']=p.get('geometry_kind','Schematic reconstruction') if pts else ('Drawing / data only' if p['sources'] else 'Data not available')
        p['points']=pts
        if pts:
            p['calculated']={k:round(v,3) for k,v in properties(pts).items()}
            errors={k:round(100*(p['calculated'][k]-v)/v,2) for k,v in p['properties'].items() if k in p['calculated'] and isinstance(v,(int,float)) and v}
            p['difference_percent']=errors
            base=out/p['id']; base.mkdir(exist_ok=True)
            with (base/'coordinates-reference-only.csv').open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['x_mm','y_mm']);w.writerows(pts+[pts[0]])
            (base/'profile-reference-only.dxf').write_text(dxf(pts,p['id']))
            H=p['height']; lo=min(x for x,y in pts); hi=max(x for x,y in pts); path=' '.join(('M' if i==0 else 'L')+f'{x:.4f},{-y:.4f}' for i,(x,y) in enumerate(pts))+' Z'
            (base/'profile-reference-only.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{lo-8} {-H-8} {hi-lo+16} {H+16}"><title>{p["name"]} — reference outline; not for design</title><path d="{path}" fill="#d9e1e7" stroke="#173c52" stroke-width=".65"/></svg>')
            (base/'README.txt').write_text(f"{p['name']} — {p['geometry_status']}\nReference only. Not a manufacturing, rail-wheel contact, procurement or structural-design profile.\nCoordinates in millimetres, x across rail, y up from underside of foot. Boundary closed; orientation may vary.\nGeometry method: {p['geometry_method']}\nGeometry source: {json.dumps(p.get('geometry_source',{}),ensure_ascii=False)}\nSection properties are calculated from the closed outline, not certified.\nSources: "+'\n'.join(s['url'] for s in p['sources'])+'\n')
            with zipfile.ZipFile(base/'profile-package.zip','w',zipfile.ZIP_DEFLATED) as z:
                for fn in ['coordinates-reference-only.csv','profile-reference-only.dxf','profile-reference-only.svg','README.txt']: z.write(base/fn,fn)
        # Published value for the same axis/fibre takes priority.
        p['effective_properties']={k:p['properties'].get(k,p.get('calculated',{}).get(k)) for k in PROPERTY_KEYS}
        p['property_provenance']={k:('published' if k in p['properties'] else 'calculated' if k in p.get('calculated',{}) else 'unavailable') for k in PROPERTY_KEYS}
    (DIST/'catalog.json').write_text(json.dumps(ps,indent=2,ensure_ascii=False))
    (DIST/'catalog.js').write_text('window.RAIL_PROFILES = '+json.dumps(ps,ensure_ascii=False,separators=(',',':'))+';\n')
    with (DIST/'profiles.csv').open('w',newline='') as f:
        fields=['id','name','aliases','region','standard','family','height','foot','head','web',*PROPERTY_KEYS,'history_status','geometry_status','geometry_method','geometry_source','dimension_provenance','sources','usage']+[f'{k}_{suffix}' for k in PROPERTY_KEYS for suffix in ('origin','published','calculated')]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for p in ps:
            row={k:p.get(k) for k in fields};row.update(p['effective_properties']);row.update({f'{k}_origin':p['property_provenance'][k] for k in PROPERTY_KEYS});row.update({f'{k}_published':p['properties'].get(k) for k in PROPERTY_KEYS});row.update({f'{k}_calculated':p.get('calculated',{}).get(k) for k in PROPERTY_KEYS});row['geometry_source']=json.dumps(p.get('geometry_source',{}),ensure_ascii=False);row.update(aliases='; '.join(p['aliases']),sources='; '.join(s['url'] for s in p['sources']),usage='; '.join(u['railway'] for u in p['usage']))
            w.writerow({k:row.get(k) for k in fields})
    datasets=json.loads((DATA/'measurement-sources.json').read_text())
    (DIST/'measurement-sources.json').write_text(json.dumps(datasets,indent=2,ensure_ascii=False))
    (DIST/'measurement-sources.js').write_text('window.RAIL_DATASETS = '+json.dumps(datasets,ensure_ascii=False,separators=(',',':'))+';\n')
    condition=json.loads((DATA/'conditions.json').read_text())
    (DIST/'conditions.json').write_text(json.dumps(condition,indent=2,ensure_ascii=False))
    (DIST/'conditions.js').write_text('window.RAIL_CONDITIONS = '+json.dumps(condition,ensure_ascii=False,separators=(',',':'))+';\n')
    traces=json.loads((DATA/'digitized-traces.json').read_text())
    (DIST/'digitized-traces.json').write_text(json.dumps(traces,indent=2,ensure_ascii=False))
    (DIST/'digitized-traces.js').write_text('window.RAIL_TRACES = '+json.dumps(traces,ensure_ascii=False,separators=(',',':'))+';\n')
    trace_dir=DIST/'trace-downloads';trace_dir.mkdir(exist_ok=True)
    for t in traces['traces']:
        with (trace_dir/(t['id']+'.csv')).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['x_mm_plot_datum','y_mm_plot_datum']);w.writerows(t['points'])
    for key in ['coefficients','fra']:
        rows=traces[key]['rows']
        with (trace_dir/(key+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (DIST/'usage.csv').open('w',newline='') as f:
        fields=['profile_id','profile_name','railway','country','evidence','date','context','source_url','axle_type']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for p in ps:
            for u in p['usage']:w.writerow({k:v for k,v in dict(u,profile_id=p['id'],profile_name=p['name']).items() if k in fields})
    print(f'{len(ps)} profiles; {sum(bool(p["points"]) for p in ps)} CAD/CSV models; {sum(bool(p["usage"]) for p in ps)} usage-linked profiles.')
if __name__=='__main__':build()
