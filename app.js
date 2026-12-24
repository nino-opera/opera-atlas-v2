(function(){
'use strict';
if(location.search==='?lite=1')return;
const old='https://raw.githubusercontent.com/nino-opera/opera-atlas/main/';
const labels={ka:['მთავარი','ნინო სურგულაძე','თეატრები','რეპერტუარი','მომღერლები','სიახლეები','რეცენზიები','ოპერის მსოფლიო ატლასი','აღმოაჩინე საოპერო ხელოვნება','თეატრები','ქალაქები','ღონისძიებები','ძიება','ყველა თეატრი','წყარო','ბიოგრაფია','ჯილდოები','კარიერა','ვიდეოები','გალერეა','მომავალი ღონისძიებები','როლები','მონაცემები ვერ ჩაიტვირთა','შედეგი არ მოიძებნა'],en:['Home','Nino Surguladze','Theatres','Repertoire','Singers','News','Reviews','The world of opera','Discover the art of opera','Venues','Cities','Events','Search','All venues','Source','Biography','Awards','Career','Videos','Gallery','Upcoming','Roles','Unable to load archive','No results'],it:['Home','Nino Surguladze','Teatri','Repertorio','Cantanti','Notizie','Recensioni','Il mondo dell’opera','Scopri l’arte dell’opera','Teatri','Città','Eventi','Cerca','Tutti i teatri','Fonte','Biografia','Premi','Carriera','Video','Galleria','Prossimi eventi','Ruoli','Archivio non disponibile','Nessun risultato']};
const routes=['home','nino','houses','events','singers','news','reviews','map','calendar','videos'];
let lang='ka';
try{
  const saved=window.localStorage.getItem('opera-language');
  if(['ka','en','it'].includes(saved))lang=saved;
}catch(error){ /* Private storage is optional. */ }
const queryLanguage=new URLSearchParams(location.search).get('lang');
if(['ka','en','it'].includes(queryLanguage))lang=queryLanguage;
function replaceContent(node,...children){
  node.textContent='';
  children.forEach(child=>node.appendChild(child));
}
let d,s;
const E=x=>String(x==null?'':x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const L=x=>typeof x==='string'?x:(x&&(x[lang]||x.en))||'';
const T=i=>labels[lang][i];
function syncProfileGlobeReturn(route){
  const header=document.querySelector('header');
  if(!header)return;
  let anchor=document.getElementById('profile-globe-return');
  if(route!=='nino'){if(anchor)anchor.hidden=true;return;}
  if(!anchor){
    anchor=document.createElement('a');
    anchor.id='profile-globe-return';
    anchor.className='profile-globe-return';
    header.appendChild(anchor);
  }
  anchor.href='globe/?lang='+lang;
  anchor.textContent='← '+L({ka:'გლობუსზე დაბრუნება',en:'Back to globe',it:'Torna al globo'});
  anchor.hidden=false;
}

const creativeLabel=kind=>L(kind==='honours'?{ka:'ჯილდოები და აღიარება',en:'Honours & recognition',it:'Premi e riconoscimenti'}:kind==='photo-chronology'?{ka:'ფოტოქრონოლოგია',en:'Photo chronology',it:'Cronologia fotografica'}:kind==='partners'?{ka:'სცენური პარტნიორები',en:'Stage partners',it:'Partner di scena'}:kind==='productions'?{ka:'დადგმები',en:'Productions',it:'Produzioni'}:kind==='conductors'?{ka:'დირიჟორები',en:'Conductors',it:'Direttori d’orchestra'}:{ka:'რეჟისორები',en:'Stage directors',it:'Registi'});
const creativeLink=(kind,filter=false,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+kind+'.html?lang='+lang+(filter?'&amp;filter=nino':'')+'">'+E(creativeLabel(kind))+'</a>';
const url=x=>{try{let u=new URL(x);return u.protocol==='https:'?E(u.href):''}catch{return ''}};
let mirrors={};
const primary=x=>/^archive\/[a-z0-9-]+\.(?:jpg|webp|png)$/.test(mirrors[x])?mirrors[x]:'';
const original=x=>x?url(x.startsWith('images/')?old+x:x):'';
const img=x=>primary(x)||(/^halls\/[a-z]+-\d+\.jpg$/.test(x)?x:original(x));
const link=(u,t=T(14))=>url(u)?'<a target="_blank" rel="noopener noreferrer" href="'+url(u)+'">'+E(t)+' ↗</a>':'';
const pic=(u,a)=>img(u)?'<img loading="lazy" decoding="async" '+(primary(u)?'data-origin="'+original(u)+'" ':'')+'src="'+img(u)+'" alt="'+E(a)+'">':'<div class="portrait-placeholder" aria-label="'+E(a)+'">'+E(String(a||'').split(/\s+/).slice(0,2).map(x=>x[0]||'').join(''))+'</div>';
const tile=(title,body,meta='',u='')=>'<article class="tile"><small>'+E(meta)+'</small><h3>'+E(title)+'</h3><p>'+E(body)+'</p>'+link(u)+'</article>';
const section=(title,body)=>'<section class="section"><h2>'+E(title)+'</h2>'+body+'</section>';
const grid=a=>'<div class="grid">'+a.join('')+'</div>';
const house=h=>h==='tbs'?L({ka:'თბილისის ოპერისა და ბალეტის თეატრი',en:'Tbilisi Opera and Ballet State Theatre',it:'Teatro statale di opera e balletto di Tbilisi'}):(d.houses[h]||{}).n||h||'';
const mapCoords={ny:[40.77,-73.98],ldn:[51.51,-0.12],vie:[48.20,16.37],mil:[45.47,9.19],tur:[45.07,7.69],tbs:[41.70,44.80],reg:[49.02,12.10],par:[48.87,2.33],mad:[40.42,-3.71],lge:[50.64,5.57],syd:[-33.86,151.21],mel:[-37.82,144.97]};
const mapLabel=()=>({ka:'მსოფლიო რუკა',en:'World map',it:'Mappa mondiale'}[lang]);
function worldMap(){return section(mapLabel(),'<div id="opera-map" aria-label="'+E(mapLabel())+'"></div><div class="map-venues">'+Object.entries(d.houses).map(([k,h])=>'<a href="theatre-'+E(k)+'.html">'+E(h.n)+'</a>').join('')+'</div>')}
let activeMap;
let mapLoading=false;
function requestMap(){
  if(window.L){initMap();return}
  if(mapLoading)return;
  mapLoading=true;
  const base='https://unpkg.com/leaflet@1.9.4/dist/';
  const sheet=document.createElement('link');
  sheet.rel='stylesheet';
  sheet.href=base+'leaflet.css';
  document.head.appendChild(sheet);
  const script=document.createElement('script');
  script.src=base+'leaflet.js';
  script.onload=()=>{mapLoading=false;if(document.getElementById('opera-map'))initMap()};
  script.onerror=()=>{
    mapLoading=false;
    const area=document.getElementById('opera-map');
    if(area)area.hidden=true;
  };
  document.head.appendChild(script);
}
function initMap(){if(activeMap){activeMap.remove();activeMap=null}if(!window.L||!document.getElementById('opera-map'))return;const leaflet=window.L;activeMap=leaflet.map('opera-map',{scrollWheelZoom:false}).setView([28,20],2);leaflet.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(activeMap);Object.entries(mapCoords).forEach(([city,coords])=>{const venues=Object.entries(d.houses).filter(([k,h])=>h.c===city);if(!venues.length)return;leaflet.marker(coords).addTo(activeMap).bindPopup('<strong>'+E(L(d.cities[city]))+'</strong><div class="map-popup">'+venues.map(([k,h])=>'<a href="theatre-'+E(k)+'.html">'+E(h.n)+'</a>').join('')+'</div>')})}
const calendarLabel=()=>({ka:'კალენდარი',en:'Calendar',it:'Calendario'}[lang]);
let calMonth=new Date();calMonth.setDate(1);let calVenue='',calComposer='',calDay='';
const isoDay=(y,m,n)=>[y,String(m+1).padStart(2,'0'),String(n).padStart(2,'0')].join('-');
const localDay=(now=new Date())=>isoDay(now.getFullYear(),now.getMonth(),now.getDate());
const asDate=day=>new Date(day+'T12:00:00');
const monthsKa='იანვარი თებერვალი მარტი აპრილი მაისი ივნისი ივლისი აგვისტო სექტემბერი ოქტომბერი ნოემბერი დეკემბერი'.split(' ');
function formatRun(x){
  if(lang==='ka'){
    const start=asDate(x.s),end=asDate(x.e||x.s);
    const part=date=>date.getDate()+' '+monthsKa[date.getMonth()];
    const sameYear=start.getFullYear()===end.getFullYear();
    const prefix=start.getTime()===end.getTime()?'':sameYear&&start.getMonth()===end.getMonth()?start.getDate()+'–':part(start)+(sameYear?'':', '+start.getFullYear())+' – ';
    return prefix+part(end)+', '+end.getFullYear();
  }
  const fmt=new Intl.DateTimeFormat(lang,{day:'numeric',month:'short',year:'numeric'});
  return x.e&&x.e!==x.s?(typeof fmt.formatRange==='function'?fmt.formatRange(asDate(x.s),asDate(x.e)):fmt.format(asDate(x.s))+' – '+fmt.format(asDate(x.e))):fmt.format(asDate(x.s));
}
const programText=()=>({
  ka:['დღეს','ფილტრების გასუფთავება','ყველა კომპოზიტორი','წინა თვე','შემდეგი თვე','კალენდარში ნახვა','დადგმების რაოდენობა','თარიღი'],
  en:['Today','Clear filters','All composers','Previous month','Next month','View in calendar','Productions','Date'],
  it:['Oggi','Azzera filtri','Tutti i compositori','Mese precedente','Mese successivo','Vedi nel calendario','Produzioni','Data']
})[lang];
const tours={"car":"https://artsandculture.google.com/streetview/VAE3BGEridkgXg","onp":"https://artsandculture.google.com/streetview/yQGoOms_-6Cn6w","sca":"https://artsandculture.google.com/streetview/stage-pit/nAEO79eP6Q_OhA","oa":"https://artsandculture.google.com/streetview/sydney-opera-house/iwGQnazspnN7-w","tre":"https://artsandculture.google.com/streetview/teatro-real-roof/twG90Qy_5m6vfA","reg":"https://www.teatroregio.torino.it/i-nostri-spazi/visita-virtuale","orw":"https://www.operaliege.be/a-propos/visite-virtuelle/","wso":"https://www.youtube.com/watch?v=Uj4uqlnBv2E","roh":"https://www.youtube.com/watch?v=ktMGQYXCy8A","met":"https://www.youtube.com/watch?v=-0KrNyLy7-c","eno":"https://www.youtube.com/watch?v=kTcS_QZyh-U","rgb":"https://www.youtube.com/watch?v=Q4wz9E_hCtI","oam":"https://www.youtube.com/watch?v=7Y5mpci3Nok","tbs":"https://www.youtube.com/watch?v=l-fevvZmn5U"};
function tourTitle(k){
 if(k==='tre')return L({ka:'360° · თეატრის სახურავი',en:'360° · Theatre rooftop',it:'360° · Tetto del teatro'});
 if(k==='tbs')return L({ka:'შენობის ისტორია',en:'History of the building',it:'Storia dell’edificio'});
 if(['eno','met','oam'].includes(k))return L({ka:'ვიდეო კულისებიდან',en:'Backstage video',it:'Video dietro le quinte'});
 if(tours[k].includes('youtube.com'))return L({ka:'ვიდეოტური',en:'Video tour',it:'Videotour'});
 return L({ka:'ვირტუალური ტური',en:'Virtual tour',it:'Visita virtuale'});
}
function virtualTour(k){
  if(!tours[k])return '';
  const label=tourTitle(k);
  const source=tours[k].includes('youtube.com')?'YouTube':tours[k].includes('artsandculture')?'Google Arts &amp; Culture':E(house(k));
  return '<div class="tour-link"><span aria-hidden="true">'+(tours[k].includes('youtube.com')?'▷':'360°')+'</span><div>'+link(tours[k],label)+'<small>'+source+'</small></div></div>';
}
const workNames=[
 ['ბოჰემა','La Bohème','La bohème'],['მაკნატუნა','The Nutcracker','Lo schiaccianoci'],
 ['ჯადოსნური ფლეიტა','The Magic Flute','Il flauto magico'],['გედების ტბა','Swan Lake','Il lago dei cigni'],
 ['აბესალომ და ეთერი','Abesalom and Eteri','Abesalom ed Eteri'],['დონ კიხოტი','Don Quixote','Don Chisciotte'],
 ['მძინარე მზეთუნახავი','The Sleeping Beauty','La bella addormentata'],['რაიმონდა / ლეა','Raymonda / Leah','Raymonda / Lea'],
 ['სიყვარულის ნექტარი','The Elixir of Love','L’elisir d’amore'],['ტრავიატა','La traviata','La traviata'],
 ['დონ ჟუანი','Don Giovanni','Don Giovanni'],['ფიგაროს ქორწინება','The Marriage of Figaro','Le nozze di Figaro'],
 ['ტრუბადური','Il Trovatore','Il trovatore'],['ოტელო','Otello','Otello'],['აიდა','Aida','Aida'],
 ['კარმენი','Carmen','Carmen'],['ტურანდოტი','Turandot','Turandot'],['ტოსკა','Tosca','Tosca'],
 ['ნორმა','Norma','Norma'],['მაკბეტი','Macbeth','Macbeth'],['პარსიფალი','Parsifal','Parsifal'],
 ['სევილიელი დალაქი','The Barber of Seville','Il barbiere di Siviglia'],['მანონი','Manon','Manon'],
 ['ევგენი ონეგინი','Eugene Onegin','Evgenij Onegin'],['სალომე','Salome','Salome'],['ჟიზელი','Giselle','Giselle'],
 ['რომეო და ჯულიეტა','Roméo et Juliette','Romeo e Giulietta'],['ვერთერი','Werther','Werther'],
 ['სამსონი და დალილა','Samson et Dalila','Sansone e Dalila'],['ლოჰენგრინი','Lohengrin','Lohengrin'],
 ['ჯაკომო პუჩინი','Giacomo Puccini','Giacomo Puccini']
];
const workKey=v=>String(v||'').toLowerCase().replace(/’/g,"'");
const translations=new Map();
workNames.forEach(row=>row.forEach(name=>translations.set(workKey(name),row)));
const workLabel=v=>(translations.get(workKey(v))||[])[['ka','en','it'].indexOf(lang)]||v;
const boxOffices={
  met:'https://www.metopera.org/season/tickets/',car:'https://www.carnegiehall.org/Calendar',
  roh:'https://www.rbo.org.uk/tickets-and-events?venue=main-stage',eno:'https://www.eno.org/whats-on/',
  wso:'https://www.wiener-staatsoper.at/en/calendar/',sca:'https://www.teatroallascala.org/en/season/box-office/tickets/tickets.html',
  reg:'https://www.teatroregio.torino.it/en/calendar/opera',tbs:'https://www.opera.ge/geo/playbill',
  rgb:'https://tickets.staatstheater-regensburg.de/webshop/webticket/shop',onp:'https://www.operadeparis.fr/en/ticketing',
  tre:'https://www.teatroreal.es/en/entradas',orw:'https://www.operaliege.be/billetterie/',
  oa:'https://opera.org.au/buy-tickets/',oam:'https://opera.org.au/buy-tickets/'
};
const metShows={'La Bohème':'la-boheme','Silent Night':'silent-night','Manon':'manon','Aida':'aida','Parsifal':'parsifal','The Magic Flute':'the-magic-flute','La fanciulla del West':'la-fanciulla-del-west'};
function booking(x){
  if((x.e||x.s)<localDay())return link(x.u);
  const tickets=L({ka:'ბილეთები',en:'Tickets',it:'Biglietti'});
  const show=L({ka:'სპექტაკლის გვერდი',en:'Event details',it:'Dettagli evento'});
  const box=L({ka:'თეატრის სალარო',en:'Box office',it:'Biglietteria'});
  const domains={tbs:['tkt.ge','biletebi.ge'],oa:['opera.org.au'],oam:['opera.org.au'],tre:['tickets.teatroreal.es'],reg:['teatroregiotorino.vivaticket.it']};
  const host=u=>{try{return new URL(u).hostname.replace(/^www\./,'')}catch{return ''}};
  if(x.ticket&&(domains[x.h]||[]).includes(host(x.ticket))&&url(x.ticket))return link(x.u)+' '+link(x.ticket,tickets);
  if(x.h==='met'&&x.s<'2027-08-01'&&metShows[x.t])return link(x.u)+' '+link('https://www.metopera.org/season/2026-27-season/'+metShows[x.t]+'/',show);
  const official=host(x.u)===host(programme.links[x.h])&&x.h!=='met'&&x.u!==programme.links[x.h];
  if(official&&x.h==='eno')return link(x.u.split('#')[0]+'#calendar',L({ka:'თარიღები და ბილეთები',en:'Dates & tickets',it:'Date e biglietti'}));
  const desk=boxOffices[x.h];
  return (x.u===desk?'':link(x.u,official?show:T(14))+' ')+link(desk,box);
}
const saveListKey='opera-atlas-v2:favourites';
const savedShows=new Set();
let onlySaved=false,sessionOnly=false;
try{
  const saved=JSON.parse(localStorage.getItem(saveListKey)||'[]');
  if(Array.isArray(saved))saved.filter(v=>typeof v==='string').forEach(v=>savedShows.add(v));
}catch{sessionOnly=true}
const showKey=x=>JSON.stringify([x.h,x.s,x.time||'',workKey(x.t)]);
const savedLabel=()=>L({ka:'რჩეულები',en:'Favourites',it:'Preferiti'});
const saveAction=on=>on?L({ka:'რჩეულებიდან წაშლა',en:'Remove from favourites',it:'Rimuovi dai preferiti'}):L({ka:'რჩეულებში დამატება',en:'Add to favourites',it:'Aggiungi ai preferiti'});
function saveButton(x){
 const key=showKey(x),on=savedShows.has(key);
 return '<button type="button" class="save-show" data-save="'+E(key)+'" aria-pressed="'+on+'" aria-label="'+E(saveAction(on)+' · '+workLabel(x.t))+'" title="'+E(saveAction(on))+'"><span aria-hidden="true">'+(on?'♥':'♡')+'</span></button>';
}
function updateSaved(){
 const bar=document.getElementById('saved-filter');
 if(!bar)return;
 const count=d.events.filter(x=>savedShows.has(showKey(x))).length;
 bar.textContent='♥ '+savedLabel()+' · '+count;
 bar.setAttribute('aria-pressed',String(onlySaved));
 document.getElementById('saved-note').textContent=sessionOnly?
   L({ka:'ბრაუზერში შენახვა გამორთულია. რჩეულები გვერდის განახლებამდე დარჩება.',en:'Storage is off. Favourites last until reload.',it:'Salvataggio disattivato. Preferiti disponibili fino alla ricarica.'}):
   L({ka:'რჩეულები ამ ბრაუზერში ინახება.',en:'Favourites are saved in this browser.',it:'I preferiti sono salvati in questo browser.'});
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-save]');
 if(!b)return;
 const k=b.dataset.save,on=!savedShows.has(k);
 if(on)savedShows.add(k);else savedShows.delete(k);
 try{localStorage.setItem(saveListKey,JSON.stringify([...savedShows]));sessionOnly=false}catch{sessionOnly=true}
 for(const item of document.querySelectorAll('button[data-save]')){
  if(item.dataset.save!==k)continue;
  item.setAttribute('aria-pressed',String(on));
  item.title=saveAction(on);
  item.setAttribute('aria-label',item.title+' · '+item.closest('article').querySelector('h3').textContent);
  item.firstElementChild.textContent=on?'♥':'♡';
 }
 updateSaved();
 if(onlySaved&&currentRoute==='events'){
  filter('events');
  document.getElementById('saved-filter').focus();
 }
});
const zones={met:'America/New_York',car:'America/New_York',roh:'Europe/London',eno:'Europe/London',wso:'Europe/Vienna',sca:'Europe/Rome',reg:'Europe/Rome',tbs:'Asia/Tbilisi',rgb:'Europe/Berlin',onp:'Europe/Paris',tre:'Europe/Madrid',orw:'Europe/Brussels',oa:'Australia/Sydney',oam:'Australia/Melbourne'};
function calendarLink(x){
 if((x.e&&x.e!==x.s)||x.s<localDay())return '';
 const date=x.s.replace(/-/g,''),zone=zones[x.h];
 const timed=zone&&/^([01]\d|2[0-3]):[0-5]\d$/.test(x.time||'');
 const params=new URLSearchParams({action:'TEMPLATE',text:workLabel(x.t),location:house(x.h)+', '+L(d.cities[d.houses[x.h].c])});
 const start=new Date(x.s+'T'+(timed?x.time:'00:00')+':00Z');
 const end=new Date(start.getTime()+(timed?7200000:86400000));
 const stamp=t=>t.toISOString().replace(/[-:]/g,'').slice(0,timed?15:8);
 params.set('dates',stamp(start)+'/'+stamp(end));
 if(timed)params.set('ctz',zone);
 const note=timed?L({ka:'დასრულების დრო სავარაუდოა (2 სთ).',en:'Estimated duration: 2 hours.',it:'Durata stimata di 2 ore.'}):L({ka:'საათი გადაამოწმეთ აფიშაზე.',en:'Check the start time with the venue.',it:'Verifica l’orario con il teatro.'});
 params.set('details',note+'\n'+x.u);
 return '<a class="gcal" target="_blank" rel="noopener noreferrer" href="https://calendar.google.com/calendar/render?'+E(params.toString())+'">＋ Google Calendar</a><small class="duration">'+E(note)+'</small>';
}
function production(x,calendar=false){
  const theatre='<a class="production-venue" href="theatre-'+E(x.h)+'.html">'+E(house(x.h))+'</a>';
  const when=calendar?'':'<a href="calendar.html" data-run="'+E(x.id)+'">'+programText()[5]+' →</a>';
  return '<article class="tile production"><div class="show-head">'+saveButton(x)+'<small>'+(x.s!==x.e&&x.e?L({ka:'დადგმის პერიოდი',en:'Production run',it:'Periodo di rappresentazione'})+' · ':'')+E(formatRun(x))+(x.time?' · '+E(x.time):'')+'</small></div><h3>'+E(workLabel(x.t))+'</h3>'+
    '<div>'+theatre+(x.c?' · '+E(workLabel(x.c)):'')+'</div>'+(L(x.n)?'<p>'+E(L(x.n))+'</p>':'')+'<div class="production-links">'+when+booking(x)+calendarLink(x)+'</div></article>';
}
document.addEventListener('click',e=>{
  const anchor=e.target.closest('[data-run]');
  if(!anchor||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  const run=d.events.find(x=>x.id===anchor.dataset.run);
  if(!run)return;
  const today=localDay();
  calDay=run.s<=today&&today<=(run.e||run.s)?today:run.s;
  calMonth=asDate(calDay);
  calMonth.setDate(1);
  calVenue=run.h;
  calComposer=run.c||'';
});
function eventMatches(){
  const value=id=>document.getElementById(id).value;
  const query=value('query').trim().toLocaleLowerCase(),venue=value('venue'),composer=value('composer'),period=value('period'),today=localDay();
  return d.events.filter(x=>{
    if(onlySaved&&!savedShows.has(showKey(x)))return false;
    const archived=(x.e||x.s)<today;
    return (!venue||venue===x.h)&&(!composer||composer===x.c)&&
      (period==='all'||archived===(period==='past'))&&
      matchesTerms(query,[x.t,x.c,...(translations.get(workKey(x.t))||[]),...(translations.get(workKey(x.c))||[]),x.s,x.e,...venueTerms(x.h),...Object.values(x.n||{})]);
  }).sort((a,b)=>orderProgramme(a,b));
}
function bindProgram(){
  updateSaved();
  document.getElementById('saved-filter').onclick=()=>{
    onlySaved=!onlySaved;
    if(onlySaved){
      for(const id of ['query','venue','composer'])document.getElementById(id).value='';
      document.getElementById('period').value='all';
    }
    updateSaved();filter('events');
  };
  const composer=document.querySelector('#composer');
  composer.onchange=()=>filter('events');
  document.querySelector('#clear-program').onclick=()=>{
    onlySaved=false;updateSaved();
    for(const id of ['query','venue','composer'])document.getElementById(id).value='';
    document.querySelector('#period').value='all';
    filter('events');
    document.querySelector('#query').focus();
  };
}
function calendarPage(){const y=calMonth.getFullYear(),m=calMonth.getMonth(),locale={ka:'ka-GE',en:'en-GB',it:'it-IT'}[lang],offset=(new Date(y,m,1).getDay()+6)%7,days=new Date(y,m+1,0).getDate(),events=d.events.filter(x=>(!calVenue||x.h===calVenue)&&(!calComposer||x.c===calComposer)),matches=day=>events.filter(x=>x.s<=day&&(x.e||x.s)>=day),opts=(arr,val)=>arr.map(([k,n])=>'<option value="'+E(k)+'"'+(k===val?' selected':'')+'>'+E(n)+'</option>').join(''),all={ka:'ყველა კომპოზიტორი',en:'All composers',it:'Tutti i compositori'}[lang],month=lang==='ka'?monthsKa[m]+' '+y:new Intl.DateTimeFormat(locale,{month:'long',year:'numeric'}).format(calMonth),week=lang==='ka'?['ორშ','სამ','ოთხ','ხუთ','პარ','შაბ','კვი']:Array.from({length:7},(_,i)=>new Intl.DateTimeFormat(locale,{weekday:'short'}).format(new Date(2024,0,1+i)));const results=(calDay?matches(calDay):events.filter(x=>x.s<=isoDay(y,m,days)&&(x.e||x.s)>=isoDay(y,m,1))).sort((a,b)=>a.s.localeCompare(b.s));
return section(calendarLabel(),'<div class="filters"><select id="cal-venue" aria-label="'+T(13)+'">'+opts([['',T(13)],...Object.entries(d.houses).map(([k,h])=>[k,house(k)])],calVenue)+'</select><select id="cal-composer" aria-label="'+all+'">'+opts([['',all],...[...new Set(d.events.map(x=>x.c).filter(Boolean))].sort().map(x=>[x,workLabel(x)])],calComposer)+'</select><button id="cal-today">'+programText()[0]+'</button><button id="cal-clear">'+programText()[1]+'</button></div><div class="calendar-toolbar"><button id="cal-prev" aria-label="'+programText()[3]+'">‹</button><h3>'+E(month)+'</h3><button id="cal-next" aria-label="'+programText()[4]+'">›</button></div><div class="calendar-grid">'+week.map(w=>'<div class="calendar-week">'+E(w)+'</div>').join('')+Array.from({length:offset},()=>'<div></div>').join('')+Array.from({length:days},(_,i)=>{const day=isoDay(y,m,i+1),a=matches(day);return '<button class="calendar-day'+(day===calDay?' selected':'')+'" data-cal-day="'+day+'"><strong>'+(i+1)+'</strong>'+(a.length?'<span>'+a.length+'</span>':'')+'</button>'}).join('')+'</div><p class="calendar-note">'+E({ka:'მონიშნულია დადგმების თარიღების დიაპაზონი და არა თითოეული სპექტაკლის დადასტურებული დღე.',en:'Dates indicate production runs, not confirmed individual performance dates.',it:'Le date indicano i periodi delle produzioni, non le singole recite confermate.'}[lang])+'</p><h3>'+E(calDay?formatRun({s:calDay}):month)+' · '+results.length+'</h3>'+(results.length?grid(results.map(x=>production(x,true))):'<p>'+E(T(23))+'</p>'))}
function bindCalendar(){
  function refresh(selector){
    document.querySelector('#main').innerHTML=calendarPage();
    bindCalendar();
    if(document.querySelector(selector))document.querySelector(selector).focus({preventScroll:true});
  }
  for(const [id,step] of [['#cal-prev',-1],['#cal-next',1]]){
    document.querySelector(id).onclick=()=>{
      calMonth.setMonth(calMonth.getMonth()+step);calDay='';refresh(id);
    };
  }
  document.querySelector('#cal-today').onclick=()=>{
    calMonth=new Date();calDay=localDay(calMonth);calMonth.setDate(1);refresh('#cal-today');
  };
  document.querySelector('#cal-clear').onclick=()=>{
    calDay=calVenue=calComposer='';refresh('#cal-clear');
  };
  document.querySelector('#cal-venue').onchange=e=>{calVenue=e.target.value;refresh('#cal-venue')};
  document.querySelector('#cal-composer').onchange=e=>{calComposer=e.target.value;refresh('#cal-composer')};
  document.querySelectorAll('[data-cal-day]').forEach(b=>{
    const day=b.dataset.calDay;
    b.setAttribute('aria-pressed',String(day===calDay));
    if(day===localDay())b.setAttribute('aria-current','date');
    b.setAttribute('aria-label',formatRun({s:day})+' · '+programText()[6]+' '+((b.querySelector('span')||{}).textContent||0));
    b.onclick=()=>{calDay=day===calDay?'':day;refresh('[data-cal-day="'+day+'"]')};
  });
}
const videoLabel=()=>T(18);
function featuredVideo(){return '<article class="tile"><h3>Giuseppe Verdi — Rigoletto: Bella figlia dell’amore</h3><p>Nino Surguladze · Marcelo Álvarez · Inva Mula · Carlos Álvarez</p><iframe title="Rigoletto — Gran Teatre del Liceu" loading="lazy" style="width:100%;aspect-ratio:16/9;border:0" src="https://www.youtube-nocookie.com/embed/RZj4L2_tfZI" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><p>'+link('https://www.youtube.com/watch?v=RZj4L2_tfZI','Gran Teatre del Liceu · YouTube')+' · '+link('https://www.youtube.com/channel/UClnmKTJnsPlrW7ZKgSf4GZA','Nino Surguladze — Official Channel')+'</p></article>'}
function archiveTestimony(){
  const title=L({ka:'რობერტ უილსონი — ნინოს შესახებ',en:'Robert Wilson — on Nino',it:'Robert Wilson — su Nino'});
  return '<article class="tile archive-video-feature"><small>'+E(L({ka:'ნინოს პირადი არქივიდან',en:'From Nino’s archive',it:'Dall’archivio di Nino'}))+'</small><h3>'+E(title)+'</h3><p>'+E(L({ka:'რეჟისორის ვიდეომონათხრობი შემოქმედებითი თანამშრომლობის შესახებ.',en:'The director speaks about their artistic collaboration.',it:'Il regista racconta la loro collaborazione artistica.'}))+'</p><video controls playsinline preload="metadata" class="atlas-video-player" aria-label="'+E(title)+'"><source src="archive/robert-wilson-testimonial.mp4" type="video/mp4">'+E(L({ka:'ვიდეოს დაკვრა ამ ბრაუზერში არ არის შესაძლებელი.',en:'This browser cannot play the video.',it:'Il browser non può riprodurre il video.'}))+'</video><p><a href="nino-interviews.html?lang='+lang+'">'+E(L({ka:'ყველა ინტერვიუ',en:'All interviews',it:'Tutte le interviste'}))+' →</a></p></article>';
}
function videoPage(){
  return section(videoLabel(),'<div class="video-feature-grid">'+featuredVideo()+archiveTestimony()+'</div><div class="video-library-nav"><a href="nino-films.html?lang='+lang+'">'+E(L({ka:'ფილმები და სატელევიზიო პროექტები',en:'Films and television projects',it:'Film e progetti televisivi'}))+' →</a><a href="nino-interviews.html?lang='+lang+'">'+E(L({ka:'ინტერვიუები და ვიდეომონათხრობები',en:'Interviews and video testimonials',it:'Interviste e testimonianze video'}))+' →</a></div><div class="filters"><input id="video-query" type="search" aria-label="'+E(T(12))+'" placeholder="'+E(T(12))+'"><select id="video-category" aria-label="'+E(L({ka:'კატეგორია',en:'Category',it:'Categoria'}))+'"><option value="all">'+E(L({ka:'ყველა',en:'All',it:'Tutti'}))+'</option><option value="nino">'+E(T(1))+'</option><option value="artists">'+E(T(4))+'</option><option value="direct">'+E(L({ka:'კონკრეტული ვიდეოების ბმულები',en:'Direct video links',it:'Link diretti ai video'}))+'</option></select></div><div id="video-results"></div>');
}
function videoResults(){
  const q=document.querySelector('#video-query').value.toLocaleLowerCase().trim(),cat=document.querySelector('#video-category').value;
  const ninoEntries=(d.nino.videos||[]).filter(x=>!['Nino Surguladze interview','Nino Surguladze concert'].includes(x.q)).map(x=>({title:L(x.t),name:T(1),query:x.q,cat:'nino',u:x.u}));
  const mantua=ninoEntries.find(x=>x.query==='Rigoletto a Mantova Nino Surguladze Maddalena'); if(mantua)mantua.u='https://youtu.be/FWI3pdZb8fU';
  const romeo=ninoEntries.find(x=>x.query==='Nino Surguladze I Capuleti e i Montecchi Romeo'); if(romeo){romeo.u='https://www.youtube.com/watch?v=ohWEdGd_hSw';romeo.name+=' · Bergen National Opera (2016)';}
  const carmen=ninoEntries.find(x=>x.query==='Nino Surguladze Carmen'); if(carmen){carmen.u='https://www.youtube.com/watch?v=ph6M9GeL_Ws';carmen.title+=' — La chanson bohème';carmen.name+=' · Macerata (2008)';}
  const aida=ninoEntries.find(x=>x.query==='Nino Surguladze Aida Amneris'); if(aida){aida.u='https://www.youtube.com/watch?v=cBpnS23-ifM';aida.title=L({ka:'„აიდა“ — ბერგენის დადგმის ნაწყვეტი',en:'Aida — excerpt from the Bergen production',it:'Aida — estratto della produzione di Bergen'});aida.name+=' · Bergen National Opera (2014) · Amneris';}
  const archiveEntries=[
    {t:{ka:'შუბერტი — Gretchen am Spinnrade',en:'Schubert — Gretchen am Spinnrade',it:'Schubert — Gretchen am Spinnrade'},u:'https://www.youtube.com/watch?v=Rj_-H-MIvAg',group:{ka:'Rosenblatt Recitals · ლონდონი, 2014',en:'Rosenblatt Recitals · London, 2014',it:'Rosenblatt Recitals · Londra, 2014'}},
    {t:{ka:'სენ-სანსი — Mon cœur s’ouvre à ta voix',en:'Saint-Saëns — Mon cœur s’ouvre à ta voix',it:'Saint-Saëns — Mon cœur s’ouvre à ta voix'},u:'https://www.youtube.com/watch?v=f6EmKLjCX-A',group:{ka:'Rosenblatt Recitals · ლონდონი, 2014',en:'Rosenblatt Recitals · London, 2014',it:'Rosenblatt Recitals · Londra, 2014'}},
    {t:{ka:'ჩილეა — Acerba voluttà',en:'Cilea — Acerba voluttà',it:'Cilea — Acerba voluttà'},u:'https://www.youtube.com/watch?v=YdCnAqYo4-A',group:{ka:'Rosenblatt Recitals · ლონდონი, 2014',en:'Rosenblatt Recitals · London, 2014',it:'Rosenblatt Recitals · Londra, 2014'}},
    {t:{ka:'„მეტიჩარა“',en:'Metichara',it:'Metichara'},u:'https://youtu.be/4XxOG36bocM',group:{ka:'ფილმი',en:'Film',it:'Film'}},
    {t:{ka:'„მარტივი პასიანსი“',en:'Simple Solitaire',it:'Solitario semplice'},u:'https://youtu.be/4_K72q-_mb0',group:{ka:'ფილმი',en:'Film',it:'Film'}},
    {t:{ka:'„ვალსი პეჩორაზე“',en:'Waltz on the Pechora',it:'Valzer sulla Pečora'},u:'https://youtu.be/x1-aYACu4uk',group:{ka:'ფილმი',en:'Film',it:'Film'}},
    {t:{ka:'ინტერვიუ გენუის „რიგოლეტოს“ შესახებ',en:'Interview about Rigoletto in Genoa',it:'Intervista sul Rigoletto a Genova'},u:'https://www.youtube.com/watch?v=Ej4nz3nwmLI',group:{ka:'ინტერვიუ',en:'Interview',it:'Intervista'}},
    {t:{ka:'ნინო სურგულაძე — ღამის შოუ',en:'Nino Surguladze — Night Show',it:'Nino Surguladze — Night Show'},u:'https://www.youtube.com/watch?v=UtXSdA4fcMM',group:{ka:'ინტერვიუ',en:'Interview',it:'Intervista'}}
  ].map(x=>({title:L(x.t),name:T(1)+' · '+L(x.group),cat:'nino',u:x.u}));
  const artistEntries=s.singers.map(x=>({title:L(x.name)+(x.guide?' · '+L(x.guide.aria):''),name:x.guide?L(x.guide.voice):voiceName(x.voice),query:x.guide?.search||x.name.en+' opera performance',photo:(x.img||{}).src,cat:'artists'}));
  const entries=[...ninoEntries.filter(x=>x.u),...archiveEntries,...ninoEntries.filter(x=>!x.u),...artistEntries].filter(x=>(cat==='all'||cat==='direct'&&x.u||x.cat===cat)&&JSON.stringify(x).toLocaleLowerCase().includes(q));
  const direct=entries.filter(x=>x.u), searches=entries.filter(x=>!x.u);
  const card=x=>'<article class="tile video-card video-library-card">'+(x.photo?'<div class="video-poster">'+pic(x.photo,x.title)+'</div>':'')+'<small>'+E(x.name)+'</small><h3>'+E(x.title)+'</h3><p class="video-link-type">'+E(x.u?L({ka:'კონკრეტული ვიდეო',en:'Direct video link',it:'Link diretto al video'}):L({ka:'საძიებო ბმული',en:'Search link',it:'Link di ricerca'}))+'</p>'+link(x.u||'https://www.youtube.com/results?search_query='+encodeURIComponent(x.query),x.u?L({ka:'ვიდეოს წყაროზე ნახვა',en:'Watch at the source',it:'Guarda alla fonte'}):L({ka:'YouTube-ზე მოძიება',en:'Find on YouTube',it:'Cerca su YouTube'}))+'</article>';
  document.querySelector('#video-results').innerHTML=(!entries.length?'<p>'+E(T(23))+'</p>':'')+(direct.length?'<h3 class="video-group-title">'+E(L({ka:'კონკრეტული ვიდეოები',en:'Direct video links',it:'Video con link diretto'}))+'</h3>'+grid(direct.map(card)):'')+(searches.length?'<h3 class="video-group-title">'+E(L({ka:'შემსრულებლებისა და ჩანაწერების ძიება',en:'Search for artists and recordings',it:'Ricerca di artisti e registrazioni'}))+'</h3>'+grid(searches.map(card)):'');
}
function bindVideos(){document.querySelector('#video-query').oninput=videoResults;document.querySelector('#video-category').onchange=videoResults;videoResults()}
// Architectural linework remains visible when the remote cover is unavailable.
function operaFacade(){
  const repeat=(n,step,shape)=>Array.from({length:n},(_,i)=>'<g transform="translate('+i*step+' 0)">'+shape+'</g>').join('');
  const column='<path d="M-8 0h16l-3 8H-5ZM-4 8h8l2 99H-6ZM-7 108H7v5H-7Z"/><path d="M-2 10v94M2 10v94"/>';
  const windowBay='<path fill="#190f19" d="M9 112V42a29 29 0 0 1 58 0v70Z"/><path d="M14 112V42a24 24 0 0 1 48 0v70M14 42h48M38 18v94M20 26l18 16 18-16M9 94h58M9 98h58"/><path stroke-dasharray="2 4" stroke-width="12" d="M13 105h50"/>';
  const tower='<g transform="translate(0 120)">'+'<path d="M0 0H148L124-64H24ZM-5 0h158v10H-5ZM0 10h148v227H0Z"/><path d="M0 52 74 12l74 40ZM16 48l58-29 58 29ZM-3 52h154v6H-3ZM0 180h148v11H0Z"/><circle cx="74" cy="35" r="10"/><g transform="translate(36 60)">'+windowBay+'</g><g transform="translate(11 62)">'+repeat(2,21,column)+'</g><g transform="translate(116 62)">'+repeat(2,21,column)+'</g><path d="M18 236v-36h112v36M49 200v36M99 200v36"/></g>';

  return `<svg class="facade" aria-hidden="true" viewBox="-20 -30 868 440" fill="#301823" stroke="currentColor" stroke-width="1.2">
    <path d="M232 136Q252 28 414 22Q576 28 596 136Z"/><path d="M278 130Q290 35 414 22Q538 35 550 130M353 134Q356 42 414 22Q472 42 475 134M414 22v112"/>
    <path d="M395 22v-8h38v8ZM414 14V-9M404 3h20M184 151V92l40-34h380l40 34v59Z"/>
    <path d="M176 94h476v12H176ZM168 120h492v24H168Z"/><g transform="translate(186 98)">${repeat(38,12,'<path d="M0 0h6v4H0Z"/>')}</g>
    <path d="M148 143h532v214H148Z"/><g transform="translate(148 150)">${repeat(7,76,windowBay)}${repeat(8,76,column)}</g>
    <path d="M142 263h544v11H142ZM142 278h544v6H142Z"/>
    <g transform="translate(148 287) scale(1 .62)">${repeat(7,76,windowBay)}</g>
    ${tower}<g transform="translate(680 0)">${tower}</g>
    <path d="M-12 357h852v6H-12ZM-16 368h860M-20 374h868"/>
  </svg>`;
}

const menu=document.querySelector('#menu-toggle'),nav=document.querySelector('#nav');
function setMenu(open){
  if(!menu)return;
  menu.setAttribute('aria-expanded',String(open));
  menu.setAttribute('aria-label',(open?{ka:'მენიუს დახურვა',en:'Close menu',it:'Chiudi menu'}:{ka:'მენიუ',en:'Menu',it:'Menu'})[lang]);
}
if(menu)menu.onclick=()=>setMenu(menu.getAttribute('aria-expanded')!=='true');
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&menu&&menu.getAttribute('aria-expanded')==='true'){setMenu(false);menu.focus()}
});
document.addEventListener('click',e=>{if(menu&&!menu.contains(e.target))setMenu(false)});
document.addEventListener('focusin',e=>{if(!e.target.closest('header'))setMenu(false)});

function tourShelf(){
 const title=L({ka:'თეატრები შიგნიდან',en:'Inside the theatres',it:'Dentro i teatri'});
 const cards=['tbs','reg','onp','met','wso','orw','roh','eno','sca','car','oa','oam','rgb','tre'].map(k=>{
  const p=k==='tbs'?{file:'https://upload.wikimedia.org/wikipedia/commons/'+tbilisiPhotos[0].path,source:'https://commons.wikimedia.org/wiki/File:'+tbilisiPhotos[0].path.split('/').pop(),author:tbilisiPhotos[0].author,license:'CC BY-SA 4.0',terms:'https://creativecommons.org/licenses/by-sa/4.0/'}:(halls[k]||[])[0];
  if(!p)return '';
  const format=tourTitle(k);
  return '<figure><a class="hall-preview" href="'+url(tours[k])+'" rel="noopener noreferrer" target="_blank"><img loading="lazy" decoding="async" alt="" src="'+(primary(p.file)||E(p.file))+'"><span>'+E(format)+' ↗</span><strong>'+E(house(k))+'</strong></a><figcaption>'+link(p.source,p.author)+' · '+(p.terms?link(p.terms,p.license):E(p.license))+'</figcaption></figure>';
 }).join('');
 return cards?'<section class="section tour-shelf"><div><h2>'+title+'</h2><button data-slide="-1" aria-label="'+L({ka:'წინა ტური',en:'Previous tour',it:'Tour precedente'})+'">←</button><button data-slide="1" aria-label="'+L({ka:'შემდეგი ტური',en:'Next tour',it:'Tour successivo'})+'">→</button></div><div class="hall-strip">'+cards+'</div><a class="inside-all" href="houses.html?view=interiors">'+L({ka:'ყველა თეატრის ინტერიერი',en:'All theatre interiors',it:'Tutti gli interni dei teatri'})+' →</a></section>':'';
}
document.addEventListener('click',e=>{
 const arrow=e.target.closest('[data-slide]');
 if(!arrow)return;
 const rail=arrow.closest('.tour-shelf').querySelector('.hall-strip');
 const step=rail.firstElementChild.getBoundingClientRect().width+18;
 let left=rail.scrollLeft+Number(arrow.dataset.slide)*step;
 if(left<0)left=rail.scrollWidth;
 else if(arrow.dataset.slide==='1'&&rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2)left=0;
 rail.scrollTo({left,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
});
function home(){const today=localDay(),shown=new Set(),up=d.events.filter(x=>(x.e||x.s)>=today).sort((a,b)=>(a.s<today?1:0)-(b.s<today?1:0)||a.s.localeCompare(b.s)).filter(x=>!shown.has(x.h)&&shown.add(x.h)).slice(0,6);return '<section class="atlas-cover">'+operaFacade()+ '<div class="venue-photo"></div>'+'<div class="atlas-cover-copy"><div class="eyebrow">Opera Atlas</div><h1>'+E(T(7))+'</h1><p>'+E(T(8))+'</p><a class="cta" href="houses.html">'+E(T(2))+' →</a> <a class="cta" href="events.html">'+E(T(3))+' →</a></div></section><section class="section atlas-stats"><div class="stats">'+[[Object.keys(d.houses).length,T(9)],[Object.keys(d.cities).length,T(10)],[d.events.length,T(11)],[s.singers.length,T(4)]].map(([n,t],i)=>'<div><a href="'+pathFor(['houses','map','events','singers'][i])+'"><strong>'+n+'</strong>'+E(t)+' <span aria-hidden="true">↗</span></a></div>').join('')+'</div></section>'+tourShelf()+section(T(20),grid(up.map(x=>production(x))))+section(T(2),grid(['sca','met','tbs'].map(k=>'<article class="tile venue-card">'+venuePhoto(k)+'<h3><a href="theatre-'+k+'.html">'+E(house(k))+'</a></h3></article>')))+section(T(5),grid(d.news.slice(0,3).map(x=>tile(house(x.h),L(x.t),x.d,x.u))))}
function zoomPic(u,a,full=u){
  if(!img(u))return pic(u,a);
  return '<button type="button" class="zoom-photo" aria-label="'+E(a)+'" data-zoom="'+(img(full)||img(u))+'">'+pic(u,a)+'<span aria-hidden="true">＋</span></button>';
}
function openGallery(trigger){
  const photos=[...document.querySelectorAll('#main [data-zoom]')].filter(item=>item===trigger||item.querySelector('img'));
  let index=photos.indexOf(trigger),start=null;
  const [close,prev,next,error]={
    ka:['დახურვა','წინა ფოტო','შემდეგი ფოტო','ფოტო ვერ ჩაიტვირთა'],
    en:['Close','Previous photo','Next photo','Photo unavailable'],
    it:['Chiudi','Foto precedente','Foto successiva','Foto non disponibile']
  }[lang];
  const dlg=document.createElement('dialog');
  dlg.className='photo-dialog';
  dlg.setAttribute('aria-label',T(19));
  dlg.innerHTML=`<div class="photo-stage"></div>
    <button class="photo-close" aria-label="${close}" autofocus>×</button>
    <button class="photo-prev" aria-label="${prev}">‹</button>
    <button class="photo-next" aria-label="${next}">›</button>
    <div class="photo-caption" aria-live="polite"></div>`;
  const stage=dlg.querySelector('.photo-stage'),caption=dlg.querySelector('.photo-caption');
  function show(n){
    index=(n+photos.length)%photos.length;
    const item=photos[index],im=new Image(),preview=(item.querySelector('img')||{}).src;
    if(preview&&item.closest('.house-hall'))im.src=preview;
    im.alt=item.getAttribute('aria-label');
    caption.textContent=(photos.length>1?(index+1)+' / '+photos.length+'  ·  ':'')+im.alt;
    im.className='photo-enter';
    im.onerror=()=>{
      const thumb=item.querySelector('img');
      if(thumb&&thumb.dataset.origin&&im.src===preview){
       im.onerror=()=>im.replaceWith(document.createTextNode(error));
       im.src=thumb.dataset.origin;
      }else if(preview&&preview!==im.src)im.src=preview;
      else im.replaceWith(document.createTextNode(error));
    };
    replaceContent(stage,im);
    if(im.src){
      if(!navigator.onLine||item.dataset.zoom===item.querySelector('img').getAttribute('src'))return;
      const large=new Image();
      large.onload=()=>{if(im.isConnected)im.src=large.src};
      large.src=item.dataset.zoom;
    }else im.src=item.dataset.zoom;
  }
  const move=delta=>{if(photos.length>1)show(index+delta)};
  dlg.querySelector('.photo-close').onclick=()=>dlg.close();
  for(const [cls,delta] of [['prev',-1],['next',1]]){
    const button=dlg.querySelector('.photo-'+cls);
    if(photos.length===1)button.remove();
    else button.onclick=()=>move(delta);
  }
  dlg.onkeydown=e=>{
    if(e.key==='Escape'&&dlg.classList.contains('legacy-dialog'))dlg.close();
    if(['ArrowLeft','ArrowRight'].includes(e.key)){
      e.preventDefault();
      move(e.key==='ArrowRight'?1:-1);
    }
  };
  stage.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
  stage.addEventListener('touchend',e=>{
    if(!start)return;
    const end=e.changedTouches[0],dx=end.clientX-start.clientX,dy=end.clientY-start.clientY;
    start=null;
    if(Math.abs(dx)>Math.max(45,Math.abs(dy)*1.5))move(dx<0?1:-1);
  },{passive:true});
  stage.addEventListener('touchcancel',()=>{start=null});
  dlg.onclick=e=>{if(e.target===dlg||e.target===stage)dlg.close()};
  dlg.onclose=()=>{
    dlg.remove();
    if(document.querySelector('.photo-dialog[open]'))return;
    document.documentElement.classList.remove('gallery-open');
    if(trigger.isConnected)trigger.focus({preventScroll:true});
  };
  document.documentElement.classList.add('gallery-open');
  document.body.append(dlg);
  show(index);
  if(typeof dlg.showModal==='function')dlg.showModal();
  else{
    dlg.classList.add('legacy-dialog');
    dlg.setAttribute('role','dialog');
    dlg.setAttribute('aria-modal','true');
    dlg.setAttribute('open','');
    dlg.close=()=>dlg.onclose();
    dlg.querySelector('.photo-close').focus();
  }
}
document.querySelector('#main').addEventListener('click',e=>{
  if(e.target.closest('[data-press-jump]')){const target=document.querySelector('#nino-press-reviews h2');if(target){target.focus({preventScroll:true});target.scrollIntoView({block:'start'})}return;}
  const item=e.target.closest('[data-zoom]');
  if(item)openGallery(item);
});
// Text archive supplied by the artist; source originals and posting dates are retained.
function ninoPress(){
  const archive=d.nino.press;
  if(!archive||!archive.groups)return '';
  const post=L({ka:'პოსტი',en:'Posted',it:'Post'});
  const originalLabel=L({ka:'ორიგინალი',en:'Original text',it:'Testo originale'});
  const sourceLabel=L({ka:'წყარო',en:'Source',it:'Fonte'});
  const paragraphs=value=>String(value||'').split(/\n\n+/).map(p=>'<p>'+E(p)+'</p>').join('');
  const source=u=>/^https?:\/\//i.test(u||'')?'<p><a href="'+E(u)+'" target="_blank" rel="noopener noreferrer">'+E(sourceLabel)+'</a></p>':'';
  const article=r=>'<article class="tile press-review"><h4>'+E(r.byline)+'</h4>'+
    (r.context?'<p class="press-meta">'+E(L(r.context))+'</p>':'')+
    (r.posted?'<p class="press-meta">'+E(post)+' · '+E(formatRun({s:r.posted}))+'</p>':'')+
    '<blockquote>'+paragraphs(L(r.text))+'</blockquote>'+
    (r.note?'<p class="press-meta">'+E(L(r.note))+'</p>':'')+source(r.url)+
    (r.original&&r.originalLanguage!==lang?'<details><summary>'+E(originalLabel)+' ('+E(r.originalLanguage.toUpperCase())+')</summary><div lang="'+E(r.originalLanguage)+'">'+paragraphs(r.original)+'</div></details>':'')+'</article>';
  return '<section id="nino-press-reviews" class="section press-archive"><h2 tabindex="-1">'+E(L(archive.title))+'</h2><p>'+E(L(archive.intro))+'</p>'+
    archive.groups.map(group=>'<h3>'+E(L(group.title))+'</h3><div class="press-list">'+group.entries.map(article).join('')+'</div>').join('')+'</section>';
}
function ninoMediaLinks(){
  const items=[
    ['films',{ka:'ფილმები',en:'Filmography',it:'Filmografia'},{ka:'კინო და ტელევიზია',en:'Film and television',it:'Cinema e televisione'}],
    ['interviews',{ka:'ინტერვიუები',en:'Interviews',it:'Interviste'},{ka:'ვიდეო, აუდიო და ტექსტი',en:'Video, audio and print',it:'Video, audio e stampa'}],
    ['reviews',{ka:'რეცენზიები',en:'Reviews',it:'Recensioni'},{ka:'კრიტიკა და პრესის არქივი',en:'Criticism and press archive',it:'Critica e archivio stampa'}],
    ['articles',{ka:'სტატიები',en:'Articles',it:'Articoli'},{ka:'პრესა, „ნატვრის ხე“, თანამშრომლობა',en:'Press, Desire Tree and collaborations',it:'Stampa, beneficenza e collaborazioni'}]
  ];
  return '<section class="section nino-media-launchers"><h2>'+E(L({ka:'კინო და მედია',en:'Film & media',it:'Cinema e media'}))+'</h2><div class="nino-media-grid">'+items.map(([key,title,desc])=>'<a class="tile nino-media-card" href="nino-'+key+'.html?lang='+lang+'"><strong>'+E(L(title))+'</strong><span>'+E(L(desc))+'</span></a>').join('')+'</div></section>';
}
function nino(){let n=d.nino;return '<section class="hero"><div class="copy"><div class="eyebrow">'+E(voiceName('mezzo'))+'</div><h1>'+E(T(1))+'</h1><p class="lead">'+E(L(((n.bio||[])[0]||{}).p))+'</p>'+'<a class="cta" href="globe/archive.html?lang='+lang+'">'+E(L({ka:'გამოსვლების არქივი',en:'Performance archive',it:'Archivio delle esibizioni'}))+'</a> '+creativeLink('conductors',true,'cta')+' '+creativeLink('directors',true,'cta')+' '+creativeLink('productions',false,'cta')+' '+creativeLink('partners',false,'cta')+' '+creativeLink('photo-chronology',false,'cta')+' '+creativeLink('honours',false,'cta')+' '+(n.press?'<button type="button" class="cta" data-press-jump>'+E(T(6))+'</button>':'')+'</div>'+zoomPic(n.img,T(1))+'</section>'+ninoMediaLinks()+section(T(15),(n.bio||[]).map(x=>'<h3>'+E(L(x.h))+'</h3><p class="bio">'+E(L(x.p))+'</p>').join(''))+section(T(16),'<p>'+creativeLink('honours',false,'cta')+'</p>'+grid(n.awards.map(x=>tile(L(x),''))))+section(T(17),'<div class="timeline">'+n.timeline.map(x=>'<article><small>'+E(x.y)+'</small><p>'+E(L(x.t))+'</p>'+(x.l||[]).map(y=>link(y[1],y[0])).join(' · ')+'</article>').join('')+'</div>')+section(T(21),'<p>'+E(L(n.roles))+'</p>')+section(T(20),grid((n.upcoming||[]).map(x=>tile(L(x.t),'','',x.u))))+section(T(19),'<p>'+creativeLink('photo-chronology',false,'cta')+'</p>'+grid((n.gallery||[]).map(x=>'<figure class="tile">'+zoomPic(x.src,L(x.c||x.alt)||T(1))+'<figcaption>'+E(L(x.c||x.alt)||T(1))+'</figcaption></figure>')))+section(T(18),grid((n.videos||[]).map(x=>tile(L(x.t),'','',x.q==='Nino Surguladze interview'?'nino-interviews.html?lang='+lang:x.u||'https://www.youtube.com/results?search_query='+encodeURIComponent(x.q||'')))))+section(L((n.rev||{}).title),'<p>'+E(L((n.rev||{}).note))+'</p>'+grid(((n.rev||{}).cards||[]).map(x=>'<article class="tile">'+zoomPic(x.img,L(x.cap)||'Amneris')+'<p>'+E(L(x.cap||x.t||x.caption||x.c))+'</p>'+(x.q||[]).map(q=>'<blockquote>'+E(L(q.t)||q.o)+'<cite>'+E(q.a)+' · '+E(q.s)+'</cite></blockquote>').join('')+link(x.u||x.url)+'</article>')))+ninoPress()}
const voiceLabels={
  soprano:{ka:'სოპრანო',en:'Soprano',it:'Soprano'},
  mezzo:{ka:'მეცო-სოპრანო',en:'Mezzo-soprano',it:'Mezzosoprano'},
  tenor:{ka:'ტენორი',en:'Tenor',it:'Tenore'},
  baritone:{ka:'ბარიტონი',en:'Baritone',it:'Baritono'},
  bass:{ka:'ბანი',en:'Bass',it:'Basso'},
  'bass-baritone':{ka:'ბას-ბარიტონი',en:'Bass-baritone',it:'Basso-baritono'}
};
const eraLabels={
  historic:{ka:'ისტორიული',en:'Historic',it:'Storici'},
  contemporary:{ka:'თანამედროვე',en:'Contemporary',it:'Contemporanei'}
};
const voiceName=key=>L(voiceLabels[key])||key;
function artistFilters(){
  function select(id,title,labels){
    const options=Object.entries(labels).map(([key,name])=>'<option value="'+key+'">'+E(L(name))+'</option>');
    return '<select id="'+id+'" aria-label="'+title+'"><option value="">'+title+'</option>'+options.join('')+'</select>';
  }
  return select('voice',L({ka:'ყველა ხმა',en:'All voices',it:'Tutte le voci'}),voiceLabels)+
    select('era',L({ka:'ყველა ეპოქა',en:'All eras',it:'Tutte le epoche'}),eraLabels);
}
function normalizeSearch(value){
  return String(value||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[-–—]/g,' ').trim();
}
function artistList(fields){
  const terms=normalizeSearch(fields.query).split(/\s+/);
  return s.singers.filter(x=>{
    if(fields.voice&&x.voice!==fields.voice||fields.era&&x.era!==fields.era)return false;
    const voices=Object.values(voiceLabels[x.voice]||{});
    const text=normalizeSearch([...Object.values(x.name),...(x.aliases||[]),...Object.values(x.country),
      ...voices,x.voice,x.sort,x.born,x.died,...Object.values(x.blurb),...(x.guide?[x.guide.opera,...Object.values(x.guide.aria),...Object.values(x.guide.role),...Object.values(x.guide.composer),...Object.values(x.guide.voice)]:[])].join(' '));
    return terms.every(term=>text.includes(term));
  });
}
function artistCard(x){
  return '<article class="tile artist-card">'+zoomPic((x.img||{}).src,L(x.name))+
    '<div class="artist-info"><small>'+E([x.guide?L(x.guide.voice):voiceName(x.voice),L(x.country)].filter(Boolean).join(' · '))+'</small>'+
    '<h3><a href="'+pathFor('singer/'+E(x.id))+'">'+E(L(x.name))+' <span aria-hidden="true">↗</span></a></h3>'+
    '<p>'+E(L(x.blurb))+'</p><div class="artist-credit">'+(x.img?.remoteOnly?link(x.img.file,x.img.author):x.portraitPage?link(x.portraitPage,L({ka:'ფოტოები',en:'Photos',it:'Foto'})):link((x.img||{}).file,(x.img||{}).author||T(14)))+' '+link((x.img||{}).lic_u,(x.img||{}).lic||'')+'</div></div></article>';
}
function artistNav(x){
  const fields={};
  for(const [key,value] of savedFilters.get('singers')||[])fields[key]=value;
  let list=artistList(fields);
  if(!list.includes(x))list=s.singers;
  const i=list.indexOf(x);
  const back='<a href="singers.html">← '+E(T(4))+'</a>';
  if(list.length<2)return back;
  const adjacent=step=>{
    const artist=list[(i+step+list.length)%list.length];
    const label=step<0?L({ka:'წინა',en:'Previous',it:'Precedente'}):L({ka:'შემდეგი',en:'Next',it:'Successivo'});
    return '<a href="'+pathFor('singer/'+E(artist.id))+'" aria-label="'+label+' · '+E(L(artist.name))+'">'+(step<0?'‹ ':'')+label+(step>0?' ›':'')+'</a>';
  };
  return '<div class="artist-nav">'+back+'<div>'+adjacent(-1)+'<span>'+(i+1)+' / '+list.length+'</span>'+adjacent(1)+'</div></div>';
}
function catalog(route){let options=route==='singers'?artistFilters():route==='events'?'<select id="venue" aria-label="'+T(13)+'"><option value="">'+E(T(13))+'</option>'+Object.entries(d.houses).map(([k,v])=>'<option value="'+E(k)+'">'+E(house(k))+'</option>').join('')+'</select><select id="composer" aria-label="'+programText()[2]+'"><option value="">'+programText()[2]+'</option>'+[...new Set(d.events.map(x=>x.c).filter(Boolean))].sort().map(c=>'<option value="'+E(c)+'">'+E(workLabel(c))+'</option>').join('')+'</select><select id="period" aria-label="'+programText()[7]+'"><option value="all">'+({ka:'ყველა თარიღი',en:'All dates',it:'Tutte le date'}[lang])+'</option><option value="future">'+({ka:'მიმდინარე და მომავალი',en:'Current and upcoming',it:'In corso e futuri'}[lang])+'</option><option value="past">'+({ka:'არქივი',en:'Past events',it:'Archivio'}[lang])+'</option></select><button id="clear-program">'+programText()[1]+'</button>':'';return section(T(routes.indexOf(route)),(route==='houses'?houseTabs():'')+'<div class="filters"><input id="query" type="search" placeholder="'+E(T(12))+'" aria-label="'+E(T(12))+'">'+options+'</div>'+(route==='events'?'<div class="saved-bar"><button id="saved-filter" type="button"></button><span id="saved-note" role="status"></span></div>':'')+'<div id="results"></div>')}
const venueTitles={met:'Metropolitan_Opera_House_(Lincoln_Center)',eno:'London_Coliseum',oa:'Sydney_Opera_House'};
// Filenames from the venue pages. Use direct images even when the summary API is unavailable.
const venues={
  met:['e/ef/MET_Opera_%2848047450723%29.jpg','მეტროპოლიტენ ოპერა მეტროპოლიტენის ოპერის თეატრი მეტროპოლიტანი'],
  car:['2/26/Carnegie_Hall_-_Full_%2848155558466%29.jpg','კარნეგი ჰოლი',true],
  roh:['b/bb/Royal_Opera_House_and_ballerina.jpg','სამეფო ოპერა სამეფო ოპერის თეატრი კოვენტ გარდენი covent garden'],
  eno:['0/02/London_Coliseum.jpg','ინგლისის ეროვნული ოპერა ლონდონის კოლიზეუმი'],
  wso:['9/94/Wiener_Staatsoper_Front.jpg','ვენის სახელმწიფო ოპერა ვენის ოპერის თეატრი'],
  sca:['7/71/Exterior_Teatro_Alla_Scala_high_quality_01.jpg','ლა სკალა ლა სკალას თეატრი მილანის ოპერა'],
  reg:['6/6c/IB_teatro_regio.jpg','ტურინის სამეფო თეატრი ტურინის ოპერა'],
  tbs:['1/1f/National_Opera_House._Tbilisi%2C_Georgia.jpg','თბილისის ოპერა ზაქარია ფალიაშვილის სახელობის თბილისის ოპერისა და ბალეტის სახელმწიფო თეატრი',true],
  rgb:['6/60/Regensburg_Stadttheater_Zuschauerraum_2004.jpg','რეგენსბურგის თეატრი'],
  onp:['d/dc/Paris_Opera_full_frontal_architecture%2C_May_2009.jpg','პარიზის ეროვნული ოპერა გარნიეს სასახლე ოპერა გარნიე'],
  tre:['9/90/Teatro_Real_de_Madrid_2025.jpg','მადრიდის სამეფო თეატრი მადრიდის ოპერა',true],
  orw:['3/3a/Th%C3%A9atre_royal%2C_Place_de_l%27Op%C3%A9ra%2C_Li%C3%A8ge%2C_2026.jpg','ლიეჟის სამეფო თეატრი ვალონიის სამეფო ოპერა',true],
  oa:['3/38/Sydney_opera_house_side_view.jpg','სიდნეის ოპერის სახლი სიდნეის ოპერა ავსტრალია'],
  oam:['5/57/Arts_Centre_Spire_Pano%2C_Melbourne%2C_jjron%2C_29.09.2010.jpg','მელბურნის ხელოვნების ცენტრი მელბურნის ოპერა ავსტრალია']
};

function venueImages(k){
  const [file,,scaled]=venues[k];
  const thumb=size=>'https://thumb.wikimedia.org/wikipedia/commons/thumb/'+file+'/'+size+'px-'+file.split('/').pop()+'?utm_source=en.wikipedia.org&utm_campaign=api&utm_content=thumbnail';
  const full=scaled?thumb(3840):'https://upload.wikimedia.org/wikipedia/commons/'+file+'?utm_source=en.wikipedia.org&utm_campaign=api&utm_content=thumbnail_unscaled';
  return {full,small:thumb(330)};
}
function matchesTerms(query,values){
  const text=normalizeSearch(values.join(' ').replace(/_/g,' '));
  return normalizeSearch(query).split(/\s+/).every(word=>text.includes(word));
}
function venueTerms(k){
  const h=d.houses[k];
  return [h.n,h.w,venueTitles[k],(venues[k]||[])[1],...Object.values(d.cities[h.c]||{})];
}
const venueCache=new Map();
function venuePhoto(k){return '<div class="venue-photo" data-venue-photo="'+E(k)+'"><span aria-hidden="true">♪</span></div>'}
function venueSummary(title){
  if(!venueCache.has(title)){
    const request=fetch('https://en.wikipedia.org/api/rest_v1/page/summary/'+encodeURIComponent(title))
      .then(r=>{if(!r.ok)throw Error(r.status);return r.json()})
      .catch(()=>{venueCache.delete(title);return null});
    venueCache.set(title,request);
  }
  return venueCache.get(title);
}
function bindCover(){
  const cover=document.querySelector('.atlas-cover'),stage=cover.querySelector('.venue-photo');
  const names={onp:'Palais Garnier',tbs:L({ka:'თბილისის ოპერა',en:'Tbilisi Opera',it:'Opera di Tbilisi'}),sca:'Teatro alla Scala',oa:'Sydney Opera House'};
  const keys=Object.keys(names);
  const [prev,next]=({ka:['წინა თეატრი','შემდეგი თეატრი'],en:['Previous theatre','Next theatre'],it:['Teatro precedente','Teatro successivo']})[lang];
  const bar=document.createElement('div');
  bar.className='cover-controls';
  bar.innerHTML=`<a aria-live="polite"></a><button aria-label="${prev}">←</button><button aria-label="${next}">→</button>`;
  cover.append(bar);
  const caption=bar.querySelector('a');
  let index=0;
  function change(step,attempt=1){
    if(bar.hasAttribute('aria-busy'))return;
    bar.setAttribute('aria-busy','true');
    const target=(index+step*attempt+keys.length)%keys.length;
    const skip=()=>{
      bar.removeAttribute('aria-busy');
      if(!step)change(1);
      else if(attempt<keys.length-1)change(step,attempt+1);
    };
    const key=keys[target],title=venueTitles[key]||d.houses[key].w;
    const original=venueImages(key).full;
    const im=new Image();
    im.alt=names[key];
    im.fetchPriority='high';
    im.onload=()=>{
      bar.removeAttribute('aria-busy');
      if(!cover.isConnected)return;
      if(im.naturalWidth<1400)return skip();
      const oldImage=stage.querySelector('img:last-of-type');
      stage.append(im);
      if(oldImage)setTimeout(()=>oldImage.remove(),1250);
      cover.classList.add('has-photo');
      index=target;
      caption.href=pathFor('house/'+key);
      caption.textContent=String(index+1).padStart(2,'0')+'  /  04   ·   '+names[key];
      let credit=stage.querySelector('a');
      if(!credit){
        credit=document.createElement('a');
        credit.className='photo-credit';
        credit.target='_blank';
        credit.rel='noopener noreferrer';
        credit.textContent='Wikipedia ↗';
        stage.append(credit);
      }
      credit.href='https://en.wikipedia.org/wiki/'+encodeURIComponent(title);
    };
    im.onerror=skip;
    im.src=original;
  }
  bar.querySelectorAll('button').forEach((button,i)=>button.onclick=()=>change(i?1:-1));
  let start=null;
  cover.addEventListener('touchstart',event=>{
    start=event.touches.length===1&&!event.target.closest('a,button')?event.touches[0]:null;
  },{passive:true});
  cover.addEventListener('touchend',event=>{
    if(!start)return;
    const end=event.changedTouches[0],dx=end.clientX-start.clientX,dy=end.clientY-start.clientY;
    start=null;
    if(Math.abs(dx)>Math.max(55,Math.abs(dy)*1.7))change(dx<0?1:-1);
  },{passive:true});
  cover.addEventListener('touchcancel',()=>{start=null});
  bar.addEventListener('keydown',event=>{
    if(['ArrowRight','ArrowLeft'].includes(event.key)){
      event.preventDefault();
      change(event.key==='ArrowRight'?1:-1);
    }
  });
  change(0);
}
function loadVenuePhotos(single){
  const elements=single?[single]:document.querySelectorAll('[data-venue-photo]');
  elements.forEach(async el=>{
    const k=el.dataset.venuePhoto,h=d.houses[k];
    if(!h)return;
    const title=venueTitles[k]||h.w;
    const page='https://en.wikipedia.org/wiki/'+encodeURIComponent(title);
    const direct=venues[k]&&venueImages(k);
    const backup=k==='tbs'?primary('https://upload.wikimedia.org/wikipedia/commons/'+tbilisiPhotos[0].path):((halls[k]||[])[0]||{}).file;
    const sources=direct?[direct.small,direct.full]:[];
    if(backup){
      if(!navigator.onLine)sources.length=0;
      sources.push(backup);
    }
    let fallback=false;
    const im=new Image();
    im.alt=h.n;
    im.decoding='async';
    // The image is inserted only after loading, so it must not wait for viewport intersection.
    im.loading='eager';
    const credit=document.createElement('a');
    credit.href=page;
    credit.target='_blank';
    credit.rel='noopener noreferrer';
    credit.textContent='Wikipedia ↗';
    credit.className='photo-credit';
    im.onload=()=>{
      if(!el.isConnected)return;
      if(backup&&im.getAttribute('src')===backup){
        credit.href=k==='tbs'?'https://commons.wikimedia.org/wiki/File:'+tbilisiPhotos[0].path.split('/').pop():halls[k][0].source;
        credit.textContent=interiorLabel()+' ↗';
      }
      const open=document.createElement('button');
      open.type='button';
      open.className='zoom-photo';
      open.setAttribute('aria-label',h.n);
      open.dataset.zoom=direct&&!fallback&&im.src===direct.small?direct.full:im.src;
      open.innerHTML='<span aria-hidden="true">＋</span>';
      open.prepend(im);
      replaceContent(el,open,credit);
      // Keep the preview visible while the large detail image loads.
      if(direct&&!fallback&&!el.closest('.venue-card')&&im.src===direct.small){
        const large=new Image();
        large.alt=h.n;
        large.onload=()=>{if(im.isConnected)im.replaceWith(large)};
        large.onerror=()=>{open.dataset.zoom=im.src};
        large.src=direct.full;
      }
    };
    async function trySource(){
      if(!el.isConnected)return;
      if(!sources.length&&!fallback){
        fallback=true;
        const summary=await venueSummary(title);
        if(!el.isConnected)return;
        if(summary)for(const photo of [summary.thumbnail,summary.originalimage]){
          if(photo&&url(photo.source)&&photo.source!==im.src)sources.push(photo.source);
        }
      }
      if(sources.length)im.src=sources.shift();
      else {
        const retry=document.createElement('button');
        retry.textContent=({ka:'ხელახლა ჩატვირთვა',en:'Retry photo',it:'Ricarica foto'})[lang];
        retry.onclick=()=>{venueCache.delete(title);loadVenuePhotos(el)};
        replaceContent(el,retry,credit);
      }
    }
    im.onerror=trySource;
    trySource();
  });
}
const insideView=()=>new URLSearchParams(location.search).get('view')==='interiors';
function houseTabs(){
 const labels=[L({ka:'თეატრების სია',en:'Theatre list',it:'Elenco dei teatri'}),L({ka:'ინტერიერები',en:'Interiors',it:'Interni'})];
 return '<div class="house-switch">'+labels.map((name,i)=>'<button type="button" data-inside="'+i+'" aria-pressed="'+(insideView()===Boolean(i))+'">'+E(name)+'</button>').join('')+'</div>';
}
document.addEventListener('click',event=>{
 const button=event.target.closest('button[data-inside]');
 if(!button||button.getAttribute('aria-pressed')==='true')return;
 const path=button.dataset.inside==='1'?'houses.html?view=interiors':'houses.html';
 try{history.pushState(null,'',path)}catch{location.href=path;return}
 for(const b of document.querySelectorAll('[data-inside]'))b.setAttribute('aria-pressed',b===button?'true':'false');
 filter('houses');
});
function galleryItems(query){
 const items=[];
 const sequence=['tbs',...Object.keys(d.houses).filter(k=>k!=='tbs')];
 for(const k of sequence){
  if(!matchesTerms(query,venueTerms(k)))continue;
  const pictures=k==='tbs'?tbilisiPhotos.map(p=>({
   file:'https://upload.wikimedia.org/wikipedia/commons/'+p.path,
   author:p.author,license:'CC BY-SA 4.0',terms:'https://creativecommons.org/licenses/by-sa/4.0/',
   source:'https://commons.wikimedia.org/wiki/File:'+p.path.split('/').pop(),title:L(p)
  })):(halls[k]||[]);
  pictures.forEach((p,i)=>{
   const city=L(d.cities[d.houses[k].c]);
   const caption=house(k)+' · '+city+' · '+(p.title||String(i+1));
   items.push('<figure class="inside-picture">'+zoomPic(p.file,caption,p.full||p.file)+
    '<figcaption><small>'+E(city)+' · '+(i+1)+' / '+pictures.length+'</small>'+
    '<a class="inside-name" href="'+pathFor('house/'+k)+'">'+E(house(k))+' →</a>'+
    '<div>'+link(p.source,p.author)+' · '+(p.terms?link(p.terms,p.license):E(p.license))+'</div></figcaption></figure>');
  });
 }
 return items;
}
function filter(route){let q=document.querySelector('#query').value.toLocaleLowerCase(),v=(document.querySelector('#venue')||{}).value||'',items=[];if(route==='houses'&&insideView()){
    items=galleryItems(q);
    const heading=L({ka:'თეატრების ინტერიერები',en:'Theatre interiors',it:'Interni dei teatri'});
    document.getElementById('results').innerHTML='<p role="status">'+heading+' · '+items.length+'</p>'+(items.length?'<div class="inside-grid house-hall">'+items.join('')+'</div>':E(T(23)));
    return;
  }
  if(route==='houses')items=Object.entries(d.houses).filter(([k])=>matchesTerms(q,venueTerms(k))).map(([k,x])=>'<article class="tile venue-card">'+venuePhoto(k)+'<small>'+E(L(d.cities[x.c]))+'</small><h3><a href="theatre-'+E(k)+'.html">'+E(house(k))+'</a></h3><p>'+d.events.filter(y=>y.h===k).length+' · '+E(T(11))+'</p><a class="cta" href="theatre-'+E(k)+'.html">'+E(T(3))+' →</a></article>');if(route==='events')items=eventMatches();if(route==='singers'){
    items=artistList({query:q,voice:document.getElementById('voice').value,era:document.getElementById('era').value}).map(artistCard);
  }
  const title=route==='events'?programText()[6]:route==='houses'?T(2):T(4);
  const stamp=Object.values(programme.checked).sort().pop();
  const info=route!=='events'?'':v?notice(v):stamp?'<p class="source-note">'+E(({ka:'აფიშების ბოლო განახლება',en:'Last programme update',it:'Ultimo aggiornamento'})[lang])+' · '+E(formatRun({s:stamp}))+'</p>':'';
  document.querySelector('#results').innerHTML=info+'<p role="status">'+E(title)+' · '+items.length+'</p>'+(items.length?grid(route==='events'?items.slice(0,36).map(x=>production(x)):items):route==='events'&&onlySaved&&!d.events.some(x=>savedShows.has(showKey(x)))?E(L({ka:'რჩეულებში დასამატებლად სპექტაკლის ბარათზე გულს დააჭირეთ.',en:'Tap a heart on a performance to save it here.',it:'Tocca il cuore su uno spettacolo per salvarlo qui.'})):E(T(23)));if(route==='houses')loadVenuePhotos();
  if(route==='events'&&items.length>36){
    const results=document.getElementById('results'),more=document.createElement('button');
    let shown=36;
    more.className='show-more';
    const label=()=>{more.textContent=L({ka:'მეტის ნახვა',en:'Show more',it:'Mostra altri'})+' · '+shown+' / '+items.length};
    label();
    more.onclick=()=>{
      const cards=results.querySelector('.grid');
      cards.insertAdjacentHTML('beforeend',items.slice(shown,shown+36).map(x=>production(x)).join(''));
      const next=cards.children[shown];
      shown+=36;
      if(shown>=items.length)more.remove();else label();
      next.querySelector('.save-show').focus({preventScroll:true});
    };
    results.appendChild(more);
  }
}
const artistCareer={"cecilia-bartoli":{"ka":"როსინისა და ბაროკოს მუსიკის ინტერპრეტაციები","en":"Rossini and Baroque interpretations","it":"Interpretazioni di Rossini e del Barocco","roles":"La Cenerentola · Il barbiere di Siviglia"},"maria-callas":{"ka":"ბელკანტოს აღორძინება და დრამატული ინტერპრეტაცია","en":"Bel canto revival and dramatic interpretation","it":"Riscoperta del belcanto e interpretazione drammatica","roles":"Norma · Tosca · La traviata"},"luciano-pavarotti":{"ka":"იტალიური საოპერო ტრადიცია და საერთაშორისო საკონცერტო კარიერა","en":"Italian operatic tradition and international concert career","it":"Tradizione operistica italiana e carriera concertistica internazionale","roles":"La bohème · Turandot · Rigoletto"},"nino-surguladze":{"ka":"საერთაშორისო მეცოსოპრანოს კარიერა","en":"International mezzo-soprano career","it":"Carriera internazionale di mezzosoprano","roles":"Carmen · Aida · Rigoletto"},"enrico-caruso":{"ka":"ადრეული ხმისჩანაწერების პიონერი და მეტროპოლიტენ ოპერის ვარსკვლავი","en":"Pioneer of early recordings and Metropolitan Opera star","it":"Pioniere delle incisioni sonore e star del Metropolitan","roles":"Pagliacci · La bohème"},"beniamino-gigli":{"ka":"ლირიკული ტენორის იტალიური ტრადიცია","en":"Italian lyric tenor tradition","it":"Tradizione italiana del tenore lirico","roles":"L'elisir d'amore · La bohème"},"aureliano-pertile":{"ka":"ტოსკანინის ეპოქის გამორჩეული იტალიელი ტენორი","en":"Distinguished Italian tenor of the Toscanini era","it":"Insigne tenore italiano dell'epoca di Toscanini","roles":"Aida · Il trovatore"},"joan-sutherland":{"ka":"კოლორატურული ვირტუოზობა და ბელკანტო","en":"Coloratura virtuosity and bel canto","it":"Virtuosismo di coloratura e belcanto","roles":"Lucia di Lammermoor · Norma"},"franco-corelli":{"ka":"დრამატული ტენორის ძლიერი ვოკალური სტილი","en":"Powerful dramatic tenor style","it":"Potente stile di tenore drammatico","roles":"Turandot · Tosca"},"renata-scotto":{"ka":"იტალიური ოპერის ვოკალური და თეატრალური ინტერპრეტაცია","en":"Vocal and theatrical interpretation of Italian opera","it":"Interpretazione vocale e teatrale dell'opera italiana","roles":"Madama Butterfly · La traviata"},"nicolai-ghiaurov":{"ka":"ბასის იტალიური და რუსული რეპერტუარი","en":"Italian and Russian bass repertoire","it":"Repertorio italiano e russo per basso","roles":"Boris Godunov · Don Carlo"},"dmitri-hvorostovsky":{"ka":"ვერდის ბარიტონული პარტიები და რუსული კამერული მუსიკა","en":"Verdi baritone roles and Russian chamber music","it":"Ruoli verdiani per baritono e musica da camera russa","roles":"Eugene Onegin · Il trovatore"},"tito-gobbi":{"ka":"ბარიტონის დრამატული და სამსახიობო ოსტატობა","en":"Dramatic and theatrical mastery of baritone roles","it":"Maestria drammatica e teatrale nei ruoli baritonali","roles":"Tosca · Rigoletto"},"montserrat-caballe":{"ka":"ბელკანტო და დახვეწილი პიანისიმო","en":"Bel canto and refined pianissimo","it":"Belcanto e raffinato pianissimo","roles":"Norma · Lucrezia Borgia"},"tsisana-tatishvili":{"ka":"ქართული დრამატული სოპრანოს ტრადიცია","en":"Georgian dramatic soprano tradition","it":"Tradizione georgiana del soprano drammatico","roles":"Aida · Tosca"},"david-gamrekeli":{"ka":"ქართული ბარიტონული სკოლის წარმომადგენელი","en":"Representative of the Georgian baritone school","it":"Esponente della scuola baritonale georgiana","roles":""},"vano-sarajishvili":{"ka":"ქართული პროფესიული ვოკალური ხელოვნების ერთ-ერთი ფუძემდებელი","en":"One of the founders of Georgian professional vocal art","it":"Uno dei fondatori dell'arte vocale professionale georgiana","roles":""},"lado-ataneli":{"ka":"ვერდის ბარიტონული რეპერტუარი და საერთაშორისო კარიერა","en":"Verdi baritone repertoire and international career","it":"Repertorio verdiano per baritono e carriera internazionale","roles":"Rigoletto · Macbeth"},"paata-burchuladze":{"ka":"საერთაშორისო საოპერო ბასის კარიერა","en":"International operatic bass career","it":"Carriera internazionale di basso operistico","roles":"Boris Godunov · Don Carlo"},"george-gagnidze":{"ka":"დრამატული ბარიტონის საერთაშორისო კარიერა","en":"International dramatic baritone career","it":"Carriera internazionale di baritono drammatico","roles":"Rigoletto · Tosca"}};
function listeningGuide(x){
  const g=x.guide;if(!g)return '';
  const [title,role,aria,source,listen]={ka:['მოსასმენი გზამკვლევი','პარტია','არია ან სცენა','წყარო','მოძებნეთ შესრულება YouTube-ზე'],en:['Listening guide','Role','Aria or scene','Source','Find performance on YouTube'],it:['Guida all’ascolto','Ruolo','Aria o scena','Fonte','Cerca l’esecuzione su YouTube']}[lang];
  return '<h3>'+E(title)+'</h3><p><strong>'+E(L(g.composer)+' · '+g.opera)+'</strong><br>'+E(role+': '+L(g.role))+'<br>'+E(aria+': '+L(g.aria))+'</p><p>'+link(g.source,source)+' · '+link('https://www.youtube.com/results?search_query='+encodeURIComponent(g.search),listen)+'</p>';
}
function artistExtra(x){const a=artistCareer[x.id];if(!a)return '';return '<h3>'+E(T(17))+'</h3><p>'+E(L(a))+'</p>'+(a.roles?'<h3>'+E(T(21))+'</h3><p>'+a.roles.split(' · ').map(role=>link('https://www.youtube.com/results?search_query='+encodeURIComponent(x.name.en+' '+role),role+' ▷')).join(' · ')+'</p>':'')+'<p>'+link('https://en.wikipedia.org/wiki/Special:Search?search='+encodeURIComponent(x.name.en),T(14))+'</p>'}
function exploreVoice(x){
  const peers=s.singers.filter(a=>a.id!==x.id&&a.voice===x.voice);
  if(!peers.length)return '';
  return '<h2>'+E(L({ka:'სხვა მომღერლები',en:'More singers',it:'Altri cantanti'}))+' · '+E(voiceName(x.voice))+'</h2>'+grid(peers.map(artistCard));
}
function singerPage(x){return section(L(x.name),artistNav(x)+'<div class="artist-detail">'+zoomPic((x.img||{}).src,L(x.name))+'<div><p class="eyebrow">'+E([L(x.country),x.guide?L(x.guide.voice):voiceName(x.voice)].filter(Boolean).join(' · '))+'</p><h2>'+E(L(x.name))+'</h2><p>'+E([x.born,x.died].filter(Boolean).join(' – '))+'</p><p class="bio">'+E(L(x.blurb))+'</p>'+artistExtra(x)+listeningGuide(x)+(x.img?.remoteOnly?link(x.img.file,x.img.author):x.portraitPage?link(x.portraitPage,L({ka:'ფოტოები',en:'Photos',it:'Foto'})):link((x.img||{}).file,(x.img||{}).author||T(14)))+' '+link((x.img||{}).lic_u,(x.img||{}).lic||'')+'<p>'+link('https://www.youtube.com/results?search_query='+encodeURIComponent(L(x.name)+' opera'),T(18))+'</p>'+(x.id==='nino-surguladze'?'<a class="cta" href="nino-surguladze.html">'+E(T(15))+'</a>':'')+'</div></div>'+exploreVoice(x))}

const interiorLabel=()=>({ka:'თეატრის ინტერიერი',en:'Theatre interiors',it:'Interni del teatro'}[lang]);
const tbilisiPhotos=[
  {path:'a/a7/Tbilisi_Opera_House_-_Main_Hall_from_Stage.jpg',author:'Hundnase',ka:'მთავარი დარბაზი სცენიდან',en:'Main auditorium from the stage',it:'La sala principale vista dal palcoscenico'},
  {path:'4/41/Tbilisi_Opera_House_-_Main_Hall_-_SideView.jpg',author:'Hundnase',ka:'მთავარი დარბაზის გვერდითი ხედი',en:'Side view of the auditorium',it:'Vista laterale della sala'},
  {path:'8/89/Inside_TBilisi_Opera_house._Chandelier.jpg',author:'Eka Samkharadze',ka:'თბილისის ოპერის ჭაღი',en:'Tbilisi Opera chandelier',it:'Il lampadario dell’Opera di Tbilisi'}
];
function tbilisiInteriors(){
  return '<h2>'+E(interiorLabel())+'</h2><div class="interior-grid tbilisi-hall">'+tbilisiPhotos.map(photo=>{
    const src='https://upload.wikimedia.org/wikipedia/commons/'+photo.path;
    const source='https://commons.wikimedia.org/wiki/File:'+photo.path.split('/').pop();
    return '<figure class="interior-card">'+zoomPic(src,L(photo))+
      '<figcaption><strong>'+E(L(photo))+'</strong><br>'+link(source,photo.author)+' · '+
      link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')+'</figcaption></figure>';
  }).join('')+'</div>';
}
let halls={};
function interiorPanel(k){
  if(k==='tbs')return tbilisiInteriors();
  const photos=halls[k]||[];
  if(!photos.length)return '<p><a href="theatre-'+E(k)+'.html?lite=1">'+E(interiorLabel())+'</a>'+'</p>';
  const captions=({ka:['მთავარი დარბაზი','დარბაზის სხვა ხედი','ფოიე'],en:['Auditorium','Another view of the auditorium','Foyer'],it:['Sala principale','Un’altra vista della sala','Foyer']})[lang];
  return '<h2>'+E(interiorLabel())+'</h2><div class="interior-grid house-hall">'+photos.map((p,i)=>{
    const title=captions[k==='tre'&&i===1?2:i];
    const label=d.houses[k].n+' · '+title;
    return '<figure class="interior-card">'+zoomPic(p.file,label,p.full)+
      '<figcaption><strong>'+E(title)+'</strong><br>'+link(p.source,p.author)+' · '+
      (p.terms?link(p.terms,p.license):E(p.license))+'</figcaption></figure>';
  }).join('')+'</div>';
}
let programme={checked:{},links:{}};
function notice(k){
  const [name,stamp,note]={
    ka:['ოფიციალური აფიშა','აფიშა შემოწმდა','თარიღები გადაამოწმე თეატრის ოფიციალურ გვერდზე.'],
    en:['Official programme','Programme checked','Confirm dates on the theatre website.'],
    it:['Programma ufficiale','Programma verificato','Conferma le date sul sito del teatro.']
  }[lang];
  const day=programme.checked[k];
  return '<p class="source-note">'+(day?stamp+' · '+E(formatRun({s:day})):note)+' '+link(programme.links[k],k==='met'?'OperaWire':name)+'</p>';
}
function mergeProgramme(feed){
  if(!feed||!feed.checked||!feed.links||!Array.isArray(feed.events))return;
  programme=feed;
  const norm=v=>normalizeSearch(v).replace(/[^a-z0-9ა-ჰ]/g,'').replace('katia','kata');
  const manual=d.events.slice();
  for(const x of feed.events){
    if(!d.houses[x.h]||!x.t||!url(x.u)||!/^20\d\d-\d\d-\d\d$/.test(x.s)||!x.e||x.e<x.s)continue;
    const match=manual.find(a=>a.h===x.h&&a.s<=x.e&&(a.e||a.s)>=x.s&&
      (norm(a.t)===norm(x.t)||(a.s===x.s&&a.e===x.e&&a.u===x.u)||(x.h==='car'&&a.s===x.s&&x.t.includes('Surguladze')&&a.t.includes('Surguladze'))));
    if(match){
      match.seen=x.seen;match.time=x.time;
      match.s=x.s;match.e=x.e;
      match.u=x.u;match.ticket=x.ticket;
      continue;
    }
    d.events.push({...x,id:'live-'+d.events.length,n:''});
  }
}
function orderProgramme(a,b){
  const today=localDay(),group=x=>x.s>=today?0:(x.e||x.s)>=today?1:2;
  return group(a)-group(b)||(group(a)===2?b.s.localeCompare(a.s):a.s.localeCompare(b.s));
}
const venueHistory={"met":{"ka":"მეტროპოლიტენ ოპერა 1883 წელს დაარსდა. ლინკოლნ-ცენტრის ამჟამინდელი თეატრი 1966 წელს გაიხსნა.","en":"The Metropolitan Opera was founded in 1883. Its present Lincoln Center theatre opened in 1966.","it":"Il Metropolitan Opera fu fondato nel 1883. L'attuale teatro del Lincoln Center aprì nel 1966."},"car":{"ka":"კარნეგი ჰოლი 1891 წელს გაიხსნა და ნიუ-იორკის ისტორიული საკონცერტო დარბაზია.","en":"Carnegie Hall opened in 1891 and is a historic New York concert venue.","it":"Carnegie Hall, inaugurata nel 1891, è una storica sala da concerto di New York."},"roh":{"ka":"კოვენტ-გარდენის ამჟამინდელი თეატრი 1858 წელს გაიხსნა. იგი სამეფო ოპერისა და სამეფო ბალეტის სახლია.","en":"The present Covent Garden theatre opened in 1858 and is home to the Royal Opera and Royal Ballet.","it":"L'attuale teatro di Covent Garden aprì nel 1858 ed è sede della Royal Opera e del Royal Ballet."},"eno":{"ka":"ლონდონის კოლიზეუმი 1904 წელს გაიხსნა და ინგლისის ეროვნული ოპერის მთავარი სცენაა.","en":"The London Coliseum opened in 1904 and is the principal home of English National Opera.","it":"Il London Coliseum aprì nel 1904 ed è la sede principale dell'English National Opera."},"wso":{"ka":"ვენის სახელმწიფო ოპერა 1869 წელს მოცარტის „დონ ჯოვანის“ წარმოდგენით გაიხსნა. ომის შემდეგ აღდგენილი თეატრი 1955 წელს გაიხსნა.","en":"Vienna State Opera opened in 1869 with Mozart's Don Giovanni and reopened after wartime reconstruction in 1955.","it":"L'Opera di Stato di Vienna aprì nel 1869 con il Don Giovanni di Mozart e riaprì nel 1955 dopo la ricostruzione postbellica."},"sca":{"ka":"ლა სკალა 1778 წელს გაიხსნა. მისი ისტორია მჭიდროდ უკავშირდება იტალიურ ოპერასა და ჯუზეპე ვერდის შემოქმედებას.","en":"La Scala opened in 1778. Its history is closely associated with Italian opera and Giuseppe Verdi.","it":"La Scala fu inaugurata nel 1778. La sua storia è strettamente legata all'opera italiana e a Giuseppe Verdi."},"reg":{"ka":"ტურინის ისტორიული სამეფო თეატრი 1740 წელს გაიხსნა. ხანძრის შემდეგ ახალი შენობა 1973 წელს ამოქმედდა.","en":"Turin's historic royal theatre opened in 1740. Following a fire, the new building opened in 1973.","it":"Lo storico Teatro Regio di Torino aprì nel 1740. Dopo un incendio, il nuovo edificio fu inaugurato nel 1973."},"tbs":{"ka":"თბილისის საოპერო თეატრის ისტორია 1851 წლიდან იწყება. დღევანდელი შენობა 1896 წელს გაიხსნა და ქართული საოპერო კულტურის ცენტრია.","en":"Tbilisi's opera history dates to 1851. The present building opened in 1896 and is a centre of Georgian operatic culture.","it":"La storia dell'opera di Tbilisi risale al 1851. L'edificio attuale aprì nel 1896 ed è un centro della cultura operistica georgiana."},"rgb":{"ka":"რეგენსბურგის თეატრი მრავალჟანრული დაწესებულებაა, რომლის პროგრამაში ოპერა, დრამა და ცეკვაა წარმოდგენილი.","en":"Theater Regensburg is a multidisciplinary institution presenting opera, drama and dance.","it":"Il Theater Regensburg è un'istituzione multidisciplinare che presenta opera, prosa e danza."},"onp":{"ka":"შარლ გარნიეს პროექტით აგებული პარიზის საოპერო სასახლე 1875 წელს გაიხსნა. იგი პარიზის ეროვნული ოპერის ერთ-ერთი სცენაა.","en":"Designed by Charles Garnier, the Palais Garnier opened in 1875 and is one of the venues of the Paris National Opera.","it":"Progettato da Charles Garnier, il Palais Garnier fu inaugurato nel 1875 ed è una delle sedi dell'Opéra national de Paris."},"tre":{"ka":"მადრიდის სამეფო თეატრი 1850 წელს გაიხსნა და 1997 წელს კვლავ საოპერო თეატრად ამოქმედდა.","en":"Madrid's Teatro Real opened in 1850 and reopened as an opera house in 1997.","it":"Il Teatro Real di Madrid aprì nel 1850 e riaprì come teatro d'opera nel 1997."},"orw":{"ka":"ლიეჟის სამეფო თეატრი 1820 წელს გაიხსნა და ვალონიის სამეფო ოპერის სახლია.","en":"The royal theatre in Liège opened in 1820 and is home to the Opéra Royal de Wallonie.","it":"Il teatro reale di Liegi aprì nel 1820 ed è sede dell'Opéra Royal de Wallonie."},"oa":{"ka":"სიდნეის ოპერის სახლი 1973 წელს გაიხსნა. იორნ უტზონის პროექტით შექმნილი შენობა ავსტრალიის არქიტექტურული სიმბოლოა.","en":"Sydney Opera House opened in 1973. Designed by Jørn Utzon, it is an Australian architectural landmark.","it":"La Sydney Opera House aprì nel 1973. Progettata da Jørn Utzon, è un simbolo architettonico australiano."},"oam":{"ka":"მელბურნის Arts Centre-ის თეატრების შენობა 1984 წელს გაიხსნა. State Theatre საოპერო და საბალეტო წარმოდგენებს მასპინძლობს.","en":"The Arts Centre Melbourne theatres building opened in 1984. Its State Theatre hosts opera and ballet.","it":"L'edificio dei teatri dell'Arts Centre Melbourne aprì nel 1984. Lo State Theatre ospita opera e balletto."}};
function venuePage(k){const h=d.houses[k];return section(house(k),venuePhoto(k)+'<p class="lead">'+E(L(venueHistory[k]))+'</p><p class="eyebrow">'+E(L(d.cities[h.c]))+'</p><a class="cta" href="houses.html">← '+E(T(2))+'</a> '+link('https://en.wikipedia.org/wiki/'+encodeURIComponent(h.w))+virtualTour(k)+interiorPanel(k)+'<h2>'+E(T(3))+'</h2>'+notice(k)+grid(d.events.filter(x=>x.h===k).sort(orderProgramme).map(x=>production(x))))}
function liveNews(){return '<div id="live-news" aria-live="polite"><p>'+E({ka:'სიახლეები იტვირთება…',en:'Loading latest news…',it:'Caricamento delle notizie…'}[lang])+'</p></div>'}
function loadNews(){const el=document.querySelector('#live-news');if(!el)return;fetch('live-news.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(a=>{if(!el.isConnected)return;if(!Array.isArray(a)||!a.length){el.textContent={ka:'ახალი ამბები ჯერ არ არის.',en:'No recent headlines yet.',it:'Nessuna notizia recente.'}[lang];return;}el.innerHTML=section({ka:'უახლესი ამბები (ინგლისურად)',en:'Latest news',it:'Ultime notizie (in inglese)'}[lang],grid(a.map(x=>tile(x.title,'',x.date.slice(0,10)+' · '+x.source,x.url))))}).catch(()=>{if(el.isConnected)el.textContent={ka:'უახლესი ამბები დროებით მიუწვდომელია.',en:'Latest headlines temporarily unavailable.',it:'Ultime notizie temporaneamente non disponibili.'}[lang]})}
document.addEventListener('error',e=>{const im=e.target;if(im.tagName!=='IMG'||im.closest('.photo-dialog, #opera-map'))return;
 if(im.dataset.origin){
  const src=im.dataset.origin;
  delete im.dataset.origin;
  const button=im.closest('[data-zoom]');
  if(button)button.dataset.zoom=src;
  im.src=src;
  return;
 }
 const p=document.createElement('div');p.className='portrait-placeholder';p.textContent=im.alt||'Opera Atlas';(im.closest('.zoom-photo')||im).replaceWith(p)},true);
// Preserve the previous search when returning from a profile or the calendar.
const catalogues={houses:['query'],singers:['query','voice','era'],events:['query','venue','period','composer'],videos:['video-query','video-category']};
let currentRoute='';
const savedFilters=new Map();
function rememberFilters(){
  const fields=catalogues[currentRoute];
  if(!Array.isArray(fields))return;
  const values=[];
  for(const id of fields){
    const input=document.getElementById(id);
    if(input)values.push([id,input.value]);
  }
  savedFilters.set(currentRoute,values);
}
function restoreFilters(route){
  for(const [id,value] of savedFilters.get(route)||[]){
    const input=document.getElementById(id);
    if(input)input.value=value;
  }
}
// Match the static entry pages produced by scripts/build_search.py.
function pathFor(route){
  if(route==='home')return './';
  if(route==='nino'||route==='singer/nino-surguladze')return 'nino-surguladze.html';
  if(route.startsWith('singer/'))return route.slice(7)+'.html';
  if(route.startsWith('house/'))return 'theatre-'+route.slice(6)+'.html';
  return route+'.html';
}
function routeFor(path){
  const slug=path.split('/').pop().replace(/\.html$/,'');
  if(slug==='nino-surguladze')return 'nino';
  if(routes.includes(slug))return slug;
  if(slug.startsWith('theatre-')&&d.houses[slug.slice(8)])return 'house/'+slug.slice(8);
  if(s.singers.some(x=>x.id===slug))return 'singer/'+slug;
  return 'home';
}
function routeNow(){
  const legacy=location.hash.slice(1);
  if(legacy&&(routes.includes(legacy)||/^house\/[a-z]+$/.test(legacy)&&d.houses[legacy.slice(6)]||
     s.singers.some(x=>legacy==='singer/'+x.id))){
    try{history.replaceState(null,'',pathFor(legacy))}catch(error){return legacy}
  }
  return routeFor(location.pathname);
}
const originalPath=new URL(document.querySelector('link[rel=canonical]').href).pathname;
const originalTitle=document.title;
const originalDescription=document.querySelector('meta[name="description"]').content;
const schemaNode=document.querySelector('script[type="application/ld+json"]');
const originalSchema=schemaNode.textContent;
function syncPage(){
  const address=new URL(pathFor(currentRoute),location.href).href;
  const isEntry=location.pathname===originalPath;
  if(isEntry&&lang==='ka')document.title=originalTitle;
  else if(currentRoute==='home')document.title=T(7)+' | Opera Atlas';
  const text=document.querySelector('#main .bio, #main .lead, #main .atlas-cover-copy p, #main article p');
  const description=isEntry&&lang==='ka'?originalDescription:document.title+' — '+(text?text.textContent.slice(0,150):T(7));
  document.querySelector('meta[name="description"]').content=description;
  document.querySelector('meta[property="og:description"]').content=description;
  schemaNode.textContent=isEntry&&lang==='ka'?originalSchema:JSON.stringify({'@context':'https://schema.org','@type':'WebPage',url:address,name:document.title,inLanguage:lang});
  document.querySelector('link[rel="canonical"]').href=address;
  document.querySelector('meta[property="og:url"]').content=address;
  document.querySelector('meta[property="og:title"]').content=document.title;
}
document.addEventListener('click',event=>{
  if(!document.documentElement.classList.contains('atlas-ready')||!d||!s||event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  const anchor=event.target.closest('a[href]');
  if(!anchor||anchor.target||anchor.hasAttribute('download'))return;
  const href=anchor.getAttribute('href');
  if(!/^(?:\.\/|[a-z0-9-]+\.html)$/.test(href))return;
  try{history.pushState(null,'',href)}catch(error){return}
  event.preventDefault();
  render();
  window.scrollTo(0,0);
});
window.addEventListener('popstate',()=>{if(d&&s&&!location.hash){render();window.scrollTo(0,0)}});

function render(){
  rememberFilters();
  currentRoute=routeNow();
if(document.querySelector("dialog.photo-dialog[open]"))document.querySelector("dialog.photo-dialog[open]").close();setMenu(false);const root=document.querySelector('#main');if(root){root.style.animation='none';void root.offsetWidth;root.style.animation=''}if(activeMap){activeMap.remove();activeMap=null}document.documentElement.lang=lang;document.querySelectorAll('[data-lang]').forEach(b=>b.setAttribute('aria-label',({ka:'ქართული',en:'English',it:'Italiano'})[b.dataset.lang]));let route=currentRoute;const venueKey=route.startsWith('house/')?route.slice(6):'',artist=route.startsWith('singer/')?s.singers.find(x=>x.id===route.slice(7)):null;if(!routes.includes(route))route=artist?'singers':d.houses[venueKey]?'houses':'home';syncProfileGlobeReturn(route);document.querySelector('#nav').innerHTML=routes.map((r,i)=>'<a class="'+(r===route?'active':'')+'" href="'+pathFor(r)+'">'+E(r==='map'?mapLabel():r==='calendar'?calendarLabel():r==='videos'?videoLabel():T(i))+'</a>').join('')+creativeLink('conductors')+creativeLink('directors')+creativeLink('productions')+creativeLink('partners');if(nav.querySelector('.active'))nav.querySelector('.active').setAttribute('aria-current','page');document.querySelectorAll('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.lang===lang));let main=document.querySelector('#main');if(artist)main.innerHTML=singerPage(artist);else if(venueKey&&d.houses[venueKey])main.innerHTML=venuePage(venueKey);else if(route==='home')main.innerHTML=home();else if(route==='nino'){main.innerHTML=nino()}else if(route==='map'){main.innerHTML=worldMap();requestMap()}else if(route==='calendar'){main.innerHTML=calendarPage();bindCalendar()}else if(route==='videos'){main.innerHTML=videoPage();restoreFilters(route);bindVideos()}else if(['houses','events','singers'].includes(route)){main.innerHTML=catalog(route);restoreFilters(route);if(route==='events')bindProgram();
else{
  const clear=document.createElement('button');
  clear.textContent=programText()[1];
  clear.onclick=()=>{
    document.getElementById('query').value='';
    if(route==='singers')for(const id of ['voice','era'])document.getElementById(id).value='';
    filter(route);
    document.getElementById('query').focus();
  };
  main.querySelector('.filters').appendChild(clear);
}
document.querySelector('#query').addEventListener('input',()=>filter(route));['venue','voice','era','period'].forEach(id=>{
  const field=document.getElementById(id);
  if(field)field.addEventListener('change',()=>filter(route));
});filter(route)}else main.innerHTML=(route==='news'?liveNews():'')+section(T(routes.indexOf(route)),grid(d[route].map(x=>tile(x.w||house(x.h),L(x.t),[x.d,x.src].filter(Boolean).join(' · '),x.u))))+(route==='reviews'?ninoPress():'');document.title=(artist?L(artist.name):venueKey&&d.houses[venueKey]?house(venueKey):route==='home'?'Opera Atlas':route==='map'?mapLabel():route==='calendar'?calendarLabel():route==='videos'?videoLabel():T(routes.indexOf(route)))+' | Opera Atlas 2.0';document.querySelector('footer a').textContent=L({ka:'გამარტივებული ვერსია',en:'Lite version',it:'Versione leggera'});document.querySelector('#updated').textContent=d.updated?L({ka:'არქივი',en:'Archive',it:'Archivio'})+' · '+formatRun({s:d.updated}):'';if(route==='home')bindCover();if(venueKey||route==='home')loadVenuePhotos();if(route==='news')loadNews();syncPage();appTools()}
document.querySelectorAll('[data-lang]').forEach(b=>b.addEventListener('click',()=>{
  lang=b.dataset.lang;
  try{window.localStorage.setItem('opera-language',lang)}catch(error){ /* Keep the in-memory selection. */ }
  if(d&&s)render();
}));
window.addEventListener('hashchange',()=>{if(d&&s){render();window.scrollTo(0,0)}});
// Keep the HTML catalogue usable when a request stalls or fails.
async function requestArchiveFile(path){
  for(let attempt=0;attempt<2;attempt++){
    const controller=typeof AbortController==='function'?new AbortController():null;
    let timer;
    try{
      const options={cache:attempt?'reload':'no-cache'};
      if(controller)options.signal=controller.signal;
      const timeout=new Promise((_,reject)=>{
        timer=setTimeout(()=>{
          if(controller)controller.abort();
          reject(Error('Timeout: '+path));
        },attempt?15000:9000);
      });
      const request=fetch(path,options).then(response=>{
        if(!response.ok)throw Error(response.status);
        return response.json();
      });
      return await Promise.race([request,timeout]);
    }catch(error){
      if(attempt)throw error;
    }finally{clearTimeout(timer)}
  }
}
async function loadArchive(){
  const main=document.querySelector('#main');
  main.setAttribute('aria-busy','true');
  main.textContent='';
  try{
    const optional=path=>fetch(path,{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null);
    const timed=path=>Promise.race([optional(path),new Promise(ok=>setTimeout(()=>ok(null),3500))]);
    const schedule=timed('programme.json');
    const fresh=optional('https://raw.githubusercontent.com/nino-opera/opera-atlas-v2/main/programme.json');
    // Keep a local copy when GitHub's raw content service is slow.
    const remote=Promise.race([fresh,schedule.then(local=>local&&local.events?
      new Promise(ok=>setTimeout(()=>ok(null),650)):fresh),new Promise(ok=>setTimeout(()=>ok(null),2200))]);
    const files=await Promise.all([requestArchiveFile('data.json'),requestArchiveFile('singers.json'),
      remote,schedule,timed('halls/credits.json'),timed('archive/sources.json')]);
    d=files[0];
    s=files[1];
    halls=files[4]||{};mirrors=files[5]||{};
    const feed=files.slice(2,4).filter(f=>f&&f.checked&&f.links&&Array.isArray(f.events))
      .sort((a,b)=>(b.updatedAt||0)-(a.updatedAt||0))[0];
    mergeProgramme(feed);
    render();
    document.documentElement.classList.add('atlas-ready');
  }catch(error){
    d=s=null;
    console.error(error);
    main.innerHTML='<section class="section"><p>'+E(T(22))+'</p><button id="retry-archive">'+
      ({ka:'ხელახლა ჩატვირთვა',en:'Try again',it:'Riprova'})[lang]+'</button></section>';
    document.getElementById('retry-archive').onclick=loadArchive;
  }finally{document.documentElement.classList.remove('starting');main.removeAttribute('aria-busy')}
}
let installPrompt;
function appTools(){
 let box=document.getElementById('app-tools');
 if(!box){box=document.createElement('div');box.id='app-tools';document.querySelector('footer').appendChild(box)}
 const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
 const share=L({ka:'გაზიარება',en:'Share',it:'Condividi'});
 const install=L({ka:'მთავარ ეკრანზე დამატება',en:'Add to Home Screen',it:'Aggiungi alla schermata Home'});
 const guide=L({ka:'iPhone-ზე Safari-ში აირჩიეთ გაზიარება → მთავარ ეკრანზე დამატება. Android-ზე Chrome-ის მენიუში აირჩიეთ „აპის დაყენება“ ან „მთავარ ეკრანზე დამატება“.',en:'iPhone · Safari → Share → Add to Home Screen. Android · Chrome menu → Install app or Add to Home screen.',it:'iPhone · Safari → Condividi → Aggiungi alla schermata Home. Android · Menu di Chrome → Installa app o Aggiungi alla schermata Home.'});
 box.innerHTML='<button id="share-page">↗ '+share+'</button>'+(standalone?'':'<button id="install-app">＋ '+install+'</button>')+'<p role="status"></p>';
 const note=box.querySelector('p');
 const button=box.querySelector('#install-app');
 if(button)button.onclick=async()=>{
  if(!installPrompt){note.textContent=note.textContent===guide?'':guide;return}
  const event=installPrompt;installPrompt=null;
  try{await event.prompt()}catch{note.textContent=guide}
 };
 box.querySelector('#share-page').onclick=async()=>{
  const address=currentRoute==='houses'&&insideView()?new URL('houses.html?view=interiors',location.href).href:document.querySelector('link[rel=canonical]').href;
  if(navigator.share){
   try{await navigator.share({title:document.title,url:address});return}catch(err){if(err.name==='AbortError')return}
  }
  try{await navigator.clipboard.writeText(address);note.textContent=L({ka:'ბმული დაკოპირდა',en:'Link copied',it:'Link copiato'})}
  catch{note.textContent=address}
 };
 if(!navigator.onLine)note.textContent=L({ka:'ოფლაინ რეჟიმი · შენახული მონაცემები',en:'Offline · Saved listings',it:'Offline · Dati salvati'});
}
window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();installPrompt=event});
window.addEventListener('appinstalled',()=>{const b=document.getElementById('install-app');if(b)b.remove()});
if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').catch(()=>{}));

loadArchive();
})();
