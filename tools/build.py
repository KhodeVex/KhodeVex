"""Generate self-contained animated SVGs for the KhodeVex profile."""
import json,math,random,hashlib,os,sys,urllib.request
from html import escape
from pathlib import Path
from datetime import date
from collections import Counter
root=Path(__file__).resolve().parents[1]
src=root/'tools/data.json'
data=json.loads(src.read_text())
if '--live' in sys.argv:
    query="""query { user(login:"KhodeVex"){
    contributionsCollection{ totalCommitContributions totalIssueContributions totalPullRequestContributions
      contributionCalendar { weeks { contributionDays {date contributionCount contributionLevel} } } }
    repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC){
      totalCount nodes{name stargazerCount languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
    }}"""
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),
        {'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=45) as response:
        result=json.load(response)
    if result.get('errors'): raise ValueError(result['errors'])
    u=result['data']['user']
    c=u['contributionsCollection']
    r=u['repositories']
    days={day['date']:day['contributionCount'] for week in c['contributionCalendar']['weeks'] for day in week['contributionDays']}
    grades=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    data['levels']={day['date']:grades.index(day['contributionLevel']) for week in c['contributionCalendar']['weeks'] for day in week['contributionDays']}
    assert len(days)>=365 and r['totalCount']==len(r['nodes'])
    sizes=Counter()
    stars={}
    for repo in r['nodes']:
        stars[repo['name']]=repo['stargazerCount']
        for e in repo['languages']['edges']: sizes[e['node']['name']]+=e['size']
    data.update(days=days,langs=dict(sizes.most_common()),stars=stars,
        stats=[c['totalCommitContributions'],c['totalPullRequestContributions'],c['totalIssueContributions'],sum(stars.values()),len(stars)])
    src.write_text(json.dumps(data,indent=2))
days=[(date.fromisoformat(k),v) for k,v in sorted(data['days'].items())]
total=sum(v for _,v in days)
P=['#112016','#0E4429','#006D32','#26A641','#39D353']
ink,muted,edge='#EEF8F0','#8FB09A','#1A2E1F'
green,lime=P[3:]
rng=random.Random(95041997)
out=[]
add=out.append
def anim(delay,kind='fade'):
    return f'class="{kind}" style="animation-delay:{delay:.3f}s"'
def square(x,y,s,color,d=None,r=2,extra=''):
    a=anim(d,'pop') if d is not None else ''
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{s:.2f}" height="{s:.2f}" rx="{r}" fill="{color}" {a} {extra}/>'
def box(*args,**kwargs):add(square(*args,**kwargs))
def txt(x,y,s,t,color=ink,d=.2,b=False,align='start'):
    add(f'<text x="{x:.2f}" y="{y}" font-size="{s}" font-weight="{700 if b else 400}" text-anchor="{align}" fill="{color}" {anim(d)}>{escape(str(t))}</text>')
def begin(w,h,duration,title):
    out.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}"><style>')
    add("text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}")
    for name,start,mid in [('pop','scale(.2)','scale(1.18)'),('drop','translateY(-70px)','translateY(4px)'),('fade','translateY(6px)','none')]:
        a=100/duration
        add(f'@keyframes {name}{{0%,{100-1.35*a:.2f}%,100%{{opacity:0;transform:{start}}}{.27*a:.2f}%{{opacity:1;transform:{mid}}}{.45*a:.2f}%,{100-1.7*a:.2f}%{{opacity:1;transform:none}}}}')
    add("""@keyframes pixel{0%,90.36%,100%{opacity:0;transform:scale(.3)}1.93%{opacity:1;transform:scale(1.15)}3.21%,87.86%{opacity:1;transform:none}0%,15%,100%{fill:var(--seed)}18.57%,90.36%{fill:var(--final)}}
    @keyframes shine{0%,33%{transform:translateX(0)}43.71%,100%{transform:translateX(960px)}}
    @keyframes draw{0%,91%,100%{stroke-dashoffset:156}13%,86%{stroke-dashoffset:0}}
    .pop,.fade,.drop,.pixel,.shine,.draw{animation:var(--fx) DURs ease-out infinite backwards}
    .pop,.pixel{transform-origin:center;transform-box:fill-box}.pop{--fx:pop}.pixel{--fx:pixel}.fade{--fx:fade}.drop{--fx:drop}.shine{--fx:shine}.draw{--fx:draw;animation-timing-function:linear}
    @media(prefers-reduced-motion:reduce){*{animation:none!important}.shine{display:none}}</style>""".replace('DUR',str(duration)))
    add(f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" fill="#0A140D" rx="14" stroke="{edge}"/>')
def save(name):
    (root/'assets'/(name+'.svg')).write_text(''.join(out)+'</svg>\n')
def heading(label,sub,x=40,y=52):
    for i,c in enumerate([2,3,4,1,2,4]):box(x+i%3*11,y-15+i//3*11,8,P[c],i*.055,1.5)
    txt(x+44,y,24,label,ink,.16,True)
    txt(x+58+len(label)*14.4,y,18,sub,muted,.30)
def legend(x,y):
    txt(x-8,y,14,'Less',muted,1.6,False,'end')
    for i,c in enumerate(P):box(x+i*16,y-11,12,c,1.64+i*.06)
    txt(x+84,y,14,'More',muted,1.95)
def command(y,s,size,x,speed):
    txt(x,y,size,'$',green,.1,True)
    for i,ch in enumerate(s):
        if ch!=' ':txt(x+1.25*size+i*.6*size,y,size,ch,ink if size==24 else muted,.23+i*speed)
begin(1280,420,14,'KhodeVex | Cyber Security & Networking')
tones=[P[0],P[1],'#07592e',P[2],'#138a3a',green,'#30bd4a',lime]
for j,row in enumerate(data['portrait']):
    for i,c in enumerate(row):
        box(36+i*360/28,30+j*360/28,10.8,tones[int(c)],math.hypot(i-13.5,j-13.5)*.09+rng.random()*.15,1.6)
txt(452,78,18,'~/KhodeVex $ whoami',muted)
font={'K':[17,18,20,24,20,18,17],'h':[16,16,22,25,17,17,17],'o':[0,0,14,17,17,17,14],'d':[1,1,13,19,17,17,15],'e':[0,0,14,17,31,16,14],'V':[17,17,17,17,17,10,4],'x':[0,0,17,10,4,10,17]}
mask=[]
for i in range(49):
    for j in range(7):
        x,y=452+i*16,102+j*16
        lit=1<=i<=47 and (i-1)%6<5 and font['KhodeVex'[(i-1)//6]][j] & (16>>((i-1)%6))
        col=lime if lit else P[0]
        if lit:mask.append(square(x,y,12.8,'white',r=2.4))
        seed=rng.choice(P[:4]+P[:2])
        box(x,y,12.8,col,r=2.4,extra=f'class="pixel" style="--seed:{seed};--final:{col};animation-delay:{i*.035+j*.014:.3f}s"')
add('<defs><linearGradient id="light"><stop stop-color="white" stop-opacity="0"/><stop offset=".5" stop-color="white" stop-opacity=".7"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient><clipPath id="name">'+''.join(mask)+'</clipPath></defs><g clip-path="url(#name)"><rect class="shine" x="292" y="98" width="160" height="120" fill="url(#light)"/></g>')
legend(1116,238)
txt(452,288,36,'Cyber Security & Networking',ink,1.2,True)
add(f'<g {anim(1.4,"pop")} stroke="{green}" fill="none" stroke-width="2"><path d="M462 334 Q446 314 462 312 Q478 314 462 334Z"/><circle cx="462" cy="320" r="2.5"/></g>')
txt(482,330,22,'Linux • Python • TypeScript',muted,1.46)
txt(452,372,20,'@KhodeVex',green,1.7)
save('header')
begin(1280,376,12,'About KhodeVex')
heading('About','git log --graph')
add(f'<rect x="28" y="78" width="1224" height="276" rx="10" stroke="{edge}" fill="none"/>')
command(118,'git log --graph --oneline --decorate',18,52,.024)
add(f'<path d="M66 168v156" stroke="{green}" stroke-width="3" stroke-dasharray="156" {anim(1.2,"draw")}/>')
for i,(line,tag) in enumerate([('Information security student building hands-on labs.','now'),('Exploring Linux, networking and web security.','focus'),('Building an interactive playground for learning REST APIs.','project'),(f'{total:,} contributions in the last year','last 12 months')]):
    y=175+i*52
    d=1.2+.45*i
    box(57,y-16,18,green if i else lime,d,3)
    txt(96,y,20,hashlib.sha256(line.encode()).hexdigest()[:7],green,d+.1)
    if not i:txt(192,y,20,'(HEAD -> main)',lime,d+.14,True)
    txt(192 if i else 372,y,20,line,ink,d+.2)
    txt(1228,y,18,tag,muted,d+.26,False,'end')
save('about')
begin(630,400,11,'GitHub statistics')
heading('Stats','last 12 months',30,50)
for i in range(59):box(24+i*10,322,7,edge,r=1)
for i,(label,n) in enumerate(zip(['Commits','PRs','Issues','Stars','Repos'],data['stats'])):
    x=79+i*118
    height=round(9*math.log1p(n)/math.log1p(max(1,*data['stats'])))
    if n:height=max(2,height)
    for j in range(height):
        add(f'<g {anim(.36+.2*i+.07*j,"drop")}>')
        for k in range(3):box(x-28.5+k*20,298-20*j,17,P[1+int(j/2.5)],r=2.5)
        add('</g>')
    txt(x,304-height*20,24,f'{n:,}',ink,1.1+i*.2,True,'middle')
    txt(x,352,17,label,muted,.3+i*.2,False,'middle')
txt(315,382,13,'log scale',muted,1.7,False,'middle')
save('stats')
begin(630,400,12,'Languages by code size')
heading('Languages','by code size',30,50)
langs=list(data['langs'].items())
if len(langs)>6:langs=langs[:5]+[('Other',sum(v for _,v in langs[5:]))]
start=acc=0
for i,(lang,n) in enumerate(langs):
    acc+=n
    stop=round(100*acc/sum(data['langs'].values()))
    color=[lime,green,P[2],P[1],muted,'#b3ecc8'][i]
    for j in range(start,stop):box(34+j%10*25,86+j//10*25,21,color,.3+.023*j,3)
    box(314,96+i*40,18,color,.6+i*.25,3)
    txt(346,112+i*40,19,lang[:16],ink,.68+i*.25)
    txt(596,112+i*40,19,f'{stop-start}%',ink,.76+i*.25,True,'end')
    start=stop
txt(34,380,14,'1 square = 1%',muted,2)
save('languages')
begin(1280,330,14,'Contribution calendar and streaks')
heading('Contributions','last 12 months')
offset=(days[0][0].weekday()+1)%7
run=best=end=0
for i,(_,n) in enumerate(days):
    run=run+1 if n else 0
    if run>best:best,end=run,i
prev=-5
step=min(15,780/((offset+len(days)-1)//7))

for i,(day,n) in enumerate(days):
    col,row=divmod(i+offset,7)
    x=96+col*step
    if (i==0 or day.day==1) and col-prev>=3:
        txt(x,100,14,day.strftime('%b'),muted,.1+col*.035)
        prev=col
    border='stroke="#EEF8F0" stroke-width="1.1" stroke-opacity=".8"' if end-best<i<=end else ''
    level=data['levels'][day.isoformat()]
    box(x,112+15*row,12,P[level],.2+col*.043+row*.055,2.4,border)
for i,s in enumerate(['Mon','Wed','Fri']):txt(86,137+i*30,14,s,muted,.3,False,'end')
box(96,234,12,green,1.3,2,'stroke="white"')
txt(118,245,14,'longest streak',muted,1.4)
legend(768,245)
txt(96,285,17,f'{total:,} contributions in the last year',ink,2.5)
for i in range(19):box(928,84+i*12,6,edge,r=1)
def interval(last,length):
    if not length:return 'No active streak'
    a,b=days[last-length+1][0],days[last][0]
    return a.strftime('%b %d')+' - '+b.strftime('%b %d, %Y')
for i,(label,num,span) in enumerate([('Total contributions',f'{total:,}',days[0][0].strftime('%b %d, %Y')+' - Present'),('Current streak',str(run)+' day'+('s' if run!=1 else ''),interval(len(days)-1,run)),('Longest streak',str(best)+' day'+('s' if best!=1 else ''),interval(end,best))]):
    y=96+80*i
    txt(960,y,16,label,muted,.7+i*.5)
    txt(960,y+32,30,num,ink if i<2 else green,1+i*.5,True)
    txt(960,y+54,15,span,muted,1.2+i*.5)
save('calendar')
begin(1280,100,10,'Projects')
heading('Projects','click a card to open it',40,60)
for i in range(26):box(798+i*17,41,13,P[i//6 if i<24 else 4],.2+i*.05)
save('projects')
base='https://github.com/KhodeVex'
projects=[('Live-learn-and-test-APIs','Test REST requests, read examples and inspect logs.','JavaScript','#f1e05a',1),('daily-commits','A daily record of GitHub activity.','Activity',green,0)]
for i,(name,desc,lang,color,stars) in enumerate(projects):
    begin(630,210,10,name)
    add(f'<path d="M34 61V36a4 4 0 0 1 4-4h14v26H38a4 4 0 0 0 0 8h14" fill="none" stroke="{green}" stroke-width="2" {anim(.2,"pop")}/>')
    for j in range(9):box(564+j%3*13,26+j//3*13,10,P[1+(j%3+j//3+1)*3//5],.3+j*.08)
    txt(70,54,26,name,ink,.35,True)
    txt(70,80,15,'github.com/KhodeVex/'+name,muted,.55)
    txt(30,122,18,desc,ink,.8)
    box(30,170,13,color,1)
    txt(51,182,16,lang,muted,1.1)
    txt(600,182,16,'★ '+str(data.get('stars',{}).get(name,stars)),muted,1.2,False,'end')
    save('repo'+str(i))
links=[('GitHub',base),('Instagram','https://instagram.com/KhodeVex'),('YouTube','https://youtube.com/@KhodeVex')]
for label,url in links:
    begin(300,84,10,label)
    for i,c in enumerate([2,3,3,4]):box(26+i%2*17,25+i//2*17,14,P[c],.2+i*.08)
    txt(76,51,22,label,ink,.4,True)
    for i,(x,y) in enumerate([(0,4),(1,3),(2,2),(3,1),(4,0),(2,0),(3,0),(4,1),(4,2)]):box(244+x*6,27+y*6,5,green,.55+i*.06,1)
    save(label.lower())
begin(1280,210,12,'git push origin main')
command(62,'git push origin main',24,40,.06)
for i in range(50):box(40+24*i,88,19,P[1+i*4//50],1.7+.036*i,2.5)
txt(40,160,24,'Everything up-to-date',green,3.55,True)
txt(1240,160,16,'github.com/KhodeVex',muted,3.75,False,'end')
save('footer')
def img(name,alt,w=100,url=None):
    tag=f'<img src="assets/{name}.svg" width="{w}%" alt="{escape(alt)}">'
    return f'<a href="{url}">{tag}</a>' if url else tag
rows=[img('header','KhodeVex | Cyber Security & Networking'),img('about','Information security student building hands-on labs'),
 img('stats','GitHub stats',49)+' '+img('languages','Languages by code size',49),
 img('calendar','Contributions and streaks',100,base+'?tab=overview'),img('projects','Projects'),
 ' '.join(img('repo'+str(i),item[0],49,base+'/'+item[0]) for i,item in enumerate(projects)),
 ' '.join(img(label.lower(),label,24,url) for label,url in links),img('footer','git push origin main')]
(root/'README.md').write_text('\n\n'.join('<p align="center">'+row+'</p>' for row in rows)+'\n')
