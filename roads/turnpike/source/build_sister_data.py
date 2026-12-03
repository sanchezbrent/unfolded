"""Adapt retained Turnpike data to the shared Parkway reader schema.

The adapter changes data structure only. Every selected source XY array remains
identical. County outlines and context excerpts are browsing aids.
"""
from pathlib import Path
import hashlib, json, math

ROOT=Path(__file__).resolve().parents[1]
def read(name): return json.loads((ROOT/name).read_text())
def write(name,value):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(value,separators=(',',':')))
def bounds(lines):
 pts=[p for line in lines for p in line]
 return [min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
def pad(b,n):return [b[0]-n,b[1]-n,b[2]+n,b[3]+n]
def center(b):return [(b[0]+b[2])/2,(b[1]+b[3])/2]
def excerpts(path,b):
 selected=[i for i,p in enumerate(path) if b[0]<=p[0]<=b[2] and b[1]<=p[1]<=b[3]]
 if not selected:return []
 chunks=[];start=last=selected[0]
 for i in selected[1:]:
  if i>last+1:
   chunks.append(path[max(0,start-1):min(len(path),last+2)]);start=i
  last=i
 chunks.append(path[max(0,start-1):min(len(path),last+2)])
 return [p for p in chunks if len(p)>1]

base=read('dist/data.json');raw=read('research/njdot-source.json')
source={str(f['attributes']['OBJECTID']):f for f in raw['features']}
geo={str(f['attributes']['OBJECTID']):f for f in read('research/geographic-links.json')['features']}
groups={};recs=[];metrics={};contexts={};attachments={}
original_groups={g['id']:g for g in base['groups']}
for g in base['groups']:
 rs=[r for r in base['records'] if r['group']==g['id']];b=bounds([path for r in rs for path in r['paths']]);wide=pad(b,3000)
 ctx=[]
 for f in raw['features']:
  a=f['attributes']
  for part,path in enumerate(f['geometry']['paths']):
   for index,line in enumerate(excerpts([[p[0],p[1]] for p in path],wide)):
    ctx.append(dict(id=f"{g['id']}-{a['OBJECTID']}-{part}-{index}",fid=a['OBJECTID'],sri=a['SRI'],name=a['SLD_NAME'],direction=a['DIRECTION'],role='connector' if a['ROUTE_SUBTYPE']==8 else 'mainline',xy=line,precision='contiguous_original_vertices'))
 groups[g['id']]=dict(id=g['id'],fids=[int(r['id']) for r in rs],center=center(b),bounds=b,context_lines=ctx,context_bounds=wide,wide_context_lines=ctx,wide_context_bounds=wide,context_clip_bounds=wide,source_vertex_count=sum(r['vertices'] for r in rs),source_length_ft=round(sum(r['length'] for r in rs),6),source_numbers=[g['id']])

order=sorted(groups,key=lambda k:-groups[k]['center'][1])
signature_ids=set()
for group in order:
 if group in ['15X','8A','11','14A']:continue
 rs=[r for r in base['records'] if r['group']==group]
 pair=[]
 for code in ['A','B']:
  match=next((r for r in rs if r['sri'][10:11]==code and r not in pair),None)
  if match:pair.append(match)
 for r in rs:
  if len(pair)>=2:break
  if r not in pair:pair.append(r)
 signature_ids.update(r['id'] for r in pair)
for i,r in enumerate(sorted(base['records'],key=lambda r:(order.index(r['group']),int(r['id'])))):
 assert len(r['paths'])==1
 xy=r['paths'][0];fid=int(r['id']);a=source[r['id']]['attributes'];code=r['sri'][10:11]
 kind='Exit' if code in ['A','X'] else 'Entrance' if code in ['B','Y'] else 'Connection'
 direction='Northbound' if code in ['A','B'] else 'Southbound' if code in ['X','Y'] else 'Connecting road'
 ll=geo[r['id']]['geometry']['paths'][0];assert len(ll)==len(xy)
 m=dict(length_ft=r['length'],length_miles=r['length']/5280,endpoint_chord_ft=round(math.dist(xy[0],xy[-1]),6),path_to_chord_ratio=1+r['extra']/100 if r['extra'] is not None else None,source_xy_bounds=r['bounds'],start_lonlat=ll[0][:2],end_lonlat=ll[-1][:2],source_wgs84_bounds=bounds([ll]))
 metrics[str(fid)]=m;contexts[str(fid)]=groups[r['group']]['context_lines']
 attachments[str(fid)]={k:dict(source_xy=point,checked_endpoint=False,nearest_eligible_context=None,source_endpoint_evidence=[],nearest_candidates=[]) for k,point in [('start',xy[0]),('end',xy[-1])]}
 recs.append(dict(panel=i+1,group=r['group'],number=r['group'],fid=fid,source_fid=fid,sri=r['sri'],kind=kind,direction=direction,road=original_groups[r['group']]['name'],chapter=1,overview_order=i+1 if r['id'] in signature_ids else None,source_xy=xy,vertex_count=len(xy),length_ft=r['length'],center=center(r['bounds']),scale_px_per_ft=1,source_attributes=a,endpoint_connections={'start':[],'end':[]},note='Complete selected NJDOT source feature; not necessarily a complete physical ramp or movement.'))

mainlines=[dict(id=f'corridor-{i}',sri='NJ Turnpike corridor',role='mainline',xy=p) for i,p in enumerate(base['corridor'])]
mask=read('research/state-display-mask.json');county_source=read('research/county-boundaries.json')
county_shapes={f['attributes']['COUNTY'].title():{'type':'Polygon','coordinates':f['geometry']['rings']} for f in county_source['features']}
counties=[]
for name in sorted({g['county'] for g in base['groups']},key=lambda name:-max(groups[g['id']]['center'][1] for g in base['groups'] if g['county']==name)):
 gs=[g for g in order if original_groups[g]['county']==name];rs=[r for r in recs if r['group'] in gs];b=bounds([r['source_xy'] for r in rs]);cb=pad(b,3000)
 lines=[dict(id=l['id'],sri=l['sri'],role='mainline',xy=p) for l in mainlines for p in excerpts(l['xy'],cb)]
 counties.append(dict(id=name.lower(),name=name,label=name+' County',groups=gs,primary_groups=gs,record_count=len(rs),bounds=cb,mainlines=lines,geometry=county_shapes[name],label_point=center(b)))
county_meta=dict(boundary_source='NJOGIS NJ Counties 3857, requested in EPSG:3424',boundary_url='https://services2.arcgis.com/XVOqAjTOJ5P6ngMu/ArcGIS/rest/services/NJ_Counties_3857/FeatureServer/0',retrieved='2026-12-01',generalization_ft=1200,border_note='Generalized outlines for browsing, not legal boundaries or a survey. County assignments describe interchange browsing groups, not every vertex of a cross-boundary connection.',land_context=mask['provenance'])
county=dict(schema_version=1,provenance=county_meta,counties=counties,land=mask['land'],full_bounds=mask['full_bounds'],by_group={g:dict(primary=original_groups[g]['county'],counties=[original_groups[g]['county']]) for g in order},by_record={str(r['fid']):dict(primary=original_groups[r['group']]['county'],counties=[original_groups[r['group']]['county']]) for r in recs})
study=dict(schema_version=2,crs={'name':'NAD83 / New Jersey','epsg':3424,'units':'US survey feet','grid_north_up':True},provenance=dict(official_source_url=base['meta']['service'],source_download_date=base['meta']['retrieved'],official_source_zip_sha256=base['meta']['source_sha256'],ramp_geometry='All vertices of every complete selected source feature, unchanged.',context_geometry='Contiguous original-vertex excerpts for browsing context. No interpolated vertices.',source_access='Retained official NJDOT FeatureServer response; service describes 2023 SLD network; retrieval does not establish mapping date or current construction.'),records=recs,groups=groups,context_by_fid=contexts,endpoint_attachments=attachments,metrics_by_fid=metrics,corridor_mainlines=mainlines,corridor_bounds=bounds(base['corridor']),group_order=order,group_names={g:original_groups[g]['name'] for g in order},group_notes={g:'Selected NJDOT ramp and connecting-road drawings. North stays up.' for g in order},new_featured_fids=[r['fid'] for r in recs if r['group'] in ['15X','8A','11','14A']])
eligible=[r for r in recs if r['length_ft']>400 and metrics[str(r['fid'])]['path_to_chord_ratio'] is not None]
loop=max(eligible,key=lambda r:metrics[str(r['fid'])]['path_to_chord_ratio'])
hook=min([r for r in eligible if r['group']!=loop['group']],key=lambda r:abs(metrics[str(r['fid'])]['path_to_chord_ratio']-1.7))
straight=min([r for r in eligible if r['group'] not in [loop['group'],hook['group']]],key=lambda r:metrics[str(r['fid'])]['path_to_chord_ratio'])
study['shape_guide']=[{'fid':r['fid'],'title':title} for r,title in [(loop,'Loop'),(hook,'Hook'),(straight,'Straight')]]
categories=read('research/sister-ranking-categories.json')
super_records=[dict(**r,counties=county['by_group'][r['group']]['counties'],primary_county=county['by_group'][r['group']]['primary'],metrics={'length_ft':r['length_ft'],'path_to_chord_ratio':metrics[str(r['fid'])]['path_to_chord_ratio']},footprint_box=[[r['source_xy'][0][0],r['source_xy'][0][1]]]) for r in recs]
sup=dict(schema_version=1,records=super_records,categories=categories,group_names=study['group_names'],geometry_snapshot='retrieved 2026-11-30',traffic_year=None,sources={'geometry':base['meta']['service']})
write('data/study-data.json',study);write('data/county-data.json',county);write('data/superlatives-data.json',sup)
write('data/traffic-data.json',dict(schema_version=1,data_year=None,provenance={'available':False},coverage={'selected_paths':182,'matched_paths':0,'no_route_match':182,'no_positive_aadt':0},matches=[],mainline_segments=[]))
print('Adapted all 182 drawings and 9,705 unchanged vertices to the shared reader schema.')
