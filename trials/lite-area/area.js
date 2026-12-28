"use strict";
const $ = (id) => document.getElementById(id),
  app = $("app"),
  params = new URLSearchParams(location.search);
const esc = (v) =>
  String(v ?? "").replace(/[<>&"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
const effects = {
  solid: "Color fijo",
  pulse: "Pulso",
  heart: "Latido",
  stars: "Estrellas",
  fade: "Fundido",
  flash: "Destello",
  strobe: "Estrobo",
  blackout: "Negro",
  music: "Música",
};
let code = "",
  key = "",
  eventData,
  opened = false,
  sid = crypto.randomUUID(),
  timer,
  toast,
  stream,
  context,
  raf,
  busy = false;
function notify(msg) {
  $("notice").textContent = msg;
  clearTimeout(toast);
  toast = setTimeout(() => ($("notice").textContent = ""), 6000);
}
async function api(path, data = {}) {
  if (["recover", "checkout"].includes(path)) {
    Object.assign(data, await window.formProof($(path), path));
  }
  const response = await fetch((document.documentElement.dataset.apiBase || "/api/lite/store/") + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...data, code, sid }),
  });
  const json = await response.json();
  if (!response.ok)
    throw Error(json.error || "No se pudo completar la operación.");
  return json;
}
window.addEventListener("unhandledrejection", (e) =>
  notify(e.reason.message || "Comprueba tu conexión."),
);
function input(name, label, type = "text", extra = "") {
  return (
    "<label>" +
    label +
    '<input maxlength="180" name="' +
    name +
    '" type="' +
    type +
    '" ' +
    extra +
    " required></label>"
  );
}
function title(kicker, text) {
  return '<p class="eyebrow">' + kicker + "</p><h1>" + text + "</h1>";
}
const guarantee =
  "<h2>Garantía de espectáculo</h2><p>Supervisamos en directo las conexiones y la ejecución de los efectos. Si detectamos y confirmamos un fallo de CrowdPixel que impida realizar tu espectáculo, iniciaremos la devolución íntegra del importe del evento y te avisaremos por correo. No tendrás que solicitarla.</p><small>Las incidencias de la red del recinto, los dispositivos o la operación requieren revisión. Si detectas un problema, puedes escribirnos aunque no aparezca una alerta. Esta garantía no limita tus derechos legales.</small>";
async function buy(plan) {
  const { plans, limits, sandbox } = await api("plans");
  if (!plans.includes(plan)) {
    app.innerHTML =
      '<section>La compra directa aún no está disponible. <a href="/lite/#planes">Consultar tarifas</a></section>';
    return;
  }
  const zones = [
    ...new Set([
      "Europe/Madrid",
      "Atlantic/Canary",
      "UTC",
      ...Intl.supportedValuesOf("timeZone"),
    ]),
  ];
  app.innerHTML =
    title(
      sandbox ? "ENTORNO DE PRUEBA · SIN COBRO REAL" : "CONTRATACIÓN",
      "Prepara tu <em>evento.</em>",
    ) +
    `<form id="checkout"><input hidden name="website" tabindex="-1" autocomplete="off"><div class="grid"><div><section><h2>01 · Datos del cliente</h2><div class="fields">
 <label>Tipo de cliente<select name="type"><option>Empresa</option><option>Particular</option></select></label>
 ${input("company", "Razón social")}${input("name", "Responsable")}${input("email", "Correo para el código", "email")}${input("taxId", "NIF / CIF")}${input("address", "Dirección fiscal y código postal")}${input("country", "País de facturación")}${input("phone", "Teléfono", "tel")}
 </div></section><section><h2>02 · Tu evento</h2><div class="fields">
 ${input("event", "Nombre del evento")}${input("venue", "Recinto")}${input("city", "Ciudad y país")}${input("size", "Aforo estimado", "number", 'min="1" max="' + limits[plan] + '"')}${input("date", "Día de la jornada", "date")}${input("hour", "Inicio previsto", "time")}
 <label>Zona horaria del recinto<select name="zone">${zones.map((z) => "<option>" + z + "</option>").join("")}</select></label></div>
 <p id="hours"></p></section></div>
 <div><aside><p class="eyebrow">RESUMEN DEL PEDIDO</p><h2>CrowdPixel Lite · ${plan}</h2><p>Hasta ${limits[plan]} conexiones simultáneas<br>Un recinto · Pases ilimitados<br>Ensayo con 5 dispositivos</p>
 <p id="summary"></p><div class="total">Stripe</div><p>Podrás introducir un código de descuento y revisar el desglose y el total en Stripe antes de confirmar el pago.</p>
 <label><input required type="checkbox" name="accepted"> He leído la <a target="_blank" rel="noopener noreferrer" href="../privacidad.html">política de privacidad</a> y confirmo los datos de la reserva.</label>
 <button class="primary wide" id="pay">Revisar pedido →</button><small>El código de acceso se enviará al correo del responsable tras confirmar el pago.</small></aside>${sandbox ? '<section><p class="eyebrow">BORRADOR · SOLO PRUEBAS</p>' + guarantee + "</section>" : ""}</div></div></form>`;
  const form = $("checkout"),
    f = form.elements;
  f.company.maxLength = 160;
  f.phone.maxLength = 40;
  f.phone.pattern = String.raw`[+0-9\(\) .#xX\-]{3,40}`;
  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  if (zones.includes(zone)) f.zone.value = zone;
  let reviewed = false,
    id = crypto.randomUUID();
  form.oninput = () => {
    f.company.required = f.type.value === "Empresa";
    f.company.parentElement.hidden = !f.company.required;
    reviewed = false;
    id = crypto.randomUUID();
    $("pay").textContent = "Revisar pedido →";
    $("hours").textContent =
      "Desde las 06:00 del día elegido hasta las 06:00 del día siguiente, hora del recinto. Para empezar de madrugada antes de las 06:00, elige el día anterior.";
    $("summary").textContent = "";
  };
  form.oninput();
  form.onsubmit = async (e) => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(form));
    if (!reviewed) {
      reviewed = true;
      $("summary").textContent = [
        d.event,
        d.venue,
        d.city,
        d.date,
        d.hour,
        d.zone,
        d.email,
      ].join(" · ");
      $("pay").textContent = "Revisar el total en Stripe →";
      $("pay").scrollIntoView({ block: "center" });
      return;
    }
    $("pay").disabled = true;
    try {
      const res = await api("checkout", {
        ...d,
        accepted: true,
        id,

        plan,
        size: Number(d.size),
      });
      const destination = new URL(res.url);
      if (destination.origin !== "https://checkout.stripe.com") throw Error("Destino de pago no válido.");
      location.assign(destination.href);
    } finally {
      $("pay").disabled = false;
    }
  };
}
function login(admin = false) {
  app.innerHTML =
    '<section class="login">' +
    title(
      admin ? "DALSTON LABS · INTERNO" : "ÁREA CLIENTE",
      admin ? "Operaciones" : "Accede a <em>tu evento.</em>",
    ) +
    (admin
      ? ""
      : "<p>" +
        (params.has("success")
          ? "Estamos verificando tu pago. Cuando se confirme, recibirás el código por correo."
          : "Introduce el código privado que recibiste al contratar CrowdPixel Lite.") +
        "</p>") +
    '<form id="access"><input id="code" aria-label="Código de acceso" required type="password" placeholder="' +
    (admin ? "Clave interna" : "CP-XXXX-XXXX-XXXX-XXXX") +
    '"><button class="primary wide">Entrar →</button></form>' +
    (admin
      ? ""
      : '<details><summary>¿Has perdido tu código?</summary><form id="recover"><input hidden name="website" tabindex="-1" autocomplete="off">' +
        input("email", "Correo de contratación", "email") +
        '<button class="wide">Reenviar código</button></form></details>') +
    "</section>";
  if (!admin)
    $("recover").onsubmit = async (e) => {
      e.preventDefault();
      await api("recover", { email: e.target.email.value });
      notify("Si hay un evento asociado, recibirás el acceso por correo.");
    };
  $("access").onsubmit = async (e) => {
    e.preventDefault();
    if (admin) {
      key = $("code").value;
      await orders();
    } else {
      code = $("code").value.trim().toUpperCase();
      eventData = await api("login");
      dashboard();
    }
    $("exit").hidden = false;
  };
}
$("exit").onclick = async () => {
  if (opened) await control("close");
  location.replace(location.pathname);
};
function dashboard() {
  const d = eventData;
  app.innerHTML =
    title("LITE / " + d.plan + " · " + esc(d.venue), esc(d.event)) +
    `<p>${esc(d.hours)}</p>
 <aside><div class="row"><div><span class="tag" id="mode">${d.mode}</span><div class="total" id="count">— / ${d.capacity}</div><small>Dispositivos conectados</small></div>
 <button id="open" class="primary" ${d.mode === "Finalizado" ? "disabled" : ""}>Abrir sala</button><button class="danger" id="stop" disabled>Finalizar pase</button></div><div id="alert" role="alert"></div></aside>
 <nav>${["Control", "Bienvenida", "QR público", "Informes"].map((t, i) => '<button data-tab="' + i + '">' + t + "</button>").join("")}</nav><div id="view"></div>`;
  $("open").onclick = () => control(opened ? "close" : "open");
  $("stop").onclick = () => control("stop");
  document
    .querySelectorAll("[data-tab]")
    .forEach((b) => (b.onclick = () => tab(+b.dataset.tab)));
  tab(d.mode === "Finalizado" ? 3 : 0);
}
function tab(i) {
  if (stream && i !== 0) {
    mute();
    control("stop");
  }
  document
    .querySelectorAll("[data-tab]")
    .forEach((b) => b.classList.toggle("selected", +b.dataset.tab === i));
  const view = $("view");
  if (i === 0) panel(view);
  if (i === 1) brand(view);
  if (i === 2) qr(view);
  if (i === 3) report(view);
}
function panel(v) {
  v.innerHTML = `<div class="grid"><div><section><p class="eyebrow">01 / SECUENCIA</p><h2>Escaleta del espectáculo</h2><p>Elige un efecto, su color y los segundos hasta el siguiente paso.</p>
 <div class="row"><label>Efecto<select id="preset">${Object.entries(effects)
   .filter(([k]) => k !== "music")
   .map(([k, t]) => '<option value="' + k + '">' + t + "</option>")
   .join(
     "",
   )}</select></label><label>Color<input type="color" value="#00efff" id="color"></label><label>Segundos<input id="duration" type="number" min="1" max="60" value="5"></label></div>
 <button id="add" class="wide">+ Añadir paso</button><div id="cues"></div><p id="length"></p>
 <div class="row"><button id="save">Guardar</button><button class="primary" id="play">▶ Lanzar escaleta</button></div>
 <small>Al terminar se apagan las pantallas. Los destellos son breves y el estrobo dura 2 s como máximo. Avisa al público antes de usar luces intermitentes.</small></section></div>
 <section><p class="eyebrow">02 / DIRECTO</p><h2>Control manual</h2><p>Un toque sustituye la secuencia en curso.</p><div class="pads">${Object.entries(
   effects,
 )
   .map(([k, t]) => '<button data-fx="' + k + '">' + t + "</button>")
   .join("")}</div>
 <label>Color en directo<input type="color" value="#ff2e93" id="live"></label><p id="audio"></p><small>Música usa el micrófono de este dispositivo para detectar pulsos. El audio se procesa aquí.</small></section></div>`;
  $("add").onclick = () => {
    const n = +$("duration").value;
    if (!Number.isInteger(n) || n < 1 || n > 60)
      return notify("Elige entre 1 y 60 segundos.");
    eventData.cues.push({
      effect: $("preset").value,
      color: $("color").value,
      duration: n,
    });
    renderCues();
  };
  $("save").onclick = async () => {
    await api("script", { cues: eventData.cues });
    notify("Escaleta guardada.");
  };
  $("play").onclick = async () => {
    if (!opened) return notify("Abre la sala primero.");
    await api("script", { cues: eventData.cues });
    await control("play");
    notify("Escaleta en marcha.");
  };
  document.querySelectorAll("[data-fx]").forEach(
    (b) =>
      (b.onclick = async () => {
        if (!opened) return notify("Abre la sala primero.");
        const fx = b.dataset.fx;
        if (fx === "music") return music();
        await control(fx, $("live").value);
        document
          .querySelectorAll("[data-fx]")
          .forEach((x) => x.classList.toggle("selected", x === b));
      }),
  );
  renderCues();
}
function renderCues() {
  const q = eventData.cues;
  $("cues").innerHTML = q
    .map(
      (c, i) =>
        `<div class="row"><span style="flex:3"><i class="swatch" style="background:${esc(c.color)}"></i> ${i + 1}. ${effects[c.effect]} · ${c.duration}s</span><button aria-label="Subir" data-move="-1">↑</button><button aria-label="Bajar" data-move="1">↓</button><button aria-label="Editar" data-move="edit">✎</button><button aria-label="Quitar" data-move="0">×</button></div>`,
    )
    .join("");
  [...$("cues").children].forEach((row, i) =>
    row.querySelectorAll("button").forEach(
      (b) =>
        (b.onclick = () => {
          const to = i + Number(b.dataset.move);
          if (b.dataset.move === "edit") {
            const c = q[i];
            $("preset").value = c.effect;
            $("color").value = c.color;
            $("duration").value = c.duration;
            $("add").textContent = "Aplicar cambios";
            const add = $("add").onclick;
            $("add").onclick = () => {
              if (!$("duration").checkValidity() || !$("duration").value)
                return;
              Object.assign(c, {
                effect: $("preset").value,
                color: $("color").value,
                duration: +$("duration").value,
              });
              $("add").textContent = "+ Añadir paso";
              $("add").onclick = add;
              renderCues();
            };
            return;
          }
          if (i === to) q.splice(i, 1);
          else if (to >= 0 && to < q.length) [q[to], q[i]] = [q[i], q[to]];
          renderCues();
        }),
    ),
  );
  $("length").textContent =
    q.length +
    " pasos · " +
    q.reduce((n, c) => n + c.duration, 0) +
    " segundos";
}
async function control(action, color = "#00ffee") {
  if (!["music", "sync"].includes(action)) mute();
  const r = await api("control", { action, color });
  if (action === "open") {
    opened = true;
    clearInterval(timer);
    timer = setInterval(
      () =>
        control("sync").catch((e) => {
          $("alert").textContent = e.message;
          mute();
          clearInterval(timer);
          opened = false;
          $("open").textContent = "Reabrir sala";
        }),
      3000,
    );
  }
  if (action === "close") {
    opened = false;
    clearInterval(timer);
  }
  $("open").textContent = opened ? "Cerrar sala" : "Abrir sala";
  $("stop").disabled = !opened;
  $("count").textContent = (opened ? r.connected : "—") + " / " + r.capacity;
  $("mode").textContent =
    r.mode +
    (r.active
      ? " · " + (effects[r.current] || "EN CURSO") + " · " + r.elapsed + " s"
      : "");
  $("alert").textContent = r.alerts.join(" · ");
  document
    .querySelectorAll("[data-fx]")
    .forEach((x) => x.classList.toggle("selected", x.dataset.fx === r.current));
}
function mute() {
  cancelAnimationFrame(raf);
  stream?.getTracks().forEach((t) => t.stop());
  context?.close();
  context = stream = null;
  if ($("audio")) $("audio").textContent = "";
}
async function music() {
  if (stream) {
    await control("stop");
    return;
  }
  await control("blackout");
  stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  context = new AudioContext();
  const a = context.createAnalyser();
  context.createMediaStreamSource(stream).connect(a);
  const bins = new Uint8Array(a.frequencyBinCount);
  let avg = 45,
    last = 0;
  $("audio").textContent = "Micrófono activo · Pulsa Música para detener";
  function frame(t) {
    if (!stream) return;
    a.getByteFrequencyData(bins);
    const v = bins.slice(2, 12).reduce((x, y) => x + y) / 10;
    avg = 0.96 * avg + 0.04 * v;
    if (!busy && v > Math.max(65, avg * 1.25) && t - last > 520) {
      last = t;
      busy = true;
      control("music", $("live")?.value)
        .catch(() => mute())
        .finally(() => (busy = false));
    }
    raf = requestAnimationFrame(frame);
  }
  raf = requestAnimationFrame(frame);
}
function brand(v) {
  const b = { ...eventData.brand };
  v.innerHTML =
    '<div class="grid"><section><h2>Personaliza la bienvenida</h2><p>Usa un logotipo PNG y una imagen vertical de fondo.</p><label>Logotipo<input type="file" id="logo" accept="image/png,image/jpeg,image/webp"></label><label>Fondo<input type="file" id="background" accept="image/png,image/jpeg,image/webp"></label><button class="wide" id="reset">Restablecer identidad</button><button class="primary wide" id="saveBrand">Guardar bienvenida</button></section><aside><p class="eyebrow">VISTA PREVIA</p><div class="preview" id="preview"></div></aside></div>';
  function draw() {
    $("preview").style.backgroundImage = b.background
      ? "url(" + b.background + ")"
      : "";
    $("preview").style.backgroundSize = b.background ? "cover" : "";
    $("preview").innerHTML = b.logo
      ? '<img alt="Marca" src="' + esc(b.logo) + '">'
      : "";
  }
  draw();
  $("reset").onclick = () => {
    b.logo = b.background = "";
    draw();
  };
  for (const id of ["logo", "background"])
    $(id).onchange = async (e) => {
      const file = e.target.files[0];
      if (!file) return;
      if (!/^image\/(png|webp|jpeg)$/.test(file.type) || file.size > 10000000)
        return notify("Elige una imagen de hasta 10 MB.");
      const img = await createImageBitmap(file),
        c = document.createElement("canvas"),
        scale = Math.min(
          1,
          (id === "logo" ? 480 : 1200) / Math.max(img.height, img.width),
        );
      c.width = img.width * scale;
      c.height = img.height * scale;
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      b[id] = c.toDataURL("image/webp", 0.74);
      draw();
    };
  $("saveBrand").onclick = async () => {
    await api("save", b);
    eventData.brand = b;
    notify("Bienvenida guardada.");
  };
}
async function qr(v) {
  const r = await api("qr"),
    uri = "data:image/png;base64," + r.png;
  v.innerHTML =
    '<section><h2>QR del público</h2><p>Comparte este QR. Abre la sala antes de que el público lo escanee.</p><img class="qr" alt="QR para entrar" src="' +
    uri +
    '"><a class="button primary wide" download="CrowdPixel.png" href="' +
    uri +
    '">Descargar PNG</a><a target="_blank" rel="noopener noreferrer" href="' +
    esc(eventData.url) +
    '">Probar enlace del público ↗</a></section>';
}
function graph(run) {
  const samples = run.samples || [];
  if (samples.length < 2) return "";
  const start = samples[0].at,
    span = Math.max(0.01, samples.at(-1).at - start);
  const points = samples
    .map((p) =>
      [
        Math.round((600 * (p.at - start)) / span),
        75 - (70 * p.connected) / Math.max(1, run.peak),
      ].join(","),
    )
    .join(" ");
  return (
    '<p class="eyebrow">CONEXIONES DURANTE EL PASE</p><svg role="img" aria-label="Conexiones a lo largo del pase" viewBox="0 0 600 80" style="width:100%;max-height:140px" preserveAspectRatio="none"><polygon fill="#00f0ff14" points="0,80 ' +
    points +
    ' 600,80"/><polyline fill="none" stroke="#00d6ee" stroke-width="2" points="' +
    points +
    '"/></svg>'
  );
}
async function report(v, id) {
  const { runs, refund } = id
    ? await api("admin", { key, id, action: "report" })
    : await api("report");
  const stamp = (r, n) =>
    new Date(1000 * n).toLocaleString("es-ES", { timeZone: r.zone });
  v.innerHTML =
    '<section><div class="row"><h2>Informes por pase</h2><button id="refresh">Actualizar</button><button id="print">Imprimir / PDF</button></div><p>El recinto es el declarado al contratar. Las confirmaciones indican que el navegador procesó un fotograma en primer plano. Una confirmación ausente no demuestra que la pantalla fallara.</p>' +
    (refund ? "<p>Revisión de garantía · " + esc(refund.status) + "</p>" : "") +
    (runs.length ? "" : "Todavía no hay pases.") +
    "</section>" +
    runs
      .map(
        (
          r,
        ) => `<section><p class="eyebrow">${esc(r.mode)} / PASE ${r.id}</p><h2>${esc(r.venue)}</h2><p>${stamp(r, r.started)} — ${r.ended ? stamp(r, r.ended) : "En curso"} · ${esc(r.zone)}<br>${Math.round((r.ended || Date.now() / 1000) - r.started)} s · Pico de ${r.peak} ${r.peak === 1 ? "conexión" : "conexiones"} · ${esc(r.reason)}</p>
 ${graph(r)}
 ${r.alerts.map((a) => '<p style="color:#ffb1d5">' + stamp(r, a.at) + " · " + esc(a.reason) + "</p>").join("")}
 <div class="scroll"><table><thead><tr><th>Hora local</th><th>Efecto</th><th>Intervalo</th><th>Conexiones</th><th>Enviados</th><th>Confirmados</th></tr></thead><tbody>${r.cues.map((c, i) => `<tr><td>${stamp(r, c.at)}</td><td><i class="swatch" style="background:${esc(c.color)}"></i> ${effects[c.effect]}</td><td>${Math.max(0, (r.cues[i + 1]?.at || r.ended || Date.now() / 1000) - c.at).toFixed(1)} s</td><td>${c.connected ?? "—"}</td><td>${c.command ? c.sent : "Error"}</td><td>${c.shown}</td></tr>`).join("")}</tbody></table></div></section>`,
      )
      .join("");
  $("refresh").onclick = () => report(v, id);
  $("print").onclick = () => window.print();
}
async function orders(data = {}) {
  const { orders } = await api("admin", { key, ...data });
  app.innerHTML =
    title("OPERACIONES / LITE", "Reservas") +
    '<p>Pedidos pagados · ' + orders.filter(o => o.state === "paid").length +
    '</p><div id="reports"></div>' +
    orders
      .map(
        (
          o,
        ) => `<details><summary>${esc(o.date)} · ${esc(o.event)} · ${esc(o.state)} ${o.active ? " · EN SALA" : ""}</summary><p>${esc(o.email)} · ${o.sent ? "Correo enviado" : "Sin envío confirmado"}<br>${esc(o.hours)} · ${o.capacity} dispositivos · Pico ${o.peak}<br>Pago Stripe · ${esc(o.payment)}</p><button data-act="report">Informe</button>
 ${o.state === "paid" ? `<button data-act="send">Reenviar</button><button data-act="rotate">Renovar código</button><button data-act="cancel">Cancelar acceso sin reembolso</button><div class="row"><label>Fecha<input type="date" value="${esc(o.date)}"></label><label>Ampliación en horas<input type="number" value="0" min="0" max="24"></label><label>Aforo<input type="number" value="${o.capacity}"></label><button data-act="change">Modificar</button></div>` : ""}</details>`,
      )
      .join("");
  document.querySelectorAll("details").forEach((el, i) =>
    el.querySelectorAll("[data-act]").forEach(
      (b) =>
        (b.onclick = () => {
          const action = b.dataset.act,
            id = orders[i].id;
          if (action === "report") {
            scrollTo(0, 0);
            return report($("reports"), id);
          }
          if (!confirm(b.textContent + " · " + orders[i].event + "?")) return;
          const inputs = el.querySelectorAll("input");
          return orders({
            id,
            action,
            date: inputs[0].value,
            hours: +inputs[1].value,
            capacity: +inputs[2].value,
          });
        }),
    ),
  );
}
if (params.has("plan")) buy(params.get("plan"));
else login(params.has("admin"));
if (location.origin === "http://127.0.0.1:18480" && params.has("demo")) {
  history.replaceState(null, "", location.pathname);
  $("code").value = params.get("demo");
  $("access").requestSubmit();
  $("context").textContent = "DEMO LOCAL · SIN COBROS";
}
