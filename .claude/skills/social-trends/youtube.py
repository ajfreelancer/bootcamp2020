"""Most watched Shorts for a search, from YouTube's public search page. youtube.py [--month|--year] "flat roof uk" "roof leak" ...
Prints views, title and link. --month keeps videos posted in the last month. Do not open the video pages with a script: YouTube blocks that. Low volume only: a few searches a week."""
import sys,re,json,time,urllib.parse,urllib.request
def num(s):
    m=re.search(r'([\d.,]+)\s*(thousand|million|billion|K|M|B)?\s+views',s or '',re.I)
    return float(m.group(1).replace(',',''))*{'t':1e3,'k':1e3,'m':1e6,'b':1e9}.get((m.group(2) or ' ')[0].lower(),1) if m else 0
seen={}
def walk(o):
    if isinstance(o,dict):
        if 'shortsLockupViewModel' in o:
            v=o['shortsLockupViewModel'];a=v.get('accessibilityText','');seen[v['entityId'][-11:]]=(num(a),re.sub(r',\s*[\d.,]+\s*(thousand|million|billion|K|M|B)?\s+views.*','',a,flags=re.I))
        if 'videoRenderer' in o:
            v=o['videoRenderer'];seen[v['videoId']]=(num(v.get('viewCountText',{}).get('simpleText')),v['title']['runs'][0]['text']+' ['+v.get('publishedTimeText',{}).get('simpleText','')+', '+v.get('lengthText',{}).get('simpleText','')+']')
        for x in o.values():walk(x)
    elif isinstance(o,list):
        for x in o:walk(x)
av=sys.argv[1:];SP='&sp=EgIIBA%3D%3D' if '--month' in av else '&sp=EgIIBQ%3D%3D' if '--year' in av else ''
for q in [x for x in av if x[:2]!='--']:
    u='https://www.youtube.com/results?hl=en-GB&gl=GB&search_query='+urllib.parse.quote(q)+SP
    s=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read().decode('utf8','ignore')
    m=re.search(r'ytInitialData = (\{.*?\});</script>',s,re.S)
    if m:walk(json.loads(m.group(1)))
    else:print('no result page for',q)
    time.sleep(1.5)
if not seen:print('nothing found')
for i,(n,t) in sorted(seen.items(),key=lambda x:-x[1][0])[:25]:print(f'{int(n):>12,}  {t[:85]}  https://youtu.be/{i}')
