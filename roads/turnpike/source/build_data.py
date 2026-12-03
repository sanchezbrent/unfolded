"""Build an inspectable selected-path collection from the retained NJDOT response."""
import json, math, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT/'research/njdot-source.json').read_bytes()
features = json.loads(raw)['features']
# Parent mileposts belong to NJDOT's route inventory, not NJTA's signed mileage.
# One group may contain several complete source branches of the same connection.
specs = [
 ('1','Delaware Memorial Bridge / Route 140','Salem','Southern Turnpike','700',0,1.2),
 ('2','US 322 / Swedesboro','Gloucester','Southern Turnpike','700',12.4,13.2),
 ('3','Route 168 / Woodbury','Camden','Southern Turnpike','700',25.7,26.5),
 ('4','Route 73 / Mount Laurel','Burlington','Southern Turnpike','700',34.2,34.9),
 ('5','County Route 541 / Mount Holly','Burlington','Southern Turnpike','700',43.8,44.6),
 ('6A','US 130 / Florence','Burlington','Pennsylvania Extension','95',2.2,2.9),
 ('7','US 206 / Bordentown','Burlington','Main Turnpike','95',8,8.9),
 ('7A','I-195 / Trenton / Shore points','Mercer','Main Turnpike','95',14.8,15.5),
 ('8','Route 33 / Route 133 / Hightstown','Mercer','Main Turnpike','95',21.8,22.6),
 ('8A','Route 32 / Jamesburg / Cranbury','Middlesex','Main Turnpike','95',27.9,28.9),
 ('9','Route 18 / New Brunswick','Middlesex','Main Turnpike','95',37.5,38.3),
 ('10','I-287 / Route 440 / Edison','Middlesex','Main Turnpike','95',42.2,43.1),
 ('11','Garden State Parkway / Woodbridge','Middlesex','Main Turnpike','95',45.3,46.4),
 ('12','Carteret / Rahway','Middlesex','Main Turnpike','95',50.1,50.8),
 ('13','I-278 / Elizabeth / Goethals Bridge','Union','Main Turnpike','95',54.4,55),
 ('13A','Route 81 / Newark Airport / Elizabeth Seaport','Union','Main Turnpike','95',55.7,57.3),
 ('14','I-78 / Newark Airport','Essex','Main Turnpike','95',58.4,59.5),
 ('14A','Route 440 / Bayonne','Hudson','Newark Bay Extension','78',61.6,62.3),
 ('14B','Jersey City / Liberty State Park','Hudson','Newark Bay Extension','78',63.8,64.4),
 ('14C','Jersey City / Holland Tunnel approach','Hudson','Newark Bay Extension','78',64.5,65.3),
 ('15E','Doremus Avenue / Newark / Jersey City','Essex','Eastern Spur','95',61.3,62),
 ('15W','I-280 / Kearny / The Oranges','Hudson','Western Spur','95W',2.8,3.2),
 ('15X','Secaucus Junction','Hudson','Eastern Spur','95',65,65.6),
 ('16E–17','Route 3 / Route 495 / Lincoln Tunnel / Secaucus','Hudson','Eastern Spur','95',66.9,68.2),
 ('16W','Route 3 / Meadowlands / Rutherford','Bergen','Western Spur','95W',6.7,7.2),
]

def route(sri):
 if sri.startswith('00000700'): return '700'
 if sri.startswith('00000095W'): return '95W'
 if sri.startswith('00000095'): return '95'
 if sri.startswith('00000078'): return '78'

groups = [dict(id=s[0],name=s[1],county=s[2],branch=s[3],records=[]) for s in specs]
records=[]; assignments=[]
for f in features:
 a=f['attributes']; sri=a['SRI']; mp=a['PARENT_MP_START']; rt=route(sri)
 if a['ROUTE_SUBTYPE']!=8 or 'SERVICE AREA' in a['SLD_NAME'].upper() or 'PRIVATE' in a['SLD_NAME'].upper(): continue
 idx=next((i for i,s in enumerate(specs) if rt==s[4] and s[5]<=mp<=s[6]),None)
 # These are the complete airport-interchange branches that start north of
 # the milepost window but connect to I-78, not the nearby Doremus interchange.
 if sri in ['00000095__B106080','00000095__B206080','00000095__B306080','00000095__B406080','00000095__X106090','00000095__X206090']: idx=16
 if idx is None: continue
 paths=f.get('geometry',{}).get('paths',[])
 if not paths: continue
 pts=[p for path in paths for p in path]
 length=round(sum(math.dist(p[:2],q[:2]) for path in paths for p,q in zip(path,path[1:])),6)
 chord=round(sum(math.dist(path[0][:2],path[-1][:2]) for path in paths if len(path)>1),6)
 rec=dict(id=str(a['OBJECTID']),group=groups[idx]['id'],sri=sri,sourceName=a['SLD_NAME'],
          paths=[[[p[0],p[1]] for p in path] for path in paths],vertices=len(pts),length=length,
          extra=round((length/chord-1)*100,9) if chord>0 else None,
          bounds=[min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)])
 records.append(rec);groups[idx]['records'].append(rec['id'])
 assignments.append(dict(id=rec['id'],sri=sri,parent_milepost=mp,group=rec['group'],source_name=rec['sourceName']))

corridor=[]
for f in features:
 a=f['attributes'];sri=a['SRI']
 if sri in ['00000700__','00000700_S','00000700E_','00000700ES','00000095__','00000095_S','00000095W_','00000095WS','00000095E_','00000095ES']:
  corridor.extend(f['geometry']['paths'])
 # Keep only the eastern suffix of I-78, starting at an existing source
 # vertex beside the airport interchange. No new point is interpolated.
 if sri=='00000078__':
  junction=next(r for r in records if r['sri']=='00000095__A105900')['paths'][0][-1]
  for path in f['geometry']['paths']:
   j=min(range(len(path)),key=lambda i:math.dist(path[i][:2],junction))
   # Original I-78 order runs west to east.
   corridor.append(path[j:])

assert all(g['records'] for g in groups)
assert len({r['id'] for r in records})==len(records)
meta=dict(retrieved='2026-11-30',crs='EPSG:3424',source='NJDOT Roadway Network',
 service='https://services.arcgis.com/HggmsDF7UJsNN1FK/arcgis/rest/services/NJDOT_Roadway_Network/FeatureServer/0',
 source_sha256=hashlib.sha256(raw).hexdigest(),record_count=len(records),vertex_count=sum(r['vertices'] for r in records),group_count=len(groups),
 scope='Selected complete source ramp/connection features in 25 browsing groups. Not every physical ramp or driving movement. Exit 6 mainline connection, northern toll barriers, service areas and unassigned branches are outside this selected-path edition. 16E and 17 are grouped as one interchange complex. County labels refer to the interchange browsing group, not every vertex of a cross-boundary connection.',
 geometry_policy='All vertices of each selected feature are retained, north up. The UI uses translation and uniform scaling only. I-78 corridor context is an indexed contiguous excerpt; other corridor features are complete. Retrieval date does not establish the date every road was mapped or confirm current construction.')
(ROOT/'dist/data.json').write_text(json.dumps(dict(meta=meta,groups=groups,records=records,corridor=corridor),separators=(',',':')))
(ROOT/'research/group-crosswalk.json').write_text(json.dumps(assignments,indent=2))
(ROOT/'research/provenance.json').write_text(json.dumps(meta,indent=2))
print(f"Built {len(records)} drawings, {meta['vertex_count']} vertices, {len(groups)} groups")
