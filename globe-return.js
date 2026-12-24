/* Keep the direct Globe return link in the active catalogue language. */
(() => {
  'use strict';
  const link = document.querySelector('.atlas-globe-return');
  if (!link) return;
  const labels = {
    ka: '← გლობუსზე დაბრუნება',
    en: '← Back to globe',
    it: '← Torna al globo'
  };
  const valid = value => Object.prototype.hasOwnProperty.call(labels, value);
  const setLanguage = value => {
    const lang = valid(value) ? value : 'ka';
    const url = new URL(link.href, document.baseURI);
    url.searchParams.set('lang',lang);
    link.href = url.href;
    link.textContent = labels[lang];
  };
  const fromQuery = new URLSearchParams(location.search).get('lang');
  let initial = document.documentElement.lang;
  if (valid(fromQuery)) initial = fromQuery;
  else if (document.querySelector('script[src^="app.js"]') && !document.documentElement.classList.contains('atlas-ready')) {
    try {
      const saved = localStorage.getItem('opera-language');
      if (valid(saved)) initial = saved;
    } catch {}
  }
  setLanguage(initial);
  new MutationObserver(() => setLanguage(document.documentElement.lang))
    .observe(document.documentElement, {attributes:true,attributeFilter:['lang']});
})();
