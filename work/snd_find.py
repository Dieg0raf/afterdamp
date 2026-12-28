# search Wikimedia Commons for freely licensed recordings. prints title, seconds, licence
import json,urllib.request,urllib.parse,sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'sound-library-search/1.0'}
def q(term):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=f'filetype:audio {term}',gsrnamespace=6,gsrlimit=14,prop='imageinfo',iiprop='url|size|extmetadata|mime',iiextmetadatafilter='LicenseShortName|Artist'))
    try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
    except Exception as e: return term,[str(e)]
    o=[]
    for p in d.get('query',{}).get('pages',{}).values(): i=p['imageinfo'][0]; m=i.get('extmetadata',{}); o.append((p['title'][5:],round(i.get('duration',0),1),m.get('LicenseShortName',{}).get('value','?'),i['url']))
    return term,o
with ThreadPoolExecutor(3) as ex:
    for t,o in ex.map(q,sys.argv[1:]):
        print('##',t)
        for r in o: print('  ',*(r[:3] if isinstance(r,tuple) else (r,)),sep=' | ')
