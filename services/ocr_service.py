from services.document_service import words,page_size
def scaled(profile,model,size):
 b=profile['base_referencia'];sx=size[0]/b['page_width'];sy=size[1]/b['page_height'];f=lambda r:[r[0]*sx,r[1]*sy,r[2]*sx,r[3]*sy]
 return {'table_rects':[f(r) for r in model.get('table_rects',[])],'columns':{k:[f(r) for r in v] for k,v in model.get('columns',{}).items()}}
def extract(doc,page,profile,model):
 m=scaled(profile,model,page_size(doc,page));ws=words(doc,page);inside=lambda x,r:r[0]<=(x['x0']+x['x1'])/2<=r[2] and r[1]<=(x['y0']+x['y1'])/2<=r[3];rows=[]
 for x in sorted(ws,key=lambda z:((z['y0']+z['y1'])/2,z['x0'])):
  if m['table_rects'] and not any(inside(x,r) for r in m['table_rects']):continue
  y=(x['y0']+x['y1'])/2;r=next((r for r in rows if abs(r['y']-y)<7),None);r['words'].append(x) if r else rows.append({'y':y,'words':[x]})
 out=[]
 for i,r in enumerate(rows):
  q={'_page':page,'_row_id':f'{page}-{i}','_boxes':{}}
  for f,rects in m['columns'].items():
   h=[x for x in r['words'] if any(inside(x,z) for z in rects)];q[f]=' '.join(x['text'] for x in sorted(h,key=lambda z:z['x0']))
   if h:q['_boxes'][f]=[min(x['x0'] for x in h),min(x['y0'] for x in h),max(x['x1'] for x in h),max(x['y1'] for x in h)]
  if sum(bool(str(v).strip()) for k,v in q.items() if not k.startswith('_'))>=2:out.append(q)
 return out
