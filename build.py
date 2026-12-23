import json, os, sys, math, re, textwrap
from pathlib import Path
from urllib.request import Request,urlopen
from html import escape
from xml.etree import ElementTree as ET

user='TharunEdrik1000'
cfg=json.loads(Path('theme.json').read_text())
bg,line,mid,ink=cfg['palettes'][cfg['active']]
assert all(re.fullmatch('#[a-fA-F0-9]{6}',c) for c in (bg,line,mid,ink))
demo='--demo' in sys.argv
live='--live' in sys.argv
assert not (demo and live)
out=Path('demo' if demo else 'assets')
out.mkdir(exist_ok=True)
repos=[]
weeks=[]
if live:
    query="""query($login:String!,$cursor:String){
    user(login:$login){
      contributionsCollection{contributionCalendar{weeks{contributionDays{weekday contributionCount}}}}
      repositories(first:100,after:$cursor,privacy:PUBLIC,ownerAffiliations:[OWNER],orderBy:{field:PUSHED_AT,direction:DESC}){
       pageInfo{hasNextPage endCursor}
       nodes{name visibility isFork isArchived description stargazerCount primaryLanguage{name}}
      }
    }}"""
    cursor=None
    while True:
        req=Request('https://api.github.com/graphql',json.dumps(dict(query=query,variables=dict(login=user,cursor=cursor))).encode(),
                    {'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
        with urlopen(req,timeout=45) as res:
            data=json.load(res)
        if data.get('errors'): raise RuntimeError(data['errors'])
        u=data['data']['user']
        weeks=[{d['weekday']:d['contributionCount'] for d in w['contributionDays']} for w in u['contributionsCollection']['contributionCalendar']['weeks']]
        page=u['repositories']
        repos.extend(r for r in page['nodes'] if r['visibility']=='PUBLIC')
        if not page['pageInfo']['hasNextPage']: break
        cursor=page['pageInfo']['endCursor']
    if not weeks: raise ValueError('Missing contribution calendar')
elif demo:
    import random
    rng=random.Random(12)
    weeks=[{j:rng.choice([0,0,0,1,2,5,12]) for j in range(7)} for i in range(53)]
    for n,d,l in [('KitStamp','Approve jersey orders before printing.','TypeScript'),('NodeFrame','Connect sensors with modular plugins.','Python'),('Sample-UI','A workspace for interface experiments.','JavaScript'),('Sample-CLI','Inspect local files from the terminal.','Java')]:
        repos.append(dict(name=n,description=d,primaryLanguage=dict(name=l),isFork=False,isArchived=False,stargazerCount=0))

def t(x,y,s,size=18,c=None,bold=False,anchor='start'):
    font='Arial,sans-serif' if bold else 'monospace'
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{c or ink}">{escape(str(s))}</text>'
def path(d,c=None,fill='none',w=1):
    return f'<path d="{d}" fill="{fill}" stroke="{c or line}" stroke-width="{w}"/>'
def save(name,h,s,w=1000):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" rx="16" fill="{bg}"/>'+s+'</svg>'
    ET.fromstring(svg)
    (out/(name+'.svg')).write_text(svg,encoding='utf8')
def ring(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}"/>'
s=''.join(path(f'M{x} 0v290') for x in range(610,1000,32))
s+=''.join(path(f'M610 {y}h390') for y in range(17,290,32))
for r in (74,107,127): s+=ring(803,145,r,mid)
s+='<g stroke="'+ink+'" fill="none"><animateTransform attributeName="transform" type="rotate" from="0 803 145" to="360 803 145" dur="36s" repeatCount="indefinite"/>'
for i in range(26):
    s+=f'<ellipse cx="803" cy="145" rx="93" ry="39" transform="rotate({i*7} 803 145)" opacity=".64"/>'
s+='</g>'+path('M655 145h296M803 10v270',mid)+ring(803,145,9,ink)
s+=t(42,52,'TE   /   COMPUTER SCIENCE & ENGINEERING',17,mid)+t(36,160,'THARUN',86,ink,True)+t(430,160,'.EXE',63,mid,True)
s+=t(43,209,'Tharun Edrik   /   Software developer',21)+t(43,252,'WEB SYSTEMS     +     IoT     +     DEVELOPER TOOLS',15,mid)
s+=f'<rect x="42" y="67" height="2" width="55" fill="{ink}"><animate attributeName="width" values="55;510;55" dur="6s" repeatCount="indefinite"/></rect>'
save('header',290,s)
save('stack',92,t(32,54,'STACK',17,mid)+''.join(t(195+i*120,55,n,21,ink,True,'middle') for i,n in enumerate(cfg['stack'])))
priority=[n.lower() for n in cfg['priority']]
def rank(r):
    n=r['name'].lower()
    return priority.index(n) if n in priority else len(priority)
cards=sorted([r for r in repos if not r['isFork'] and not r['isArchived'] and r['name'].lower()!=user.lower()],key=rank)[:4]
def img(n,alt,w=100):
    return f'<img src="{out}/{n}.svg" width="{w}%" alt="{escape(alt)}">'
md=img('header','Tharun Edrik · Software developer')+'\n\n'+img('stack',', '.join(cfg['stack']))+'\n\n'
if cards: md+='### Selected projects\n\n'
for i,r in enumerate(cards):
    name=r['name']
    assert re.fullmatch(r'[\w.-]+',name)
    lang=(r['primaryLanguage'] or {}).get('name','Repository')
    s=t(25,37,lang.upper(),16,mid)+t(24,90,name[:21]+"…" if len(name)>22 else name,min(36,360/min(22,len(name))),ink,True)
    for k in range(9):
        s+=f'<rect x="412" y="30" width="44" height="44" fill="none" stroke="{mid}" transform="rotate({k*(i+2)*2} 434 52)"/>'
    for j,v in enumerate(textwrap.wrap(' '.join((r['description'] or 'View source on GitHub').split()),39,max_lines=2,placeholder='…')):
        s+=t(25,132+j*25,v,18,mid)
    save('p'+str(i),186,s,490)
    card=img('p'+str(i),name,49)
    md+=(card if demo else f'<a href="https://github.com/{user}/{name}">{card}</a>')+(' ' if i%2==0 else '\n\n')
for i in range(len(cards),4): (out/f'p{i}.svg').unlink(missing_ok=True)
if weeks:
    vals=[v for week in weeks for v in week.values()]
    stats=[('PUBLIC REPOS',len(repos)),('STARS',sum(r['stargazerCount'] for r in repos)),('CONTRIBUTIONS',sum(vals)),('ACTIVE DAYS',sum(v>0 for v in vals))]
    save('stats',118,''.join(t(35+i*245,38,l,16,mid)+t(34+i*245,91,f'{v:,}',41,ink,True) for i,(l,v) in enumerate(stats)))
    s=t(32,41,'CONTRIBUTION CITY',21,ink,True)+t(966,40,'LAST YEAR   /   HEIGHT = ACTIVITY',16,mid,False,'end')
    a=t(32,38,'SIGNAL RUN',21,ink,True)+t(966,38,'SUN → SAT   /   ONE COLUMN PER WEEK',15,mid,False,'end')
    route=[]
    peak=math.log1p(max(vals) or 1)
    for i,week in enumerate(weeks):
        for j in range(7):
            v=week.get(j,0)
            h=round(112*math.log1p(v)/peak)
            x=133+15*i-15*j
            y=172+1.65*i+9*j
            if h:
                s+=path(f'M{x-13} {y-h}l13 5v{h}l-13 -5Z',bg,mid)+path(f'M{x} {y-h+5}l13 -5v{h}l-13 5Z',bg,line)
            s+=path(f'M{x} {y-h-5}l13 5 -13 5 -13 -5Z',bg,ink if v else line)
    for j in range(7):
        for i in (range(len(weeks)) if j%2==0 else reversed(range(len(weeks)))):
            x,y=42+i*17,67+j*17
            route.append(f'{x},{y}')
            v=weeks[i].get(j,0)
            a+=f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="{line}"/>'
            if v:
                p=len(route)/(len(weeks)*7)
                a+=f'<circle cx="{x}" cy="{y}" r="{3+v/(max(vals) or 1)*2}" fill="{ink}"><animate attributeName="opacity" values="1;0;0" calcMode="discrete" keyTimes="0;{min(.999,p)};1" dur="28s" repeatCount="indefinite"/></circle>'
    a+=f'<g><animateMotion path="M{" L".join(route)}" rotate="auto" dur="28s" repeatCount="indefinite"/>'+path('M10 0L-7 -8 -4 0 -7 8Z',ink,bg,2)+'</g>'
    save('city',342,s)
    save('run',195,a)
    md+='\n\n'+img('stats',', '.join(f'{v} {l}' for l,v in stats))+'\n\n'+img('city','3D contribution city')+'\n\n'+img('run','Signal Run · animated contribution grid')
md+=f'\n\n[All repositories ↗](https://github.com/{user}?tab=repositories)\n'
if demo:
    Path('Preview.html').write_text('<meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>body{background:'+bg+';color:'+ink+';font:16px system-ui;margin:3% auto;width:94%;max-width:940px}img{margin-bottom:10px}div{display:flex;justify-content:space-between}</style><p>DESIGN PREVIEW · Sample projects and activity</p>'+''.join('<div>'+v+'</div>' for v in md.splitlines() if '<img' in v),encoding='utf8')
else:
    Path('README.md').write_text(md,encoding='utf8')
