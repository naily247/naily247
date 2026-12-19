#!/usr/bin/env python3
"""Self-hosted SVG contribution art. --demo produces labeled sample data for local review ONLY.
Production requires GitHub GraphQL token. All generated counts come from the API.
"""
import argparse, datetime as dt, html, json, math, os, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
OWNER = os.environ.get('PROFILE_USERNAME', 'naily247')
C = {'bg':'#090A0B','ivory':'#F0E9E4','muted':'#B4A9AE','wine':'#6E2D40','teal':'#0B6B6E','violet':'#4B1E7A','blue':'#0D2C8E'}


def text(x,y,s,size=20,color='ivory',font='Georgia,serif',extra=''):
    return f'<text x="{x}" y="{y}" fill="{C.get(color,color)}" font-family="{font}" font-size="{size}" {extra}>{html.escape(str(s))}</text>'


def fetch_data():
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('GITHUB_TOKEN missing; refusing to invent live data')
    query='''query($login:String!, $after:String) {
        user(login:$login) {
          contributionsCollection { contributionCalendar { totalContributions weeks {
            contributionDays { date contributionCount weekday }
          } } }
          repositories(first:100, after:$after, privacy:PUBLIC, ownerAffiliations:OWNER) {
            totalCount pageInfo { hasNextPage endCursor } nodes { stargazerCount primaryLanguage { name color } }
          }
        }
    }'''
    cursor=None; stars=0; calendar=None; repos=None; languages={}
    while True:
        payload=json.dumps({'query':query,'variables':{'login':OWNER,'after':cursor}}).encode()
        req=urllib.request.Request('https://api.github.com/graphql', data=payload,headers={
            'Authorization':'Bearer '+token,'Content-Type':'application/json',
            'Accept':'application/vnd.github+json','User-Agent':'naily-editorial-profile'})
        with urllib.request.urlopen(req,timeout=40) as r:
            result=json.load(r)
        if result.get('errors') or not result.get('data',{}).get('user'):
            raise RuntimeError('GitHub GraphQL query unsuccessful: '+str(result.get('errors')))
        user=result['data']['user']
        calendar=user['contributionsCollection']['contributionCalendar']
        page=user['repositories']; repos=page['totalCount']
        stars+=sum(r['stargazerCount'] for r in page['nodes'])

        for repository in page['nodes']:

            language = repository.get('primaryLanguage') or {}

            name = language.get('name') or 'Not detected'

            colour = language.get('color') or '#6B5F84'

            if name not in languages:

                languages[name] = {
                    'name': name,
                    'color': colour,
                    'count': 0,
                }

            languages[name]['count'] += 1
        if not page['pageInfo']['hasNextPage']: break
        cursor=page['pageInfo']['endCursor']
    weeks=calendar['weeks']
    days=[{'week':w,'weekday':d['weekday'],'count':d['contributionCount'],'date':d['date']}
          for w,week in enumerate(weeks) for d in week['contributionDays']]
    return days,{
        'contributions': calendar['totalContributions'],
        'repos': repos,
        'stars': stars,
        'languages': sorted(
            languages.values(),
            key=lambda item: (
                -item['count'],
                item['name'],
            ),
        ),
    }


def demo_data():
    # Clearly marked sample; never committed into production assets.
    start=dt.date(2025,12,1)
    days=[]
    for i in range(365):
        date=start+dt.timedelta(days=i)
        activity=max(0, int(4+3*math.sin(i*.13)+2*math.sin(i*.39))-3) if i%11 else 0
        days.append({'week':i//7,'weekday':date.weekday(),'date':date.isoformat(),'count':activity})
    return days,{'contributions':'—','repos':'—','stars':'—'}


def render(days,metrics,demo=False):
    if not days: raise ValueError('No contribution days returned')
    max_count=max(1,max(d['count'] for d in days))
    # Order geometry back-to-front so the volume reads like a terrain, not a flat heatmap.
    cubes=[]
    for d in days:
        w=d['week']; wd=d['weekday']; count=d['count']
        # Isometric projection of week/day grid. Individual bars represent calendar days.
        x=170+w*17-wd*7
        y=220+w*3.0+wd*9.5
        normalized=math.log1p(count)/math.log1p(max_count) if count else 0
        ht=2 if not count else 4+round(normalized*46)
        cubes.append((w+wd*.08,x,y,ht,count,d['date']))
    cubes.sort(key=lambda v:v[0])
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 510" role="img" aria-label="Isometric contribution calendar for {html.escape(OWNER)}">',
        '<style>@keyframes emerge{from{opacity:.15;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}@media(prefers-reduced-motion:no-preference){.week{animation:emerge .8s ease-out both}}</style>',
        '<rect width="1280" height="510" fill="#090A0B"/>',
        text(46,54,'04   /   CONTRIBUTIONS',23,extra='letter-spacing="2"'),
        text(1234,54,'YEARLY CALENDAR  /  ACTIVITY AS ARCHITECTURE',15,'muted',extra='text-anchor="end" letter-spacing="1.5"'),
        '<path d="M46 72 H1234" stroke="#6E2D40" stroke-width="1"/>',
        text(46,113,'A year, given form.',36),
        text(46,140,'One block per day. Height reflects contribution volume.',16,'muted')]
    if demo:
        lines.append(text(1234,113,'SAMPLE DATA / DESIGN PREVIEW',17,'wine',extra='text-anchor="end"'))
    last_week=None
    for week,x,y,h,count,date in cubes:
        wk=int(week)
        if wk!=last_week:
            if last_week is not None:lines.append('</g>')
            lines.append(f'<g class="week" style="animation-delay:{min(1.25,wk*.025):.3f}s">')
            last_week=wk
        # Teal is primary; intensity determined only by actual daily count.
        top=('#171C20' if count==0 else '#0B6B6E' if h<22 else '#12898D' if h<38 else '#5AB6B3')
        left=('#101619' if count==0 else '#10484C')
        right=('#141B1D' if count==0 else '#08383D')
        # 12x6 diamond. The cube faces show physical height.
        lines.extend([
            f'<polygon points="{x:.1f},{y-h:.1f} {x+9:.1f},{y-h-5:.1f} {x+20:.1f},{y-h:.1f} {x+11:.1f},{y-h+5:.1f}" fill="{top}"/>',
            f'<polygon points="{x:.1f},{y-h:.1f} {x+11:.1f},{y-h+5:.1f} {x+11:.1f},{y+5:.1f} {x:.1f},{y:.1f}" fill="{left}"/>',
            f'<polygon points="{x+11:.1f},{y-h+5:.1f} {x+20:.1f},{y-h:.1f} {x+20:.1f},{y:.1f} {x+11:.1f},{y+5:.1f}" fill="{right}"/>'])
    if last_week is not None: lines.append('</g>')
    lines.extend([
        text(46,460,days[0]['date'],15,'muted'),
        text(1234,460,days[-1]['date'],15,'muted',extra='text-anchor="end"'),
        '<path d="M46 476 H1234" stroke="#3B3035" stroke-width="1"/>',
        text(46,497,'SOURCE   GITHUB CONTRIBUTION CALENDAR',12,'muted',extra='letter-spacing="1.5"'),
        text(1234,497,'TEAL  /  ACTIVITY    ·    DARK  /  REST',12,'muted',extra='text-anchor="end" letter-spacing="1"'),'</svg>'])
    (ASSETS/'activity.svg').write_text('\n'.join(lines),encoding='utf-8')

    m=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 260" role="img" aria-label="GitHub activity statistics for {html.escape(OWNER)}">',
       '<rect width="1280" height="260" fill="#090A0B"/>',
       text(46,46,'05   /   THE RECORD',22,extra='letter-spacing="2"'),
       text(1234,46,'GITHUB   /   NUMBERS IN CONTEXT',15,'muted',extra='text-anchor="end" letter-spacing="1.3"'),
       '<path d="M46 64 H1234" stroke="#6E2D40"/>']
    for i,(key,label,note,color) in enumerate([
        ('contributions','CONTRIBUTIONS','Rolling GitHub calendar','#0B6B6E'),
        ('repos','PUBLIC REPOSITORIES','Owned repositories','#6E2D40'),
        ('stars','PUBLIC REPO STARS','Across owned public repos','#4B1E7A')]):
        x=46+i*414
        val=metrics[key]
        m += [text(x,145,val,62),text(x,180,label,17,extra='letter-spacing="1.2"'),
              text(x,212,note,14,'muted'),f'<path d="M{x} 229 h120" stroke="{color}" stroke-width="3"/>']
        if i!=2:m.append(f'<path d="M{x+374} 88 v143" stroke="#342D32"/>')
    if demo:m.append(text(1234,248,'DESIGN PREVIEW — NOT LIVE COUNTS',12,'wine',extra='text-anchor="end"'))
    m.append('</svg>')
    (ASSETS/'stats.svg').write_text('\n'.join(m),encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true',help='Create SAMPLE local preview only')
    args=parser.parse_args()
    days,metrics=demo_data() if args.demo else fetch_data()
    render(days,metrics,args.demo)
    print('Wrote activity.svg and stats.svg ('+('SAMPLE PREVIEW' if args.demo else 'LIVE GITHUB DATA')+')')
