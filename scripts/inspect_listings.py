from sources import *
def check(k):
 u='https://'+urls[k]
 try:
  s=get(u)
  if k=='wso':
   for selector in ['tr a[href*="/calendar/detail/"]','a[href*="/calendar/detail/"] h2.event-title']:
    node=s.select_one(selector)
    if node:
     print('VIENNA structure',[(p.name,p.get('class'),text(p)[:140]) for p in list(node.parents)[:7]])
   stamp=s.find(string=re.compile(r'\d\d:\d\d'))
   if stamp:print('VIENNA clock',[(p.name,p.get('class'),text(p)[:120]) for p in list(stamp.parents)[:6]])
  if k=='met':
   lines=[text(p)[:72] for p in s.select('article p,.entry-content p') if 'Performance Date' in text(p)]
   print('DATES',lines)
  if k=='roh':
   for h in s.select('h2')[:5]:print('ROH',text(h),[a['href'] for a in h.parent.select('a[href]')][:2])
  if k=='orw':
   print('ORW',[a['href'] for a in s.select('a[href]') if 'lohengrin' in a['href'].lower()])
  if k=='reg' or k=='onp':
   print(k,'SEASON',list(dict.fromkeys(a['href'] for a in s.select('a[href]') if re.search('2026|26-27|calendar|calendar|season',a['href'])))[:45])
  row=next((r for r in json.load(open('programme.json'))['events'] if r['h']==k),None)
  if row and row['u']!=u:s=get(row['u'])
  tickets=list(dict.fromkeys((text(a)[:32],a['href'].split('?')[0][:125]) for a in s.select('a[href]') if re.search('ticket|bille|buy|book|reserv|acquista|kaufen|karten|entradas|acheter|bigliett|agenda|comprar',text(a),re.I)))
  print('SHOP',k,tickets[:6])
 except Exception as e: print('ERROR',k,str(e)[:120])
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(check,urls))
for key,page,sel in [('reg','https://www.teatroregio.torino.it/en/opera-e-balletto-2026-2027/carmen','time'),('roh','https://'+urls['roh'],'h2'),('orw','https://'+urls['orw'],'.item-content'),('onp','https://www.operadeparis.fr/en/season-26-27/opera/il-trovatore','h1'),('wso','https://'+urls['wso'],'a[href*="2027-"]')]:
 try:
  s=get(page)
  print('DETAIL',key,text(s.h1) if s.h1 else '',[(n.name,n.get('class'),n.get('datetime'),n.get('href'),text(n)[:42]) for n in s.select(sel)[:3]])
  if key=='reg':
   n=s.find(string=re.compile(r'2027-05-14'))
   if n:print('REGDATE',[(p.name,p.get('class'),text(p)[:80]) for p in list(n.parents)[:5]])
  if key in ['roh','orw']:
   for n in s.select(sel)[:3]:print('PARENT',key,[(p.name,p.get('href'),[a['href'] for a in p.select('a[href]')][:2]) for p in list(n.parents)[:3]])
  if key=='onp':print('FROM',[t for t in s.stripped_strings if 'from ' in t and len(t)<100])
 except Exception as e:print('ERR',key,e)
