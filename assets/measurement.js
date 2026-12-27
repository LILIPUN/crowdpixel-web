(() => {
  'use strict';
  if (location.hostname !== 'crowdpixel.es' || window.cpMetrics) return;
  const id = 'G-WEG42FC7PD', pref = 'cp.analytics.v1', seen = 'cp.events.v1';
  const en = document.documentElement.lang.startsWith('en');
  const plans = ['SALA','CLUB','STAGE'];
  const read = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch {} };
  const choice = () => {
    const v = read(pref);
    return v && v.until > Date.now() ? v.allow : null;
  };
  let enabled = false, started = false, recent = {};
  const consent = {analytics_storage:'denied', ad_storage:'denied', ad_user_data:'denied', ad_personalization:'denied'};
  function gtag() { window.dataLayer.push(arguments); }
  function apply(allow) {
    enabled = allow === true;
    window['ga-disable-'+id] = !enabled;
    if (!enabled) {
      if (started) gtag('consent','update',consent);
      for (const name of ['_ga','_ga_'+id.slice(2)]) {
        for (const domain of ['', '; Domain=crowdpixel.es'])
          document.cookie = name+'=; Max-Age=0; Path=/'+domain;
      }
      recent = {};
      try { localStorage.removeItem(seen); } catch {}
      return;
    }
    window.dataLayer = window.dataLayer || [];
    if (!started) gtag('consent','default',consent);
    gtag('consent','update',{...consent,analytics_storage:'granted'});
    if (started) return;
    started = true;
    let ref = '';
    try { ref = new URL(document.referrer).origin; } catch {}
    gtag('set',{page_location:location.origin+location.pathname,page_referrer:ref,
      allow_google_signals:false,allow_ad_personalization_signals:false,cookie_expires:15552000});
    window.dataLayer.push({'gtm.start':Date.now(),event:'gtm.js'});
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-K4QFWGK5';
    document.head.append(s);
  }
  function once(event, key, fields) {
    if (!enabled || !key) return;
    const now = Date.now();
    recent = Object.fromEntries(Object.entries({...recent,...read(seen)}).filter(([,t])=>now-t<86400000).slice(-99));
    if (recent[key]) return;
    recent[key] = now;
    save(seen,recent);
    gtag('event',event,{send_to:id,site_language:en?'en':'es',...fields});
  }
  window.cpMetrics = {
    lead(kind,plan,reference) {
      if (typeof reference !== 'string' || !/^[a-f0-9-]{36}$/i.test(reference)) return;
      const demo = kind==='demo' && plan==='DEMO';
      if (!demo && !(kind==='tariff' && plans.includes(plan)) && !(kind==='produced' && plan==='PRODUCIDO')) return;
      once(demo?'demo_request':'tariff_request','l'+reference.slice(-12),{plan});
    },
    // Only call from a verified live order response. Never from checkout URL parameters.
    purchase(order) {
      if (!order || order.state!=='paid' || order.livemode!==true || order.sandbox!==0 ||
          order.currency!=='EUR' || !plans.includes(order.plan) ||
          typeof order.transaction_id!=='string' || !/^[a-zA-Z0-9_-]{6,80}$/.test(order.transaction_id) ||
          /^(cs_|pi_|sk_)/.test(order.transaction_id) ||
          !['subtotal','discount','tax','total'].every(k=>Number.isSafeInteger(order[k]) && order[k]>=0) ||
          order.total!==order.subtotal-order.discount+order.tax || order.subtotal<=order.discount) return;
      const value = (order.subtotal-order.discount)/100;
      once('purchase','p'+order.transaction_id,{transaction_id:order.transaction_id,currency:'EUR',value,
        tax:order.tax/100,items:[{item_id:order.plan,item_name:'CrowdPixel Lite '+order.plan,price:value,quantity:1}]});
    }
  };
  const host = document.createElement('div');
  const root = host.attachShadow({mode:'open'});
  root.innerHTML = `<style>
    section{position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom));width:min(380px,100vw - 24px);z-index:96;
    box-sizing:border-box;padding:16px;background:#0a0c1b;color:white;border:1px solid #49546a;border-radius:16px;
    font:14px/1.45 system-ui;text-align:left;max-height:55dvh;overflow:auto;box-shadow:0 6px 25px #0004}
    @media(max-width:980px){section.lite{bottom:calc(84px + env(safe-area-inset-bottom))}}
    div{display:flex;gap:12px;margin-top:12px}summary,a{color:#65eeff;cursor:pointer}details{margin-top:5px}
    button{flex:1;background:#151b30;color:white;border:1px solid #65eeff;border-radius:22px;cursor:pointer;font:inherit;min-height:44px}
    button:hover,button:focus-visible{background:#284052}
    </style><section role="region" aria-label="Cookies" class="${location.pathname.startsWith('/lite/')?'lite':''}">
    ${en?'May we use Google Analytics cookies to measure visits, demo and pricing requests, and purchases?':'¿Nos permites usar cookies de Google Analytics para medir visitas, solicitudes de demo y tarifas, y compras?'}
    <details><summary>${en?'Cookie details':'Más información'}</summary>
    ${en?'Dalston Labs uses Google Tag Manager and Google Analytics for statistics only. Google may process data outside the EEA. We store your choice for 180 days. Analytics cookies (_ga, _ga_WEG42FC7PD) last up to 180 days per visit. We keep local event IDs for one day to avoid duplicates. Change your choice in the footer.':'Dalston Labs usa Google Tag Manager y Google Analytics solo con fines estadísticos. Google puede tratar datos fuera del EEE. Guardamos tu elección 180 días. Las cookies _ga y _ga_WEG42FC7PD duran hasta 180 días desde la última visita. Usamos identificadores locales durante un día para evitar duplicados. Puedes cambiar tu elección en el pie de página.'}
    <a target="_blank" rel="noopener noreferrer" href="https://policies.google.com/privacy?hl=${en?'en':'es'}">${en?'Google privacy policy':'Privacidad de Google'}</a></details>
    <div><button>${en?'Reject':'Rechazar'}</button><button>${en?'Accept':'Aceptar'}</button></div></section>`;
  const panel = root.querySelector('section');
  const footer = document.querySelector('footer');
  let link = [...document.querySelectorAll('footer a')].find(a=>/cookies?|cookie policy/i.test(a.textContent));
  if (!link && footer) {
    link = document.createElement('a');
    link.href = '#';
    link.textContent = 'Cookies';
    (footer.querySelector('.footer-bottom') || footer).append(link);
  }
  link?.addEventListener('click',e=>{ e.preventDefault(); panel.hidden=false; root.querySelector('summary').focus(); });
  root.querySelectorAll('button').forEach((btn,i)=>btn.onclick=()=>{
    panel.hidden = true;
    save(pref,{allow:!!i,until:Date.now()+15552000000});
    apply(!!i);
  });
  function sync() {
    const v = choice();
    panel.hidden = v !== null;
    apply(v);
  }
  sync();
  document.body.append(host);
  window.addEventListener('storage',e=>{if (!e.key || e.key===pref) sync();});
  window.addEventListener('pageshow',e=>{if(e.persisted) sync();});
})();
