(()=>{
'use strict';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],langs=['ka','en','it'];
const params=new URLSearchParams(location.search);let lang=langs.includes(params.get('lang'))?params.get('lang'):'ka',data=[],projects=new Map();
const tr={
ka:{photoChronology:'ფოტოქრონოლოგია',heading:'სცენური პარტნიორები',intro:'მომღერლები, რომელთა სახელებიც ნინოს დადგმების, კონცერტებისა და ჩანაწერების წყაროებში გვხვდება.',globe:'3D გლობუსი',nino:'ნინო სურგულაძე',back:'← ნინო სურგულაძე',productions:'დადგმები',conductors:'დირიჟორები',directors:'რეჟისორები',partners:'პარტნიორები',world:'მსოფლიო ოპერის ხმები',materials:'ფოტოები, აფიშები და პროგრამები',past:'ისტორიული შემადგენლობა',withFuture:'მომღერალი ანონსების ჩათვლით',projects:'დადგმა / კონცერტი',search:'მომღერალი, ოპერა, ქალაქი…',project:'ყველა დადგმა',period:'ყველა შემადგენლობა',pastOnly:'ისტორიული',upcomingOnly:'დაგეგმილი',sort:'პირველად მრავალჯერადი',alphabet:'ანბანურად',portraits:'პორტრეტებით პირველად',reset:'გასუფთავება',showing:'ნაჩვენებია',cast:'დადგმის შემადგენლობა',alternate:'მონაცვლე შემადგენლობა',recorded:'ჩანაწერის შემადგენლობა',programme:'პროგრამა · თარიღი დაუზუსტებელია',upcoming:'დაგეგმილი',more:'სხვა დაკავშირებული დადგმები',role:'პარტია',source:'წყარო',profile:'მომღერლის სრული პროფილი',credit:'ფოტო',empty:'შესაბამისი მომღერალი ვერ მოიძებნა.',accuracy:'წყაროები და სიზუსტე',note:'ერთსა და იმავე დადგმაში მონაწილეობა თავისთავად არ ადასტურებს ერთსა და იმავე საღამოს გამოსვლას. მონაცვლე შემადგენლობები, ჩანაწერები და მომავალი ანონსები ცალკეა მონიშნული. ჩამონათვალი შერჩეულია და ეტაპობრივად ივსება.',error:'კატალოგი ვერ ჩაიტვირთა. სცადეთ განახლება.'},
en:{photoChronology:'Photo chronology',heading:'Stage & concert partners',intro:'Singers named in sources for Nino’s productions, concerts and recordings.',globe:'3D globe',nino:'Nino Surguladze',back:'← Nino Surguladze',productions:'Productions',conductors:'Conductors',directors:'Stage directors',partners:'Stage partners',world:'World opera voices',materials:'Photographs, posters & programmes',past:'Historical casts',withFuture:'singers including announcements',projects:'productions / concerts',search:'Singer, opera, city…',project:'All productions',period:'All casts',pastOnly:'Historical',upcomingOnly:'Upcoming',sort:'Most engagements first',alphabet:'Alphabetical',portraits:'Portraits first',reset:'Clear',showing:'Showing',cast:'Production cast',alternate:'Alternate cast',recorded:'Recorded cast',programme:'Programme · date unverified',upcoming:'Upcoming',more:'More related productions',role:'Role',source:'Source',profile:'Full singer profile',credit:'Photo',empty:'No matching singers.',accuracy:'Sources and accuracy',note:'A shared production does not by itself prove a shared performance date. Alternate casts, recording credits and future announcements are marked separately. This is a selected, growing directory.',error:'Unable to load the directory. Please reload.'},
it:{photoChronology:'Cronologia fotografica',heading:'Partner di scena e di concerto',intro:'Cantanti citati nelle fonti di produzioni, concerti e registrazioni di Nino.',globe:'Globo 3D',nino:'Nino Surguladze',back:'← Nino Surguladze',productions:'Produzioni',conductors:'Direttori d’orchestra',directors:'Registi',partners:'Partner di scena',world:'Voci dell’opera',materials:'Fotografie, locandine e programmi',past:'Cast storici',withFuture:'cantanti inclusi gli annunci',projects:'produzioni / concerti',search:'Cantante, opera, città…',project:'Tutte le produzioni',period:'Tutti i cast',pastOnly:'Storici',upcomingOnly:'In programma',sort:'Più impegni per primi',alphabet:'Ordine alfabetico',portraits:'Prima i ritratti',reset:'Cancella',showing:'Risultati',cast:'Cast della produzione',alternate:'Cast alternato',recorded:'Cast della registrazione',programme:'Programma · data non verificata',upcoming:'In programma',more:'Altre produzioni collegate',role:'Ruolo',source:'Fonte',profile:'Profilo completo del cantante',credit:'Foto',empty:'Nessun cantante corrispondente.',accuracy:'Fonti e accuratezza',note:'Una stessa produzione non dimostra automaticamente una stessa recita. Cast alternati, registrazioni e annunci futuri sono indicati separatamente. Il catalogo è selettivo e in crescita.',error:'Impossibile caricare il catalogo. Ricaricare la pagina.'}
};
const [search,project,period,sort]=['search','project','period','sort'].map(id=>$('#'+id));
const local=a=>a?.[langs.indexOf(lang)]||'';
const norm=x=>String(x||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n};
const anchor=(text,url,external=false)=>{const a=el('a',text);a.href=url;if(external){a.target='_blank';a.rel='noopener noreferrer'}return a};
const url=(page,more={})=>page+'?'+new URLSearchParams({lang,...more});
function options(sel,label,items){const old=sel.value;sel.replaceChildren(new Option(label,''),...items.map(([n,v])=>new Option(n,v)));sel.value=old}
function nav(){
 const w=tr[lang];document.documentElement.lang=lang;document.title=w.heading+' · '+w.nino+' | Opera Atlas';
 $$('[data-word]').forEach(e=>{e.textContent=w[e.dataset.word]});
 $$('[data-page]').forEach(a=>{a.href=url(a.dataset.page,a.dataset.media?{media:'1'}:{})});
 $$('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lang===lang)));
 search.placeholder=w.search;search.setAttribute('aria-label',w.search);
 options(project,w.project,[...projects.values()].filter(p=>p.cast.length).map(p=>[p.title+' · '+p.year+' · '+local(p.location),p.id]));
 options(period,w.period,[[w.pastOnly,'past'],[w.upcomingOnly,'future']]);
 options(sort,w.sort,[[w.alphabet,'alpha'],[w.portraits,'photos']]);
 project.setAttribute('aria-label',w.project);period.setAttribute('aria-label',w.period);sort.setAttribute('aria-label',w.sort);
}
function engagement(a){
 const p=projects.get(a.id),w=tr[lang],d=el('div',null,'partner-engagement');
 d.append(anchor(p.title+' · '+p.year,url('productions.html')+'#'+p.id),el('span',local(p.location)+' · '+p.venue,'partner-place'),el('span',w.role+': '+a.role,'partner-role'),el('span',w[a.evidence]+(a.date?' · '+a.date:''),'partner-evidence '+a.evidence),anchor(w.source+' ↗',a.source||p.sources[0].url,true));return d
}
function card(person,visible){
 const w=tr[lang],a=el('article',null,'partner-card');a.id=person.id;
 const head=el('div',null,'partner-head'),names=el('div',null,'partner-name');
 if(person.photo){
  const ph=person.photo,link=anchor('',ph.file,true);link.className='partner-portrait';const im=el('img');im.alt=local(person.name);im.loading='lazy';im.decoding='async';
  im.onerror=()=>{if(ph.original&&im.getAttribute('src')!==ph.original)im.src=ph.original;else link.hidden=true};im.src=ph.src;link.append(im);head.append(link);
 }
 names.append(el('h2',local(person.name)));if(lang==='ka')names.append(el('span',person.name[1],'latin'));names.append(el('small',visible.length+' · '+w.projects));head.append(names);a.append(head);
 if(person.photo){const ph=person.photo;const cap=el('p',w.credit+': ','partner-credit');cap.append(anchor(ph.author,ph.file,true));if(ph.lic&&ph.license)cap.append(document.createTextNode(' · '),anchor(ph.lic,ph.license,true));a.append(cap)}
 const list=el('div',null,'partner-engagements');visible.slice(0,2).forEach(z=>list.append(engagement(z)));a.append(list);
 if(visible.length>2){const more=el('details'),rest=el('div',null,'partner-engagements');more.append(el('summary',w.more+' · '+(visible.length-2)));visible.slice(2).forEach(z=>rest.append(engagement(z)));more.append(rest);a.append(more)}
 if(person.catalogue){const link=anchor(w.profile+' ↗',url(person.catalogue));link.className='profile-link';a.append(link)}return a
}
function render(){
 const q=norm(search.value).trim().split(/\s+/);
 const rows=data.map(a=>({a,visible:a.projects.filter(z=>{const p=projects.get(z.id);return !!p&&(!project.value||project.value===z.id)&&(!period.value||(period.value==='future'?z.evidence==='upcoming':z.evidence!=='upcoming'))&&q.every(k=>norm([...a.name,p.title,p.year,p.venue,...p.location,z.role].join(' ')).includes(k))})})).filter(x=>x.visible.length);
 rows.sort((x,y)=>{if(sort.value==='photos'&&!!x.a.photo!==!!y.a.photo)return Number(!!y.a.photo)-Number(!!x.a.photo);if(sort.value!=='alpha'&&x.visible.length!==y.visible.length)return y.visible.length-x.visible.length;if(sort.value!=='alpha'&&!!x.a.photo!==!!y.a.photo)return Number(!!y.a.photo)-Number(!!x.a.photo);return local(x.a.name).localeCompare(local(y.a.name),lang)});
 $('#partner-grid').replaceChildren(...rows.map(x=>card(x.a,x.visible)));$('#result').textContent=tr[lang].showing+' '+rows.length+' / '+data.length;$('#empty').hidden=!!rows.length;
 const u=new URLSearchParams({lang});for(const f of [search,project,period,sort])if(f.value)u.set(f.id,f.value);history.replaceState(null,'','?'+u+location.hash)
}
async function init(){const res=await Promise.all(['partners.json?v=52','productions.json?v=50'].map(x=>fetch(x,{cache:'reload'}).then(r=>{if(!r.ok)throw Error(x);return r.json()})));data=res[0];projects=new Map(res[1].map(p=>[p.id,p]));nav();for(const f of [search,project,period,sort])f.value=params.get(f.id)||'';render();if(location.hash)document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({block:'start'});search.addEventListener('input',render);for(const f of [project,period,sort])f.addEventListener('change',render);$('#reset').onclick=()=>{for(const f of [search,project,period,sort])f.value='';history.replaceState(null,'','?lang='+lang);render()};$$('[data-lang]').forEach(b=>b.onclick=()=>{lang=b.dataset.lang;try{localStorage.setItem('opera-language',lang)}catch{}nav();render()})}
init().catch(e=>{console.error(e);$('#result').textContent=tr[lang].error});
})();
