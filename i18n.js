'use strict';
let locale=document.documentElement.lang.startsWith('es')?'es':document.documentElement.lang.startsWith('en')?'en':'pt';
try{const stored=localStorage.getItem('claude-study-lab-language');if(['pt','en','es'].includes(stored))locale=stored}catch{}
let onLocaleChange=()=>{};
function t(key){return locale==='pt'?key:(COPY[key]?.[locale]||key)}
function applyLocale(){document.documentElement.lang=locale==='pt'?'pt-BR':locale;document.querySelectorAll('[data-i18n]').forEach(el=>el.textContent=t(el.dataset.i18n));document.querySelectorAll('[data-i18n-label]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.i18nLabel)));const select=document.getElementById('siteLanguage');if(select)select.value=locale;const meta=document.querySelector('meta[name="description"]');if(meta?.dataset.i18n)meta.content=t(meta.dataset.i18n)}
const localeSelect=document.getElementById('siteLanguage');
if(localeSelect)localeSelect.onchange=event=>{locale=event.target.value;try{localStorage.setItem('claude-study-lab-language',locale)}catch{}applyLocale();onLocaleChange()};
applyLocale();
