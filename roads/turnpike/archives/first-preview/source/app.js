'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const colors=['#16845b','#b34e2c','#347eae','#9760b2','#a17b19','#c14e77','#187f85','#7b7f2f'];
let data,byId,groupById,view='map',activeGroup=null,selected=null,unfolded=false,county='',shapeLimit=40,adoptions={},storageAvailable=true,animationToken=0;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
try{adoptions=JSON.parse(localStorage.getItem('turnpike-unfolded-family-v1')||'{}');if(!adoptions||typeof adoptions!=='object'||Array.isArray(adoptions))adoptions={};if(localStorage.getItem('turnpike-unfolded-theme')==='dark')document.body.classList.add('dark');}catch{storageAvailable=false;adoptions={};}
const palettes=()=>document.body.classList.contains('dark')?['#73cea6','#ef9876','#83b8e2','#c3a1df','#dfbe65','#f39abe','#70c6cb','#b7c779']:colors;
function announce(s){$('announcement').textContent=s;}
function bounds(paths){const pts=paths.flat();return [Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))];}
function fit(b,x,y,w,h,pad=20){const scale=Math.min((w-2*pad)/Math.max(1,b[2]-b[0]),(h-2*pad)/Math.max(1,b[3]-b[1]));return {s:scale,x:x+w/2-(b[0]+b[2])/2*scale,y:y+h/2+(b[1]+b[3])/2*scale};}
function pathD(paths){return paths.map(p=>p.map((v,i)=>(i?'L':'M')+v[0]+','+(-v[1])).join(' ')).join(' ');}
function transform(t){return `translate(${t.x} ${t.y}) scale(${t.s})`;}
function length(ft){return ft>=5280?(ft/5280).toFixed(2)+' mi':Math.round(ft).toLocaleString()+' ft';}
function groupRecords(g){return g.records.map(id=>byId[id]);}
function colorFor(r){const rs=groupById[r.group].records;return palettes()[rs.indexOf(r.id)%colors.length];}
function eyesAt(r,t){const path=r.paths.reduce((a,b)=>a.length>b.length?a:b);const p=path[Math.floor(path.length*.52)];const x=p[0]*t.s+t.x,y=-p[1]*t.s+t.y;return `<g class="eyes" aria-hidden="true" transform="translate(${x} ${y})"><ellipse cx="-7" cy="-6" rx="7" ry="10" fill="white" stroke="#18232c" stroke-width="1.5"/><ellipse cx="7" cy="-6" rx="7" ry="10" fill="white" stroke="#18232c" stroke-width="1.5"/><circle cx="-5" cy="-4" r="3" fill="#18232c"/><circle cx="9" cy="-4" r="3" fill="#18232c"/></g>`;}
function drawing(r,w=260,h=190,eyes=false){const t=fit(r.bounds,0,0,w,h,25);return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Ramp shape at Exit ${esc(r.group)}"><path class="ramp-path" d="${pathD(r.paths)}" transform="${transform(t)}" stroke="${colorFor(r)}" stroke-width="4"/>${eyes?eyesAt(r,t):''}</svg>`;}
function saveFamily(){try{localStorage.setItem('turnpike-unfolded-family-v1',JSON.stringify(adoptions));storageAvailable=true;return true;}catch{storageAvailable=false;announce('Browser storage is unavailable. Your ramp cannot be saved on this device.');return false;}}
function updateFamilyCount(){$('familyCount').textContent=Object.keys(adoptions).filter(id=>byId?.[id]).length;}
function currentGroups(){return data.groups.filter(g=>!county||g.county===county);}
function hideViews(){for(const id of ['mapView','shapesView','topView','exploreView','familyView'])$(id).hidden=true;}
function setHash(value){if(location.hash!==value)history.pushState(null,'',value);}
function setView(next,options={}){
 animationToken++;view=next;hideViews();$(next+'View').hidden=false;
 const browsing=['map','shapes','top'].includes(next);
 $('landing').hidden=next!=='map';$('browserTools').hidden=!browsing;
 document.querySelector('.tabs').hidden=!browsing;
 document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===next)));
 if(next==='map')renderOverview();
 if(next==='shapes')renderShapes();
 if(next==='top')renderRankings();
 if(next==='family')renderFamily();
 if(!options.noHash&&browsing)setHash('#'+next);
 if(options.focus){$('main').focus();scrollTo({top:0,behavior:'instant'});}
}
function renderExitList(){
 const gs=currentGroups();$('scope').textContent=`${gs.length} exit groups · ${gs.reduce((n,g)=>n+g.records.length,0)} drawings`;
 $('exitList').innerHTML=gs.map(g=>`<button class="exit-row" data-exit="${g.id}"><span class="exit-badge ${g.id.length>3?'long':''}">${esc(g.id)}</span><span><strong>${esc(g.name)}</strong><small>${g.county} County · ${g.records.length} drawings</small></span></button>`).join('');
}
function renderOverview(){
 const svg=$('overview'),mobile=innerWidth<720,w=mobile?320:620,t=fit(bounds(data.corridor),mobile?30:75,8,mobile?220:470,510,20);svg.setAttribute('viewBox',`0 0 ${w} 540`);
 const lines=data.corridor.map(p=>`<path class="corridor" d="${pathD([p])}" transform="${transform(t)}"/>`).join('');
 const gs=currentGroups().map(g=>{const b=bounds(groupRecords(g).flatMap(r=>r.paths));return {g,x:(b[0]+b[2])/2*t.s+t.x,y:-(b[1]+b[3])/2*t.s+t.y};}).sort((a,b)=>a.y-b.y);
 // Place dense northern exit labels in two readable banks, with leaders.
 const left=[],right=[];gs.forEach((o,i)=>{(o.g.branch==='Western Spur'||(o.y<180&&i%2===0)?left:right).push(o);});
 for(const bank of [left,right]){let last=-15;for(const o of bank){o.ly=Math.max(o.y,last+27);last=o.ly;}if(last>505){let excess=last-505;for(const o of bank)o.ly-=excess;}}
 const markers=gs.map(o=>{const isLeft=left.includes(o),width=o.g.id.length>3?(mobile?80:70):(mobile?45:37),lx=Math.max(4,Math.min(w-width-4,isLeft?o.x-(mobile?76:72):o.x+34)),ly=o.ly;const markerWidth=width;return `<g class="map-exit" tabindex="0" role="button" data-exit="${o.g.id}" aria-label="Explore Exit ${esc(o.g.id)}, ${esc(o.g.name)}"><title>Exit ${esc(o.g.id)} · ${esc(o.g.name)}</title><line class="map-leader" x1="${o.x}" y1="${o.y}" x2="${lx+markerWidth/2}" y2="${ly}"/><circle cx="${o.x}" cy="${o.y}" r="3" fill="var(--green)"/><rect x="${lx}" y="${ly-12}" width="${markerWidth}" height="24"/><text style="font-size:${mobile?16:18}px" x="${lx+markerWidth/2}" y="${ly+5}" text-anchor="middle">${esc(o.g.id)}</text></g>`;}).join('');
 svg.innerHTML=`<title>The New Jersey Turnpike</title><desc>Road lines from NJDOT. Selected exits can be opened with Enter or a click.</desc>${lines}${markers}<text class="map-label" x="${w-100}" y="28">New York</text>`;
}
function renderShapes(){const rs=currentGroups().flatMap(groupRecords);$('shapeGrid').innerHTML=rs.slice(0,shapeLimit).map(r=>card(r)).join('');$('moreShapes').hidden=rs.length<=shapeLimit;}
function card(r,family=false){const g=groupById[r.group],saved=adoptions[r.id];return `<button class="shape-card" data-ramp="${r.id}">${drawing(r,260,190,!!(family&&saved))}<span class="card-copy"><strong>${family?esc(saved?.name||'My ramp'):'Exit '+esc(r.group)}</strong><small>${family?'Exit '+esc(r.group)+' · ':''}${esc(g.name)}</small><small>${length(r.length)} · ${g.county} County</small></span></button>`;}
function renderRankings(){
 const metric=$('ranking').value;
 const rs=currentGroups().flatMap(groupRecords).filter(r=>metric==='length'||r.extra!==null).sort((a,b)=>metric==='length'?b.length-a.length:metric==='extra'?b.extra-a.extra:a.extra-b.extra);
 $('rankingNote').textContent=metric==='length'?'Length follows the supplied road line, including every bend. These are selected drawings, not every ramp on the Turnpike.':'Extra distance compares the road line with a straight line between its endpoints. Each shape is enlarged to fit; the drawings do not share a scale.';
 let rank=0,prior=null;
 $('topList').innerHTML=rs.slice(0,10).map((r,i)=>{const value=metric==='length'?Math.round(r.length):Math.round(r.extra*10);if(value!==prior)rank=i+1;prior=value;return `<button class="top-row" data-ramp="${r.id}"><span class="rank">${rank}</span>${drawing(r,120,90)}<span><strong>Exit ${esc(r.group)}</strong><small>${esc(groupById[r.group].name)}</small><span class="metric">${metric==='length'?length(r.length):r.extra.toFixed(1)+'% extra distance'}</span></span></button>`;}).join('');
}
function openExit(id,options={}){
 const g=groupById[id];if(!g)return;
 activeGroup=g;selected=null;unfolded=false;setView('explore');$('detail').hidden=true;
 $('exitHeading').textContent='Exit '+g.id;$('exitRoad').textContent=g.name+' · '+g.county+' County';$('exitBranch').textContent=g.branch;
 const idx=data.groups.indexOf(g);$('previousExit').textContent=idx?'Previous · Exit '+data.groups[idx-1].id:'Southern end of this collection';$('previousExit').disabled=!idx;
 $('nextExit').textContent=idx<data.groups.length-1?'Next · Exit '+data.groups[idx+1].id:'Northern end of this collection';$('nextExit').disabled=idx===data.groups.length-1;
 renderExitMap();if(!options.noHash)setHash('#exit='+encodeURIComponent(id));
 if(!options.noFocus){$('exitHeading').tabIndex=-1;$('exitHeading').focus();scrollTo({top:0,behavior:'instant'});}
 announce('Exit '+g.id+'. '+g.records.length+' ramp drawings.');
}
function exitScene(){
 const rs=groupRecords(activeGroup),mobile=innerWidth<720,w=mobile?540:1080,h=mobile?570:510;
 const b=bounds(rs.flatMap(r=>r.paths));const margin=Math.max(b[2]-b[0],b[3]-b[1])*.13;
 const t=fit([b[0]-margin,b[1]-margin,b[2]+margin,b[3]+margin],0,0,w,h,35);
 const cols=mobile?Math.min(3,Math.ceil(Math.sqrt(rs.length))):Math.min(5,Math.ceil(Math.sqrt(rs.length*1.8))),rows=Math.ceil(rs.length/cols),cw=w/cols,ch=h/rows;
 return {rs,w,h,t,targets:rs.map((r,i)=>fit(r.bounds,(i%cols)*cw,Math.floor(i/cols)*ch,cw,ch,28))};
}
function renderExitMap(){
 const {rs,w,h,t,targets}=exitScene(),svg=$('exitMap');svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
 const ctx=data.corridor.map(p=>`<path class="corridor" d="${pathD([p])}" transform="${transform(t)}"/>`).join('');
 svg.innerHTML=`<title>Exit ${esc(activeGroup.id)} ramp drawings</title><g id="mapContext" opacity="${unfolded?0:1}">${ctx}</g>`+rs.map((r,i)=>`<g class="exit-ramp ${selected===r.id?'selected':''}" data-ramp-select="${r.id}" role="button" tabindex="0" aria-label="Drawing ${i+1}, ${length(r.length)}. View ramp details."><title>${esc(r.sourceName)}</title><g data-transform="${i}" transform="${transform(unfolded?targets[i]:t)}"><path class="hit" d="${pathD(r.paths)}"/><path class="ramp-path" stroke="${colorFor(r)}" stroke-width="3.7" d="${pathD(r.paths)}"/></g></g>`).join('');
 updatePhase();
}
function updatePhase(){$('phase').textContent=unfolded?'Off the map':'On the map';$('unfoldButton').textContent=unfolded?'Put ramps back':'Unfold this exit';$('unfoldButton').setAttribute('aria-expanded',String(unfolded));$('hint').textContent=unfolded?'The same roads, in their own spaces. Choose a shape to look closer.':'The colored lines are the ramps. Choose one to look closer.';}
function toggleUnfold(){
 const was=unfolded;unfolded=!unfolded;updatePhase();
 const {t,targets}=exitScene(),nodes=[...document.querySelectorAll('[data-transform]')],ctx=$('mapContext'),start=performance.now(),duration=reduced.matches?0:850,token=++animationToken;
 function frame(now){if(token!==animationToken)return;const v=duration?Math.min(1,(now-start)/duration):1,e=v*v*(3-2*v);nodes.forEach((n,i)=>{const a=was?targets[i]:t,b=was?t:targets[i];n.setAttribute('transform',transform({x:a.x+(b.x-a.x)*e,y:a.y+(b.y-a.y)*e,s:a.s+(b.s-a.s)*e}));});ctx.setAttribute('opacity',String(was?e:1-e));if(v<1)requestAnimationFrame(frame);else announce(unfolded?'The ramps are unfolded. Their bends stay the same.':'The ramps are back on the map.');}requestAnimationFrame(frame);
}
function selectRamp(id,options={}){
 const r=byId[id];if(!r)return;
 if(activeGroup?.id!==r.group||view!=='explore')openExit(r.group,{noFocus:true,noHash:true});
 selected=id;const g=groupById[r.group],n=g.records.indexOf(id)+1,saved=adoptions[id];
 $('detail').hidden=false;
 $('detail').innerHTML=`<div class="detail-drawing">${drawing(r,450,340,!!saved)}</div><div class="detail-copy"><p class="eyebrow">Exit ${esc(g.id)} · Drawing ${n}</p><h3 tabindex="-1" id="detailHeading">${saved?esc(saved.name):'A little piece of the Turnpike.'}</h3><p>${esc(g.name)}</p><div class="stats"><div><strong>${length(r.length)}</strong><span>along this road line</span></div><div><strong>${r.extra===null?'Unavailable':r.extra.toFixed(1)+'%'}</strong><span>extra distance over a straight line</span></div></div><div class="detail-buttons"><button class="primary" id="adoptButton">${saved?'Rename this ramp':'Adopt this ramp'}</button><button id="downloadButton">Save shape as SVG</button>${saved?'<button id="certificateButton">Adoption paper</button><button id="releaseButton">Release ramp</button>':''}</div><details><summary>About this drawing: data and notes</summary><p>${esc(r.sourceName)}</p><p>Source road: ${esc(r.sri)}. ${r.vertices.toLocaleString()} original vertices. NJDOT coordinates, retrieved November 30, 2026. A selected road branch may be part of a larger connection.</p><p>Extra distance is the line’s length divided by the straight distance between its endpoints, minus one. This describes the drawing; it is not a driving or safety rating.</p></details></div>`;
 $('adoptButton').onclick=()=>showAdoption(r);$('downloadButton').onclick=()=>downloadShape(r);if(saved){$('certificateButton').onclick=()=>downloadCertificate(r);$('releaseButton').onclick=()=>{const old=adoptions[id];delete adoptions[id];if(!saveFamily()){adoptions[id]=old;return;}updateFamilyCount();selectRamp(id,{noScroll:true});announce('Your ramp has been released.');};}
 document.querySelectorAll('[data-ramp-select]').forEach(el=>el.classList.toggle('selected',el.dataset.rampSelect===id));
 if(!options.noHash)setHash('#exit='+encodeURIComponent(r.group)+'&ramp='+encodeURIComponent(id));
 if(!options.noScroll){$('detailHeading').focus({preventScroll:true});$('detail').scrollIntoView({behavior:'instant',block:'start'});}
}
function showAdoption(r){$('adoptPreview').innerHTML=drawing(r,450,230,true);const nicknames=['Noodle','Pretzel','Little Loop','Macaroni','Wiggle','Hairpin','Curly','Linguine'];$('rampName').value=adoptions[r.id]?.name||nicknames[Number(r.id)%nicknames.length];$('adoptDialog').showModal();$('rampName').focus();$('rampName').select();}
function renderFamily(){const ids=Object.keys(adoptions).filter(id=>byId[id]);$('familyList').innerHTML=ids.length?ids.map(id=>card(byId[id],true)).join(''):'<p class="empty">Your road family starts with one ramp. Explore an exit, choose a shape, and give it a name.</p>';}
function download(content,type,name){const url=URL.createObjectURL(new Blob([content],{type}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function svgDocument(r,caption,certificate=false){const w=800,h=certificate?900:700,t=fit(r.bounds,0,certificate?200:60,w,480,65);return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="100%" height="100%" fill="white"/><g font-family="Arial,Helvetica,sans-serif" fill="#18232c"><text x="44" y="55" font-size="25" font-weight="bold">Turnpike Unfolded</text><text x="756" y="55" font-size="18" text-anchor="end">N ↑</text>${certificate?`<text x="400" y="120" text-anchor="middle" font-size="18">Extremely unofficial adoption paper</text><text x="400" y="174" text-anchor="middle" font-size="36" font-weight="bold">${esc(caption)}</text>`:''}<path d="${pathD(r.paths)}" transform="${transform(t)}" fill="none" stroke="#176c46" stroke-width="5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/>${certificate?eyesAt(r,t):''}<text x="44" y="${h-114}" font-size="22" font-weight="bold">Exit ${esc(r.group)} · ${length(r.length)}</text><text x="44" y="${h-76}" font-size="16">${esc(certificate?'The roads are real. The adoption is pretend.':caption)}</text><text x="44" y="${h-38}" font-size="13" fill="#52606b">NJDOT road geometry · retrieved Nov. 30, 2026 · north up · every source vertex retained</text></g></svg>`;}
function downloadShape(r){download(svgDocument(r,groupById[r.group].name),'image/svg+xml','turnpike-exit-'+r.group+'-drawing-'+r.id+'.svg');announce('Your ramp shape is ready to save.');}
function downloadCertificate(r){download(svgDocument(r,adoptions[r.id].name,true),'image/svg+xml','turnpike-adoption-'+r.id+'.svg');}
function searchExits(){const q=$('search').value.trim().toLowerCase().replace(/^exit\s*/,'');if(!q){$('searchResults').hidden=true;return;}const exact=data.groups.filter(g=>g.id.toLowerCase()===q),matches=exact.length?exact:data.groups.filter(g=>(g.id+' '+g.name+' '+g.county+' '+g.branch).toLowerCase().includes(q));$('searchResults').hidden=false;$('searchResults').innerHTML=matches.length?matches.map(g=>`<button data-exit="${g.id}"><strong>Exit ${esc(g.id)}</strong> · ${esc(g.name)}<small>${g.county} County · ${g.records.length} drawings</small></button>`).join(''):'<p>No matching exit in this collection. Try a road or county, or browse the exit list below.</p>';announce(matches.length+' matching exit groups.');}
function restoreHash(){const hash=location.hash.slice(1);if(hash.startsWith('exit=')){const q=new URLSearchParams(hash),id=q.get('exit');if(groupById[id]){openExit(id,{noHash:true,noFocus:true});const rid=q.get('ramp');if(byId[rid]?.group===id)selectRamp(rid,{noHash:true,noScroll:true});return;}}setView(['map','shapes','top'].includes(hash)?hash:'map',{noHash:true});}
async function init(){
 try{const response=await fetch('data.json');if(!response.ok)throw new Error('Road data did not load.');data=await response.json();}catch(err){$('main').innerHTML='<p role=\"alert\">The road data could not load. Please reload the page.</p>';return;}
 byId=Object.fromEntries(data.records.map(r=>[r.id,r]));groupById=Object.fromEntries(data.groups.map(g=>[g.id,g]));
 $('county').innerHTML+=[...new Set(data.groups.map(g=>g.county))].sort().map(c=>`<option>${c}</option>`).join('');
 $('dataFooter').textContent=`${data.meta.record_count} road drawings · NJDOT · retrieved Nov. 30, 2026`;
 $('aboutCounts').textContent=`This edition contains ${data.meta.record_count} selected road drawings, ${data.meta.vertex_count.toLocaleString()} original vertices and ${data.meta.group_count} browsing groups, including the Eastern Spur, Western Spur and Newark Bay Extension.`;
 updateFamilyCount();$('themeButton').setAttribute('aria-label',document.body.classList.contains('dark')?'Switch to light theme':'Switch to dark theme');renderExitList();restoreHash();
 document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view,{focus:b.dataset.view!=='map'}));
 document.addEventListener('click',event=>{const exit=event.target.closest('[data-exit]');if(exit){openExit(exit.dataset.exit);return;}const ramp=event.target.closest('[data-ramp]');if(ramp){selectRamp(ramp.dataset.ramp);return;}const choice=event.target.closest('[data-ramp-select]');if(choice)selectRamp(choice.dataset.rampSelect);});
 document.addEventListener('keydown',event=>{if(!['Enter',' '].includes(event.key))return;const el=event.target.closest('svg [role=button]');if(el){event.preventDefault();el.dispatchEvent(new MouseEvent('click',{bubbles:true}));}});
 $('county').onchange=()=>{county=$('county').value;shapeLimit=40;renderExitList();if(view==='map')renderOverview();if(view==='shapes')renderShapes();if(view==='top')renderRankings();announce($('scope').textContent);};
 $('searchForm').onsubmit=e=>{e.preventDefault();searchExits();const only=$('searchResults').querySelectorAll('[data-exit]');if(only.length===1)openExit(only[0].dataset.exit);};$('search').oninput=searchExits;
 $('demoButton').onclick=()=>openExit('8A');$('backButton').onclick=()=>setView('map',{focus:true});$('familyBack').onclick=()=>setView('map',{focus:true});
 $('unfoldButton').onclick=toggleUnfold;$('familyButton').onclick=()=>{setView('family',{focus:true});};
 $('previousExit').onclick=()=>openExit(data.groups[data.groups.indexOf(activeGroup)-1].id);$('nextExit').onclick=()=>openExit(data.groups[data.groups.indexOf(activeGroup)+1].id);
 $('ranking').onchange=renderRankings;$('moreShapes').onclick=()=>{shapeLimit+=40;renderShapes();announce('Showing '+Math.min(shapeLimit,currentGroups().flatMap(groupRecords).length)+' ramp drawings.');};
 $('aboutButton').onclick=()=>$('about').showModal();document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>$(b.dataset.close).close());
 $('themeButton').onclick=()=>{document.body.classList.toggle('dark');$('themeButton').setAttribute('aria-label',document.body.classList.contains('dark')?'Switch to light theme':'Switch to dark theme');try{localStorage.setItem('turnpike-unfolded-theme',document.body.classList.contains('dark')?'dark':'light');}catch{}if(view==='map')renderOverview();if(view==='shapes')renderShapes();if(view==='top')renderRankings();if(view==='explore'){animationToken++;renderExitMap();if(selected)selectRamp(selected,{noScroll:true});}if(view==='family')renderFamily();};
 $('shareButton').onclick=()=>{$('shareURL').value=location.href;$('shareDialog').showModal();$('shareURL').focus();$('shareURL').select();};
 $('adoptForm').onsubmit=e=>{e.preventDefault();const r=byId[selected],name=$('rampName').value.trim();if(!name){$('rampName').setCustomValidity('Give your ramp a name.');$('rampName').reportValidity();return;}const old=adoptions[r.id];adoptions[r.id]={name,date:new Date().toISOString().slice(0,10)};if(!saveFamily()){if(old)adoptions[r.id]=old;else delete adoptions[r.id];$('adoptDialog').close();return;}$('adoptDialog').close();updateFamilyCount();selectRamp(r.id,{noScroll:true});announce(name+' has joined your road family.');};$('rampName').oninput=()=>$('rampName').setCustomValidity('');
 addEventListener('popstate',restoreHash);addEventListener('hashchange',restoreHash);
 let resizeTimer;addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>{if(view==='explore'){animationToken++;renderExitMap();}if(view==='map')renderOverview();},200);});
}
init();
