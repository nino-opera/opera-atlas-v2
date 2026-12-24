import json, html, re
from pathlib import Path
from urllib.parse import urlsplit
E=lambda v:html.escape(str(v),quote=True)
data=json.loads(Path('creative-people.json').read_text())
projects=json.loads(Path('productions.json').read_text())
country={'IT':'იტალია','IN':'ინდოეთი','GB':'დიდი ბრიტანეთი','CH':'შვეიცარია','IL':'ისრაელი','FR':'საფრანგეთი','AT':'ავსტრია','HU':'უნგრეთი','DE':'გერმანია','US':'აშშ','GE':'საქართველო','ES':'ესპანეთი','AR':'არგენტინა','PL':'პოლონეთი','AU':'ავსტრალია','SK':'სლოვაკეთი','RU':'რუსეთი','CA':'კანადა','GR':'საბერძნეთი'}
BASE='https://nino-opera.github.io/opera-atlas-v2/'
massimo=data['collaborationSources'][0]['url']; agency=data['collaborationSources'][1]['url']
for kind, title, intro in [('conductors','დიდი დირიჟორები','მსოფლიო საოპერო დირიჟორების კატალოგი — ისტორიული ფიგურები, თანამედროვე მაესტროები და ნინო სურგულაძის დადასტურებული შემოქმედებითი პარტნიორები.'),('directors','დიდი რეჟისორები','მსოფლიო საოპერო დადგმების ოსტატები — ისტორიული რეჟისორები, თანამედროვე ხედვები და ნინო სურგულაძის დადასტურებული შემოქმედებითი პარტნიორები.')]:
    items=data[kind]
    cards=[]
    for x in items:
        n=x['name'][0]; initials=''.join(z[0] for z in x['name'][1].split()[:2])
        img=''; credit=''
        if p:=x.get('photo'):
            original=p['src']
            stem=original.split('/commons/',1)[1] if '/commons/' in original else ''
            # Standard Commons preview width; original as fallback for an unavailable derivative.
            preview=original if p.get('local') or x['id'] in ['arturo-toscanini','graham-vick','pier-luigi-pizzi','marin-alsop'] else 'https://upload.wikimedia.org/wikipedia/commons/thumb/'+stem+'/500px-'+stem.split('/')[-1]
            display=' style="object-fit:contain"' if p.get('local') else ''
            img=f'<img{display} src="{E(preview)}" data-original="{E(original)}" alt="{E(n)}" loading="lazy" decoding="async" width="500" height="400">'
            resize=' · resized' if p.get('local') else ''
            credit=f'<p class="credit"><span data-word="credit">გამოსახულება</span>: <a href="{E(p["source"])}" target="_blank" rel="noopener">{E(p["author"])}</a> · <a href="{E(p["terms"])}" target="_blank" rel="noopener">{E(p["license"])}</a>{resize}</p>'
        badge='<span class="collaboration" data-word="withNino">★ ნინოსთან თანამშრომლობა</span>' if x['nino'] else ''
        proof=''
        if x['nino']:
            source='https://keynoteartistmanagement.com/media/2746/surguladze-nino-biography-en-2025-26.pdf#page=1' if x['id']=='nicola-luisotti' else agency if x['id'] in ['giampaolo-bisanti','daniel-harding'] else massimo
            source=x.get('proof',source)
            proof=f'<a href="{E(source)}" target="_blank" rel="noopener" data-word="proof">თანამშრომლობის წყარო ↗</a>'
        work=f'<div class="work"><b data-word="work">დადასტურებული პროექტი</b><span class="work-text">{E(x["work"][0])}</span></div>' if x['work'] else ''
        related=[p for p in projects if any(z and z.get('id')==x['id'] for z in (p['conductor'],p['director']))]
        if related:
            project_links=''.join(f'<li><a data-page="productions.html" data-anchor="{E(p["id"])}" href="productions.html?lang=ka#{E(p["id"])}">{E(p["title"])} · {p["year"]}</a></li>' for p in related)
            work+=f'<details class="related-works"><summary><span data-word="projects">დაკავშირებული დადგმები</span> · {len(related)}</summary><ul>{project_links}</ul><a data-page="productions.html" data-artist="{E(x["id"])}" href="productions.html?lang=ka&amp;artist={E(x["id"])}" data-word="viewProjects">ყველა დაკავშირებული დადგმა ↗</a></details>'
        cards.append(f'''<article class="card" id="{E(x['id'])}"><div class="portrait"><div class="fallback"><strong aria-hidden="true">{E(initials)}</strong><small data-word="photo">ილუსტრაცია დასამატებელია</small></div>{img}</div><div class="card-body">{badge}<h2>{E(n)}</h2><span class="latin">{E(x['name'][1])}</span><span class="country">{E(country[x['country']])}</span><p class="description">{E(x['description'][0])}</p>{work}<div class="links"><a href="{E(x['bio'])}" target="_blank" rel="noopener" data-word="bio">ბიოგრაფია ↗</a>{proof}</div>{credit}</div></article>''')
    nav=''.join(f'<a data-page="{page}" href="{page}?lang=ka" data-word="{key}"'+(' aria-current="page"' if key==('conNav' if kind=='conductors' else 'dirNav') else '')+f'>{txt}</a>' for page,key,txt in [('globe/','globe','3D გლობუსი'),('nino-surguladze.html','nino','ნინო სურგულაძე'),('conductors.html','conNav','დირიჟორები'),('directors.html','dirNav','რეჟისორები'),('productions.html','prodNav','დადგმები'),('partners.html','partnerNav','პარტნიორები')])
    collabs=sum(x['nino'] for x in items); photos=sum('photo' in x for x in items)
    jsondata=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
    schema=json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':BASE+kind+'.html','inLanguage':'ka','mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':[{'@type':'ListItem','position':i+1,'item':{'@type':'Person','name':x['name'][1],'url':BASE+kind+'.html#'+x['id'],'sameAs':x['bio']}} for i,x in enumerate(items)]}},ensure_ascii=False).replace('<','\\u003c')
    srcs=''.join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["name"])} ↗</a></li>' for s in data['collaborationSources'])
    content=f'''<!doctype html>
<html lang="ka"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | Opera Atlas</title><meta name="description" content="{E(intro)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{BASE}{kind}.html"><meta property="og:title" content="{title} | Opera Atlas"><meta property="og:description" content="{E(intro)}"><meta property="og:url" content="{BASE}{kind}.html"><meta property="og:type" content="website"><link rel="stylesheet" href="creative.css?v=2"><script type="application/ld+json">{schema}</script><script defer src="creative.js?v=4"></script><meta name="theme-color" content="#190f1a"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="identity/atlas-180.png"><meta property="og:image" content="https://nino-opera.github.io/opera-atlas-v2/identity/share.jpg"><meta name="twitter:card" content="summary_large_image"></head>
<body data-kind="{kind}"><header><a class="logo" href="./">OPERA <b>ATLAS</b></a><nav aria-label="Opera Atlas">{nav}</nav><div class="languages" aria-label="ენა"><button data-lang="ka" aria-pressed="true" aria-label="ქართული">KA</button><button data-lang="en" aria-pressed="false" aria-label="English">EN</button><button data-lang="it" aria-pressed="false" aria-label="Italiano">IT</button></div></header>
<main><section class="hero"><div><a href="./" class="back" data-word="back">← Opera Atlas</a><h1 data-word="{kind}">{title}</h1><p class="intro" data-word="{'introC' if kind=='conductors' else 'introD'}">{intro}</p></div><div class="stats"><div class="stat"><strong>{len(items)}</strong><small data-word="profiles">პროფილი</small></div><div class="stat"><strong>{collabs}</strong><small data-word="collabs">ნინოსთან თანამშრომლობა</small></div><div class="stat"><strong>{photos}</strong><small data-word="photos">ილუსტრირებული პროფილი</small></div></div></section>
<div class="filters"><div class="tabs" role="group" aria-label="ფილტრი"><button data-mode="all" aria-pressed="true" data-word="all">ყველა</button><button data-mode="nino" aria-pressed="false" data-word="ninoFilter">ნინოსთან ნამუშევარი</button><button data-mode="other" aria-pressed="false" data-word="other">სხვა ოსტატები</button></div><div class="search-row"><input type="search" id="search" placeholder="სახელი ან ქვეყანა…" aria-label="ძებნა"><select id="country" aria-label="ქვეყანა"><option value="">ყველა ქვეყანა</option></select></div></div><div id="result" aria-live="polite">ნაჩვენებია {len(items)} / {len(items)}</div>
<section class="grid" aria-label="{E(title)}">{''.join(cards)}</section><p class="empty" hidden id="empty" data-word="empty">შესაბამისი პროფილი ვერ მოიძებნა.</p>
<section class="source-note"><h2 data-word="sourceHead">წყაროები და სიზუსტე</h2><p data-word="sourceText">ვარსკვლავით აღნიშნული თანამშრომლობა დადასტურებულია ნინოს პროფესიულ ბიოგრაფიებში ან დადგმების მითითებულ წყაროებში. კონკრეტული სპექტაკლი მოცემულია მხოლოდ მაშინ, როცა წყაროში ცალსახადაა მითითებული. დანარჩენი ხელოვანები მსოფლიო ოპერის დამოუკიდებელი კატალოგის ნაწილია — მათი ნინოსთან თანამშრომლობა აქ არ იგულისხმება.</p><ul>{srcs}</ul></section></main>
<footer><a href="./" data-word="foot">ოპერის მსოფლიო ატლასი</a> · <a href="globe/" data-page="globe/" data-word="globe">3D გლობუსი</a></footer>
<script type="application/json" id="catalogue-data">{jsondata}</script></body></html>'''
    Path(kind+'.html').write_text(content)
    print(kind,len(content.encode()),len(cards))
