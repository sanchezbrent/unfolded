/* Keep the shared controls honest until Turnpike traffic and tolls are sourced. */
(function(){
 const empty={plazas:[],matches:[],pricing:{profiles:[]},provenance:{available:false}};
 window.GSPTolls={enabled:false,data:empty,lookup:()=>null,rows:()=>[],profile:()=>({id:'unavailable',family:'unavailable'}),profileID:'unavailable',basis:'unavailable',setProfile(){},setBasis(){}};
 for(const id of ['trafficLayerButton','tollLayerButton']){
  const button=document.getElementById(id);button.disabled=true;
  button.title=(id==='trafficLayerButton'?'Traffic':'Toll')+' data has not been added to this edition.';
  button.querySelector('.layer-year').textContent='';button.setAttribute('aria-label',button.title);
 }
 for(const id of ['tollDirectoryBtn','trafficRankings'])document.getElementById(id).hidden=true;
 document.querySelector('[data-super-family="traffic"]').hidden=true;
 document.getElementById('trafficCoverage').textContent='Traffic and toll layers have not been added to this edition.';
 document.getElementById('quickToll').hidden=true;
 const prior=trafficRefresh;trafficRefresh=function(){prior();document.getElementById('trafficCoverage').textContent='Traffic and toll data have not been added · '+areaLabel();};trafficRefresh();
})();
