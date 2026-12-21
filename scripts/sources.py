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
from urllib.parse import urlparse
def check(k):
 try:
  u='https://'+urls[k]
  root='https://'+urlparse(u).netloc
  if k in ['met','car','orw','onp','roh']:
   r=requests.get(root+'/robots.txt',headers=headers,timeout=10)
   maps=re.findall('(?i)sitemap: *(https://[^\\s]+)',r.text)
   print('MAPS',k,maps[:5])
   if maps:
    r=requests.get(maps[0],headers=headers,timeout=17)
    loc=re.findall('<loc>(.*?)</loc>',r.text)
    print('URLS',k,len(loc),loc[:3],[x for x in loc if re.search('season-26-27/opera/|/events/opera-|/tickets-and-events/|/Calendar/2027|2026-27-season/',x)][:3])
  if k=='met':return
  if k=='orw':u=root+'/programmation-2026-2027/'
  if k=='onp':u=root+'/en/season-26-27/opera/lelisir-damore'
  if k=='car':u=root+'/Calendar/2027/02/10/Nino-Surguladze-and-Jonathan-Tetelman-0800PM'
  s=get(u)
  if k=='roh':
   print('ROH',[(a['href'],list(a.stripped_strings)[:2]) for a in s.select('a[href]') if 'nutcracker' in a['href'] or 'opera' in a['href']][:6])
   print('ROH2',str([x for x in s.stripped_strings if '2027' in x])[:250])
   for n in s.select('h2,h3,h4'):
    if 'Nutcracker' in n.text:print('ROH3',str(n.parent.parent)[:520].replace('\n',' '))
  if k=='tbs':print('TBS',str([list(x.stripped_strings)[:7] for x in s.select('.season.active .tab-pane-block')][-5:])[:560])
  if k=='orw': print('ORW',[(a['href'],list(a.stripped_strings)[:3]) for a in s.select('a[href*="/evenement/"]')][:3])
  print('JSON',k,[(len(a.text),a.text.strip()[:220]) for a in s.select('script[type="application/ld+json"]')][:3])
  if k in ['onp','orw','oa']:print('DATE',k,[x[:120] for x in s.stripped_strings if re.search('2027|2026',x)][:12])
 except Exception as e:print('ERR',k,str(e)[:120])
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(check,['tbs','roh','oa','onp','car','orw','met']))
