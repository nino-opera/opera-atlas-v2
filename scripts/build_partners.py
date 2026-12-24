"""Build the unique singer index and cross-references from the documented projects.
A production cast is not assumed to establish a shared date; alternate casts retain
their separate evidence labels and future performers are explicitly announced.
"""
from pathlib import Path
import json, unicodedata, re, hashlib
from urllib.parse import quote
root=Path(__file__).resolve().parent.parent
p=json.loads((root/'productions.json').read_text())
names=dict(line.split('|',1) for line in (root/'scripts/partner_names.txt').read_text().splitlines() if line.strip())
def slug(n):
    n=n.replace('ł','l').replace('Ł','L')
    return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower()).strip('-')
def commons(file,author,lic='CC BY-SA 4.0'):
    base=file.replace(' ','_'); h=hashlib.md5(base.encode()).hexdigest(); fn=quote(base,safe='()')
    label,version=lic.rsplit(' ',1); u='https://creativecommons.org/licenses/'+('by-sa' if 'SA' in label else 'by')+'/'+version+'/'
    original=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{fn}'
    preview=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{fn}/500px-{fn}'
    return dict(src=preview,original=original,author=author,lic=lic,license=u,file='https://commons.wikimedia.org/wiki/File:'+fn)
photos={
 'Dmitri Hvorostovsky':commons('Hvorostovsky (cropped).jpeg','Kremlin.ru','CC BY 4.0'),
 'Plácido Domingo':commons('Concierto de Plácido Domingo (cropped).jpg','Fotografías – archimadrid.es','CC BY-SA 2.0'),
 'Ildar Abdrazakov':commons('Ildar Abdrazakov.jpg','Gil Zetbase'),
 'Rolando Villazón':commons('Rolando Villazón 2014 (cropped).JPG','BernardoStecchino','CC BY-SA 3.0'),
 'Saimir Pirgu':commons('15 08 07 SCALA SAIMIR PIGRU 02 139kk.jpg','Lohengrin222'),
 'Marco Berti':commons('Marco Berti (7171691687) (cropped).jpg','Yossi Zwecker / israeltourism','CC BY 2.0'),
 'Erwin Schrott':commons('Erwin Schrott (DFDB).JPG','Dein Freund der Baum'),
 'Joyce El-Khoury':commons('NLN Joyce El-Khoury.jpg','Thomas Good / NLN','CC BY-SA 3.0'),
 'Rafał Siwek':commons('Rafał Siwek.jpg','Rafał Kubała'),
 'George Gagnidze':commons('George Gagnidze.jpg','Jorrjio'),
}
profiles={'Dmitri Hvorostovsky':'dmitri-hvorostovsky','Plácido Domingo':'placido-domingo','George Gagnidze':'george-gagnidze','Lado Ataneli':'lado-ataneli'}
# Keep sourced portraits when the production list is rebuilt.
previous = root/'partners.json'
if previous.exists():
 for entry in json.loads(previous.read_text()):
  if entry.get('photo'):photos[entry['name'][1]]=entry['photo']
partners={}
for x in p:
 for c in x['cast']:
    n=c['name']; assert n in names,n
    id=slug(n)
    entity=partners.setdefault(id,{'id':id,'name':[names[n],n,n],'projects':[]})
    assert entity['name'][1]==n
    if n in profiles:entity['catalogue']=profiles[n]+'.html'
    if n in photos:entity['photo']=photos[n]
    c['id']=id
    c['nameKA']=names[n]
    evidence='upcoming' if x['status']=='upcoming' else 'programme' if x['status']=='programme' else c.get('evidence','cast')
    # Role suffix 29.09 / 16.03 comes from specific reviews or cast sheets.
    entity['projects'].append({'id':x['id'],'role':c['role'],'evidence':evidence,**({'date':c['date']} if c.get('date') else {}),**({'source':c['source']} if c.get('source') else {})})
result=sorted(partners.values(),key=lambda a:a['name'][1].casefold())
assert len(result)==len(set(c['name'] for x in p for c in x['cast']))
assert all(x['projects'] for x in result)
(root/'partners.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(root/'productions.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
print('partners',len(result),'past cast',sum(any(z['evidence']!='upcoming' for z in x['projects']) for x in result),'portrait files',sum('photo' in x for x in result))
