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
  sel=dict(tbs='a[href*="playbillinner"]',reg='time',wso='a[href*="calendar/detail"]',sca='a[href*="/opera/"]',eno='a[href*="/events/"]',oa='a[href*="/productions/"]',tre='a[href*="/show/"]')
  nodes=s.select(sel.get(k,'a[href]'))
  if k not in sel:
   print('OTHER',k,' '.join(s.stripped_strings)[580:1020],str([n['href'] for n in nodes if len(n.get_text(strip=True))>10][10:24])[:550])
   print('SCRIPT',k,[(n.get('id'),len(n.text),n.text.strip()[:55]) for n in s.select('script') if len(n.text)>1000][:7])
  if nodes:
   n=nodes[len(nodes)//2]
   for i in range(5):
    print('NODE',k,i,n.name,n.get('class'),n.get('href','')[:95],n.get('datetime',''),' '.join(' '.join(n.stripped_strings).split())[:145])
    n=n.parent
 except Exception as e:print('ERR',k,str(e)[:150])
def photos():
 names=[n for a in json.load(open('scripts/halls.json')).values() for n in a]
 r=requests.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',titles='|'.join('File:'+n for n in names),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960,format='json'),headers=headers,timeout=30)
 print('COMMONS',r.status_code,r.text[:100])
 for p in r.json()['query']['pages'].values():
  info=p.get('imageinfo',[{}])[0]
  md=info.get('extmetadata',{})
  print('PHOTO',p['title'],*[bs4.BeautifulSoup(md.get(key,{}).get('value',''),'html.parser').get_text(strip=True)[:110] for key in ['Artist','LicenseShortName','ImageDescription']])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as pool:list(pool.map(sample,urls))
 photos()
