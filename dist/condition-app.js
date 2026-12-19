'use strict';
// Condition catalogue is separate from nominal rolled sections.
const conditionData=window.RAIL_CONDITIONS;
const usageRows=profiles.flatMap(p=>p.usage.map(u=>({p,...u})));
const evidenceOptions=[...new Set(usageRows.map(u=>u.evidence))].sort();
evidenceOptions.forEach(x=>el('networkEvidence').add(new Option(x,x)));
function renderNetworks(){
 const q=el('networkSearch').value.trim().toLowerCase(),e=el('networkEvidence').value;
 const rows=usageRows.filter(u=>(!e||u.evidence===e)&&(!q||[u.p.name,...u.p.aliases,u.railway,u.country,u.context,u.evidence,u.date].join(' ').toLowerCase().includes(q))).sort((a,b)=>a.railway.localeCompare(b.railway)||a.p.name.localeCompare(b.p.name));
 el('networkCount').textContent=rows.length+' usage records · '+new Set(rows.map(u=>u.railway)).size+' named networks / organisations';
 el('networkRecords').innerHTML=rows.length?'<table class="data-table network-table"><thead><tr><th>Network / organisation</th><th>Rail section</th><th>Evidence</th><th>Context & source</th></tr></thead><tbody>'+rows.map(u=>'<tr><td><strong>'+esc(u.railway)+'</strong><small>'+esc(u.country)+'</small></td><td><button class="profile-open" data-profile="'+u.p.id+'">'+esc(u.p.name)+'</button></td><td><span class="tag '+(u.evidence.includes('Historical')?'amber':'blue')+'">'+esc(u.evidence)+'</span><small>'+esc(u.date||'Date not recorded')+'</small></td><td>'+esc(u.context)+'<br><a target="_blank" rel="noopener noreferrer" href="'+esc(u.source_url)+'">Source ↗</a><small>Axle / wheel: '+esc(u.axle_type||'Not established')+'</small></td></tr>').join('')+'</tbody></table>':'<p class="empty">No matching evidence records.</p>';
}
el('networkSearch').addEventListener('input',renderNetworks);el('networkEvidence').addEventListener('change',renderNetworks);renderNetworks();
function conditionSource(id){const s=conditionData.sources[id];return '<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title)+' ↗</a>';}
el('wearStudies').innerHTML=conditionData.case_studies.map(s=>'<article class="study-card"><span class="tag blue">'+esc(s.kind)+'</span><h4>'+esc(s.title)+'</h4><p class="tiny-note">'+esc(s.network)+'</p><p>'+esc(s.description)+'</p>'+conditionSource(s.source)+(s.profile_ids.length?'<div class="study-links">'+s.profile_ids.map(id=>'<button class="text-btn" data-profile="'+id+'">'+esc(byId.get(id)?.name)+'</button>').join('')+'</div>':'')+'</article>').join('');
[...new Set(conditionData.records.map(c=>c.category))].sort().forEach(x=>el('defectCategory').add(new Option(x,x)));
function renderDefects(){
 const q=el('defectSearch').value.trim().toLowerCase(),cat=el('defectCategory').value;
 const rs=conditionData.records.filter(c=>(!cat||cat===c.category)&&(!q||[c.name,c.description,c.location,c.category,c.representation].join(' ').toLowerCase().includes(q)));
 el('defectCards').innerHTML=rs.length?rs.map(c=>'<article class="defect-card"><span class="tag '+(c.model?'teal':'gray')+'">'+esc(c.category)+'</span><h4>'+esc(c.name)+'</h4><p class="defect-location">'+esc(c.location)+'</p><p>'+esc(c.description)+'</p><div class="representation">'+esc(c.representation)+'</div>'+(c.model?'<button class="outline-btn" data-wear-preset="'+c.model+'">Explore synthetic model</button>':'')+'<details><summary>Evidence sources</summary><div class="condition-sources">'+c.evidence.map(conditionSource).join('')+'</div></details></article>').join(''):'<p class="empty">No matching conditions.</p>';
}
el('defectSearch').addEventListener('input',renderDefects);el('defectCategory').addEventListener('change',renderDefects);renderDefects();
// Wear model uses ordinary material-removal polygon clipping. Section-property calculation
// is the same centroidal area-integration convention as the Python build.
const wearProfiles=profiles.filter(p=>p.family==='Flat bottom'&&p.points&&p.model&&p.height>=90&&p.head>p.web+24);
wearProfiles.sort((a,b)=>a.name.localeCompare(b.name,undefined,{numeric:true})).forEach(p=>el('wearRail').add(new Option(p.name,p.id)));
el('wearRail').value=wearProfiles.some(p=>p.id==='60e1')?'60e1':wearProfiles[0].id;
const clip=(pts,inside,intersect)=>{
 const out=[];for(let i=0;i<pts.length;i++){
  const a=pts[(i+pts.length-1)%pts.length],b=pts[i],ia=inside(a),ib=inside(b);
  if(ib!==ia)out.push(intersect(a,b));if(ib)out.push(b);
 }
 return out.filter((p,i)=>i===0||Math.hypot(p[0]-out[i-1][0],p[1]-out[i-1][1])>1e-8);
};
function props(pts){
 let cr=0,mx=0,my=0,ix=0,iy=0,ixy=0;
 for(let i=0;i<pts.length;i++){const [x,y]=pts[i],[u,v]=pts[(i+1)%pts.length],a=x*v-u*y;cr+=a;mx+=(x+u)*a;my+=(y+v)*a;ix+=(y*y+y*v+v*v)*a;iy+=(x*x+x*u+u*u)*a;ixy+=(2*x*y+x*v+u*y+2*u*v)*a;}
 const sign=cr>0?1:-1,A=sign*cr/2,cx=sign*mx/(6*A),cy=sign*my/(6*A),Ixx=sign*ix/12-A*cy**2,Iyy=sign*iy/12-A*cx**2;
 const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);
 return {area:A/100,mass:A*.00785,ixx:Ixx/1e4,iyy:Iyy/1e4,zhead:Ixx/(Math.max(...ys)-cy)/1000,zbase:Ixx/(cy-Math.min(...ys))/1000,zleft:Iyy/(cx-Math.min(...xs))/1000,zright:Iyy/(Math.max(...xs)-cx)/1000,centroid:cy,centroid_x:cx,ixy:(sign*ixy/24-A*cx*cy)/1e4};
}
let activeWear=null;
function wearModel(p,v,g,side){
 let out=p.points.map(q=>q.slice()), top=p.height-v;
 if(v>0)out=clip(out,q=>q[1]<=top,(a,b)=>{const t=(top-a[1])/(b[1]-a[1]);return [a[0]+t*(b[0]-a[0]),top];});
 // The gauge clip is confined above the head-web transition. The cut never alters
 // the foot or web. Intersection with the head cut is at the vertical trim boundary.
 const cutoff=p.height-p.model[0]-5, sign=side==='left'?-1:1;
 const headExtent=Math.max(...p.points.filter(q=>q[1]>cutoff).map(q=>sign*q[0])),limit=headExtent-g;
 if(g>0)out=clip(out,q=>q[1]<=cutoff||sign*q[0]<=limit,(a,b)=>{
  const x=sign*limit,t=(x-a[0])/(b[0]-a[0]);
  if(t>=0&&t<=1){const y=a[1]+t*(b[1]-a[1]);if(y>=cutoff-1e-7)return [x,y];}
  const u=(cutoff-a[1])/(b[1]-a[1]);return [a[0]+u*(b[0]-a[0]),cutoff];
 });
 return out.map(q=>q.map(x=>+x.toFixed(5)));
}
function updateWear(){
 const p=byId.get(el('wearRail').value),v=+el('verticalLoss').value,g=+el('gaugeLoss').value,side=el('wearSide').value;
 if(!p)return;
 const points=wearModel(p,v,g,side),original=props(p.points),remaining=props(points);
 activeWear={type:'synthetic material removal',source_profile_id:p.id,source_profile_name:p.name,source_model:p.geometry_status,axes:'mm, x across foot; y above foot; gauge side selected',vertical_loss_mm:v,gauge_side_loss_mm:g,gauge_side:side,disclaimer:conditionData.disclaimer,source_urls:p.sources.map(s=>s.url),nominal:original,remaining,points};
 el('verticalValue').textContent=fmt(v,1)+' mm';el('gaugeValue').textContent=fmt(g,1)+' mm';
 const B=p.foot,H=p.height,wearPath=path({points}),nomPath=path(p),cx=remaining.centroid_x,cy=remaining.centroid;
 el('wearDiagram').innerHTML='<svg viewBox="'+[-B/2-22,-H-12,B+44,H+24].join(' ')+'" role="img" aria-label="'+esc(p.name)+' nominal and synthetic worn section overlay"><path d="M'+(-B/2-12)+' 0 H'+(B/2+12)+' M0 '+(-H-8)+' V7" stroke="#95acb9" stroke-width=".65" stroke-dasharray="3 3"/><path d="'+nomPath+'" fill="#a8c1d1" stroke="#7c9eaf" stroke-width=".85" stroke-dasharray="2 1" fill-opacity=".75"/><path d="'+wearPath+'" fill="#6cc4b6" stroke="#13796c" stroke-width="1" fill-opacity=".85"/><circle cx="'+cx+'" cy="'+(-cy)+'" r="1.9" fill="#125b51"/></svg>';
 const fields=[['area','Area','cm²'],['mass','Mass / metre','kg/m'],['ixx','Ixx','cm⁴'],['iyy','Iyy','cm⁴'],['zhead','Zhead','cm³'],['zbase','Zbase','cm³'],['zleft','Zleft','cm³'],['zright','Zright','cm³'],['centroid','Centroid y','mm']];
 el('wearProperties').innerHTML='<table class="data-table properties-table"><thead><tr><th>Model property</th><th>Nominal</th><th>Remaining</th><th>Change</th></tr></thead><tbody>'+fields.map(([k,label,u])=>{const change=(remaining[k]-original[k])/original[k]*100;return '<tr><td>'+label+' <small>'+u+'</small></td><td>'+fmt(original[k])+'</td><td>'+fmt(remaining[k])+'</td><td>'+((change>0?'+':'')+fmt(change,1))+'%</td></tr>';}).join('')+'</tbody></table>';
}
function setPreset(s){el('wearPreset').value=s;el('verticalLoss').value=s==='vertical'||s==='combined'?4:0;el('gaugeLoss').value=s==='gauge'||s==='combined'?4:0;updateWear();}
el('wearPreset').addEventListener('change',()=>setPreset(el('wearPreset').value));
['wearRail','verticalLoss','gaugeLoss','wearSide'].forEach(id=>el(id).addEventListener(id.endsWith('Loss')?'input':'change',()=>{if(id.endsWith('Loss')){const v=+el('verticalLoss').value,g=+el('gaugeLoss').value;el('wearPreset').value=v&&g?'combined':v?'vertical':g?'gauge':'none';}updateWear();}));
document.addEventListener('click',e=>{
 const jump=e.target.closest('[data-wear]');if(jump&&wearProfiles.some(p=>p.id===jump.dataset.wear)){closeDlg(el('profileDialog'));el('wearRail').value=jump.dataset.wear;updateWear();location.hash='condition';}
 const preset=e.target.closest('[data-wear-preset]');if(preset){setPreset(preset.dataset.wearPreset);el('wearRail').scrollIntoView({behavior:'smooth',block:'center'});}
});
function downloadText(title,body,type){const url=URL.createObjectURL(new Blob([body],{type})),a=document.createElement('a');a.href=url;a.download=title;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function wearFilename(ext){return activeWear.source_profile_id+'-synthetic-wear-'+activeWear.vertical_loss_mm+'v-'+activeWear.gauge_side_loss_mm+'g-'+activeWear.gauge_side+'-REFERENCE-ONLY.'+ext;}
el('wearCsv').addEventListener('click',()=>{const w=activeWear,pts=w.points;downloadText(wearFilename('csv'),'x_mm,y_mm,geometry_status,source_profile_id,vertical_loss_mm,gauge_side_loss_mm,gauge_side\n'+[...pts,pts[0]].map(q=>q.concat(['SYNTHETIC_REFERENCE_ONLY',w.source_profile_id,w.vertical_loss_mm,w.gauge_side_loss_mm,w.gauge_side]).join(',')).join('\n'),'text/csv');});
el('wearJson').addEventListener('click',()=>downloadText(wearFilename('json'),JSON.stringify(activeWear,null,2),'application/json'));
el('wearDxf').addEventListener('click',()=>{const pts=activeWear.points,pairs=[[0,'SECTION'],[2,'HEADER'],[9,'$ACADVER'],[1,'AC1015'],[9,'$INSUNITS'],[70,4],[0,'ENDSEC'],[0,'SECTION'],[2,'ENTITIES'],[0,'LWPOLYLINE'],[100,'AcDbEntity'],[8,'SYNTHETIC_REFERENCE_ONLY'],[100,'AcDbPolyline'],[90,pts.length],[70,1]];pts.forEach(([x,y])=>pairs.push([10,x],[20,y]));pairs.push([0,'ENDSEC'],[0,'EOF']);downloadText(wearFilename('dxf'),pairs.map(p=>p.join('\n')).join('\n')+'\n','application/dxf');});
updateWear();
// Expose calculation functions for deterministic offline testing (no backend).
window.RAIL_WEAR_MODEL={wearModel,props};

// External-source register: no raw third-party trace is silently mirrored.
const dataSources=window.RAIL_DATASETS.records;
el('datasetRecords').innerHTML=dataSources.map(d=>'<article class="dataset-card"><span class="tag '+(d.status.includes('Original file')||d.status==='Open source archive'?'teal':'blue')+'">'+esc(d.status)+'</span><h4>'+esc(d.title)+'</h4><p class="tiny-note">'+esc(d.organisation)+' · '+esc(d.country)+'</p><p><strong>'+esc(d.type)+'</strong></p><p>'+esc(d.scope)+'</p><p class="tiny-note"><strong>File:</strong> '+esc(d.file)+(d.point_count?' · '+d.point_count+' points':'')+'</p><p class="tiny-note"><strong>Rights:</strong> '+esc(d.rights)+'</p><details><summary>Public-source availability</summary><p>'+esc(d.next_step)+'</p>'+(d.sha256?'<p class="tiny-note">SHA-256: '+esc(d.sha256)+'</p>':'')+'</details><div class="download-row"><a class="outline-btn" href="'+esc(d.source_url)+'" target="_blank" rel="noopener noreferrer">Original source</a>'+(d.download_url?'<a class="primary" href="'+esc(d.download_url)+'" target="_blank" rel="noopener noreferrer">Source download</a>':'')+'</div></article>').join('');
// File parser deliberately accepts only rows containing exactly two finite numbers.
// No geometry closure, registration, or fabricated foot/web; keep trace on device.
let trace=null;
function parseTrace(text){
 const num='[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[eE][+-]?\\d+)?';
 const pattern=new RegExp('^\\s*('+num+')[,;\\t ]+('+num+')\\s*$');
 const pts=text.split(/\r?\n/).map(l=>l.match(pattern)).filter(Boolean).map(m=>[Number(m[1]),Number(m[2])]).filter(p=>p.every(Number.isFinite));
 if(pts.length<3)throw new Error('No usable two-column coordinate trace found. Export numeric millimetre columns as a text or CSV file first.');
 if(pts.length>100000)throw new Error('File contains over 100,000 points; split into individual transverse traces first.');
 return pts;
}
function renderTrace(){
 if(!trace)return;
 const pts=trace.points, sg=el('traceAxis').value==='down'?1:-1;
 const x=pts.map(p=>p[0]),y=pts.map(p=>p[1]*sg);
 const lo=Math.min(...x),hi=Math.max(...x),bottom=Math.min(...y),top=Math.max(...y),pad=Math.max(2,(hi-lo)*.075);
 if(hi===lo||top===bottom){el('traceStatus').textContent='Trace has no two-dimensional extent.';return;}
 const path=pts.map((p,i)=>(i?'L':'M')+p[0]+','+(p[1]*sg)).join(' ');
 const d=el('traceDiagram');d.hidden=false;
 d.innerHTML='<svg viewBox="'+[lo-pad,bottom-pad,hi-lo+2*pad,top-bottom+2*pad].join(' ')+'" role="img" aria-label="User imported coordinate trace, unclosed and in its original reference frame"><rect x="'+(lo-pad)+'" y="'+(bottom-pad)+'" width="'+(hi-lo+2*pad)+'" height="'+(top-bottom+2*pad)+'" fill="#edf4f8"/><path d="'+path+'" fill="none" stroke="#176b98" stroke-width=".7" stroke-linejoin="round"/></svg>';
 el('traceStatus').textContent=trace.name+' · '+pts.length.toLocaleString()+' numeric points · lateral extent '+fmt(hi-lo)+' mm · vertical extent '+fmt(top-bottom)+' mm. Trace only; no full-section properties.';
}
el('traceAxis').addEventListener('change',renderTrace);
el('traceFile').addEventListener('change',async e=>{
 const file=e.target.files[0];if(!file)return;
 try{if(file.size>8*1024*1024)throw new Error('Choose an individual coordinate file under 8 MB.');trace={name:file.name,points:parseTrace(await file.text())};renderTrace();}
 catch(err){trace=null;el('traceDiagram').hidden=true;el('traceStatus').textContent=err.message;}
});
const research=window.RAIL_TRACES;
const plotT=research.traces;
function paperPlot(){
 const plot=(t,c)=>'<path d="'+t.points.map(([x,y],i)=>(i?'L':'M')+x+','+(-y)).join(' ')+'" fill="none" stroke="'+c+'" stroke-width=".24" stroke-linejoin="round"/>';
 const grid=Array.from({length:9},(_,i)=>i*5-5).map(x=>'<path d="M'+x+' -2V29" stroke="#c8dce5" stroke-width=".08"/><text x="'+x+'" y="31" font-size="1.4" text-anchor="middle" fill="#526b7b">'+x+'</text>').join('')+Array.from({length:6},(_,i)=>i*5).map(y=>'<path d="M-8 '+y+'H38" stroke="#c8dce5" stroke-width=".08"/><text x="-8.8" y="'+(y+.5)+'" font-size="1.4" text-anchor="end" fill="#526b7b">'+(-y)+'</text>').join('');
 return '<svg viewBox="-13 -4 54 38" role="img" aria-label="Plot-digitized nominal and worn UIC54 railhead, graph coordinates in millimetres">'+grid+plot(plotT[0],'#176b98')+plot(plotT[1],'#b46b16')+'<text x="15" y="33.5" text-anchor="middle" font-size="1.5" fill="#526b7b">x (mm)</text><text x="-12" y="13" font-size="1.5" text-anchor="middle" transform="rotate(-90 -12 13)" fill="#526b7b">y (mm)</text></svg>';
}
el('paperExtracts').innerHTML='<article class="dataset-card"><span class="tag teal">Plot digitization · partial trace</span><h4>UIC54 railhead: new and measured worn (h = 1.2 mm)</h4><p>Meghoe et al. · Figure 7. Plot segments reconstructed in the paper’s coordinate frame, not raw measurement coordinates.</p><div class="wear-diagram">'+paperPlot()+'</div><div class="legend"><span><i style="background:#176b98"></i>New UIC54</span><span><i style="background:#b46b16"></i>Measured worn (plot-derived)</span></div><div class="download-row">'+plotT.map(t=>'<a class="outline-btn" href="trace-downloads/'+t.id+'.csv" download>'+esc(t.id.includes('worn')?'Worn trace CSV':'New trace CSV')+'</a>').join('')+'<a href="'+esc(plotT[0].source)+'" target="_blank" rel="noopener">Original figure ↗</a></div><p class="tiny-note">Open railhead only; no whole-section modulus.</p></article><article class="dataset-card"><span class="tag blue">Published numeric data</span><h4>FRA measured railhead wear and area</h4><p>Three test specimens, converted from inches and square inches to metric.</p><div class="table-wrap"><table class="data-table"><thead><tr><th>Specimen</th><th>W1 mm</th><th>W2 mm</th><th>Third mm</th><th>Head cm²</th></tr></thead><tbody>'+research.fra.rows.map(r=>'<tr><td><strong>'+esc(r.specimen)+'</strong><small>'+esc(r.description)+'</small></td><td>'+fmt(r.w1_mm,3)+'</td><td>'+fmt(r.w2_mm,3)+'</td><td>'+fmt(r.third_wear_mm,3)+'</td><td>'+fmt(r.head_area_cm2,3)+'</td></tr>').join('')+'</tbody></table></div><p class="tiny-note">'+esc(research.fra.note)+'</p><div class="download-row"><a class="outline-btn" href="trace-downloads/fra.csv" download>Specimen data CSV</a><a href="'+esc(research.fra.source)+'" target="_blank" rel="noopener">Original table ↗</a></div></article><article class="dataset-card"><span class="tag blue">Published model parameters</span><h4>UIC54 empirical wear-fit coefficients</h4><p>All 12 coordinate-point fit parameters from Meghoe et al. Table 1.</p><details><summary>View fit coefficients</summary><div class="table-wrap"><table class="data-table"><thead><tr><th>Point</th><th>p1</th><th>q1</th><th>q2</th></tr></thead><tbody>'+research.coefficients.rows.map(r=>'<tr><td>'+esc(r.point)+'</td><td>'+r.p1+'</td><td>'+r.q1+'</td><td>'+r.q2+'</td></tr>').join('')+'</tbody></table></div></details><p class="tiny-note">'+esc(research.coefficients.note)+'</p><div class="download-row"><a class="outline-btn" href="trace-downloads/coefficients.csv" download>Coefficients CSV</a><a href="'+esc(research.coefficients.source)+'" target="_blank" rel="noopener">Original table ↗</a></div></article>';
