/* Turnpike trip fares use entry/exit matrices, rather than fixed ramp charges. */
(function(){
'use strict';
const TL=JSON.parse($('toll-data').textContent),markers=new Map(TL.markers.map(p=>[p.id,p]));
const barriers=['6A','17','19W'],tripStops=TL.stops.filter(id=>!barriers.includes(id));
const names={'6':'I-276 / Pennsylvania Turnpike','18E':'Eastern Spur / George Washington Bridge approach','18W':'Western Spur / I-80 / US 46','6A':'Pennsylvania Extension','17':'Route 3 / Lincoln Tunnel approach','19W':'Western Spur'};
let on=false,vehicle='class1',entry='1',exit='18E',basis='peak';
const title=id=>`Exit ${id} · ${groupNames[id]||names[id]||(id==='16E'?'Route 3 / Lincoln Tunnel / Secaucus':'Turnpike')}`;
const money=n=>n==null?'Not listed':`$${Number(n).toFixed(2)}`;
const profile=()=>TL.profiles.find(p=>p.id===vehicle);
const price=(from=entry,to=exit,key=vehicle)=>TL.rates[key]?.[from]?.[to]||{cash:null,peak:null,offpeak:null};
function rateHTML(pr){return `<div class="toll-rate-pair"><div><span>Cash</span><strong>${pr.cash==null&&pr.peak!=null?'Not accepted':money(pr.cash)}</strong></div><div><span>E-ZPass · standard</span><strong>${money(pr.peak)}</strong></div><div><span>NJ E-ZPass · off-peak</span><strong>${money(pr.offpeak)}</strong></div></div>`;}
function renderTrip(){
 $('turnpikeTollVehicle').value=vehicle;$('turnpikeTollFrom').value=entry;$('turnpikeTollTo').value=exit;
 const pr=price();$('turnpikeTripTitle').textContent=`Entry ${entry} to Exit ${exit}`;
 $('turnpikeTripRates').innerHTML=rateHTML(pr);
 const hasRate=Object.values(pr).some(n=>n!=null);
 $('turnpikeTripNote').textContent=hasRate?`${profile().label} · one-way Turnpike fare. ${[entry,exit].includes('18E')?'The separate Patterson Plank Road schedule is linked below.':''}`:entry===exit?'Choose different entry and exit points.':'This trip is not listed in the schedule. Check the NJTA calculator or the separate barrier rates below.';
 $('turnpikeBarrierRates').innerHTML=barriers.map(id=>`<section><h3>${esc(title(id))}</h3>${rateHTML(price(id,id))}</section>`).join('');
 $('turnpikeScheduleSource').href=profile().source_url;
}
function openDirectory(group,kind){
 const id=group==='16E–17'?'16E':group;
 if(tripStops.includes(id)){
  if(kind==='Exit'){exit=id;if(entry===exit)entry=id==='1'?'18E':'1';}
  else{entry=id;if(entry===exit)exit=id==='18E'?'1':'18E';}
 }
 renderTrip();
 $('tollDirectoryDialog').querySelector('.turnpike-barrier-rates').open=barriers.includes(group);
 if(!$('tollDirectoryDialog').open)$('tollDirectoryDialog').showModal();
}
function setProfile(id){if(TL.profiles.some(p=>p.id===id)){vehicle=id;renderTrip();}}
function refresh(){
 $('tollLegend').hidden=!on;
 $('turnpikeTollMarkerHint').textContent=state.section?'Select an exit marker for trip tolls.':'Choose a county for clickable exit markers.';
 $('tollCoverage').textContent='2026 Turnpike trip rates · eight vehicle classes · exit-area reference markers';
}
function drawMarkers(svg,project,bounds,darkStage=false){
 svg.querySelectorAll('[data-toll-layer]').forEach(n=>n.remove());if(!on)return;
 const layer=append(svg,'g',{'data-toll-layer':'2026','aria-label':'Turnpike exit-area toll information'});
 for(const p of TL.markers){
  if(state.section&&!p.counties.includes(countyById.get(state.section)?.name))continue;
  if(p.anchor_xy[0]<bounds[0]||p.anchor_xy[0]>bounds[2]||p.anchor_xy[1]<bounds[1]||p.anchor_xy[1]>bounds[3])continue;
  const q=project(p.anchor_xy);
  if(!state.section&&!darkStage){
   append(layer,'circle',{cx:q[0],cy:q[1],r:3,fill:token('--toll-ramp'),'pointer-events':'none','aria-hidden':'true'});
   continue;
  }
  const g=append(layer,'g',{transform:`translate(${q[0]},${q[1]})`,class:'toll-marker',role:'button',tabindex:0,'data-toll-id':p.id,'aria-label':`${p.name}. Find 2026 trip tolls. Exit-area reference marker.`});
  append(g,'rect',{x:-14,y:-14,width:28,height:28,fill:'transparent'});
  append(g,'path',{d:'M0 -7L7 0 0 7 -7 0Z',fill:darkStage?'#83dbc9':token('--toll-ramp'),stroke:darkStage?'#233630':token('--paper'),'stroke-width':1.5});
  append(g,'title',{},`${p.name} · 2026 trip tolls · approximate exit area`);
  const open=e=>{e.stopPropagation();openDirectory(p.id);};g.addEventListener('click',open);g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open(e);}});
 }
 append(layer,'metadata',{},JSON.stringify({year:2026,position_policy:TL.provenance.position_policy,sources:TL.profiles.map(p=>p.source_url)}));
}
const priorScene=renderScene;
renderScene=function(svg,list,context,bounds,options={}){const scene=priorScene(svg,list,context,bounds,options);if((options.mode||'context')==='context')drawMarkers(svg,scene.project,bounds,true);return scene;};
const priorOverview=drawOverview;
drawOverview=function(){
 priorOverview();if(state.workspace!=='overview')return;
 const c=countyById.get(state.section),width=Math.max(280,$('overviewMap').clientWidth),small=innerWidth<681,height=small?430:665,bounds=c?padBounds(c.bounds,.12,2200):COUNTY.full_bounds;
 drawMarkers($('overviewSVG'),overviewProjection(bounds,width,height,small),bounds);
};
function rampHTML(r){return `<div class="toll-ramp-heading">Turnpike toll · 2026</div><p>Your fare depends on your entry, exit and vehicle.</p><button class="toll-text-link" data-trip-group="${esc(r.group)}" data-trip-kind="${esc(r.kind)}">Find a trip toll</button>`;}
function bindRamp(host){host.querySelectorAll('[data-trip-group]').forEach(b=>b.addEventListener('click',()=>openDirectory(b.dataset.tripGroup,b.dataset.tripKind)));}
function updateRamp(){const r=byFID.get(state.selected);$('quickToll').hidden=!r;$('quickToll').innerHTML=r?rampHTML(r):'';bindRamp($('quickToll'));}
const priorSelection=setSelectionDisplay;
setSelectionDisplay=function(){priorSelection();updateRamp();};
const priorDetail=paintDetail;
paintDetail=function(){priorDetail();const r=byFID.get(state.detailIDs[state.detailIndex]);$('detailToll').innerHTML=r?rampHTML(r):'';bindRamp($('detailToll'));};
const priorShared=refreshSharedControls;
refreshSharedControls=function(){priorShared();refresh();};
$('turnpikeTollVehicle').innerHTML=TL.profiles.map(p=>`<option value="${esc(p.id)}">${esc(p.label)}</option>`).join('');
for(const id of ['turnpikeTollFrom','turnpikeTollTo'])$(id).innerHTML=tripStops.map(id=>`<option value="${esc(id)}">${esc(title(id))}</option>`).join('');
$('turnpikeTollVehicle').addEventListener('change',e=>{setProfile(e.target.value);});
$('turnpikeTollFrom').addEventListener('change',e=>{entry=e.target.value;renderTrip();});
$('turnpikeTollTo').addEventListener('change',e=>{exit=e.target.value;renderTrip();});
$('turnpikeTollSwap').addEventListener('click',()=>{[entry,exit]=[exit,entry];renderTrip();});
$('tollDirectoryBtn').addEventListener('click',()=>openDirectory());
$('turnpikeTripButton').addEventListener('click',()=>openDirectory());
$('tollToggle').addEventListener('change',()=>{on=$('tollToggle').checked;refresh();drawOverview();drawMain();});
document.querySelectorAll('[data-toll-close]').forEach(b=>b.addEventListener('click',()=>$(b.dataset.tollClose).close()));
$('tollDirectoryDialog').addEventListener('click',e=>{const d=e.currentTarget,r=d.getBoundingClientRect();if(e.target===d&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))d.close();});
$('turnpikeTollDownload').addEventListener('click',()=>{
 const rows=[['entry','exit','vehicle','year','cash_usd','ezpass_standard_usd','nj_ezpass_offpeak_usd','source'],[entry,exit,profile().label,2026,price().cash,price().peak,price().offpeak,profile().source_url]],q=v=>'"'+String(v??'Not listed').replace(/"/g,'""')+'"';
 save(`NJTP_Tolls_2026_${vehicle}_${entry}_${exit}.csv`,'\ufeff'+rows.map(r=>r.map(q).join(',')).join('\r\n'),'text/csv;charset=utf-8');
});
refresh();updateRamp();renderTrip();
window.GSPTolls={get enabled(){return on},data:TL,lookup:id=>markers.get(byFID.get(Number(id))?.group)||null,openPlaza:id=>openDirectory(id),openDirectory,price,profile,profileControls:()=>'',bindProfile(){},setProfile,setBasis:value=>{if(['cash','peak','offpeak'].includes(value))basis=value;},get basis(){return basis},get profileID(){return vehicle},get trip(){return {entry,exit}},rows:()=>TL.markers};
})();
