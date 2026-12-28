(() => {
  let script, pending;
  function prepare() {
    if (pending) return;
    pending = fetch(document.documentElement.dataset.apiBase ? '/api/lite/stripe-test/store/ticket' : '/api/lite/ticket', {
      method: 'POST', headers: {'Content-Type':'application/json'}, body: '{}', signal: AbortSignal.timeout(10000)
    }).then(async response => {
      if (!response.ok) throw Error();
      return {...await response.json(), start: performance.now()};
    }).catch(() => null);
  }
  document.addEventListener('focusin', e => {
    if (e.target.closest('#tarifa-form,#contact-form,#checkout,#recover')) prepare();
  });
  async function challenge(sitekey, action, form) {
    if (!script) script = new Promise((resolve, reject) => {
      const el = document.createElement('script');
      el.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      el.onload = resolve;
      el.onerror = () => { script = null; reject(Error()); };
      document.head.append(el);
    });
    await Promise.race([script, new Promise((_, reject) =>
      setTimeout(() => reject(Error()), 15000))]);
    const slot = document.createElement('div');
    form.append(slot);
    let id, timer;
    try {
      return await new Promise((resolve, reject) => {
        timer = setTimeout(() => reject(Error()), 90000);
        id = window.turnstile.render(slot, {sitekey, action, appearance:'interaction-only',
          callback: resolve, 'error-callback': () => reject(Error())});
      });
    } finally {
      clearTimeout(timer);
      if (id !== undefined) window.turnstile.remove(id);
      slot.remove();
    }
  }
  window.formProof = async (form, action) => {
    try {
      prepare();
      const request = pending;
      pending = null;
      const proof = await request;
      if (!proof || performance.now() - proof.start > 1600000) {
        prepare();
        return await fresh(form, action);
      }
      return await finish(proof, form, action);
    } catch {
      throw Error(document.documentElement.lang === 'en' ?
        'Verification failed. Please try again.' : 'No se pudo verificar el envío. Vuelve a intentarlo.');
    }
  };
  async function fresh(form, action) {
    const request = pending;
    pending = null;
    return finish(await request, form, action);
  }
  async function finish({site, ticket, start}, form, action) {
    const token = site ? await challenge(site, action, form) : '';
    await new Promise(resolve => setTimeout(resolve, Math.max(0, 2100 - performance.now() + start)));
    return {ticket, token, website: form.elements.website.value};
  }
})();
