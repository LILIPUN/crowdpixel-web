/* Stripe sandbox confirmation displayed over the actual Lite landing. */
(() => {
  const query = new URLSearchParams(location.search);
  if (query.get('stripe_test') !== '1') return;
  const en = document.documentElement.lang === 'en';
  const c = en ? {
    close: 'Close confirmation', badge: 'TEST ENVIRONMENT', status: 'PAYMENT STATUS',
    paid: 'Test payment confirmed.', pending: 'Checking your payment.',
    cancelled: 'You cancelled the test.', refunded: 'Test payment refunded.',
    error: 'We could not check the payment yet.',
    paidDetail: 'Your simulated payment has been confirmed. Your transaction breakdown is ready below.',
    pendingDetail: 'We are waiting for confirmation from Stripe. This window will update automatically.',
    cancelledDetail: 'You can return to the landing and prepare another test.',
    refundedDetail: 'The refund for this simulated payment has been recorded.',
    errorDetail: 'Please try again in a moment. We will only confirm the payment after receiving verification from Stripe.',
    plan: 'YOUR PLAN', base: 'Price excluding VAT', discount: 'Discount', tax: 'VAT', total: 'Simulated total',
    notice: 'This is a test. No real money has moved and no event has been booked or activated.',
    help: 'Need a hand?', back: 'Back to CrowdPixel Lite', retry: 'Check again', footer: 'Payment processed securely by Stripe',
  } : {
    close: 'Cerrar confirmación', badge: 'ENTORNO DE PRUEBAS', status: 'ESTADO DEL PAGO',
    paid: 'Pago de prueba confirmado.', pending: 'Estamos verificando tu pago.',
    cancelled: 'Has cancelado la prueba.', refunded: 'Pago de prueba reembolsado.',
    error: 'Aún no hemos podido consultar el pago.',
    paidDetail: 'Tu pago simulado se ha confirmado. Aquí tienes el desglose de la operación.',
    pendingDetail: 'Estamos esperando la confirmación de Stripe. Esta ventana se actualizará automáticamente.',
    cancelledDetail: 'Puedes volver a la landing y preparar otra prueba.',
    refundedDetail: 'La devolución de este pago simulado está registrada.',
    errorDetail: 'Vuelve a intentarlo en unos instantes. Solo confirmaremos el pago cuando recibamos la verificación de Stripe.',
    plan: 'TU PLAN', base: 'Base sin IVA', discount: 'Descuento', tax: 'IVA', total: 'Total simulado',
    notice: 'Esto es una prueba. No se ha movido dinero real ni se ha contratado o activado un evento.',
    help: '¿Necesitas ayuda?', back: 'Volver a CrowdPixel Lite', retry: 'Consultar de nuevo', footer: 'Pago procesado de forma segura por Stripe',
  };
  const dialog = document.createElement('dialog');
  dialog.id = 'cp-payment';
  dialog.setAttribute('aria-labelledby', 'cp-payment-title');
  dialog.innerHTML = `<div class="cp-pay-top"><span class="cp-lite-wordmark" role="img" aria-label="CrowdPixel Lite"><span class="cp-official-logo"><img src="/lite/assets/crowdpixel-official.png" alt="" width="1672" height="941"></span><b>LITE</b></span><button class="cp-pay-close" aria-label="${c.close}">×</button></div>
    <div class="cp-pay-grid"><section class="cp-pay-story"><span class="cp-pay-tag">${c.badge}</span><div class="cp-pay-symbol" aria-hidden="true">✓</div><p class="cp-pay-kicker">${c.status}</p><h2 id="cp-payment-title"></h2><p class="cp-pay-detail"></p><div class="cp-pay-scene" aria-hidden="true"><i></i><i></i><i></i><span>LIGHT. CONNECT. EXPERIENCE.</span></div></section>
    <section class="cp-pay-summary" aria-label="${c.plan}"><div class="cp-pay-receipt" hidden><p class="cp-pay-kicker">${c.plan}</p><h3>CrowdPixel Lite <span class="cp-pay-plan"></span></h3><dl>${['base','discount','tax','total'].map(k => `<div class="cp-pay-${k}"><dt>${c[k]}</dt><dd></dd></div>`).join('')}</dl></div><p class="cp-pay-notice">${c.notice}</p><button class="cp-pay-retry" hidden>${c.retry} ↻</button><button class="cp-pay-back">${c.back} <span aria-hidden="true">↗</span></button><p class="cp-pay-help">${c.help} <a href="mailto:info@dalstonlabs.es">info@dalstonlabs.es</a></p></section></div><footer class="cp-pay-footer"><span>Powered by Dalston Labs</span><span>${c.footer}</span></footer>`;
  document.body.append(dialog);
  const el = name => dialog.querySelector(name);
  const session = query.get('session_id') || '';
  const cancelled = query.get('cancel') === '1';
  let closed = false, timer, attempts = 0;
  const previousOverflow = document.body.style.overflow;
  function close() { dialog.close(); }
  function cleanup() {
    closed = true; clearTimeout(timer); document.body.style.overflow = previousOverflow;
    const url = new URL(location.href);
    ['stripe_test','session_id','cancel','success','lang'].forEach(k => url.searchParams.delete(k));
    history.replaceState(null, '', url.pathname + url.search + url.hash);
  }
  dialog.addEventListener('close', cleanup, {once:true});
  el('.cp-pay-close').addEventListener('click', close);
  el('.cp-pay-back').addEventListener('click', close);
  el('.cp-pay-retry').addEventListener('click', () => { attempts = 0; check(); });
  function paint(state, receipt) {
    dialog.dataset.state = state;
    el('#cp-payment-title').textContent = c[state];
    el('.cp-pay-detail').textContent = c[state + 'Detail'];
    el('.cp-pay-symbol').textContent = ({paid:'✓',pending:'···',cancelled:'↩',refunded:'↩',error:'!'})[state];
    el('.cp-pay-receipt').hidden = state !== 'paid';
    el('.cp-pay-retry').hidden = !['error'].includes(state);
    if (state === 'paid') {
      el('.cp-pay-plan').textContent = receipt.plan;
      const format = new Intl.NumberFormat(en ? 'en-IE' : 'es-ES', {style:'currency',currency:'EUR'});
      ['base','discount','tax','total'].forEach(k => {
        const cents = receipt[k === 'base' ? 'subtotal' : k];
        el('.cp-pay-' + k + ' dd').textContent = (k === 'discount' ? '−' : '') + format.format(cents/100);
      });
    }
  }
  async function check() {
    if (closed) return;
    clearTimeout(timer); attempts++;
    try {
      if (!/^cs_test_[a-zA-Z0-9]{1,190}$/.test(session)) { paint(cancelled ? 'cancelled' : 'error'); return; }
      const response = await fetch('/api/lite/stripe-test/result?session_id=' + encodeURIComponent(session), {cache:'no-store',signal:AbortSignal.timeout(8000)});
      if (!response.ok) throw new Error('Pending verification');
      const result = await response.json();
      if (closed) return;
      const state = result.state;
      if (state === 'paid' && result.sandbox === 1 && ['SALA','CLUB','STAGE'].includes(result.plan) && ['subtotal','discount','tax','total'].every(k => Number.isSafeInteger(result[k]) && result[k] >= 0)) paint('paid', result);
      else if (state === 'refunded') paint('refunded');
      else if (cancelled) paint('cancelled');
      else if (attempts < 8) { paint('pending'); timer = setTimeout(check, 1800); }
      else paint('error');
    } catch { if (!closed) paint('error'); }
  }
  paint(cancelled ? 'cancelled' : 'pending');
  document.body.style.overflow = 'hidden';
  dialog.showModal();
  el('.cp-pay-close').focus();
  if (!cancelled || session) check();
})();
