from sources import *
def check(k):
 u='https://'+urls[k]
 try:
  s=get(u)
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
