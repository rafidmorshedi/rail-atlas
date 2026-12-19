"""Research extraction from locally downloaded source PDFs (not redistributed).
Usage: python scripts/digitize_papers.py /path/to/tram.pdf /path/to/twente.pdf
Optional dependencies: pymupdf, numpy, scipy, contourpy.
"""
import sys,json,hashlib
from pathlib import Path
import fitz,numpy as np,contourpy
from scipy.ndimage import label
from build import DATA, load, properties
TRAM='https://hawthorntramdepot.org.au/downloads/bellcord/bc-039.pdf#page=4'
TWENTE='https://ris.utwente.nl/ws/portalfiles/portal/117750470/Meghoe2019rail.pdf#page=11'
FRA='https://railroads.dot.gov/sites/fra.dot.gov/files/2022-11/Expansion%20Rail%20Flaw%20Library%20TTC.pdf#page=3'
def rdp(pts,eps):
    if len(pts)<3:return pts
    a,b=pts[0],pts[-1];v=b-a;den=np.linalg.norm(v)
    d=np.abs(v[0]*(a[1]-pts[:,1])-v[1]*(a[0]-pts[:,0]))/den if den else np.linalg.norm(pts-a,axis=1)
    i=d.argmax()
    if d[i]<=eps:return np.array([a,b])
    return np.vstack([rdp(pts[:i+1],eps)[:-1],rdp(pts[i:],eps)])
def tram():
    ps=load(); d=fitz.open(sys.argv[1]);page=d[3];sha=hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()
    # Figure crops expressed in 1.7x rendered page pixels. First excludes touching dimension rule above crown.
    for id,box,H,B in [('bhp-melbourne-grooved',(598,198,862,463),165,165),('ri57a-r10',(612,701,856,924),130,150)]:
        p=next(p for p in ps if p['id']==id)
        clip=fitz.Rect(*(q/1.7 for q in box)); pix=page.get_pixmap(matrix=fitz.Matrix(5,5),clip=clip,colorspace=fitz.csGRAY,alpha=False)
        a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
        labels,n=label(a<95);ct=np.bincount(labels.ravel());ct[0]=0;mask=labels==ct.argmax()
        # Pad before contour tracing to close a crop that touches the crown.
        contours=contourpy.contour_generator(z=np.pad(mask.astype(float),1)).lines(.5)
        raw=max(contours,key=len);raw=rdp(raw,.75)
        ymin,ymax=min(raw[:,1]),max(raw[:,1]);xmin,xmax=min(raw[:,0]),max(raw[:,0])
        sx=B/(xmax-xmin);sy=H/(ymax-ymin)
        ctr=(xmin+xmax)/2
        pts=[[round((x-ctr)*sx,4),round((ymax-y)*sy,4)] for x,y in raw[:-1]]
        p['geometry_points']=pts;p['geometry_kind']='Raster drawing digitization'
        p['geometry_method']='Traced largest dark silhouette from the museum figure, cropped to exclude dimension rules. Independent horizontal and vertical scale from printed foot width and height. Pixel boundary approximation, not measured or official CAD.'
        p['geometry_source']=dict(url=TRAM,locator='PDF page 4',source_sha256=sha,method='Rendered at 5 px/PDF point, threshold 95/255, boundary simplified at 0.75 px',scale_basis='printed width and height',mm_per_raster_pixel_x=round(sx,7),mm_per_raster_pixel_y=round(sy,7))
        p['dimension_provenance']='Nominal height and foot width from dimensioned museum figure.'
        p.pop('geometry_calibration',None)
        for s in p['sources']:
            if s['url']==TRAM and 'Digitized outline' not in s['roles']:s['roles'].append('Digitized outline')
        if id=='ri57a-r10':p['notes']+=' Geometry is from the museum RI57A illustration; the R10 detail is not independently confirmed by this figure.'
        print(id,len(pts),properties(pts))
    (DATA/'profiles.json').write_text(json.dumps(ps,indent=2,ensure_ascii=False)+'\n')
def research():
    d=fitz.open(sys.argv[2]);ds=d[10].get_drawings();sha=hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()
    traces=[]
    for id,name,inds in [('uic54-new','New UIC54 railhead (plotted reference)',range(37,752)),('uic54-worn-h1-2','Measured UIC54 railhead, h = 1.2 mm (plot-derived)',range(752,1655))]:
        points=[]
        for i in inds:
            r=ds[i]['rect'];x=(r.x0+r.x1)/2;y=(r.y0+r.y1)/2
            points.append([round((x-190.895)/4.589,3),round((475.235-y)/4.512,3)])
        if points[0][0]>points[-1][0]:points.reverse()
        traces.append(dict(id=id,name=name,points=points,source=TWENTE,locator='Figure 7, PDF page 11',sha256=sha,kind='Partial railhead plot digitization',axes='x,y in mm, as plotted; y upward; graph datum, not rail foot',method='Center of each original PDF vector line segment, calibrated using labeled x and y ticks. Dashed curve represented by reconstructed plot samples. Not original measurements; no closure.'))
    coeff=[[.07192,.01395,.447],[2450,21620,18950],[43430,70580,19400],[276400,213400,35980],[206200,132300,19040],[50260,35080,4046],[133300,130400,17260],[6343,75680,44550],[48910,36850,4180],[291500,242700,27880],[73060,93440,12750],[25930,71090,36650]]
    fra=[]
    for id,description,w1,w2,w3,a in [('N5a','High rail, normal/minimal wear',-.001,.034,.025,4.76),('S5a','Low rail, surface damage',.171,-.008,-.008,4.46),('W1a','High rail, curve/gauge-face wear',.133,.376,.340,4.18)]:
        fra.append(dict(specimen=id,description=description,w1_in=w1,w2_in=w2,third_wear_in=w3,head_area_in2=a,w1_mm=round(w1*25.4,4),w2_mm=round(w2*25.4,4),third_wear_mm=round(w3*25.4,4),head_area_cm2=round(a*6.4516,4)))
    out=dict(traces=traces,coefficients=dict(source=TWENTE.split('#')[0]+'#page=12',locator='Table 1, PDF page 12',rows=[dict(point=f'r{i}',p1=a,q1=b,q2=c) for i,(a,b,c) in enumerate(coeff,1)],note='Published fit coefficients, not raw measurement coordinates. Equation (12) gives normal distance d_r = p1*h / (h² + q1*h + q2). Fit to 1,200 profiles measured with UFM120 on the Weesp–Almere corridor, right-hand curves with 1,000–4,000 m radii; validated on a separate 900 profiles on left-hand curves. Only the plotted example traces were digitized; individual raw measurements are not available here.'),fra=dict(source=FRA,locator='Table 1, PDF page 3',rows=fra,note='Measured head wear and head area, not full section geometry. The table repeats W2 in its third wear column; the narrative identifies W1, W2 and W3. Negative values retained as printed. Figure 1 curves overlap and cannot be unambiguously assigned to specimens; no trace invented.'))
    (DATA/'digitized-traces.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(t['id'],len(t['points']),t['points'][0],t['points'][-1]) for t in traces])
if __name__=='__main__':tram();research()
