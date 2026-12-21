import requests,bs4,concurrent.futures as cf,re
from urllib.parse import urljoin
from datetime import date
today=date.today()
y=today.year-(today.month<8)
urls=dict(met='www.metopera.org/season/2026-27-season/',car='www.carnegiehall.org/Calendar',roh='www.rbo.org.uk/tickets-and-events?venue=main-stage',eno='www.eno.org/whats-on/',wso='www.wiener-staatsoper.at/en/calendar/',sca=f'www.teatroallascala.org/en/season/{y}-{y+1}.html',reg='www.teatroregio.torino.it/en',tbs='www.opera.ge/geo/playbill',rgb='www.theaterregensburg.de/spielplan/',onp=f'www.operadeparis.fr/en/season-{y%100}-{(y+1)%100}/opera',tre='www.teatroreal.es/en/temporada/proxima-temporada/opera',orw='www.operaliege.be/en/events/',oa='opera.org.au/whats-on/')
headers={'User-Agent':'OperaAtlas/1.0 (https://github.com/nino-opera/opera-atlas-v2)'}
def get(u):
 r=requests.get(u,headers=headers,timeout=14)
 r.raise_for_status()
 return bs4.BeautifulSoup(r.content,'html.parser',from_encoding='utf-8')
def sample(k):
 try:
  s=get('https://'+urls[k])
  links=list(dict.fromkeys(a['href'] for a in s.select('a[href]') if re.search('season|spielplan|/events?/|/show/|/opera/|production|calendar|playbill|ticket|/operas/|/ballet/',a['href'],re.I)))
  print('SITE',k,len(links),len(s.select('script[type="application/ld+json"]')),len(s.select('time')),(' '.join(s.stripped_strings))[-1400:-1160],str(links[-10:])[:740],flush=True)
  print('LINK',k,str(links[:6])[:460])
 except Exception as e:print('ERR',k,str(e)[:180])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as pool:list(pool.map(sample,urls))
