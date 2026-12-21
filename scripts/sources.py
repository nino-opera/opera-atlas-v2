import requests,bs4,concurrent.futures as cf,re
from urllib.parse import urljoin
from datetime import date
today=date.today()
y=today.year-(today.month<8)
urls=dict(met='www.metopera.org/season/2026-27-season/',car='www.carnegiehall.org/Calendar',roh='www.rbo.org.uk/tickets-and-events?venue=main-stage',eno='www.eno.org/whats-on/',wso='www.wiener-staatsoper.at/en/calendar/',sca=f'www.teatroallascala.org/en/season/{y}-{y+1}.html',reg='www.teatroregio.torino.it/en',tbs='www.opera.ge/geo/playbill',rgb='www.staatstheater-regensburg.de/premieren/tanz-schauspiel-musiktheater-junges-theater-konzert.html',onp=f'www.operadeparis.fr/en/programme/season-{y%100}-{(y+1)%100}/shows-opera',tre='www.teatroreal.es/en/temporada/proxima-temporada/opera',orw='www.operaliege.be/en/events/',oa='opera.org.au/whats-on/')
headers={'User-Agent':'OperaAtlas/1.0 (https://github.com/nino-opera/opera-atlas-v2)'}
def get(u):
 r=requests.get(u,headers=headers,timeout=14)
 r.raise_for_status()
 return bs4.BeautifulSoup(r.content,'html.parser',from_encoding='utf-8')
import json
def sample(k):
 try:
  s=get('https://'+urls[k])
  sel=dict(tbs='.tab-pane-block',reg='.view-group',wso='a[href*="calendar/detail"]',sca='a[href*="/opera/"]',eno='article.card--event',oa='.production.row',tre='a[href*="/show/"]',rgb='a[href*="ID_Vorstellung"]',roh='a[href*="tickets-and-events/"]')
  if k in sel:
   n=s.select(sel[k])[0]
   if k=='sca':n=n.find_parent('article')
   print('ITEM',k,str(list(n.stripped_strings))[:220],str(n)[:530].replace('\n',' '))
   if k=='rgb':
    for p in list(n.parents)[:5]:print('RGB',p.name,p.get('class'),' '.join(p.stripped_strings)[:110])
   if k=='tbs':
    for p in list(n.parents)[:4]:print('TBS',p.get('id'),p.get('class'),' '.join(p.stripped_strings)[:115])
    print('YEARS',[(e.name,e.get('class'),e.get_text(strip=True)[:55]) for e in s.find_all(string=re.compile('2026')).__iter__() for e in [e.parent]][:8])
   if k=='roh':print('ROH',[(a.get('href',''),a.get('class')) for a in s.select('a[href*="/tickets-and-events/"]')][:4])
  if k in ['orw','onp','car','met','roh']:
   print('MORE',k,' '.join(s.stripped_strings)[1200:1580],str([a.get('href') for a in s.select('a[href]') if re.search('opera/|/events/|opera-|/evenement|season-26-27/',a['href'])][-9:])[:410])
   print('DATA',k,[x[:110] for x in re.findall('.{0,50}(?:2027-|2026-12|2027/01|Jan 2027).{0,65}',str(s))[:4]])
 except Exception as e:print('ERR',k,str(e)[:120])
if __name__=='__main__':
 for k in urls:sample(k)
