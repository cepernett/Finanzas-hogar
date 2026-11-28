import re,unicodedata
from difflib import SequenceMatcher
def key(v):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',str(v)).encode('ascii','ignore').decode().lower()).strip()
def suggest(values):
 v=[key(x) for x in values if key(x)]
 return max(v,key=lambda x:(len(x.split()),len(x))).title() if v else ''
def similarity(a,b):return SequenceMatcher(None,key(a),key(b)).ratio()
