"""v0.3 schematic geometry migration: full-section principal dimensions only.
Do not rerun against later reviewed geometry. No scanned data is synthesized.
"""
from build import load,outline,properties,DATA
import json
ps=load()
def mirror(half):
    return half+[[-x,y] for x,y in reversed(half[1:-1])]
def symmetric(H,B,C,W,t,kind):
    b,c,w=B/2,C/2,W/2
    # Fractional depth and transition shape are inferred, never source-defined radii.
    if kind=='crane':
        f=min(.38*H,.22*H*t); h=min(.50*H,.37*H*t); edge=f*.48
    else:
        f=min(.32*H,.155*H*t); h=min(.51*H,.30*H*t); edge=f*.43
    if kind=='conductor':
        f=min(.30*H,.22*H*t);h=min(.53*H,.43*H*t);edge=f*.56
    # Full-web stock can have a head narrower than the web; transitions follow that envelope.
    s=min(b,max(w,b*.60)); q=w+(c-w)*.52
    return mirror([[0,0],[b,0],[b,edge],[s,edge+(f-edge)*.48],[w,f],
      [w,H-h],[q,H-h+h*.15],[c,H-h+h*.28],[c,H-h*.14],[c*.88,H],[0,H]])
def bull(H,B,C,W,t):
    b,c,w=B/2,C/2,W/2
    f=min(H*.42,H*.28*t);h=min(H*.48,H*.36*t)
    return mirror([[0,0],[b-2,0],[b,.05*H],[b,f*.70],[w,f],
     [w,H-h],[c,H-h+h*.23],[c,H-.05*H],[c*.84,H],[0,H]])
def groove(H,B,C,W,c1,c2,t):
    b,w=B/2,W/2; l=min(-c1/2-5,b+10-C);r=l+C
    g=l+c1; gap=min(C-c1-8,max(24,min(c2*.8,43)));g2=g+gap
    # C1/C2 are manufacturer datum spans, not actual groove clearance.
    d=min(36,H*.23);hd=min(H*.51,H*.32*t);hd=max(hd,d+7)
    f=min(H*.30,H*.17*t);e=.45*f
    return [[-b,0],[b,0],[b,e],[w+min(9,b-w),f*.78],[w,f],[w,H-hd],
        [r-6,H-hd+5],[r,H-14],[r,H-7],[g2+2,H-7],
        [g2,H-d+5],[g2-3,H-d],[g+3,H-d],[g,H-8],[g-3,H-2],
        [l+6,H],[l,H-5],[l,H-19],[l+4,H-hd+6],[-w,H-hd],[-w,f],[-w-min(9,b-w),f*.78],[-b,e]]
def tongue(H,B,C,W,t):
    b,c,w=B/2,C/2,W/2; off=-min(15,(B-C)*.22)
    f=min(.36*H,.24*H*t);hd=min(.54*H,.37*H*t);e=.48*f
    return [[-b,0],[b,0],[b,e],[off+w+7,f*.8],[off+w,f],
      [off+w,H-hd],[off+c,H-hd+6],[off+c,H-4],[off+c-4,H],
      [off-c+4,H],[off-c,H-4],[off-c,H-hd+6],[off-w,H-hd],[off-w,f],[off-w-7,f*.8],[-b,e]]
def check(H,B,C,W,t):
    # 33C1-like asymmetric guard cross-section. Infer only for documented SBB Radlenker.
    b=B/2; f=min(.30*H,.17*H*t); h=min(.57*H,.37*H*t)
    return [[-b,0],[b,0],[b,f],[0,f],[0,H-h],[C-b-4,H-h],
      [C-b,H-h+4],[C-b,H-8],[C-b-4,H-5],[-b+4,H],[-b,H-4]]
n=0
for p in ps:
    if outline(p):continue
    H,B,C,W=[p.get(k) for k in ('height','foot','head','web')]
    if not all(v and v>0 for v in (H,B,C,W)):continue
    family=p['family']; klass='principal-dimension faceted I-section'
    if family=='Grooved tram':
        dims=list(p['extra_dimensions'].values())
        if len(dims)!=2:continue
        gen=lambda t:groove(H,B,C,W,*dims,t); klass='grooved running-head/lip schematic; groove clearance, depth and offset are inferred, not manufacturer datum spans'
    elif family=='Bullhead':
        gen=lambda t:bull(H,B,C,W,t); klass='symmetric bullhead schematic'
    elif family=='Switch / tongue':
        gen=lambda t:tongue(H,B,C,W,t); klass='asymmetric unmachined switch-stock schematic; head/web offset inferred'
    elif p['id']=='sbb-radlenker':
        gen=lambda t:check(H,B,C,W,t);klass='asymmetric guard schematic; arm and web transitions inferred'
    elif family in ('Flat bottom','Light / industrial','Crane / industrial','Conductor / third rail','Thick-web turnout','Crossing / full web'):
        kind='crane' if p['id'].startswith('a') and family=='Crane / industrial' else 'conductor' if family=='Conductor / third rail' else 'flat'
        gen=lambda t:symmetric(H,B,C,W,t,kind)
        if family=='Crossing / full web':klass='full-web stock schematic; head narrower than web'
        elif family=='Crane / industrial':klass='crane rail schematic'
        elif family=='Conductor / third rail':klass='steel conductor section schematic'
    else:continue
    # Published mass/area informs an otherwise unknown head/foot depth. This is a
    # calibration, not independent verification; never overwrite source attributes.
    area=p['properties'].get('area') or (p['properties'].get('mass',0)/.785)
    if area:
        ts=[.65+i*.015 for i in range(101)]
        t=min(ts,key=lambda t:abs(properties(gen(t))['area']-area))
    else:t=1
    pts=gen(t)
    p['geometry_points']=[[round(x,4),round(y,4)] for x,y in pts]
    p['geometry_method']='Principal-dimension schematic: '+klass+'. Published height, head/foot widths and web thickness constrain the envelope; remaining transitions are estimated. '+('Head/foot depth selected using published area or nominal mass as a calibration target; matching area is not independent validation. ' if area else '')+'Not measured, exact, or suitable for engineering design.'
    p['geometry_calibration']='Published area/mass used to inform estimated depth' if area else 'Principal dimensions only'
    n+=1
(DATA/'profiles.json').write_text(json.dumps(ps,indent=2,ensure_ascii=False)+'\n')
print('Added',n,'approximate full-section polygons')
