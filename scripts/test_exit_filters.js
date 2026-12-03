/* Exercise the real exit-change handler against every retained exit area. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
for(const road of ['parkway','turnpike']){
 const base=path.join(root,'roads',road),source=fs.readFileSync(path.join(base,'source/template.html'),'utf8');
 const data=JSON.parse(fs.readFileSync(path.join(base,'data/study-data.json'),'utf8'));
 const line=source.split('\n').find(line=>line.includes("$('filterGroup').addEventListener('change'"));
 const filtered=source.match(/function atlasFiltered\(\) \{[\s\S]*?\n\}/)[0];
 let handler,value='',drawn=0;
 const state={collection:'featured',filters:{group:'',direction:'',kind:''},section:'all'};
 const context={state,records:data.records,FEATURED_FIDS:new Set(),sectionGroups:()=>data.groups.map(g=>g.group||g.id||g.number),setGroup:()=>{},refreshSharedControls:()=>{},drawAtlas:()=>drawn++,$:()=>({get value(){return value},addEventListener:(name,callback)=>handler=callback})};
 // The exit list is the set of group keys actually referenced by the original records.
 context.sectionGroups=()=>[...new Set(data.records.map(r=>r.group))];
 vm.createContext(context);vm.runInContext(filtered+'\n'+line,context);
 for(const group of context.sectionGroups()){
  value=group;state.collection='featured';handler();
  assert.equal(state.collection,'all');
  assert.equal(vm.runInContext('atlasFiltered().length',context),data.records.filter(r=>r.group===group).length,road+' '+group);
 }
 value='';state.collection='signature';handler();assert.equal(state.collection,'signature');assert.equal(state.filters.group,'');assert.ok(drawn>0);
}
console.log('Passed: selecting any exit shows its complete drawings; clearing the exit preserves the chosen collection.');
