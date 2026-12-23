"""Read public venue calendars. Store theatre-local dates, never infer ticket availability."""
import concurrent.futures as cf
import json, re, calendar
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

root=Path('globe')
venues={v['id']:v for v in json.loads((root/'world.js').read_text().split('window.worldAtlas=')[1].strip().rstrip(';'))['venues']}
sites={
'venice':'www.teatrolafenice.it/en/whats-on/',
'prague':'www.narodni-divadlo.cz/en/programme',
'berlin':'www.staatsoper-berlin.de/en/programme/',
'dresden':'www.semperoper.de/en/whats-on/calendar/calendar.html',
'oslo':'www.operaen.no/en/program/',
'verona':'www.arena.it/en/arena-verona-opera-festival/calendar/',
'budapest':'www.opera.hu/en/programme/',
'rome':'www.operaroma.it/wp-admin/admin-ajax.php?action=stagione&lang=en&season={season}&location=all&genre=all&mesi=all&viewtype=overview',
'barcelona':'www.liceubarcelona.cat/en',
'garnier':'www.operadeparis.fr/en/',
'sanfrancisco':'www.sfopera.com/',
'copenhagen':'kglteater.dk/api/calendar/activities?culture=en-gb&pageSize=100&page={page}',
'buenos':'teatrocolon.org.ar/calendario/?a={y}&mes={m}',
'naples':'www.teatrosancarlo.it/spettacoli/',
'moscow':'bolshoi.ru/en/schedule',
'manaus':'teatroamazonas.com.br/programacao-de-eventos-2/'}
def fetch(url):
    r=requests.get(url,headers={'User-Agent':'OperaAtlas/1.0 (https://github.com/nino-opera/opera-atlas-v2)'},timeout=24)
    r.raise_for_status()
    return r.content.decode('utf-8','replace')
def val(e,sel=None):
    e=e.select_one(sel) if sel else e
    return ' '.join(e.get_text(' ',strip=True).split()) if e else ''
def span(t):
    months='gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
    for i,m in enumerate(months,1):t=t.lower().replace(m,calendar.month_name[i])
    pairs=re.findall(r'(\d{1,2})\s*([A-Za-z]+)?\s*(20\d\d)?',t)
    if not pairs or not pairs[-1][2]:return None
    def day(p):
        a,b,c=p
        return date(int(c or pairs[-1][2]),list(calendar.month_name).index((b or pairs[-1][1]).title()),int(a))
    start,end=day(pairs[0]),day(pairs[-1])
    if start>end and not pairs[0][2]:start=start.replace(year=end.year-1)
    return str(start),str(end)
def collect(k):
    today=datetime.now(ZoneInfo(venues[k]['zone'])).date()
    yr=today.year-(today.month<8)
    results={}
    def add(title,start,link='',end='',creator='',ticket=''):
        title=' '.join(title.split())
        if not title or not start or len(title)>190 or re.search(r'performance[- ]tour',title,re.I):return
        day=date.fromisoformat(start[:10])
        last=date.fromisoformat((end or start)[:10])
        if last<today or day>today+timedelta(days=550) or not 0<=(last-day).days<=366:return
        if re.search(r'cancelled|canceled|annullato|abgesagt',title,re.I):return
        item=dict(h=k,t=title,s=str(day),e=str(last),c=creator)
        if re.match(r'^.{10}[T ]\d{2}:\d{2}',start) and start[11:16]!='00:00':
            item['time']=datetime.strptime(start[11:16],'%H:%M').strftime('%H:%M')
        url=urljoin(base,link)
        if url.startswith('https://') and urlsplit(url).hostname in (urlsplit(base).hostname,'www.kglteater.dk'):item['u']=url
        if ticket.startswith('https://billet.kglteater.dk/'):item['ticket']=ticket
        results[(item['s'],item.get('time',''),title.casefold())]=item
    for page in range(1,5 if k in ('buenos','copenhagen') else 2):
        n=today.month-1+page-1
        base='https://'+sites[k].format(page=page,y=today.year+n//12,m=n%12+1,season=f'{yr}-{yr+1}')
        try:
            raw=fetch(base)
        except requests.RequestException:
            if results:break
            raise
        if k=='copenhagen':
            data=json.loads(raw)
            for e in data['items']:
                if e['location']=='The Opera House' and e['category'] in ('Opera','Ballet','Concert','Dance') and not e['canceled']:
                    add(e['showName'],e['startDate'],e['showUrl'],ticket='' if e.get('tixlySoldOut') or e.get('fullHouse') else e.get('tixlyBuyLink') or '')
            if not data.get('hasMore'):break
            continue
        s=BeautifulSoup(raw,'html.parser')
        if k=='venice':
            for e in s.select('[data-sn-calendar-event-start]'):
                if val(e,'.place')=='La Fenice Opera House':
                    add(val(e,'.title'),e['data-sn-calendar-event-start'],e.get('data-sn-calendar-event-link',''))
        elif k=='prague':
            for e in s.select('[class*="ProgrammeRowItem__Wrapper"]'):
                if val(e,'[class*="ProgrammeRowItem__Place"]')=='The National Theatre' and e.select_one('[itemprop=startDate]') and 'cancelled' not in val(e).lower():
                    add(val(e,'[itemprop=name]'),e.select_one('[itemprop=startDate]')['content'],e.select_one('a')['href'])
        elif k=='berlin':
            for e in s.select('article.termin-list__item:has(time)'):
                if 'Staatsoper Unter den Linden' in val(e,'.termin__meta') and e.select_one('h3 a'):
                    add(val(e,'h3'),e.time['datetime'],e.select_one('h3 a')['href'],creator=val(e,'.termin__werkinfo')[:140])
        elif k=='dresden':
            for e in s.select('.ni-schedule-event:has(time)'):
                if 'Semperoper Dresden' in list(e.stripped_strings) and e.select_one('h2 a'):
                    add(val(e,'h2'),e.time['datetime'],e.select_one('h2 a')['href'])
        elif k=='oslo':
            for e in s.select('li.day li.event:has(a.linkToProduction)'):
                if 'Main Stage' in val(e,'.event-genre'):
                    add(val(e,'h4'),e.find_parent('li').time['datetime']+'T'+val(e,'.time'),e.select_one('a.linkToProduction')['href'])
        elif k=='verona':
            for e in s.select('.ctn-text:has(.data-show)'):
                times=e.select('.data-show time')
                if not times:continue
                add(val(e,'h2'),times[0]['datetime'],e.select_one('h2 a')['href'],times[-1]['datetime'])
        elif k=='budapest':
            for a in s.find_all('a',class_='post-title-link'):
                m=re.search(r'/hungarian-state-opera-(20\d\d-\d\d-\d\d)-(\d\d)(\d\d)/',a['href'])
                if m:add(' '.join(str(x).strip() for x in a.find_all(string=True)),m[1]+'T'+m[2]+':'+m[3],a['href'])
        elif k=='rome':
            for e in s.select('li.spettacolo'):
                if val(e,'.location')!='Teatro Costanzi' or str(today.year) not in val(e,'.date') and str(today.year+1) not in val(e,'.date'):continue
                try:dates=span(val(e,'.date'))
                except ValueError:continue
                if dates:add(val(e,'a.title'),dates[0],e.select_one('a.title')['href'],dates[1],val(e,'.musica-di'))
        elif k=='barcelona':
            for e in s.select('a:has(.dates)'):
                times=e.select('.dates time')
                if not times:continue
                add(val(e,'p.title'),times[0]['datetime'][:10],e['href'],times[-1]['datetime'][:10])
        elif k=='garnier':
            for e in s.select('.component_dont_miss__slider__item__wrapper'):
                desc=val(e,'.component_dont_miss__slider__item__infos')
                if 'Palais Garnier' in desc:
                    dates=span(desc)
                    if dates:add(val(e,'h2'),dates[0],e.a['href'],dates[1])
        elif k=='sanfrancisco':
            for e in s.select('.upcoming-event'):
                year=re.search('Upcoming (20[0-9]{2}) Events',val(e.find_parent(class_='block-inner')))
                if not year or val(e,'p.label')!='War Memorial Opera House':continue
                for line in e.select('.upcoming-event-date-day'):
                    t=val(line)
                    if t[:3].title() not in calendar.month_abbr:continue
                    month=list(calendar.month_abbr).index(t[:3].title())
                    for d in re.findall(r'\b\d{1,2}\b',t):
                        add(val(e,'h3'),str(date(int(year[1]),month,int(d))),e.a['href'])
        elif k=='buenos':
            for e in s.select('.calendar-item[id]'):
                if val(e,'.category') not in ('Ópera','Ballet','Filarmónica de Buenos Aires','Orquesta Estable'):continue
                m=re.fullmatch(r'day-(\d+)-(\d+)',e['id'])
                t=re.search(r'(\d\d)[.:](\d\d)',val(e,'.day-hour'))
                if m and int(m[2])==n%12+1 and e.select_one('a.grey'):
                    add(val(e,'h1'),str(date(today.year+n//12,int(m[2]),int(m[1])))+('T'+t[1]+':'+t[2] if t else ''),e.select_one('a.grey')['href'])
        else:
            # Accept structured listings only for the named venue, never infer dates from other rooms.
            def visit(node):
                if isinstance(node,list):
                    for x in node:visit(x)
                if not isinstance(node,dict):return
                location=node.get('location') or {}
                hall=location.get('name','') if isinstance(location,dict) else str(location)
                pattern={'naples':'Teatro (di )?San Carlo','moscow':'Историческая сцена|Historic Stage','manaus':'Teatro Amazonas'}[k]
                if re.search(pattern,hall,re.I) and 'cancel' not in str(node.get('eventStatus','')).lower():
                    add(node.get('name',''),node.get('startDate',''),node.get('url',''),node.get('endDate',''))
                for key in ('@graph','itemListElement','item','subEvent'):visit(node.get(key))
            for script in s.select('script[type="application/ld+json"]'):
                try:visit(json.loads(script.string or '{}'))
                except (ValueError,TypeError):continue
    return sorted(results.values(),key=lambda e:(e['s'],e.get('time',''),e['t']))

def refresh():
    output=root/'programme-world.json'
    old=json.loads(output.read_text()) if output.exists() else {'events':[],'checked':{}}
    checked=dict(old['checked'])
    rows=[]
    refreshed=0
    def run(k):
        try:return k,collect(k)
        except Exception as ex:
            print(f'::warning::{k}: {str(ex)[:140]}')
            return k,[]
    with cf.ThreadPoolExecutor(5) as pool:
        for k,events in pool.map(run,sites):
            now=datetime.now(ZoneInfo(venues[k]['zone'])).date()
            if events:
                refreshed+=1
                checked[k]=str(now)
            else:
                events=[e for e in old['events'] if e['h']==k and e['e']>=str(now)]
                print(f'::warning::{k}: no fresh dates, retained {len(events)}')
            print(k,len(events))
            rows.extend(events)
    if not refreshed:raise RuntimeError('No usable sources')
    print('Refreshed',refreshed,'of',len(sites),'venues;',len(rows),'events')
    output.write_text(json.dumps(dict(checked=checked,events=rows),ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':refresh()
