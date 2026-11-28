import re,datetime,pandas as pd
def normalize(value,year,docdate=None,mode='por_fila'):
 if mode!='por_fila':return docdate
 s=str(value or '').strip()
 m=re.fullmatch(r'(\d{1,2})[/-](\d{1,2})',s)
 if m:
  try:return datetime.date(int(year),int(m.group(2)),int(m.group(1))).isoformat()
  except:return None
 d=pd.to_datetime(s,errors='coerce',dayfirst=True)
 if pd.isna(d):return None
 if d.year<1900:
  try:d=d.replace(year=int(year))
  except:return None
 return d.strftime('%Y-%m-%d')
