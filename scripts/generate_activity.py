#!/usr/bin/env python3
"""Generate self-hosted, README-safe editorial contribution artwork.
Requires GITHUB_TOKEN; uses GitHub's GraphQL API and Python standard library.
"""
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
import urllib.error
import urllib.request

OWNER = os.environ.get('PROFILE_USERNAME', 'naily247')
TOKEN = os.environ.get('GITHUB_TOKEN')
OUT = Path(__file__).resolve().parents[1] / 'assets'
OUT.mkdir(exist_ok=True)
if not TOKEN:
    raise SystemExit('GITHUB_TOKEN is required. No placeholder statistics will be generated.')

QUERY = '''query($login:String!, $cursor:String) {
 user(login:$login) {
   contributionsCollection { contributionCalendar {
     totalContributions weeks { contributionDays { date contributionCount } }
   }}
   repositories(first:100, after:$cursor, privacy:PUBLIC, ownerAffiliations:OWNER) {
     totalCount pageInfo { hasNextPage endCursor } nodes { stargazerCount }
   }
 }
}'''

def fetch(cursor=None):
    payload=json.dumps({'query':QUERY,'variables':{'login':OWNER,'cursor':cursor}}).encode()
    req=urllib.request.Request('https://api.github.com/graphql', data=payload,
        headers={'Authorization':f'Bearer {TOKEN}', 'Accept':'application/vnd.github+json',
                 'Content-Type':'application/json', 'User-Agent':'editorial-github-profile'})
    with urllib.request.urlopen(req,timeout=35) as response:
        result=json.load(response)
    if result.get('errors') or not result.get('data',{}).get('user'):
        raise RuntimeError('GitHub GraphQL error: '+str(result.get('errors','user not found')))
    return result['data']['user']

user=fetch()
calendar=user['contributionsCollection']['contributionCalendar']
repo_data=user['repositories']
repo_count=repo_data['totalCount']
stars=sum(n['stargazerCount'] for n in repo_data['nodes'])
while repo_data['pageInfo']['hasNextPage']:
    user=fetch(repo_data['pageInfo']['endCursor'])
    repo_data=user['repositories']
    stars+=sum(n['stargazerCount'] for n in repo_data['nodes'])
weeks=calendar['weeks']
days=[d for week in weeks for d in week['contributionDays']]
if not days:
    raise RuntimeError('GitHub returned no contribution days')

BG='#09090B'; IVORY='#EFE8E2'; MUTED='#B6ABB0'; WINE='#6E2D40'
COLORS=[('#142329','#111B20','#0B1519'),('#145156','#103F44','#0D363B'),
        ('#147B7C','#0D5256','#104448'),('#289A9A','#12696E','#105C62'),
        ('#74BEB9','#368C8A','#267878')]


def esc(s): return html.escape(str(s),quote=True)
def line(x1,y1,x2,y2,color='#3E343A'):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="1"/>'
def txt(x,y,value,size=17,color=IVORY,attrs='',font='Georgia,serif'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="{font}" {attrs}>{esc(value)}</text>'

def cube(x,y,level,when):
    height=2+level*9
    top,left,right=COLORS[level]
    x=round(x,2);y=round(y,2)
    # Shared g keeps all three faces together. CSS motion is optional: static fallback is always visible.
    return (f'<g class="cube" style="animation-delay:{when:.2f}s">'
      f'<polygon points="{x},{y-height} {x+9},{y-height-4} {x+17},{y-height} {x+8},{y-height+4}" fill="{top}"/>'
      f'<polygon points="{x},{y-height} {x+8},{y-height+4} {x+8},{y+4} {x},{y}" fill="{left}"/>'
      f'<polygon points="{x+8},{y-height+4} {x+17},{y-height} {x+17},{y} {x+8},{y+4}" fill="{right}"/>'
      '</g>')

# The live image includes no fake counts and is generated on successful API fetch only.
W,H=1400,580
p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Real GitHub contributions and public repository statistics for {esc(OWNER)}">',
   '<style>@media(prefers-reduced-motion:no-preference){.cube{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}}@keyframes rise{from{transform:translateY(18px);opacity:.1}to{transform:translateY(0);opacity:1}}</style>',
   f'<rect width="{W}" height="{H}" fill="{BG}"/>',
   txt(58,53,'04  /  CONTRIBUTION LANDSCAPE',20,IVORY,'letter-spacing="3"'),
   txt(1342,53,'GITHUB  /  REAL ACTIVITY',15,MUTED,'text-anchor="end" letter-spacing="2"'),
   line(58,69,1342,69,WINE),
   txt(58,119,'A year, in perspective.',38),
   txt(58,151,'Daily contributions, translated into an isometric study.',17,MUTED),
   line(990,104,990,490),
   txt(1023,120,'05  /  AT A GLANCE',20,IVORY,'letter-spacing="2"'),
   line(1023,140,1342,140)]

# GitHub's week/day order is used directly. Every cube corresponds to one calendar day.
values=[]
for week_idx, week in enumerate(weeks):
    for d in week['contributionDays']:
        date=dt.date.fromisoformat(d['date'])
        values.append((week_idx,date.weekday(),d['contributionCount'],d['date']))
# Use GitHub calendar positions; weekday() normalized Monday-first for visibility.
max_count=max(v[2] for v in values)
def level(count):
    if count==0: return 0
    if max_count<=1: return 2
    ratio=math.log1p(count)/math.log1p(max_count)
    return max(1,min(4,math.ceil(ratio*4)))

for wi,day,c,date in sorted(values,key=lambda v:v[0]+v[1]/7):
    x=108+wi*15.4-day*6.4
    y=322+wi*2.1+day*10
    p.append(cube(x,y,level(c),min(1.7,wi*.03)))

p.extend([
    txt(70,486,days[0]['date'],14,MUTED,'letter-spacing="1"'),
    txt(920,486,days[-1]['date'],14,MUTED,'text-anchor="end" letter-spacing="1"'),
    txt(60,531,'SOURCE  /  GITHUB CONTRIBUTION CALENDAR',14,MUTED,'letter-spacing="1.2"'),
])
metrics=[('CONTRIBUTIONS',str(calendar['totalContributions']),'Rolling GitHub calendar'),
         ('PUBLIC REPOSITORIES',str(repo_count),'Owned public repositories'),
         ('PUBLIC REPO STARS',str(stars),'Across owned public repositories')]
for i,(label,value,sub) in enumerate(metrics):
    y=199+i*105
    p.append(txt(1023,y,value,39))
    p.append(txt(1135,y-15,label,14,'#E3D8D5','letter-spacing=".5"'))
    p.append(txt(1135,y+11,sub,12,MUTED))
    if i<2:p.append(line(1023,y+35,1342,y+35,'#342F34'))
p.extend([line(58,552,1342,552,WINE),
          '<rect x="58" y="557" width="126" height="2" fill="#6E2D40"/><rect x="184" y="557" width="48" height="2" fill="#0B6B6E"/><rect x="232" y="557" width="22" height="2" fill="#4B1E7A"/><rect x="254" y="557" width="11" height="2" fill="#0D2C8E"/>',
          '</svg>'])
svg='\n'.join(p)
(OUT/'activity.svg').write_text(svg,encoding='utf-8')
print(f'Generated activity.svg from {len(days)} real calendar days; {repo_count} public repos')
