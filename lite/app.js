'use strict';

const PAGE_LANGUAGE = document.documentElement.lang === 'en' ? 'en' : 'es';
const EN_MESSAGES = {
  "Enviando solicitud…": "Sending your request…",
  "Solicitud recibida. Recibirás la información en tu correo. Si no aparece, revisa la carpeta de spam.": "Request received. You will receive the information by email. If you cannot see it, check your spam folder.",
  "Abrir menú": "Open menu",
  "Cerrar menú": "Close menu",
  "No se ha podido guardar tu solicitud. Escríbenos a hola@dalstonlabs.es.": "We could not save your request. Please email hola@dalstonlabs.es.",
  "No hemos podido confirmar la solicitud. Puedes volver a intentarlo o escribir a hola@dalstonlabs.es.": "We could not confirm your request. Please try again or email hola@dalstonlabs.es.",
  "Enviando mensaje…": "Sending your message…",
  "Mensaje recibido. Recibirás una confirmación por correo y te responderemos personalmente.": "Message received. You will receive an email confirmation and a personal reply.",
  "Ya hemos recibido tu solicitud. Para cualquier detalle, escribe a hola@dalstonlabs.es.": "We have already received your request. For anything else, please email hola@dalstonlabs.es.",
  "Revisa el email y los campos obligatorios del formulario.": "Please check your email address and the required fields.",
  "El envío no está disponible en este momento. Escríbenos a hola@dalstonlabs.es.": "Email requests are temporarily unavailable. Please email hola@dalstonlabs.es.",
  "Completa este campo.": "Please complete this field.",
  "Introduce un email válido.": "Please enter a valid email address.",
  "Debes aceptar la información de privacidad para continuar.": "Please acknowledge the privacy information to continue."
};
function t(text) { return PAGE_LANGUAGE === 'en' ? (EN_MESSAGES[text] || text) : text; }


/* Oferta objetivo del PDF. No son límites operativos de un motor desplegado. */
const TARIFF_INTERESTS = Object.freeze(['DEMO', 'SALA', 'CLUB', 'STAGE', 'PRODUCIDO']);
function normalizeTariffInterest(value) { return TARIFF_INTERESTS.includes(value) ? value : 'SALA'; }

const integration = window.CrowdPixelLiteIntegration || {};
const tariffForm = document.getElementById('tarifa-form');
const tariffStatus = document.getElementById('tarifa-status');
const submitTariff = tariffForm.querySelector('button[type="submit"]');

function openDialog(id) {
  const dialog = document.getElementById(id);
  if (dialog && typeof dialog.showModal === 'function' && !dialog.open) dialog.showModal();
}
function openTariff(interest) {
  tariffForm.reset();
  tariffForm.dataset.addon = '';
  delete tariffForm.dataset.requestId;
  submitTariff.disabled = false;
  document.getElementById('lead-plan').value = normalizeTariffInterest(interest);
  tariffStatus.textContent = '';
  openDialog('tarifa');
}

document.querySelectorAll('[data-tariff]').forEach(button => {
  button.addEventListener('click', () => {
    openTariff(button.dataset.tariff);
    tariffForm.dataset.addon = button.classList.contains('addon-cta') ? button.closest('article').querySelector('h4').textContent.trim() : '';
  });
});
document.querySelectorAll('[data-register]').forEach(button => {
  button.addEventListener('click', () => {
    if (integration.registerUrl) {
      try {
        const url = new URL(integration.registerUrl);
        if (url.origin === 'https://crowdpixel.es' && !url.username && !url.password) { window.location.assign(url.href); return; }
      } catch (_) { /* Si el destino no está configurado correctamente, no se activa un alta. */ }
    }
    openTariff('DEMO');
  });
});
document.querySelectorAll('[data-dialog]').forEach(button => button.addEventListener('click', () => openDialog(button.dataset.dialog)));
document.querySelectorAll('[data-produced]').forEach(button => button.addEventListener('click', () => openTariff('PRODUCIDO')));

document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelectorAll('.close-dialog,.close-action').forEach(button => button.addEventListener('click', () => dialog.close()));
  let pointerStartedOnBackdrop = false;
  dialog.addEventListener('pointerdown', event => {
    const rect = dialog.getBoundingClientRect();
    pointerStartedOnBackdrop = event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom);
  });
  dialog.addEventListener('click', event => {
    const shouldClose = pointerStartedOnBackdrop && event.target === dialog;
    pointerStartedOnBackdrop = false;
    if (shouldClose) dialog.close();
  });
});
document.getElementById('tarifa').addEventListener('close', () => {
  if (document.getElementById('tarifa').open) return;
  tariffForm.reset();
  tariffStatus.textContent = '';
});

tariffForm.addEventListener('submit', async event => {
  event.preventDefault();
  tariffStatus.textContent = '';
  if (!tariffForm.reportValidity()) return;
  const data = Object.fromEntries(new FormData(tariffForm));
  const plan = data.plan;
  data.addon = tariffForm.dataset.addon || '';
  data.kind = plan === 'DEMO' ? 'demo' : plan === 'PRODUCIDO' ? 'produced' : 'tariff';
  data.privacyAccepted = tariffForm.elements.privacyAccepted.checked;
  submitTariff.disabled = true;
  tariffStatus.textContent = t("Enviando solicitud…");
  try {
    await sendLead(tariffForm, data);
    tariffStatus.textContent = t("Solicitud recibida. Recibirás la información en tu correo. Si no aparece, revisa la carpeta de spam.");
  } catch (error) {
    tariffStatus.textContent = error.message;
    submitTariff.disabled = false;
  }
});

const menu = document.getElementById('main-nav');
const menuToggle = document.querySelector('.menu-toggle');
function closeMenu(returnFocus = false) {
  menu.classList.remove('is-open');
  menuToggle.setAttribute('aria-expanded', 'false');
  menuToggle.setAttribute('aria-label', t("Abrir menú"));
  if (returnFocus) menuToggle.focus();
}
menuToggle.addEventListener('click', () => {
  const open = menuToggle.getAttribute('aria-expanded') !== 'true';
  menuToggle.setAttribute('aria-expanded', String(open));
  menuToggle.setAttribute('aria-label', open ? t("Cerrar menú") : t("Abrir menú"));
  menu.classList.toggle('is-open', open);
});
menu.querySelectorAll('a').forEach(link => link.addEventListener('click', () => closeMenu()));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.classList.contains('is-open')) closeMenu(true);
});
document.addEventListener('click', event => {
  if (!menu.contains(event.target) && !menuToggle.contains(event.target)) closeMenu();
});

/* Mismo comportamiento visual de cabecera que la home: 74 px / 62 px. */
const siteHeader = document.querySelector('.site-header');
function updateHeaderAppearance() {
  siteHeader.classList.toggle('scrolled', window.scrollY > 40);
}
window.addEventListener('scroll', updateHeaderAppearance, { passive: true });
updateHeaderAppearance();

/* Reproductor de vídeo oficial: botón play superpuesto limpio */
const expVideo = document.getElementById('experience-video');
const expPlayBtn = document.getElementById('video-play-btn');
if (expVideo && expPlayBtn) {
  expPlayBtn.addEventListener('click', () => {
    expPlayBtn.classList.add('is-hidden');
    expVideo.play().catch(() => expPlayBtn.classList.remove('is-hidden'));
  });
  expVideo.addEventListener('play', () => expPlayBtn.classList.add('is-hidden'));
  expVideo.addEventListener('ended', () => expPlayBtn.classList.remove('is-hidden'));
}

/* Demo interactiva de 5 móviles sobre la mesa */
const tableDemo = document.getElementById('table-demo-card');
if (tableDemo) {
  const modeBtns = tableDemo.querySelectorAll('.mode-btn');
  modeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tableDemo.dataset.mode = btn.dataset.mode;
      modeBtns.forEach(b => {
        const active = b === btn;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', String(active));
      });
    });
  });
}

/* Real same-origin submissions. Keep the same ID when retrying after a network error. */
async function sendLead(form, data) {
  if (!form.dataset.requestId) form.dataset.requestId = crypto.randomUUID();
  data.requestId = form.dataset.requestId;
  data.language = PAGE_LANGUAGE;
  Object.assign(data, await window.formProof(form, 'leads'));
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch('/api/lite/leads', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      credentials: 'same-origin', body: JSON.stringify(data), signal: controller.signal
    });
    const result = await response.json().catch(() => ({}));
    if (typeof result.error === 'string') result.error = result.error.replace('info@dalstonlabs.es', 'hola@dalstonlabs.es');
    if (!response.ok || result.accepted !== true) throw new Error((result.error ? (PAGE_LANGUAGE === 'en' ? (EN_MESSAGES[result.error] || 'We could not process your request. Please email hola@dalstonlabs.es.') : result.error) : '') || t("No se ha podido guardar tu solicitud. Escríbenos a hola@dalstonlabs.es."));
    try { window.cpMetrics?.lead(data.kind, data.plan, result.reference); } catch {}
    return result;
  } catch (error) {
    if (error.name === 'AbortError' || error instanceof TypeError) throw new Error(t("No hemos podido confirmar la solicitud. Puedes volver a intentarlo o escribir a hola@dalstonlabs.es."));
    throw error;
  } finally { clearTimeout(timeout); }
}
const contactForm = document.getElementById('contact-form');
if (contactForm) {
  const status = document.getElementById('contact-status');
  const button = contactForm.querySelector('button[type="submit"]');
  contactForm.addEventListener('submit', async event => {
    event.preventDefault();
    if (!contactForm.reportValidity()) return;
    const data = Object.fromEntries(new FormData(contactForm));
    data.kind = 'contact';
    data.privacyAccepted = contactForm.elements.privacyAccepted.checked;
    button.disabled = true;
    status.textContent = t("Enviando mensaje…");
    try {
      await sendLead(contactForm, data);
      status.textContent = t("Mensaje recibido. Recibirás una confirmación por correo y te responderemos personalmente.");
    } catch (error) { status.textContent = error.message; button.disabled = false; }
  });
}
[tariffForm, contactForm].filter(Boolean).forEach(form => form.addEventListener('input', () => {
  delete form.dataset.requestId;
  form.querySelector('button[type="submit"]').disabled = false;
}));

/* Browser validation feedback follows the selected site language. */
document.querySelectorAll('form input, form textarea, form select').forEach(field => {
  field.addEventListener('invalid', () => {
    if (field.type === 'checkbox' && field.validity.valueMissing) field.setCustomValidity(t('Debes aceptar la información de privacidad para continuar.'));
    else if (field.validity.typeMismatch) field.setCustomValidity(t('Introduce un email válido.'));
    else if (field.validity.valueMissing) field.setCustomValidity(t('Completa este campo.'));
  });
  field.addEventListener('input', () => field.setCustomValidity(''));
});
document.querySelectorAll('.language-link').forEach(link => link.addEventListener('click', () => {
  if (location.hash) link.hash = location.hash;
}));
