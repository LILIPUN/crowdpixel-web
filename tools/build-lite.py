from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
LITE = ROOT / 'lite'

plans = [
    {
        'name': 'SALA',
        'label': 'Sala',
        'connections': '150',
        'effects': 6,
        'recommended': False,
        'description': 'Para eventos corporativos, bodas, entregas de premios y salas íntimas.',
        'items': [
            'Hasta 150 conexiones simultáneas (+10 % de margen suave)',
            '6 efectos sincronizados · 3 zonas',
            'Consola web, modo ensayo y guión de activación',
            'Informe PDF post-evento'
        ]
    },
    {
        'name': 'CLUB',
        'label': 'Club',
        'connections': '350',
        'effects': 8,
        'recommended': True,
        'description': 'Para fiestas de marca, clubes, convenciones y conciertos de medio formato.',
        'items': [
            'Hasta 350 conexiones simultáneas (+10 % de margen suave)',
            '8 efectos sincronizados · 3 zonas',
            'Consola web, modo ensayo y guión de activación',
            'Informe PDF post-evento'
        ]
    },
    {
        'name': 'STAGE',
        'label': 'Stage',
        'connections': '1.000',
        'effects': 10,
        'recommended': False,
        'description': 'Para auditorios, grandes galas, pabellones y festivales indoor.',
        'items': [
            'Hasta 1.000 conexiones simultáneas (+10 % de margen suave)',
            '10 efectos sincronizados · 3 zonas',
            'Consola web, modo ensayo y guión de activación',
            'Informe PDF post-evento'
        ]
    }
]

faqs = [
    (
        '¿Cómo entra el público?',
        'Escanean el QR con su móvil y entran en segundos, sin pulseras LED ni hardware.'
    ),
    (
        '¿Usa el flash de la cámara o la pantalla del móvil?',
        'Siempre el brillo de la pantalla. Así garantizamos color real, transiciones limpias y compatibilidad en iOS y Android sin pedir permisos de cámara.'
    ),
    (
        '¿Qué ocurre si la conexión del recinto falla o entra más gente en el pico?',
        'El sistema soporta microcortes de red sin romper la sincronía y cada plan de pago incluye un margen suave del +10 % sobre las conexiones contratadas.'
    ),
    (
        '¿Es seguro para personas fotosensibles?',
        'Los efectos incorporan un límite de frecuencia de 3 Hz. Este límite no garantiza que la experiencia sea apta para todas las personas fotosensibles.'
    ),
    (
        '¿Qué NO incluye CrowdPixel Lite?',
        'Lite está diseñado para montarse y operarse en minutos, por eso no incluye grabación de vídeo en directo, sincronización audio-reactiva ni editor de recintos. Si tu producción necesita esas funciones o supera las 1.000 conexiones, están en CrowdPixel Producido.'
    ),
    (
        '¿Hace falta un técnico de luces para lanzarlo?',
        'No. Cualquier persona de tu equipo lo maneja desde un ordenador o una tablet con la consola web, el modo ensayo y el guión de activación. Si prefieres delegar el disparo, puedes añadir un operador remoto de Dalston Labs.'
    )
]

PLAN_ICONS = {'SALA': '<span class="plan-icon" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="17" y="6" width="14" height="26" rx="3"/><path d="M21 27h6"/><path d="M11 20a13 13 0 0 0 0 8M37 20a13 13 0 0 1 0 8"/><path d="M14 40h20"/></svg></span>', 'CLUB': '<span class="plan-icon" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="24" r="6"/><path d="M24 4v6M24 38v6M4 24h6M38 24h6M10 10l4 4M34 34l4 4M38 10l-4 4M14 34l-4 4"/><circle cx="24" cy="24" r="14" stroke-dasharray="3 5"/></svg></span>', 'STAGE': '<span class="plan-icon" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 40h36"/><path d="M10 40V22l14-12 14 12v18"/><path d="M18 40V30h12v10"/><path d="M24 4v4M15 7l2 3M33 7l-2 3"/></svg></span>'}

plan_html = []
for p in plans:
    badge = '<span class="plan-badge">MÁS ELEGIDO</span>' if p['recommended'] else ''
    plan_html.append(
        f'<article class="plan {"recommended" if p["recommended"] else ""}">{badge}'
        f'{PLAN_ICONS[p["name"]]}'
        f'<h3>{p["name"]}</h3>'
        f'<p class="plan-connections"><strong>{p["connections"]}</strong><span>conexiones simultáneas</span></p>'
        f'<p class="plan-description">{escape(p["description"])}</p>'
        f'<ul>{"".join("<li>" + escape(x) + "</li>" for x in p["items"])}</ul>'
        f'<button class="button {"primary" if p["recommended"] else "outline"}" type="button" data-tariff="{p["name"]}">'
        f'Recibir tarifa de {p["label"]} <span aria-hidden="true">↗</span></button></article>'
    )

faq_html = []
for i, (q, a) in enumerate(faqs):
    faq_html.append(
        f'<details {"open" if i < 2 else ""}><summary>{escape(q)}<span aria-hidden="true">+</span></summary>'
        f'<div class="faq-answer"><p>{escape(a)}</p></div></details>'
    )

# Bespoke Neon Vector SVGs (Zero AI photos)
HERO_STAGE_SVG = """<svg viewBox="0 0 540 390" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustración vectorial de una matriz de móviles sincronizados en ondas de luz cian, violeta y magenta con código QR">
  <defs>
    <radialGradient id="hBg" cx="50%" cy="42%" r="65%">
      <stop offset="0%" stop-color="#1A1548"/>
      <stop offset="55%" stop-color="#0A0D24"/>
      <stop offset="100%" stop-color="#05060F"/>
    </radialGradient>
    <linearGradient id="beamCyan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00F0FF" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#00F0FF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beamPink" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FF2E93" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#FF2E93" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="waveLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00F0FF"/>
      <stop offset="50%" stop-color="#A855F7"/>
      <stop offset="100%" stop-color="#FF2E93"/>
    </linearGradient>
    <filter id="glowC" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="540" height="390" rx="18" fill="url(#hBg)"/>
  <!-- Stage light beams -->
  <polygon points="110,0 165,0 60,260 -10,260" fill="url(#beamCyan)"/>
  <polygon points="245,0 300,0 370,270 280,270" fill="url(#beamPink)"/>
  <polygon points="410,0 455,0 535,245 450,245" fill="url(#beamCyan)"/>
  <!-- Perspective horizon grid -->
  <g stroke="#00F0FF" stroke-opacity="0.14" stroke-width="1">
    <path d="M20 330 Q270 280 520 330"/>
    <path d="M0 365 Q270 315 540 365"/>
    <line x1="270" y1="215" x2="40" y2="390"/>
    <line x1="270" y1="215" x2="165" y2="390"/>
    <line x1="270" y1="215" x2="270" y2="390"/>
    <line x1="270" y1="215" x2="375" y2="390"/>
    <line x1="270" y1="215" x2="500" y2="390"/>
  </g>
  <!-- Sync wave arc -->
  <path d="M36 228 C120 162, 200 258, 286 196 C365 140, 435 215, 506 168" stroke="url(#waveLine)" stroke-width="3" stroke-linecap="round" filter="url(#glowC)"/>
  <!-- Matrix of glowing synchronized phones -->
  <g>
    <!-- Row 1 (back) -->
    <rect x="64" y="136" width="28" height="48" rx="6" fill="#00F0FF" fill-opacity="0.88" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="114" y="124" width="28" height="48" rx="6" fill="#38BDF8" fill-opacity="0.9" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="164" y="116" width="28" height="48" rx="6" fill="#A855F7" fill-opacity="0.92" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="214" y="112" width="28" height="48" rx="6" fill="#FF2E93" fill-opacity="0.92" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="264" y="114" width="28" height="48" rx="6" fill="#FF2E93" fill-opacity="0.9" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="314" y="120" width="28" height="48" rx="6" fill="#A855F7" fill-opacity="0.9" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="364" y="128" width="28" height="48" rx="6" fill="#00F0FF" fill-opacity="0.9" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <rect x="414" y="138" width="28" height="48" rx="6" fill="#00FF9D" fill-opacity="0.88" stroke="#FFFFFF" stroke-opacity="0.5"/>
    <!-- Row 2 (mid, larger) -->
    <rect x="44" y="210" width="38" height="66" rx="8" fill="#090D22" stroke="#00F0FF" stroke-width="2"/>
    <rect x="49" y="216" width="28" height="54" rx="5" fill="#00F0FF" filter="url(#glowC)"/>
    <rect x="104" y="198" width="38" height="66" rx="8" fill="#090D22" stroke="#67E8F9" stroke-width="2"/>
    <rect x="109" y="204" width="28" height="54" rx="5" fill="#38BDF8"/>
    <rect x="164" y="190" width="38" height="66" rx="8" fill="#090D22" stroke="#A855F7" stroke-width="2"/>
    <rect x="169" y="196" width="28" height="54" rx="5" fill="#A855F7"/>
    <rect x="224" y="186" width="38" height="66" rx="8" fill="#090D22" stroke="#FF2E93" stroke-width="2"/>
    <rect x="229" y="192" width="28" height="54" rx="5" fill="#FF2E93" filter="url(#glowC)"/>
    <rect x="284" y="190" width="38" height="66" rx="8" fill="#090D22" stroke="#FF2E93" stroke-width="2"/>
    <rect x="289" y="196" width="28" height="54" rx="5" fill="#EC4899"/>
    <rect x="344" y="198" width="38" height="66" rx="8" fill="#090D22" stroke="#00F0FF" stroke-width="2"/>
    <rect x="349" y="204" width="28" height="54" rx="5" fill="#00F0FF"/>
  </g>
  <!-- Floating Neon QR Card -->
  <g transform="translate(382, 232)">
    <rect width="134" height="134" rx="18" fill="#0B0F28" fill-opacity="0.94" stroke="#00F0FF" stroke-width="1.8"/>
    <g transform="translate(23, 13)" fill="#FFFFFF">
      <rect x="0" y="0" width="26" height="26" rx="4" fill="none" stroke="#00F0FF" stroke-width="3.5"/>
      <rect x="7" y="7" width="12" height="12" rx="2" fill="#00F0FF"/>
      <rect x="62" y="0" width="26" height="26" rx="4" fill="none" stroke="#00F0FF" stroke-width="3.5"/>
      <rect x="69" y="7" width="12" height="12" rx="2" fill="#00F0FF"/>
      <rect x="0" y="62" width="26" height="26" rx="4" fill="none" stroke="#FF2E93" stroke-width="3.5"/>
      <rect x="7" y="69" width="12" height="12" rx="2" fill="#FF2E93"/>
      <rect x="36" y="4" width="8" height="8" rx="1.5"/>
      <rect x="48" y="14" width="8" height="8" rx="1.5"/>
      <rect x="36" y="34" width="10" height="10" rx="2" fill="#00FF9D"/>
      <rect x="52" y="36" width="8" height="8" rx="1.5"/>
      <rect x="68" y="36" width="18" height="8" rx="1.5"/>
      <rect x="36" y="54" width="16" height="8" rx="1.5"/>
      <rect x="60" y="56" width="10" height="10" rx="2" fill="#A855F7"/>
      <rect x="76" y="56" width="10" height="28" rx="2"/>
      <rect x="38" y="72" width="28" height="10" rx="2" fill="#00F0FF"/>
    </g>
    <text x="67" y="119" text-anchor="middle" fill="#67E8F9" font-family="Montserrat, sans-serif" font-size="9" font-weight="800" letter-spacing="1.2">ESCANEA · SOLO QR</text>
  </g>
  <!-- Bottom status badge -->
  <rect x="24" y="318" width="206" height="46" rx="12" fill="#0B0F28" fill-opacity="0.92" stroke="#FFFFFF" stroke-opacity="0.14"/>
  <circle cx="44" cy="341" r="5" fill="#00FF9D"/>
  <text x="58" y="337" fill="#FFFFFF" font-family="Montserrat, sans-serif" font-size="10.5" font-weight="800">3 ZONAS SINCRONIZADAS</text>
  <text x="58" y="352" fill="#8E9BB8" font-family="Montserrat, sans-serif" font-size="9.5" font-weight="600">Consola web · Ordenador o tablet</text>
</svg>"""

MOMENT_WEDDING_SVG = """<svg viewBox="0 0 280 175" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="280" height="175" fill="#090B1C"/>
  <circle cx="140" cy="88" r="68" fill="#FF2E93" fill-opacity="0.14"/>
  <circle cx="140" cy="88" r="46" stroke="#FF2E93" stroke-opacity="0.55" stroke-width="1.5"/>
  <circle cx="140" cy="88" r="26" stroke="#F9A8D4" stroke-opacity="0.8" stroke-width="1.5"/>
  <g fill="#FDE047">
    <circle cx="52" cy="134" r="4"/><circle cx="78" cy="120" r="3.5"/><circle cx="104" cy="136" r="4.5"/>
    <circle cx="140" cy="128" r="5"/><circle cx="176" cy="136" r="4.5"/><circle cx="202" cy="120" r="3.5"/><circle cx="228" cy="134" r="4"/>
  </g>
  <rect x="128" y="66" width="24" height="42" rx="5" fill="#FF2E93" stroke="#FFFFFF" stroke-width="1.5"/>
</svg>"""

MOMENT_CONVENTION_SVG = """<svg viewBox="0 0 280 175" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="280" height="175" fill="#080C1F"/>
  <polygon points="85,0 135,0 75,175 15,175" fill="#00F0FF" fill-opacity="0.16"/>
  <polygon points="155,0 205,0 265,175 205,175" fill="#38BDF8" fill-opacity="0.16"/>
  <path d="M24 128 Q140 82 256 128" stroke="#00F0FF" stroke-width="2.5"/>
  <g fill="#00F0FF">
    <rect x="40" y="108" width="16" height="28" rx="3.5"/><rect x="74" y="96" width="16" height="28" rx="3.5"/>
    <rect x="108" y="88" width="16" height="28" rx="3.5"/><rect x="142" y="86" width="16" height="28" rx="3.5"/>
    <rect x="176" y="94" width="16" height="28" rx="3.5"/><rect x="210" y="106" width="16" height="28" rx="3.5"/>
  </g>
</svg>"""

MOMENT_CLUB_SVG = """<svg viewBox="0 0 280 175" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="280" height="175" fill="#0A071E"/>
  <polygon points="20,0 60,0 185,175 130,175" fill="#FF2E93" fill-opacity="0.22"/>
  <polygon points="220,0 260,0 150,175 95,175" fill="#00F0FF" fill-opacity="0.22"/>
  <g>
    <rect x="44" y="114" width="12" height="36" rx="4" fill="#00F0FF"/>
    <rect x="70" y="92" width="12" height="58" rx="4" fill="#38BDF8"/>
    <rect x="96" y="70" width="12" height="80" rx="4" fill="#A855F7"/>
    <rect x="122" y="54" width="12" height="96" rx="4" fill="#FF2E93"/>
    <rect x="148" y="66" width="12" height="84" rx="4" fill="#FF2E93"/>
    <rect x="174" y="84" width="12" height="66" rx="4" fill="#A855F7"/>
    <rect x="200" y="100" width="12" height="50" rx="4" fill="#00F0FF"/>
    <rect x="226" y="118" width="12" height="32" rx="4" fill="#00FF9D"/>
  </g>
</svg>"""

MOMENT_BRAND_SVG = """<svg viewBox="0 0 280 175" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="280" height="175" fill="#090A1E"/>
  <rect x="98" y="26" width="84" height="124" rx="16" fill="#131036" stroke="#00F0FF" stroke-width="2"/>
  <rect x="110" y="46" width="60" height="72" rx="10" fill="#FF2E93" fill-opacity="0.25" stroke="#FF2E93" stroke-width="1.5"/>
  <circle cx="140" cy="82" r="16" fill="#00F0FF"/>
  <circle cx="140" cy="82" r="24" stroke="#00F0FF" stroke-opacity="0.4" stroke-width="1.5"/>
  <rect x="34" y="62" width="38" height="64" rx="8" fill="#0D1128" stroke="#A855F7" stroke-opacity="0.65"/>
  <rect x="208" y="62" width="38" height="64" rx="8" fill="#0D1128" stroke="#A855F7" stroke-opacity="0.65"/>
</svg>"""

STEP_1_SVG = """<svg viewBox="0 0 320 124" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="s1scan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00F0FF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#00F0FF"/>
      <stop offset="100%" stop-color="#00F0FF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="320" height="124" fill="#060816"/>
  <!-- Pantalla principal con el QR proyectado -->
  <rect x="34" y="14" width="112" height="78" rx="8" fill="#0D122C" stroke="#00F0FF" stroke-width="1.8"/>
  <rect x="82" y="92" width="16" height="10" fill="#0D122C" stroke="#00F0FF" stroke-width="1.4"/>
  <path d="M68 106h44" stroke="#00F0FF" stroke-width="2" stroke-linecap="round"/>
  <g>
    <rect x="66" y="24" width="18" height="18" rx="3" stroke="#00F0FF" stroke-width="2.6"/>
    <rect x="72" y="30" width="6" height="6" rx="1" fill="#00F0FF"/>
    <rect x="96" y="24" width="18" height="18" rx="3" stroke="#00F0FF" stroke-width="2.6"/>
    <rect x="102" y="30" width="6" height="6" rx="1" fill="#00F0FF"/>
    <rect x="66" y="54" width="18" height="18" rx="3" stroke="#FF2E93" stroke-width="2.6"/>
    <rect x="72" y="60" width="6" height="6" rx="1" fill="#FF2E93"/>
    <rect x="90" y="48" width="6" height="6" rx="1" fill="#FFFFFF"/>
    <rect x="100" y="48" width="6" height="6" rx="1" fill="#00FF9D"/>
    <rect x="110" y="48" width="6" height="6" rx="1" fill="#FFFFFF"/>
    <rect x="90" y="58" width="6" height="6" rx="1" fill="#A855F7"/>
    <rect x="100" y="58" width="14" height="6" rx="1" fill="#FFFFFF"/>
    <rect x="90" y="68" width="10" height="6" rx="1" fill="#00F0FF"/>
    <rect x="106" y="68" width="8" height="6" rx="1" fill="#FFFFFF"/>
  </g>
  <!-- Haz de escaneo entre el móvil y la pantalla -->
  <path d="M150 50 L214 40 L214 78 L150 66 Z" fill="#00F0FF" fill-opacity="0.12"/>
  <path d="M150 58h64" stroke="url(#s1scan)" stroke-width="2" stroke-dasharray="4 4"/>
  <!-- Móvil del público escaneando -->
  <rect x="214" y="12" width="58" height="100" rx="11" fill="#090D22" stroke="#FF2E93" stroke-width="2"/>
  <rect x="234" y="17" width="18" height="3" rx="1.5" fill="#FF2E93" fill-opacity="0.7"/>
  <rect x="221" y="24" width="44" height="76" rx="5" fill="#0D122C"/>
  <g stroke="#00F0FF" stroke-width="2.4" stroke-linecap="round">
    <path d="M227 40v-8h8"/><path d="M251 32h8v8"/><path d="M259 84v8h-8"/><path d="M235 92h-8v-8"/>
  </g>
  <g fill="#FFFFFF" fill-opacity="0.9">
    <rect x="233" y="42" width="8" height="8" rx="1.5" fill="#00F0FF"/>
    <rect x="245" y="42" width="8" height="8" rx="1.5"/>
    <rect x="233" y="54" width="8" height="8" rx="1.5"/>
    <rect x="245" y="54" width="8" height="8" rx="1.5" fill="#FF2E93"/>
    <rect x="233" y="66" width="8" height="8" rx="1.5" fill="#A855F7"/>
    <rect x="245" y="66" width="8" height="8" rx="1.5"/>
  </g>
  <line x1="224" y1="62" x2="262" y2="62" stroke="#00FF9D" stroke-width="1.8"/>
  <!-- Cartel QR en mesa -->
  <rect x="284" y="62" width="24" height="30" rx="3" fill="#0D122C" stroke="#A855F7" stroke-width="1.6"/>
  <rect x="288" y="67" width="6" height="6" rx="1" stroke="#A855F7" stroke-width="1.4"/>
  <rect x="298" y="67" width="6" height="6" rx="1" stroke="#A855F7" stroke-width="1.4"/>
  <rect x="288" y="77" width="6" height="6" rx="1" fill="#A855F7"/>
  <rect x="297" y="78" width="7" height="5" rx="1" fill="#FFFFFF" fill-opacity="0.8"/>
  <path d="M296 92v10M290 102h12" stroke="#A855F7" stroke-width="1.6" stroke-linecap="round"/>
</svg>"""

STEP_2_SVG = """<svg viewBox="0 0 320 124" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="320" height="124" fill="#060816"/>
  <!-- Portátil con la consola web -->
  <rect x="52" y="12" width="216" height="90" rx="8" fill="#0D122C" stroke="#A855F7" stroke-width="1.8"/>
  <path d="M36 106h248l-8 8H44z" fill="#0D122C" stroke="#A855F7" stroke-width="1.6" stroke-linejoin="round"/>
  <circle cx="60" cy="19" r="2" fill="#FF2E93"/><circle cx="67" cy="19" r="2" fill="#FDE047"/><circle cx="74" cy="19" r="2" fill="#00FF9D"/>
  <path d="M84 19h60" stroke="#A855F7" stroke-opacity="0.5" stroke-width="2" stroke-linecap="round"/>
  <line x1="52" y1="25" x2="268" y2="25" stroke="#A855F7" stroke-opacity="0.35"/>
  <!-- Tres zonas -->
  <rect x="60" y="32" width="44" height="14" rx="4" fill="#00F0FF" fill-opacity="0.22" stroke="#00F0FF" stroke-width="1.2"/>
  <rect x="108" y="32" width="44" height="14" rx="4" fill="#A855F7" fill-opacity="0.25" stroke="#A855F7" stroke-width="1.2"/>
  <rect x="156" y="32" width="44" height="14" rx="4" fill="#FF2E93" fill-opacity="0.25" stroke="#FF2E93" stroke-width="1.2"/>
  <text x="82" y="42.5" text-anchor="middle" fill="#67E8F9" font-family="Montserrat, sans-serif" font-size="7.5" font-weight="800">Z1</text>
  <text x="130" y="42.5" text-anchor="middle" fill="#C4B5FD" font-family="Montserrat, sans-serif" font-size="7.5" font-weight="800">Z2</text>
  <text x="178" y="42.5" text-anchor="middle" fill="#F9A8D4" font-family="Montserrat, sans-serif" font-size="7.5" font-weight="800">Z3</text>
  <!-- Deslizadores -->
  <g stroke-linecap="round">
    <line x1="62" y1="60" x2="140" y2="60" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="3"/>
    <line x1="62" y1="60" x2="112" y2="60" stroke="#00F0FF" stroke-width="3"/>
    <circle cx="112" cy="60" r="5" fill="#060816" stroke="#00F0FF" stroke-width="2.2"/>
    <line x1="62" y1="76" x2="140" y2="76" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="3"/>
    <line x1="62" y1="76" x2="90" y2="76" stroke="#A855F7" stroke-width="3"/>
    <circle cx="90" cy="76" r="5" fill="#060816" stroke="#A855F7" stroke-width="2.2"/>
    <line x1="62" y1="92" x2="140" y2="92" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="3"/>
    <line x1="62" y1="92" x2="126" y2="92" stroke="#FF2E93" stroke-width="3"/>
    <circle cx="126" cy="92" r="5" fill="#060816" stroke="#FF2E93" stroke-width="2.2"/>
  </g>
  <!-- Botones de efectos -->
  <rect x="154" y="53" width="22" height="18" rx="4" fill="#00F0FF" fill-opacity="0.85"/>
  <rect x="181" y="53" width="22" height="18" rx="4" fill="#A855F7" fill-opacity="0.55" stroke="#A855F7"/>
  <rect x="154" y="76" width="22" height="18" rx="4" fill="#FF2E93" fill-opacity="0.55" stroke="#FF2E93"/>
  <rect x="181" y="76" width="22" height="18" rx="4" fill="#00FF9D" fill-opacity="0.45" stroke="#00FF9D"/>
  <!-- Botón de disparo / ensayo -->
  <circle cx="236" cy="66" r="20" stroke="#FF2E93" stroke-opacity="0.35" stroke-width="1.5"/>
  <circle cx="236" cy="66" r="15" fill="#FF2E93" fill-opacity="0.9"/>
  <polygon points="231,58 245,66 231,74" fill="#FFFFFF"/>
  <rect x="214" y="90" width="44" height="8" rx="4" fill="#00F0FF" fill-opacity="0.18" stroke="#00F0FF" stroke-width="1"/>
  <text x="236" y="96.3" text-anchor="middle" fill="#67E8F9" font-family="Montserrat, sans-serif" font-size="5.6" font-weight="800" letter-spacing="0.6">ENSAYO</text>
</svg>"""

STEP_3_SVG = """<svg viewBox="0 0 320 124" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="s3wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00F0FF"/>
      <stop offset="50%" stop-color="#A855F7"/>
      <stop offset="100%" stop-color="#FF2E93"/>
    </linearGradient>
  </defs>
  <rect width="320" height="124" fill="#060816"/>
  <!-- Ondas de luz sincronizadas -->
  <path d="M14 30 Q60 8 106 30 T198 30 T290 30" stroke="url(#s3wave)" stroke-width="2" stroke-opacity="0.55" stroke-linecap="round"/>
  <path d="M14 108 Q60 120 106 108 T198 108 T290 108" stroke="url(#s3wave)" stroke-width="2" stroke-opacity="0.4" stroke-linecap="round"/>
  <g stroke="#00F0FF" stroke-opacity="0.5" stroke-width="1.6" stroke-linecap="round" fill="none">
    <path d="M40 50a22 22 0 0 0 0 26"/><path d="M32 44a32 32 0 0 0 0 38"/>
    <path d="M280 50a22 22 0 0 1 0 26"/><path d="M288 44a32 32 0 0 1 0 38"/>
  </g>
  <!-- Móviles sincronizados emitiendo luz -->
  <g>
    <rect x="52" y="44" width="30" height="52" rx="6" fill="#090D22" stroke="#00F0FF" stroke-width="1.8"/>
    <rect x="56" y="49" width="22" height="42" rx="3.5" fill="#00F0FF"/>
    <rect x="90" y="36" width="32" height="60" rx="6.5" fill="#090D22" stroke="#38BDF8" stroke-width="1.8"/>
    <rect x="94.5" y="41" width="23" height="50" rx="4" fill="#38BDF8"/>
    <rect x="130" y="30" width="34" height="66" rx="7" fill="#090D22" stroke="#A855F7" stroke-width="1.8"/>
    <rect x="134.5" y="35" width="25" height="56" rx="4" fill="#A855F7"/>
    <rect x="172" y="36" width="32" height="60" rx="6.5" fill="#090D22" stroke="#FF2E93" stroke-width="1.8"/>
    <rect x="176.5" y="41" width="23" height="50" rx="4" fill="#FF2E93"/>
    <rect x="212" y="44" width="30" height="52" rx="6" fill="#090D22" stroke="#00FF9D" stroke-width="1.8"/>
    <rect x="216" y="49" width="22" height="42" rx="3.5" fill="#00FF9D" fill-opacity="0.9"/>
  </g>
  <!-- Destellos -->
  <g fill="#FFFFFF">
    <path d="M147 8l2.2 5.4 5.4 2.2-5.4 2.2-2.2 5.4-2.2-5.4-5.4-2.2 5.4-2.2z"/>
    <path d="M104 18l1.5 3.6 3.6 1.5-3.6 1.5-1.5 3.6-1.5-3.6-3.6-1.5 3.6-1.5z" fill-opacity="0.85"/>
    <path d="M192 16l1.5 3.6 3.6 1.5-3.6 1.5-1.5 3.6-1.5-3.6-3.6-1.5 3.6-1.5z" fill-opacity="0.85"/>
  </g>
  <g stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="1.4" stroke-linecap="round">
    <path d="M66 30v-6M60 27h12" transform="translate(0 4)"/>
    <path d="M228 34v-6M222 31h12"/>
  </g>
  <!-- Pulso de sincronía común -->
  <path d="M118 100h84" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="2"/>
  <circle cx="160" cy="100" r="3.5" fill="#00FF9D"/>
  <circle cx="140" cy="100" r="2.2" fill="#00F0FF"/><circle cx="180" cy="100" r="2.2" fill="#FF2E93"/>
</svg>"""

CLOSING_HORIZON_SVG = """<svg viewBox="0 0 1440 480" fill="none" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none" aria-hidden="true">
  <defs>
    <linearGradient id="cBeam1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00F0FF" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#00F0FF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cBeam2" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FF2E93" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#FF2E93" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <polygon points="220,0 320,0 120,480 -40,480" fill="url(#cBeam1)"/>
  <polygon points="620,0 720,0 840,480 680,480" fill="url(#cBeam2)"/>
  <polygon points="1120,0 1220,0 1480,480 1320,480" fill="url(#cBeam1)"/>
  <path d="M0 390 Q720 310 1440 390" stroke="#00F0FF" stroke-opacity="0.25" stroke-width="1.5"/>
  <path d="M0 435 Q720 355 1440 435" stroke="#FF2E93" stroke-opacity="0.22" stroke-width="1.5"/>
  <circle cx="720" cy="240" r="180" stroke="#00F0FF" stroke-opacity="0.16" stroke-width="1.2"/>
  <circle cx="720" cy="240" r="115" stroke="#FF2E93" stroke-opacity="0.2" stroke-width="1.2"/>
</svg>"""

html = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="alternate" hreflang="es" href="https://crowdpixel.es/lite/"><link rel="alternate" hreflang="en" href="https://crowdpixel.es/lite/en/"><link rel="alternate" hreflang="x-default" href="https://crowdpixel.es/lite/"><link rel="canonical" href="https://crowdpixel.es/lite/"><meta property="og:type" content="website"><meta property="og:locale" content="es_ES"><meta property="og:title" content="CrowdPixel Lite · Luz sincronizada para tu evento"><meta property="og:description" content="Convierte los móviles de tu público en un show de luz. Descubre CrowdPixel Lite para eventos, salas y marcas."><meta property="og:url" content="https://crowdpixel.es/lite/"><meta property="og:image" content="https://crowdpixel.es/lite/assets/hero-crowd-phones.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="description" content="CrowdPixel Lite: show de luz sincronizado en los móviles del público en modelo autoservicio, desde cualquier ordenador o tablet."><meta name="theme-color" content="#05060F"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%2305060F'/%3E%3Cpath d='M8 8l16 16M24 8L8 24' stroke='%2300F0FF' stroke-width='3.5' stroke-linecap='round'/%3E%3C/svg%3E"><title>CrowdPixel Lite · Autoservicio para eventos y salas</title><link rel="stylesheet" href="assets/fonts.css"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="brand-home.css"><link rel="stylesheet" href="lite-brand.css?v=lite-brand-3"></head>
<body><a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="https://crowdpixel.es/" aria-label="CrowdPixel, página principal"><span class="cp-lite-wordmark" role="img" aria-label="CrowdPixel Lite"><span class="cp-official-logo"><img src="/lite/assets/crowdpixel-official.png" alt="" width="1672" height="941"></span><b>LITE</b></span></a><nav id="main-nav" aria-label="Menú principal"><a href="#como-funciona">Cómo funciona</a><a href="#planes">Planes</a><a href="#preguntas">Preguntas</a></nav><button class="button primary header-cta" type="button" data-register>Demo gratis <span aria-hidden="true">↗</span></button><nav class="language-switch" aria-label="Language"><a class="language-link" href="/lite/" lang="es" hreflang="es" aria-current="page" aria-label="Español">ES</a><a class="language-link" href="/lite/en/" lang="en" hreflang="en" aria-label="English">EN</a></nav><button class="menu-toggle" type="button" aria-label="Abrir menú" aria-expanded="false" aria-controls="main-nav"><span></span><span></span></button></div></header>
<main id="contenido">
<section class="hero" aria-labelledby="hero-title"><div class="hero-backdrop" aria-hidden="true"></div><div class="container hero-grid"><div class="hero-content"><p class="eyebrow"><span></span> CROWDPIXEL LITE · AUTOSERVICIO PARA EVENTOS Y SALAS</p><h1 id="hero-title"><span>¿Tienes un evento</span> <em>de menos de 1.000 personas?</em></h1><p class="hero-description">CrowdPixel Lite es para ti: crea el momento del que todo el mundo hablará solo con un QR. Show de luz sincronizado en los móviles del público en modelo autoservicio: sencillo, económico y listo en minutos desde cualquier ordenador o tablet.</p><div class="actions"><button class="button primary large" type="button" data-register>Probar la Demo gratis <span aria-hidden="true">↗</span></button><button class="button glass large" type="button" data-tariff="SALA">Solicitar tarifas <span aria-hidden="true">↗</span></button></div></div></div></section>

<div class="benefit-strip"><div class="container"><span>Listo en minutos.</span><span>Sin pulseras LED.</span><span>Sin mesa DMX.</span><span class="powered">POWERED BY <b>DALSTON LABS</b></span></div></div>

<div class="video-showcase" id="experiencia" role="region" aria-labelledby="video-title"><div class="container"><div class="video-header"><h2 id="video-title">Así vibra una sala cuando <em>cada móvil es un píxel.</em></h2></div><div class="video-frame"><video id="experience-video" controls preload="metadata" playsinline poster="assets/crowdpixel-video-poster.jpg"><source src="assets/crowdpixel-experience.mp4" type="video/mp4">Tu navegador no soporta la reproducción de vídeo HTML5.</video><button id="video-play-btn" class="video-play-overlay" type="button" aria-label="Reproducir el vídeo de CrowdPixel Lite"><span class="play-circle" aria-hidden="true"><svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor"><polygon points="6,4 20,12 6,20"/></svg></span><span class="play-label">Ver vídeo · 0:35</span></button></div></div></div>

<section class="section demo-section" id="demo"><div class="container"><p class="eyebrow">02 / DEMO DE MESA</p><h2 class="wide-title">¿Quieres probarlo en la reunión<br><em>antes del evento?</em></h2><div class="demo-layout"><div class="demo-copy"><p class="section-intro">Pon cinco móviles sobre la mesa y dispara un efecto desde tu portátil. En diez segundos tu cliente entiende exactamente qué va a pasar cuando sean cientos de personas en el recinto. La demo de CrowdPixel es gratuita y permanente. Cárgala con su logo o el tuyo y sus colores y enseña el momento en vivo, sin vídeos ni promesas.</p><button class="button primary large" type="button" data-register>Crear mi Demo gratuita <span aria-hidden="true">↗</span></button></div><div id="table-demo-card" class="table-demo-card" data-mode="cyan"><div class="table-demo-header"><span>SIMULADOR · 5 MÓVILES EN REUNIÓN</span><span class="sync-pill"><i aria-hidden="true"></i> DEMO EN VIVO</span></div><div class="table-surface"><div class="table-phones" aria-label="Cinco teléfonos sincronizados sobre una mesa"><div class="mini-phone"><div class="mini-phone-screen" style="--i:0"><b>Z1</b></div></div><div class="mini-phone"><div class="mini-phone-screen" style="--i:1"><b>Z1</b></div></div><div class="mini-phone"><div class="mini-phone-screen" style="--i:2"><b>SYNC</b></div></div><div class="mini-phone"><div class="mini-phone-screen" style="--i:3"><b>Z1</b></div></div><div class="mini-phone"><div class="mini-phone-screen" style="--i:4"><b>Z1</b></div></div></div></div><div class="table-controls"><span>Prueba un efecto:</span><div class="demo-mode-buttons"><button class="mode-btn is-active" type="button" data-mode="cyan" aria-pressed="true">Ola Cian</button><button class="mode-btn" type="button" data-mode="magenta" aria-pressed="false">Pulso Magenta</button><button class="mode-btn" type="button" data-mode="stadium" aria-pressed="false">Estadio Neón</button></div></div></div></div><div class="moments-strip" aria-label="Posibles momentos de activación"><div class="moment"><div class="moment-art"><img src="assets/momento-1-boda.jpg" alt="Ilustración: el baile de los novios, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>Bodas</span><p>Los invitados levantan el móvil y la pista entera brilla a la vez.</p></div><div class="moment"><div class="moment-art"><img src="assets/momento-2-convencion.jpg" alt="Ilustración: la fiesta de la convención, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>Eventos B2B</span><p>Toda la convención enciende sus pantallas en el mismo instante.</p></div><div class="moment"><div class="moment-art"><img src="assets/momento-3-sala.jpg" alt="Ilustración: el momento de la sala, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>Salas de eventos / Fiestas</span><p>El DJ lanza el efecto y la sala responde como una sola ola de luz.</p></div><div class="moment"><div class="moment-art"><img src="assets/momento-4-marca.jpg" alt="Ilustración: la activación de marca, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>La activación de marca</span><p>El público tiñe el lanzamiento con el color de tu marca.</p></div><div class="moment"><div class="moment-art"><img src="assets/momento-5-premios.jpg" alt="Ilustración: la entrega de premios, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>La entrega de premios</span><p>Sube el trofeo y la gala entera se ilumina desde cada mesa.</p></div><div class="moment"><div class="moment-art"><img src="assets/momento-6-concierto.jpg" alt="Ilustración: el concierto íntimo, con el público levantando móviles iluminados" width="960" height="540" loading="lazy" decoding="async"></div><span>Conciertos</span><p>El público acompaña a la banda con un mar de luces al ritmo.</p></div></div></div></section>

<section class="section workflow" id="como-funciona"><div class="container"><p class="eyebrow">03 / CÓMO FUNCIONA</p><h2 class="wide-title">Tres pasos.<br><em>Cero cajas, cero cables, cero instalaciones.</em></h2><ol class="three-steps"><li><div class="step-visual">{STEP_1_SVG}</div><span>01</span><h3>Proyecta el QR</h3><p>Ponlo en la pantalla principal, en las mesas o en la entrada. El público escanea el QR y entra en segundos, sin pulseras LED ni mesa DMX.</p></li><li><div class="step-visual">{STEP_2_SVG}</div><span>02</span><h3>Ensaya antes de abrir puertas</h3><p>Desde la consola web —en tu ordenador o tablet— eliges los efectos, divides el recinto hasta en tres zonas y pruebas la secuencia completa en modo ensayo antes de que llegue nadie.</p></li><li><div class="step-visual">{STEP_3_SVG}</div><span>03</span><h3>Dispara el momento</h3><p>Cuando cae el tema, entra el ponente o arranca el brindis, pulsas un botón. Todas las pantallas se encienden al unísono con el brillo al máximo y la sala entera respira en un solo color.</p></li></ol></div></section>

<section class="section differential" id="patrocinio"><div class="container"><p class="eyebrow">04 / DIFERENCIAL Y PATROCINIO</p><h2 class="wide-title">Pensado para el directo real,<br><em>no para ensayos perfectos.</em></h2><div class="differential-grid"><article class="technical-card"><p class="eyebrow">DIRECTO</p><ul class="benefit-list"><li><strong>Brillo de pantalla, no flash de cámara:</strong> Color intenso, cobertura uniforme en cualquier móvil y cero bloqueos por permisos de cámara.</li><li><strong>A prueba de microcortes:</strong> Si la red del recinto pestañea, el show aguanta. El sistema absorbe microcortes y mantiene las pantallas sincronizadas.</li><li><strong>Seguridad visual y margen real:</strong> Todos los efectos respetan el límite de frecuencia de 3 Hz y cada plan de pago incluye un margen suave del +10 % sobre las conexiones contratadas para cubrir picos de entrada.</li><li><strong>Guión de activación incluido:</strong> No te dejamos solo con un QR. Te entregamos el guión probado para anunciar el momento en sala y hacer que las manos suban a la primera.</li></ul></article><article class="sponsor-card"><p class="eyebrow">PATROCINIO</p><h3>Un soporte que tus patrocinadores<br>ven en todas las manos.</h3><p class="sponsor-body">Tiñe el recinto con los colores de una marca justo en el momento clave y demuestra el impacto al día siguiente. Al cerrar el evento descargas un informe PDF con los datos reales de conexión, listo para entregar a patrocinadores y clientes.</p><div class="sponsor-visual"><div class="sponsor-phone" role="img" aria-label="Teléfono móvil con la pantalla iluminada mostrando «Este momento con tu marca»">
<i class="phone-notch" aria-hidden="true"></i>
<div class="phone-screen">
<small>ESTE MOMENTO CON</small>
<strong>TU<br>MARCA</strong>
<span>Concepto visual</span>
</div>
<i class="phone-home" aria-hidden="true"></i>
</div>
</div>
</article></div></div></section>

<section class="section pricing" id="planes"><div class="container"><p class="eyebrow">05 / PLANES</p><h2 class="wide-title">Elige la escala de tu evento.<br><em>El resto ya está montado.</em></h2><div class="demo-band"><span class="demo-icon" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="10" width="36" height="24" rx="3"/><path d="M18 40h12M24 34v6"/><rect x="20" y="15" width="8" height="14" rx="1.8"/><path d="M12 18v8M36 18v8"/></svg></span><div><span class="pill">DEMO · GRATIS</span><h3>Para enseñar el efecto en vivo en tus reuniones comerciales.</h3><p>Hasta 5 conexiones simultáneas · 3 efectos sincronizados · 1 zona · Logo y colores del cliente · Acceso permanente.</p></div><button class="button primary" type="button" data-register>Activar Demo gratis <span aria-hidden="true">↗</span></button></div><div class="plans">PLANS</div><div class="produced-band"><div><span class="eyebrow">PRODUCIDO · +1.000 CONEXIONES · A MEDIDA</span><h3>¿Más de 1.000 personas o una producción a medida?</h3><p>Cuando el recinto pide precisión de gran formato, entra el equipo de Dalston Labs: sincronización audio-reactiva, editor de recintos, marca blanca completa y operador de Dalston Labs en sala.</p></div><button class="button outline" type="button" data-produced>Hablar con producción <span aria-hidden="true">↗</span></button></div>
<div class="addons-heading"><p class="eyebrow">ADD-ONS</p><h3>Amplía cualquier <em>plan.</em></h3></div><div class="addons-grid"><article><span class="addon-icon" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="10" y="7" width="44" height="28" rx="4"/><path d="M26 41h12M32 35v6"/><path d="M6 41h52"/>
<rect x="24" y="13" width="16" height="10" rx="2" fill="currentColor" fill-opacity="0.25"/><path d="M27 18h10"/>
<path d="M15 13v4M15 13h4M49 13v4M49 13h-4"/>
<rect x="9" y="46" width="8" height="13" rx="2"/><rect x="21" y="44" width="8" height="15" rx="2" fill="currentColor" fill-opacity="0.22"/><rect x="35" y="44" width="8" height="15" rx="2" fill="currentColor" fill-opacity="0.22"/><rect x="47" y="46" width="8" height="13" rx="2"/>
<path d="M12 49h2M50 49h2"/></svg></span><span>01 / PATROCINIO</span><h4>Módulo de patrocinio</h4><p>Presencia de marca en la pantalla de entrada y cierre, lista para comercializar como activo del evento.</p><button class="button outline addon-cta" type="button" data-tariff="SALA">Obtener tarifa <span aria-hidden="true">↗</span></button></article><article><span class="addon-icon" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M32 5l21 8v15c0 12-9 21-21 26C20 49 11 40 11 28V13z"/>
<path d="M32 17l3.6 7.4 8.1 1.1-5.9 5.7 1.4 8.1L32 35.5l-7.2 3.8 1.4-8.1-5.9-5.7 8.1-1.1z" fill="currentColor" fill-opacity="0.22"/>
<path d="M17 14l11-4.2M47 14l-4-1.6"/>
<path d="M52 44l1.4 3.2 3.2 1.4-3.2 1.4-1.4 3.2-1.4-3.2-3.2-1.4 3.2-1.4z"/></svg></span><span>02 / IDENTIDAD</span><h4>Marca blanca</h4><p>Tu identidad visual al frente de toda la experiencia, sin rastro de CrowdPixel.</p><button class="button outline addon-cta" type="button" data-tariff="SALA">Obtener tarifa <span aria-hidden="true">↗</span></button></article><article><span class="addon-icon" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 50h52"/><path d="M12 50v-4M24 50v-4M36 50v-4M48 50v-4"/>
<path d="M6 32c5-16 9-16 13 0s8 16 13 0 8-16 13 0 8 16 13 0" />
<circle cx="6" cy="32" r="2.4" fill="currentColor"/><circle cx="58" cy="32" r="2.4" fill="currentColor"/>
<path d="M44 6v10M44 6l8 2v4"/><circle cx="42" cy="17" r="2.4"/><circle cx="50" cy="15" r="2.4"/>
<path d="M14 8l1.3 3 3 1.3-3 1.3-1.3 3-1.3-3-3-1.3 3-1.3z"/></svg></span><span>03 / CREATIVIDAD</span><h4>Show a medida</h4><p>Coreografía de luz y tiempos diseñados para tu música, tu escaleta o tu momento estrella.</p><button class="button outline addon-cta" type="button" data-tariff="SALA">Obtener tarifa <span aria-hidden="true">↗</span></button></article><article><span class="addon-icon" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="22" cy="17" r="6"/><path d="M11 34c0-6.5 5-10 11-10s11 3.5 11 10"/>
<path d="M12 18a10 10 0 0 1 20 0"/><rect x="9" y="16" width="5" height="8" rx="2" fill="currentColor" fill-opacity="0.3"/><rect x="30" y="16" width="5" height="8" rx="2" fill="currentColor" fill-opacity="0.3"/>
<path d="M33 23c3 1 4 3 4 5"/>
<rect x="36" y="30" width="23" height="26" rx="3"/><path d="M41 36v14M47.5 36v14M54 36v14"/>
<circle cx="41" cy="44" r="2" fill="currentColor"/><circle cx="47.5" cy="40" r="2" fill="currentColor"/><circle cx="54" cy="46" r="2" fill="currentColor"/>
<path d="M6 56h52"/></svg></span><span>04 / OPERACIÓN</span><h4>Operador remoto</h4><p>Un técnico de Dalston Labs dispara el show en directo a distancia mientras tú diriges la sala.</p><button class="button outline addon-cta" type="button" data-tariff="SALA">Obtener tarifa <span aria-hidden="true">↗</span></button></article></div></div></section>

<section class="section faq-section" id="preguntas"><div class="container"><p class="eyebrow">06 / PREGUNTAS FRECUENTES</p><h2 class="wide-title">Lo que necesitas saber<br><em>antes de llevarlo a tu próximo evento.</em></h2><div class="faq-list">FAQS</div></div></section>

<section class="closing" id="empieza"><div class="closing-horizon" aria-hidden="true">{CLOSING_HORIZON_SVG}</div><div class="container"><p class="eyebrow">07 / TU PRÓXIMO EVENTO</p><h2>La próxima vez que bajen las luces,<br><em>convierte al público en parte del show.</em></h2><p>Prueba el efecto hoy mismo sobre tu mesa o recibe las tarifas y llévalo a tu próximo evento.</p><div class="actions"><button class="button primary large" type="button" data-register>Probar la Demo gratis <span aria-hidden="true">↗</span></button><button class="button glass large" type="button" data-tariff="SALA">Solicitar tarifas <span aria-hidden="true">↗</span></button></div>
<div class="contact-block" id="contacto">
<p class="contact-lead">¿Prefieres contarnos tu evento? Escríbenos y te respondemos.</p>
<form class="contact-form" id="contact-form">
<div class="field"><label for="cf-nombre">Nombre</label><input id="cf-nombre" name="nombre" type="text" required maxlength="120" autocomplete="name" placeholder="Tu nombre"></div>
<div class="field"><label for="cf-email">Email</label><input id="cf-email" name="email" type="email" required maxlength="254" autocomplete="email" placeholder="tu@email.com"></div>
<div class="field"><label for="cf-empresa">Empresa / tipo de evento</label><input id="cf-empresa" name="empresa" type="text" maxlength="160" autocomplete="organization" placeholder="Empresa, agencia o tipo de evento"></div>
<div class="field"><label for="cf-telefono">Teléfono (opcional)</label><input id="cf-telefono" name="telefono" type="tel" maxlength="40" autocomplete="tel" placeholder="600 000 000"></div>
<div class="field full"><label for="cf-mensaje">Cuéntanos tu evento</label><textarea id="cf-mensaje" name="mensaje" required maxlength="2000" placeholder="Tipo de evento, fecha, aforo aproximado, qué quieres conseguir…"></textarea></div>
<label class="privacy-check"><input type="checkbox" name="privacyAccepted" required> <span>He leído la <a href="/lite/privacidad.html" target="_blank" rel="noopener">información de privacidad</a>. Usaremos tus datos para responder a esta solicitud.</span></label><div class="lead-honeypot" aria-hidden="true"><label>Dejar vacío<input name="website" tabindex="-1" autocomplete="off"></label></div><div class="form-submit full"><button type="submit" class="button primary large">Enviar mensaje <span aria-hidden="true">↗</span></button></div>

<p id="contact-status" class="form-status full" role="status" aria-live="polite"></p>
</form>
</div>
</div></section>
</main>
<footer class="site-footer"><div class="container"><div class="footer-top"><div><a class="brand" href="https://crowdpixel.es/" aria-label="Volver a CrowdPixel"><span class="cp-lite-wordmark" role="img" aria-label="CrowdPixel Lite"><span class="cp-official-logo"><img src="/lite/assets/crowdpixel-official.png" alt="" width="1672" height="941"></span><b>LITE</b></span></a><p>Tú produces el evento.<br>Nosotros ponemos la tecnología.</p></div><div><h3>CrowdPixel Lite</h3><a href="#como-funciona">Cómo funciona</a><a href="#planes">Planes</a><a href="#preguntas">Preguntas</a></div><div><h3>Hablemos</h3><a href="mailto:info@dalstonlabs.es">info@dalstonlabs.es</a><a href="https://crowdpixel.es/">crowdpixel.es ↗</a><a href="https://www.dalstonlabs.es/">Dalston Labs ↗</a></div></div><div class="footer-bottom"><span>© CrowdPixel · Powered by Dalston Labs</span></div></div></footer>
<div class="mobile-sticky"><button class="button primary" type="button" data-register>Probar la Demo gratis <span aria-hidden="true">↗</span></button><a href="#planes">Planes <span aria-hidden="true">↑</span></a></div>

<dialog id="tarifa" aria-labelledby="tarifa-title"><button class="close-dialog" type="button" aria-label="Cerrar ventana">×</button><p class="eyebrow">TARIFAS CROWDPIXEL LITE</p><h2 id="tarifa-title">Tu próximo evento.<br><em>Empieza aquí.</em></h2><p>Selecciona tu plan y recibe la información en tu correo.</p><form id="tarifa-form"><label for="lead-name">Nombre<input id="lead-name" name="nombre" type="text" maxlength="120" autocomplete="given-name"></label><label for="lead-email">Email profesional<input id="lead-email" name="email" type="email" required maxlength="254" autocomplete="email" placeholder="nombre@tuempresa.com"></label><label for="lead-company">Tipo de empresa<select id="lead-company" name="companyType"><option value="">Selecciona tu tipo de empresa</option><option>Agencia de eventos</option><option>Productora</option><option>Sala o club</option><option>Wedding / Corporate planner</option><option>Marca</option><option>Otro</option></select></label><label for="lead-plan">Plan<select id="lead-plan" name="plan"><option value="DEMO">Demo gratis · 5 móviles</option><option value="SALA">Sala</option><option value="CLUB">Club</option><option value="STAGE">Stage</option><option value="PRODUCIDO">Producido</option></select></label><label class="privacy-check"><input type="checkbox" name="privacyAccepted" required> <span>He leído la <a href="/lite/privacidad.html" target="_blank" rel="noopener">información de privacidad</a>. Usaremos tus datos para responder a esta solicitud.</span></label><div class="lead-honeypot" aria-hidden="true"><label>Dejar vacío<input name="website" tabindex="-1" autocomplete="off"></label></div><button class="button primary submit-tariff" type="submit">Recibir información <span aria-hidden="true">↗</span></button><p id="tarifa-status" role="status" class="form-status" aria-live="polite"></p></form></dialog>
<dialog id="registro" aria-labelledby="registro-title"><button class="close-dialog" type="button" aria-label="Cerrar ventana">×</button><p class="eyebrow">DEMO GRATIS</p><h2 id="registro-title">Cinco móviles.<br><em>Tu próxima reunión.</em></h2><p>Presenta el efecto con el logo y los colores de tu cliente.</p><a class="button primary" href="mailto:info@dalstonlabs.es?subject=Acceso%20Demo%20CrowdPixel%20Lite">Solicitar acceso a la Demo <span aria-hidden="true">↗</span></a></dialog>
<dialog id="producido-dialog" aria-labelledby="producido-title"><button class="close-dialog" type="button" aria-label="Cerrar ventana">×</button><p class="eyebrow">PRODUCIDO · A MEDIDA</p><h2 id="producido-title">Hablemos de<br><em>tu producción.</em></h2><p>Cuando el recinto pide precisión de gran formato, entra el equipo de Dalston Labs: sincronización audio-reactiva, editor de recintos, marca blanca completa y operador de Dalston Labs en sala.</p><a class="button primary" href="mailto:info@dalstonlabs.es?subject=Propuesta%20CrowdPixel%20Producido">Hablar con producción <span aria-hidden="true">↗</span></a></dialog>
<script src="integration.js"></script><script src="app.js"></script><script defer src="payment-result.js?v=lite-brand-3"></script></body></html>'''

html = html.replace('PLANS', ''.join(plan_html)).replace('FAQS', ''.join(faq_html))
for asset in ['style.css', 'brand-home.css', 'assets/fonts.css', 'app.js', 'integration.js']:
    version = (LITE / asset).stat().st_mtime_ns
    html = html.replace(f'="{asset}"', f'="{asset}?v={version}"')
(LITE / 'index.html').write_text(html)
print('Landing actualizada:', len(html.encode()), 'bytes; 7 secciones; sin precios públicos.')

from lite_languages import build_english
build_english()
