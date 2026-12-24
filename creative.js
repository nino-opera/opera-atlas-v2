(()=>{
'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const kind=document.body.dataset.kind;
const p=new URLSearchParams(location.search);
const langs=['ka','en','it'];
let lang=langs.includes(p.get('lang'))?p.get('lang'):'ka';
if(!p.has('lang'))try{const saved=localStorage.getItem('opera-language');if(langs.includes(saved))lang=saved}catch{}
let filter=['nino','other'].includes(p.get('filter'))?p.get('filter'):'all';
const words={
 ka:{openPhoto:'ფოტოს წყაროზე ნახვა ↗',linkedPhoto:'წყაროდან ჩატვირთული',webCopy:'ვებისთვის ზომაშეცვლილი',partnerNav:'პარტნიორები',prodNav:'დადგმები',projects:'დაკავშირებული დადგმები',viewProjects:'ყველა დაკავშირებული დადგმა ↗',conductors:'დიდი დირიჟორები',directors:'დიდი რეჟისორები',conNav:'დირიჟორები',dirNav:'რეჟისორები',globe:'3D გლობუსი',nino:'ნინო სურგულაძე',back:'← Opera Atlas',introC:'მსოფლიო საოპერო დირიჟორების კატალოგი — ისტორიული ფიგურები, თანამედროვე მაესტროები და ნინო სურგულაძის დადასტურებული შემოქმედებითი პარტნიორები.',introD:'მსოფლიო საოპერო დადგმების ოსტატები — ისტორიული რეჟისორები, თანამედროვე ხედვები და ნინო სურგულაძის დადასტურებული შემოქმედებითი პარტნიორები.',profiles:'პროფილი',collabs:'ნინოსთან თანამშრომლობა',photos:'ილუსტრირებული პროფილი',all:'ყველა',ninoFilter:'ნინოსთან ნამუშევარი',other:'სხვა ოსტატები',search:'სახელი ან ქვეყანა…',country:'ყველა ქვეყანა',results:'ნაჩვენებია',empty:'შესაბამისი პროფილი ვერ მოიძებნა.',withNino:'★ ნინოსთან თანამშრომლობა',bio:'ბიოგრაფია ↗',proof:'თანამშრომლობის წყარო ↗',work:'დადასტურებული პროექტი',photo:'ილუსტრაცია დასამატებელია',sourceHead:'წყაროები და სიზუსტე',sourceText:'ვარსკვლავით აღნიშნული თანამშრომლობა დადასტურებულია ნინოს პროფესიულ ბიოგრაფიებში ან დადგმების მითითებულ წყაროებში. კონკრეტული სპექტაკლი მოცემულია მხოლოდ მაშინ, როცა წყაროში ცალსახადაა მითითებული. დანარჩენი ხელოვანები მსოფლიო ოპერის დამოუკიდებელი კატალოგის ნაწილია — მათი ნინოსთან თანამშრომლობა აქ არ იგულისხმება.',credit:'გამოსახულება',foot:'ოპერის მსოფლიო ატლასი'},
 en:{openPhoto:'View photo at source ↗',linkedPhoto:'Source-linked photo',webCopy:'Web-sized copy',partnerNav:'Stage partners',prodNav:'Productions',projects:'Linked productions',viewProjects:'All linked productions ↗',conductors:'Great conductors',directors:'Great stage directors',conNav:'Conductors',dirNav:'Stage directors',globe:'3D globe',nino:'Nino Surguladze',back:'← Opera Atlas',introC:'Discover historic and contemporary opera conductors, including Nino Surguladze’s documented artistic collaborators.',introD:'Discover the creative forces behind opera productions, including Nino Surguladze’s documented stage-director collaborators.',profiles:'profiles',collabs:'Nino collaborators',photos:'illustrated profiles',all:'All',ninoFilter:'Worked with Nino',other:'Other artists',search:'Name or country…',country:'All countries',results:'Showing',empty:'No matching profiles.',withNino:'★ Worked with Nino',bio:'Biography ↗',proof:'Collaboration source ↗',work:'Documented project',photo:'Illustration pending',sourceHead:'Sources and verification',sourceText:'A star marks a collaboration documented in Nino’s published professional biographies or cited production records. Specific productions are included only when explicitly sourced. Other artists belong to the independent world opera directory; no collaboration with Nino is implied.',credit:'Image',foot:'World Opera Atlas'},
 it:{openPhoto:'Vedi foto alla fonte ↗',linkedPhoto:'Foto dalla fonte',webCopy:'Copia per il web',partnerNav:'Partner di scena',prodNav:'Produzioni',projects:'Produzioni collegate',viewProjects:'Tutte le produzioni collegate ↗',conductors:'Grandi direttori d’orchestra',directors:'Grandi registi d’opera',conNav:'Direttori d’orchestra',dirNav:'Registi',globe:'Globo 3D',nino:'Nino Surguladze',back:'← Opera Atlas',introC:'Maestri storici e contemporanei dell’opera, inclusi i collaboratori artistici documentati di Nino Surguladze.',introD:'I protagonisti della regia lirica, storici e contemporanei, inclusi i collaboratori documentati di Nino Surguladze.',profiles:'profili',collabs:'collaboratori di Nino',photos:'profili illustrati',all:'Tutti',ninoFilter:'Con Nino',other:'Altri artisti',search:'Nome o paese…',country:'Tutti i paesi',results:'Risultati',empty:'Nessun profilo corrispondente.',withNino:'★ Ha lavorato con Nino',bio:'Biografia ↗',proof:'Fonte collaborazione ↗',work:'Progetto documentato',photo:'Illustrazione da aggiungere',sourceHead:'Fonti e verifica',sourceText:'La stella indica una collaborazione documentata nelle biografie professionali di Nino o nelle fonti delle produzioni. Gli spettacoli specifici sono inclusi solo quando esplicitamente documentati. Gli altri artisti appartengono al catalogo indipendente dell’opera mondiale; non si implica una collaborazione con Nino.',credit:'Immagine',foot:'Atlante mondiale dell’opera'}
};
const countries={IT:['იტალია','Italy','Italia'],IN:['ინდოეთი','India','India'],GB:['დიდი ბრიტანეთი','United Kingdom','Regno Unito'],CH:['შვეიცარია','Switzerland','Svizzera'],IL:['ისრაელი','Israel','Israele'],FR:['საფრანგეთი','France','Francia'],AT:['ავსტრია','Austria','Austria'],HU:['უნგრეთი','Hungary','Ungheria'],DE:['გერმანია','Germany','Germania'],US:['აშშ','USA','Stati Uniti'],GE:['საქართველო','Georgia','Georgia'],ES:['ესპანეთი','Spain','Spagna'],AR:['არგენტინა','Argentina','Argentina'],PL:['პოლონეთი','Poland','Polonia'],AU:['ავსტრალია','Australia','Australia'],SK:['სლოვაკეთი','Slovakia','Slovacchia'],RU:['რუსეთი','Russia','Russia'],CA:['კანადა','Canada','Canada'],GR:['საბერძნეთი','Greece','Grecia']};
const data=JSON.parse($('#catalogue-data').textContent);
const cards=$$('.card'), byId=new Map(data.map(x=>[x.id,x]));
const countryNames=code=>countries[code]?.[langs.indexOf(lang)]||code;
function setURL(){const url=new URL(location.href);url.searchParams.set('lang',lang);if(filter==='all')url.searchParams.delete('filter');else url.searchParams.set('filter',filter);history.replaceState(null,'',url)}
function renderLanguage(){
 const w=words[lang],i=langs.indexOf(lang);document.documentElement.lang=lang;document.title=w[kind]+' | Opera Atlas';
 $$('[data-word]').forEach(el=>{const value=w[el.dataset.word];if(value!=null)el.textContent=value});
 $$('[data-lang]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lang===lang)));
 $$('[data-page]').forEach(a=>a.href=a.dataset.page+'?lang='+lang+(a.dataset.filter?'&filter='+a.dataset.filter:'')+(a.dataset.artist?'&artist='+encodeURIComponent(a.dataset.artist):'')+(a.dataset.anchor?'#'+a.dataset.anchor:''));
 $('#search').placeholder=w.search;$('#search').setAttribute('aria-label',w.search);$('#country').setAttribute('aria-label',w.country);
 const selected=$('#country').value;
 const codes=[...new Set(data.map(x=>x.country))].sort((a,b)=>countryNames(a).localeCompare(countryNames(b),lang));
 $('#country').replaceChildren(new Option(w.country,''),...codes.map(code=>new Option(countryNames(code),code)));$('#country').value=selected;
 for(const card of cards){
   const x=byId.get(card.id),name=lang==='ka'?x.name[0]:x.name[1];
   card.querySelector('h2').textContent=name;
   card.querySelector('.latin').textContent=lang==='ka'?x.name[1]:x.name[0];
   card.querySelector('.country').textContent=countryNames(x.country);
   card.querySelector('.description').textContent=x.description[i];
   const work=card.querySelector('.work-text');if(work)work.textContent=x.work[i];
   const img=card.querySelector('img');if(img)img.alt=name;
 }
 update();
}
function update(){
 const w=words[lang],q=$('#search').value.toLocaleLowerCase().trim().normalize('NFD').replace(/[\u0300-\u036f]/g,''),cn=$('#country').value;
 let n=0;
 for(const card of cards){const x=byId.get(card.id);const hay=[...x.name,...countries[x.country],...x.description].join(' ').toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');card.hidden=!(hay.includes(q)&&(!cn||x.country===cn)&&(filter==='all'||(filter==='nino'&&x.nino)||(filter==='other'&&!x.nino)));if(!card.hidden)n++;}
 $('#result').textContent=w.results+' '+n+' / '+cards.length;$('#empty').hidden=n!==0;
 $$('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===filter)));
}
$$('[data-lang]').forEach(b=>b.onclick=()=>{lang=b.dataset.lang;try{localStorage.setItem('opera-language',lang)}catch{};setURL();renderLanguage()});
$$('[data-mode]').forEach(b=>b.onclick=()=>{filter=b.dataset.mode;setURL();update()});
$('#search').addEventListener('input',update);$('#country').addEventListener('change',update);
function imageError(img){if(img.dataset.original&&img.src!==new URL(img.dataset.original,document.baseURI).href){img.src=img.dataset.original;return}img.classList.add('failed')}
$$('.portrait img').forEach(img=>{img.addEventListener('error',()=>imageError(img));if(img.complete&&!img.naturalWidth)imageError(img)});
renderLanguage();
if(location.hash)document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({block:'start'});
})();
