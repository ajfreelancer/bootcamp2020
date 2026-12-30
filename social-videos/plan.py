"""Builds schedule.json from the two captions files. plan.py <first-date> [urls.json]  (urls.json: {"file.mp4": "https://..."})"""
import re,sys,json,datetime as D,os
h=os.path.dirname(os.path.abspath(__file__));U=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}
R=re.findall(r'## Day \d+: (\S+\.mp4)\n(.*?)(?=\n## |\Z)',open(h+'/roofing/captions.md').read(),re.S)
P=re.findall(r'## Day \d+: (\S+\.mp4)\n(.*?)(?=\n## |\Z)',open(h+'/captions.md').read(),re.S)
T=re.search(r'## Tip:[^\n]*\n(.*)\Z',open(h+'/captions.md').read(),re.S).group(1)
T=re.sub(r'\(Scenes made with AI[^\n]*\)\n+','',T)
d=D.date.fromisoformat(sys.argv[1]);out=[]
for q,(f,c) in enumerate(R+[('tip-shower-tanking.mp4',T)]+P):
    # project videos show real photos, so only the voice is AI
    c=c.strip()+'\n\n'+('Voice made with AI.' if (f,c) in P else 'Voice and some scenes made with AI.')
    out.append(dict(date=str(d+D.timedelta(q)),time='18:00',timezone='Europe/London',file=f,url=U.get(f,''),ai_label=True,caption=c.strip()))
json.dump(out,open(h+'/schedule.json','w'),indent=1,ensure_ascii=False)
for o in out:print(o['date'],o['file'],len(o['caption']),'url' if o['url'] else '-')
