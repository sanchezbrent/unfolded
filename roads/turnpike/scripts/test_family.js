// Source identifiers and saved names must never become executable card markup.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const source=fs.readFileSync(path.join(root,'source/adoption_module.js'),'utf8');
const template=fs.readFileSync(path.join(root,'source/template.html'),'utf8');
const record=JSON.parse(fs.readFileSync(path.join(root,'data/study-data.json'),'utf8')).records[0];
const content={innerHTML:''},attack='\"><img src=x onerror=alert(1)>';
const env=vm.createContext({family:[{fid:record.fid,name:attack}],byFID:new Map([[record.fid,{...record,fid:attack,number:attack,road:attack}]]),$:()=>content,characterMarkup:()=>'<svg aria-hidden="true"></svg>',movement:()=>attack,publicRoad:value=>value});
vm.runInContext(template.split('\n').find(line=>line.startsWith('const esc =')),env);
const start=source.indexOf('function renderFamily(){'),end=source.indexOf('function stopZoom(){',start);
assert(start>=0&&end>start);vm.runInContext(source.slice(start,end),env);env.renderFamily();
assert(!content.innerHTML.includes('<img'));
assert(content.innerHTML.includes('&lt;img'));
assert.equal((content.innerHTML.match(/data-adoption-(?:visit|map)="NaN"/g)||[]).length,3);
env.byFID.set(record.fid,record);env.family[0].name='Noodle';env.renderFamily();
assert(content.innerHTML.includes('data-adoption-visit="'+record.fid+'"'));
assert(content.innerHTML.includes('<h3>Noodle</h3>'));
console.log('Passed: family cards escape names and labels, constrain source IDs to numeric attributes, and preserve valid selections.');
