(()=>{"use strict";
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
let lang=new URLSearchParams(location.search).get('lang');if(!['ka','en','it'].includes(lang)){try{lang=localStorage.getItem('opera-language')}catch{}}if(!['ka','en','it'].includes(lang))lang='ka';
const labels={ka:{search:'ძიება',count:n=>n+' ჩანაწერი',posted:'პოსტი',original:'ორიგინალი',source:'წყარო'},en:{search:'Search',count:n=>n+' entries',posted:'Posted',original:'Original text',source:'Source'},it:{search:'Cerca',count:n=>n+' voci',posted:'Post',original:'Testo originale',source:'Fonte'}}[lang];
try{localStorage.setItem('opera-language',lang)}catch{}
document.documentElement.lang=lang;
const translate=()=>all('[data-ka]').forEach(el=>{const v=el.dataset[lang];if(v!=null){if(el.hasAttribute('data-alt'))el.alt=v;else el.textContent=v;}});
translate();if(lang!=='ka')all('[data-original]').forEach(d=>d.open=true);document.title='Nino Surguladze — '+q('h1').textContent+' | Opera Atlas';
all('[data-page]').forEach(a=>a.href=a.dataset.page+'?lang='+lang);all('[data-lang]').forEach(a=>a.dataset.lang===lang?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
const format=q('#category'),search=q('#search'),language=q('#language');search.placeholder=labels.search;search.setAttribute('aria-label',labels.search);q('.tools').hidden=false;
const fold=s=>String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function filter(){const terms=fold(search.value).trim().split(/\s+/).filter(Boolean);let count=0;
all('.media-entry').forEach(card=>{const source=fold(card.textContent+' '+[...card.querySelectorAll('[data-ka]')].map(el=>[el.dataset.ka,el.dataset.en,el.dataset.it].join(' ')).join(' '));const ok=(format.value==='all'||card.dataset.kind===format.value||(format.value==='press'&&card.dataset.kind==='archive-review'))&&(!language?.value||(card.dataset.language||'').split('/').includes(language.value))&&terms.every(t=>source.includes(t));card.hidden=!ok;if(ok)count++});
all('[data-review-group]').forEach(group=>group.hidden=!group.querySelector('.media-entry:not([hidden])'));q('#count').textContent=labels.count(count);q('#empty').hidden=count!==0;
}
search.addEventListener('input',filter);format.addEventListener('change',filter);if(language)language.addEventListener('change',filter);filter();
if(document.body.dataset.section==='reviews'){
 const E=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const L=v=>typeof v==='string'?v:v?.[lang]||v?.ka||'';
 const trans=(v,tag,cls='')=>'<'+tag+cls+(typeof v==='object'&&v?Object.entries(v).filter(([k])=>['ka','en','it'].includes(k)).map(([k,x])=>' data-'+k+'="'+E(x)+'"').join(''):'')+'>'+E(L(v))+'</'+tag+'>';
 // One source of truth for future additions; static cards remain usable offline.
 fetch('data.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('archive');return r.json()}).then(d=>{
  const archive=d.nino?.press;if(!Array.isArray(archive?.groups)||!archive.groups.length)return;
  const generated=archive.groups.map((group,i)=>'<section class="review-group" data-review-group><h2>'+trans(group.title,'span')+'</h2>'+group.entries.map(r=>'<article class="media-entry review-entry" data-kind="press" data-group="'+i+'"><div class="entry-body"><h3>'+E(r.byline)+'</h3>'+(r.context?trans(r.context,'p',' class="role"'):'')+(r.posted?'<p class="entry-meta">'+E(labels.posted)+' · '+E(r.posted)+'</p>':'')+trans(r.text,'blockquote')+(r.note?trans(r.note,'p',' class="entry-meta"'):'')+(/^https?:\/\//i.test(r.url||'')?'<div class="source-links"><a target="_blank" rel="noopener noreferrer" href="'+E(r.url)+'">'+E(labels.source)+' ↗</a></div>':'')+(r.original?'<details><summary>'+E(labels.original)+' ('+E(r.originalLanguage?.toUpperCase())+')</summary><p lang="'+E(r.originalLanguage)+'">'+E(r.original)+'</p></details>':'')+'</div></article>').join('')+'</section>').join('');
  const container=q('#entries');const template=document.createElement('template');template.innerHTML=generated;
  all('#entries [data-review-group]').filter(g=>g.querySelector('[data-kind="press"]')).forEach(g=>g.remove());container.prepend(template.content);
  if(archive.intro)q('main > .note').textContent=L(archive.intro);filter();
 }).catch(()=>{});
}
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
})();