from build import load,outline,properties
import math
ps=load()
seen=set()
for p in ps:
    assert p['id'] not in seen and p['id']
    seen.add(p['id'])
    assert all(p.get(k) is None or (math.isfinite(p[k]) and p[k]>0) for k in ('height','foot','head','web'))
    assert p['sources'] and p['standard']
    assert all(s['url'].startswith('https://') and s['title'] and s['roles'] for s in p['sources'])
    assert all(u['source_url'].startswith('https://') and u['evidence'] for u in p['usage'])
    assert all(math.isfinite(v) and v>0 for v in p['properties'].values())
    points=outline(p)
    if points:
        assert len(points)>=8
        assert abs(max(y for x,y in points)-p['height'])<.01
        assert min(y for x,y in points)==0
        bottom=[x for x,y in points if y<=(3 if p.get('geometry_kind') else 0)]
        assert len(bottom)>=2 and abs(max(bottom)-min(bottom)-p['foot'])<max(7,.07*p['foot']), p['id']
        if not p.get('geometry_kind'):assert max(x for x,y in points)-min(x for x,y in points)<=max(p['head'],p['foot'])+15, p['id']
        else:assert p['geometry_source']['url'].startswith('https://') and p['dimension_provenance']
        prop=properties(points)
        assert prop['area']>0 and prop['ixx']>0 and prop['iyy']>0 and prop['zhead']>0 and prop['zbase']>0
        # self-intersection check, excluding adjacent sides
        def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        edges=list(zip(points,points[1:]+points[:1]))
        for i,(a,b) in enumerate(edges):
            for j,(c,d) in enumerate(edges[i+2:],i+2):
                if i==0 and j==len(edges)-1:continue
                assert not (orient(a,b,c)*orient(a,b,d)<-1e-8 and orient(c,d,a)*orient(c,d,b)<-1e-8), (p['id'],i,j)
print(f'Validated {len(ps)} unique records, source links, geometry envelopes and polygon integrity')
from build import DATA
import json
c=json.loads((DATA/'conditions.json').read_text())
source_ids=set(c['sources'])
assert len({r['id'] for r in c['records']})==len(c['records'])
assert all(set(r['evidence'])<=source_ids and r['evidence'] for r in c['records'])
assert all(s['url'].startswith('https://') for s in c['sources'].values())
assert all(set(s['profile_ids'])<=seen and s['source'] in source_ids for s in c['case_studies'])
print(f"Validated {len(c['records'])} condition records and {len(c['case_studies'])} research cases")
# Independently checked analytic rectangle: 20 mm x 40 mm.
box=[[-10,0],[10,0],[10,40],[-10,40]]
expected=dict(area=8,mass=6.28,centroid=20,centroid_x=0,
              ixx=20*40**3/12/1e4,iyy=40*20**3/12/1e4,
              zhead=20*40**3/12/20/1000,zbase=20*40**3/12/20/1000,
              zleft=40*20**3/12/10/1000,zright=40*20**3/12/10/1000)
for pts in (box,list(reversed(box)),[[x+10,y+20] for x,y in box]):
    for k,v in expected.items():
        if k in ('centroid','centroid_x') and pts[0] in [[0,20]]:continue
        assert math.isclose(properties(pts)[k],v,rel_tol=1e-9,abs_tol=1e-9),(k,properties(pts)[k],v)
d=json.loads((DATA/'measurement-sources.json').read_text())
assert len({r['id'] for r in d['records']})==len(d['records'])
assert all(r['source_url'].startswith('https://') and r['rights'] and r['scope'] for r in d['records'])
assert all(r.get('download_url','https://').startswith('https://') for r in d['records'])
print(f"Validated analytical rectangle, reverse orientation, translation and {len(d['records'])} measurement-source records.")
