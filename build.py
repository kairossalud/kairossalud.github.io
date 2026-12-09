#!/usr/bin/env python3
"""Genera la web pública de KAIROS Salud en dist/.

Uso:
  python3 build.py                 -> versión de prueba (noindex, URL de GitHub Pages)
  python3 build.py --produccion    -> versión final con dominio propio (indexable)

Para cambiar datos de contacto o el dominio, editá solo el bloque DATOS.
"""
import json, os, shutil, sys, html
from datetime import date
from urllib.parse import quote

# ======================= DATOS =======================
DATOS = {
    "marca": "KAIROS Salud",
    "whatsapp": "5491135798229",           # formato internacional sin "+"
    "whatsapp_visible": "11 3579-8229",
    "direccion": "Calle 158 esquina 53",
    "localidad": "Hudson",
    "partido": "Berazategui",
    "provincia": "Buenos Aires",
    "dominio_final": "https://www.kairossalud.com.ar",   # cambiar si se compra otro
    "url_prueba": "https://kairossalud.github.io",       # se ajusta al nombre real de la cuenta
    "zonas": ["Hudson", "Berazategui", "Plátanos", "Ranelagh", "Gutiérrez", "El Pato",
              "Villa España", "Ezpeleta", "Quilmes", "Florencio Varela", "Avellaneda", "CABA"],
    "habilitacion_aprobada": False,
    "ga4_id": "G-DR2GCEQM6F",
    "form_enfermeria": "https://docs.google.com/forms/d/e/1FAIpQLSfX6CgVieQs3joz4fXY2l_q_hNip1pGE4F_eEbVyt41Q3H5zw/viewform",                 # link público del Google Form de enfermería
    "form_cuidadores": "https://docs.google.com/forms/d/e/1FAIpQLSeDtS3U9-0AtY8Gg5fC--PoF-mwQRU4e9uiT7vwdiPCnFqfmg/viewform",                 # link público del Google Form de cuidadores             # Google Analytics 4 (vacío = sin medición)
    # URL de la implementación "Público" del Apps Script de presupuestos (termina en /exec).
    # Vacío = la agenda funciona como antes (solo WhatsApp), sin presupuesto automático.
    # Panel interno de presupuestos (implementación "Panel" del Apps Script). Se entra por www.kairossalud.com.ar/portal
    "portal_url": "https://script.google.com/macros/s/AKfycbyBZTnSDzHFVafbrgCO6WBZvZatVxGBopOg46ByjF4VYAKi6rF8wW2noegU65OlOt7N/exec",
    "presupuestos_url": "https://script.google.com/macros/s/AKfycbzokbsJ1FeCi29-TBEqMwgjB2ceSD3TSed_mbW0Os7fAzOMWP4nDM3nTDEwLpOf9tQy/exec",
}
# =====================================================

PROD = "--produccion" in sys.argv
BASE = (DATOS["dominio_final"] if PROD else DATOS["url_prueba"]).rstrip("/")
ROBOTS_META = "index,follow" if PROD else "noindex,nofollow"
SRC, DIST = "src", "dist"
HOY = date.today().isoformat()
WA = DATOS["whatsapp"]
DIR_COMPLETA = f'{DATOS["direccion"]}, {DATOS["localidad"]}, {DATOS["partido"]}'
MAPS = "https://www.google.com/maps/search/?api=1&query=" + "Calle+158+y+53+Hudson+Berazategui"


def wa_link(texto):
    from urllib.parse import quote
    return f"https://wa.me/{WA}?text={quote(texto)}"


def rel(depth):
    return "../" * depth


def head_extra(path, title, desc, depth, schema):
    r = rel(depth)
    url = BASE + "/" + path
    return f'''<meta name="robots" content="{ROBOTS_META}"/>
<link rel="canonical" href="{url}"/>
<link rel="icon" href="{r}assets/brand/favicon.ico" sizes="any"/>
<link rel="icon" type="image/png" href="{r}assets/brand/favicon-32.png"/>
<link rel="apple-touch-icon" href="{r}assets/brand/apple-touch-icon.png"/>
<meta property="og:type" content="website"/><meta property="og:locale" content="es_AR"/>
<meta property="og:site_name" content="{DATOS['marca']}"/>
<meta property="og:title" content="{html.escape(title)}"/>
<meta property="og:description" content="{html.escape(desc)}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{BASE}/assets/brand/og-kairos.jpg"/>
<meta name="twitter:card" content="summary_large_image"/>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<noscript><style>.reveal{{opacity:1!important;transform:none!important}}</style></noscript>
{ga4_snippet()}'''


def ga4_snippet():
    """GA4 sin datos personales: solo se envían nombres de evento y la página.
    Nunca se mandan valores de formularios (nombre, teléfono, situación, etc.)."""
    gid = DATOS.get("ga4_id")
    if not gid:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
            f"gtag('js',new Date());gtag('config','{gid}',{{anonymize_ip:true,allow_google_signals:false,allow_ad_personalization_signals:false}});"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'';"
            "if(h.indexOf('wa.me')>-1){gtag('event','whatsapp_click',{ubicacion:location.pathname,boton:(a.className||'link').split(' ')[0]})}"
            "else if(h.indexOf('#turnos')>-1){gtag('event','turno_click',{ubicacion:location.pathname})}"
            "else if(h.indexOf('maps')>-1){gtag('event','como_llegar_click',{ubicacion:location.pathname})}},true);"
            "document.addEventListener('submit',function(e){var f=e.target;if(!f||!f.id)return;"
            "var n={careForm:'consulta_domicilio',rentForm:'consulta_alquiler',bookingForm:'solicitud_turno'}[f.id];"
            "if(n)gtag('event','formulario_enviado',{formulario:n,ubicacion:location.pathname})},true);</script>")


def org_schema():
    tipo = "MedicalClinic" if DATOS["habilitacion_aprobada"] else "MedicalBusiness"
    return {
        "@type": tipo,
        "@id": BASE + "/#organizacion",
        "name": DATOS["marca"],
        "url": BASE + "/",
        "logo": BASE + "/assets/brand/kairos-logo.png",
        "image": BASE + "/assets/brand/og-kairos.jpg",
        "telephone": "+" + WA,
        "address": {"@type": "PostalAddress", "streetAddress": DATOS["direccion"],
                    "addressLocality": DATOS["localidad"], "addressRegion": DATOS["provincia"],
                    "postalCode": "1885", "addressCountry": "AR"},
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:00", "closes": "20:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "14:00"}],
        "areaServed": [{"@type": "City", "name": z} for z in DATOS["zonas"]],
        "contactPoint": {"@type": "ContactPoint", "telephone": "+" + WA,
                         "contactType": "customer service", "availableLanguage": "es"},
    }


def breadcrumb(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + "/" + p}
        for i, (n, p) in enumerate(items)]}


def must_replace(text, old, new, count=1):
    if old not in text:
        raise SystemExit(f"No encontrado en plantilla: {old[:70]!r}")
    return text.replace(old, new, count)


# ---------------- Página principal ----------------
def build_index():
    t = open(f"{SRC}/index.html", encoding="utf-8").read()
    title = ("KAIROS Salud · Centro de salud multidisciplinario en Hudson" if DATOS["habilitacion_aprobada"]
             else "KAIROS Salud · Consultorios y salud a domicilio en Hudson")
    desc = ("Consultorios de especialidades en Hudson, Berazategui. Enfermería, cuidadores y "
            "acompañamiento terapéutico a domicilio en Zona Sur. Consultanos por WhatsApp.")
    t = must_replace(t, '<title>KAIROS Salud | Especialistas en Hudson y cuidados a domicilio</title>', f"<title>{title}</title>")
    t = must_replace(t, 'content="KAIROS Salud: consultorios y especialidades médicas en Hudson, Berazategui. Enfermería, cuidadores y acompañamiento terapéutico a domicilio en Zona Sur."', f'content="{desc}"')
    schema = {"@context": "https://schema.org", "@graph": [org_schema(), {
        "@type": "WebSite", "@id": BASE + "/#web", "url": BASE + "/", "name": DATOS["marca"],
        "inLanguage": "es-AR", "publisher": {"@id": BASE + "/#organizacion"}}]}
    t = must_replace(t, "<style>", head_extra("", title, desc, 0, schema) + "<style>")
    # H1 con palabra clave sin cambiar el diseño: la línea chica pasa a ser el H1
    h1 = ("Centro de salud multidisciplinario en Hudson, Berazategui" if DATOS["habilitacion_aprobada"]
          else "Consultorios y salud a domicilio en Hudson, Berazategui")
    t = must_replace(t, '<span class="eyebrow hh-kicker">Hudson · Zona Sur</span>',
                     f'<h1 class="eyebrow hh-kicker">{h1}</h1>')
    # WhatsApp oficial
    t = must_replace(t, "const CONFIG={whatsapp:''}; // REEMPLAZAR con el número oficial internacional sin '+', ej. 54911... No hay número real configurado.", f"const CONFIG={{whatsapp:'{WA}'}};")
    # Presupuestos a domicilio: tarjetas que abren los Google Forms (si falta el link, abren WhatsApp)
    wa_link = f"https://wa.me/{WA}?text=" + quote("Hola KAIROS Salud, quiero consultar por un servicio a domicilio.")
    t = must_replace(t, "__FORM_ENF__", DATOS["form_enfermeria"] or wa_link)
    t = must_replace(t, "__FORM_CUI__", DATOS["form_cuidadores"] or wa_link)
    t = must_replace(t, "__WA_LINK__", wa_link, -1)
    t = must_replace(t, "</body>", "<script>document.querySelectorAll('.care-quote-card').forEach(function(a){a.addEventListener('click',function(){if(window.gtag)gtag('event','presupuesto_domicilio_click',{servicio:a.dataset.servicio});});});</script></body>")
    # Enlaces internos a cada servicio domiciliario
    t = must_replace(t, '<div class="care-clean-footer"><span>¿Trabajás en cuidados domiciliarios?</span>',
                     '<nav aria-label="Servicios a domicilio" class="care-clean-footer"><span>Conocé cada servicio:</span>'
                     '<a href="domicilio/enfermeria/">Enfermería a domicilio</a><a href="domicilio/cuidadores/">Cuidadores a domicilio</a>'
                     '<a href="domicilio/acompanamiento-terapeutico/">Acompañamiento terapéutico</a></nav>'
                     '<div class="care-clean-footer" style="margin-top:12px"><span>¿Trabajás en cuidados domiciliarios?</span>')
    # Dirección real en la sección sede
    t = must_replace(t, '<p><strong>Hudson · Berazategui · Buenos Aires</strong><br/></p><a class="btn btn-outline" href="https://maps.google.com/?q=Hudson%2C%20Berazategui" rel="noopener" target="_blank">Ver Hudson en Maps ↗</a>',
                     f'<p><strong>{DATOS["direccion"]}</strong><br/>{DATOS["localidad"]}, partido de {DATOS["partido"]}, Buenos Aires</p><a class="btn btn-outline" href="{MAPS}" rel="noopener" target="_blank">Cómo llegar ↗</a>')
    # Footer con datos reales
    t = must_replace(t, '<p>Hudson, Berazategui · Zona Sur</p><a href="#domicilio">Consulta domiciliaria</a><a href="#turnos">Consulta por turnos</a><p class="smallnote">Contactos oficiales: a confirmar antes de publicar.</p>',
                     f'<p>{DATOS["direccion"]}<br/>{DATOS["localidad"]}, {DATOS["partido"]}</p><a href="https://wa.me/{WA}" rel="noopener" target="_blank">WhatsApp {DATOS["whatsapp_visible"]}</a><a href="{MAPS}" rel="noopener" target="_blank">Cómo llegar</a><a href="privacidad/">Privacidad</a>')
    t = must_replace(t, '<a href="#domicilio">A domicilio</a><a href="#trabaja">Trabajá con KAIROS</a><a href="#sede">Nuestra sede</a>',
                     '<a href="#domicilio">A domicilio</a><a href="domicilio/">Servicios a domicilio</a><a href="#trabaja">Trabajá con KAIROS</a><a href="#sede">Nuestra sede</a>')
    # Ancho/alto de imágenes (evita saltos de diseño)
    for src, w, h in [("assets/sede-exterior.jpg", 825, 1100), ("assets/hero-clinica.jpg", 825, 1100),
                      ("assets/consultorio-4.jpg", 763, 508), ("assets/equipo.jpg", 1500, 844)]:
        t = t.replace(f'src="{src}"/>', f'src="{src}" width="{w}" height="{h}"/>').replace(f'src="{src}" alt=', f'src="{src}" width="{w}" height="{h}" alt=')
    return t


# ---------------- Para profesionales ----------------
def build_profesionales():
    t = open(f"{SRC}/profesionales.html", encoding="utf-8").read()
    title = "Alquiler de consultorios en Hudson, Berazategui · KAIROS Salud"
    desc = ("Alquilá un consultorio en Hudson por hora, módulo fijo o mensual. Recepción, sala de espera y Wi-Fi. "
            "Además, sumate al equipo de cuidados domiciliarios de Zona Sur.")
    t = must_replace(t, "<title>Profesionales | KAIROS Salud Hudson</title>", f"<title>{title}</title>")
    t = must_replace(t, 'content="Consultorios para profesionales de la salud en Hudson, Berazategui. Consultá por alquiler y postulaciones para cuidados domiciliarios KAIROS."', f'content="{desc}"')
    schema = {"@context": "https://schema.org", "@graph": [org_schema(),
              breadcrumb([("Inicio", ""), ("Para profesionales", "profesionales.html")])]}
    t = must_replace(t, "<style>", head_extra("profesionales.html", title, desc, 0, schema) + "<style>")
    t = must_replace(t, '<span class="eyebrow pro-kicker">KAIROS Salud · Hudson</span>', '<h1 class="eyebrow pro-kicker">Alquiler de consultorios en Hudson, Berazategui</h1>')
    t = must_replace(t, "const CONFIG={whatsapp:'',postulationFormUrl:''};", f"const CONFIG={{whatsapp:'{WA}',postulationFormUrl:''}};")
    t = t.replace("[Superficie] · [Ubicación dentro de la sede] · [Equipamiento por confirmar]", "Consultá medidas, equipamiento y horarios disponibles por WhatsApp.")
    t = t.replace('<a href="#modalidades">Modalidades</a>', '<a href="#modalidades">Modalidades</a><a href="#disponibilidad">Agenda</a>')
    t = must_replace(t, "<li><span>07</span>Habilitación provincial del Ministerio de Salud</li>", "<li><span>07</span>Habilitación provincial</li>")
    t = must_replace(t, "</style>", ".consultorio-ph{aspect-ratio:4/3;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:linear-gradient(135deg,#eef4fb,#dfe9f5);color:#203b60;text-align:center}.consultorio-ph span{font-weight:800;font-size:1.3rem}.consultorio-ph small{color:#62748a}</style>", )
    # Agenda de alquiler de consultorios (reemplaza el formulario de texto)
    import re as _re
    agenda = open(f"{SRC}/disponibilidad.json", encoding="utf-8").read()
    rooms = json.loads(agenda)["consultorios"]
    room_btns = "".join(f'<button type="button" class="ag-room" data-room="{r}" aria-pressed="false">{r}</button>' for r in rooms)
    room_btns += '<button type="button" class="ag-room" data-room="Cualquier consultorio" aria-pressed="false">Cualquiera disponible</button>'
    aviso_form = ("La solicitud no reserva automáticamente. Con tus datos preparamos un presupuesto personalizado que revisamos y te enviamos por WhatsApp. No incluyas información de pacientes."
                  if DATOS["presupuestos_url"] else
                  "La solicitud no reserva automáticamente: te confirmamos disponibilidad y valores por WhatsApp. No incluyas información de pacientes.")
    section = f'''<section id="disponibilidad"><div class="wrap"><div class="section-title"><span class="eyebrow">Agenda de consultorios</span><h2>Elegí consultorio,<br/><em>modalidad y horarios.</em></h2><p>Armá tu solicitud en pocos pasos y enviánosla por WhatsApp. Te confirmamos disponibilidad y valores de forma personalizada.</p></div>
<div class="ag-layout"><div class="ag-panel">
<div class="ag-step" data-step="1"><span>1</span><div style="min-width:0"><h3>Consultorio</h3><div class="ag-rooms">{room_btns}</div></div></div>
<div class="ag-step" data-step="2"><span>2</span><div style="min-width:0"><h3>¿Cómo querés alquilar?</h3><div class="ag-modes">
<button type="button" class="ag-mode" data-mode="hora" aria-pressed="false"><strong>Por hora</strong><small>Un día o algunos días sueltos. Elegís las fechas en el calendario.</small></button>
<button type="button" class="ag-mode" data-mode="semanal" aria-pressed="false"><strong>Días y horarios fijos</strong><small>Los mismos días y horarios todas las semanas (ej. martes y jueves).</small></button>
<button type="button" class="ag-mode" data-mode="mes" aria-pressed="false"><strong>Mes completo</strong><small>Todos los días que abre la sede, durante un mes.</small></button>
</div></div></div>
<div class="ag-step" data-step="3"><span>3</span><div style="min-width:0"><h3 id="agStep3Title">Días</h3><p class="notice" id="agStep3Empty"></p>
<div id="agHora" hidden><p class="notice" style="margin:0 0 10px">Tocá todos los días que necesites.</p><div class="ag-toolbar"><button type="button" class="ag-nav" id="agPrev" aria-label="Mes anterior">‹</button><strong id="agMonth" aria-live="polite"></strong><button type="button" class="ag-nav" id="agNext" aria-label="Mes siguiente">›</button></div><div class="ag-grid" id="agDays" role="group" aria-label="Calendario de disponibilidad"></div><div class="ag-key"><span><i class="ag-dot ok"></i>Con horarios libres</span><span><i class="ag-dot full"></i>Completo</span><span><i class="ag-dot off"></i>Sin atención</span></div></div>
<div id="agSemanal" hidden><p class="notice" style="margin:0 0 10px">Elegí uno o varios días.</p><div class="ag-rooms"><button type="button" class="ag-room" data-dow="lun">Lunes</button><button type="button" class="ag-room" data-dow="mar">Martes</button><button type="button" class="ag-room" data-dow="mie">Miércoles</button><button type="button" class="ag-room" data-dow="jue">Jueves</button><button type="button" class="ag-room" data-dow="vie">Viernes</button><button type="button" class="ag-room" data-dow="sab">Sábado</button></div><label class="field" style="margin-top:16px;max-width:260px">¿Desde qué fecha?<input type="date" id="agStart"/></label></div>
<div id="agMes" hidden><label class="field" style="max-width:260px">Elegí el mes<select id="agMonthSel"><option value="">Seleccioná un mes</option></select></label></div>
</div></div>
<div class="ag-step" data-step="4"><span>4</span><div style="min-width:0"><h3>Horarios</h3><button type="button" class="ag-copy" id="agCopy" hidden>Usar el horario del primer día en todos</button><div id="agRows" aria-live="polite"></div><p class="notice" id="agMissing"></p></div></div>
<div class="ag-step" data-step="5"><span>5</span><div style="min-width:0"><h3>Tus datos y envío</h3><p class="notice" id="agStep5Wait">Cuando completes los pasos anteriores, acá cargás tus datos y enviás la solicitud.</p>
<form id="rentForm" class="ag-form" hidden><div class="fields"><label class="field full">Nombre y apellido<input autocomplete="name" id="rentName" placeholder="Tu nombre completo" required=""/></label><label class="field">Especialidad<input id="rentSpec" placeholder="Ej. Psicología" required=""/></label><label class="field">WhatsApp<input autocomplete="tel" id="rentPhone" inputmode="tel" placeholder="Código de área + número" required="" type="tel"/></label></div><button class="btn" type="submit">Enviar solicitud por WhatsApp ↗</button><p class="notice">{aviso_form}</p><p class="status hidden" id="rentStatus" role="status"></p></form></div></div>
</div><aside class="ag-panel ag-detail"><span class="eyebrow">Tu solicitud</span><ol class="ag-progress"><li data-p="1">Consultorio</li><li data-p="2">Modalidad</li><li data-p="3">Días</li><li data-p="4">Horarios</li><li data-p="5">Tus datos</li></ol><div class="ag-head"><p class="ag-sum-head" id="agSummaryHead"></p><p class="ag-sum-body" id="agSummaryBody"></p></div></aside></div></div></section>'''
    t, n = _re.subn(r'<section id="disponibilidad">.*?</section>', lambda m: section, t, count=1, flags=_re.S)
    assert n == 1
    t = _re.sub(r"\$\('rentForm'\)\.addEventListener\('submit'.*?\n", "", t, count=1)
    t = _re.sub(r"document\.querySelectorAll\('\.consultorio-select'\).*?\n", "", t, count=1)
    assert "rentRoom" not in t
    css = open(f"{SRC}/agenda-consultorios.css", encoding="utf-8").read()
    t = must_replace(t, "</style></head>", css + "</style></head>")
    t = must_replace(t, "</body></html>", f'<script>window.KAIROS_AGENDA={json.dumps(json.loads(agenda), ensure_ascii=False)};window.KAIROS_WA="{WA}";</script><script src="assets/agenda-consultorios.js" defer></script>'
                     + (f'<script>window.KAIROS_PRESUPUESTOS_URL={json.dumps(DATOS["presupuestos_url"])};</script><script src="assets/presupuesto-consultorios.js" defer></script>' if DATOS["presupuestos_url"] else "")
                     + '</body></html>')
    t = must_replace(t, '<p><strong>KAIROS Salud</strong> · Hudson, Berazategui<br/><small>Consultorios y cuidados a domicilio</small></p>',
                     f'<p><strong>KAIROS Salud</strong> · {DIR_COMPLETA}<br/><small>WhatsApp {DATOS["whatsapp_visible"]} · <a href="privacidad/">Privacidad</a></small></p>')
    return t


# ---------------- Páginas de servicios a domicilio ----------------
NAV = '''<div class="topbar">KAIROS SALUD · <strong>{dir}</strong> · Consultorios + cuidados a domicilio</div>
<header class="header"><div class="nav-inner"><a aria-label="KAIROS Salud, inicio" class="brand" href="{r}"><span class="brand-copy"><span class="brand-name">kairos</span><span class="brand-sub">salud</span></span></a><nav aria-label="Navegación principal" class="nav-links" id="menu"><a href="{r}#consultorios">Consultorios</a><a href="{r}domicilio/">A domicilio</a><a href="{r}#trabaja">Trabajá con KAIROS</a><a href="{r}#sede">La sede</a><a class="btn btn-blue" href="{wa}" rel="noopener" target="_blank">Consultar por WhatsApp ↗</a></nav><button aria-controls="menu" aria-expanded="false" aria-label="Abrir menú" class="mobile-toggle" id="menuToggle">☰</button></div></header>'''

FOOTER = '''<footer class="footer"><div class="wrap"><div class="footer-grid"><div><a class="brand" href="{r}"><span class="brand-copy"><span class="brand-name">kairos</span><span class="brand-sub">salud</span></span></a><p style="margin-top:25px">Consultorios en Hudson.<br/>Cuidados en tu casa.</p></div><div><h3>A domicilio</h3><a href="{r}domicilio/enfermeria/">Enfermería a domicilio</a><a href="{r}domicilio/cuidadores/">Cuidadores a domicilio</a><a href="{r}domicilio/acompanamiento-terapeutico/">Acompañamiento terapéutico</a><a href="{r}profesionales.html">Para profesionales</a></div><div><h3>Contacto</h3><p>{dir}</p><a href="https://wa.me/{wa_num}" rel="noopener" target="_blank">WhatsApp {wa_vis}</a><a href="{maps}" rel="noopener" target="_blank">Cómo llegar</a><a href="{r}privacidad/">Privacidad</a></div></div><div class="footer-bottom"><span>© {anio} KAIROS Salud</span><span>Una forma más humana de cuidar.</span></div></div></footer>
<a class="float-wa" href="{wa}" rel="noopener" target="_blank">✆ WhatsApp</a>
<script>const t=document.getElementById('menuToggle'),m=document.getElementById('menu');t.addEventListener('click',()=>{{const o=m.classList.toggle('open');t.setAttribute('aria-expanded',String(o));t.textContent=o?'✕':'☰'}});</script>'''

PAGE_CSS = '''.svc-hero{padding:30px 0 10px}.svc-hero-inner{background:#e6eafd;border-radius:30px;padding:clamp(32px,6vw,80px)}.svc-hero h1{font-size:clamp(2.4rem,5.2vw,5rem);margin:18px 0 20px;max-width:900px}.svc-hero p{max-width:640px;color:#475d79;font-size:1.08rem}.crumbs{font-size:12px;color:var(--muted);margin-bottom:14px}.crumbs a{text-decoration:underline}.svc-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}.svc-card{background:#fff;border:1px solid var(--line);border-radius:22px;padding:30px}.svc-card h2{font-size:clamp(1.6rem,2.6vw,2.3rem);margin-bottom:14px}.svc-card p{color:var(--muted)}.zonas{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.zonas span{background:#eef3fd;border-radius:30px;padding:8px 13px;font-size:13px;font-weight:700;color:var(--navy)}.related{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.related a{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;font-weight:800;display:flex;justify-content:space-between}.related a span{color:var(--blue)}.notice-box{background:#fff5df;border:1px solid #ecd9b4;color:#634d29;border-radius:15px;padding:17px 21px;font-size:14px;margin-top:22px}.svc-steps{counter-reset:s;list-style:none;padding:0;display:grid;gap:14px}.svc-steps li{counter-increment:s;display:flex;gap:14px;align-items:flex-start}.svc-steps li:before{content:counter(s);flex:none;width:34px;height:34px;border-radius:50%;background:#eaf0ff;color:var(--navy);display:grid;place-items:center;font-weight:800}@media(max-width:850px){.svc-grid,.related{grid-template-columns:1fr}}'''


CR_JS = "<script>(function(){document.querySelectorAll('.cr-sec').forEach(function(s){var tr=s.querySelector('.cr-track'),bar=s.querySelector('.cr-bar span');if(!tr)return;function step(){var c=tr.querySelector('.cr-card');return c?c.getBoundingClientRect().width+16:320}s.querySelectorAll('.cr-btn').forEach(function(b){b.addEventListener('click',function(){tr.scrollBy({left:step()*(+b.dataset.d),behavior:'smooth'})})});function upd(){var m=tr.scrollWidth-tr.clientWidth;var p=m>0?tr.scrollLeft/m:1;bar.style.width=(18+82*p)+'%'}tr.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd();var down=false,x0=0,s0=0,moved=false;tr.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse')return;down=true;moved=false;x0=e.clientX;s0=tr.scrollLeft;tr.classList.add('drag')});window.addEventListener('pointermove',function(e){if(!down)return;var dx=e.clientX-x0;if(Math.abs(dx)>4)moved=true;tr.scrollLeft=s0-dx});window.addEventListener('pointerup',function(){if(!down)return;down=false;tr.classList.remove('drag')});})})();</script>"


def page(path, depth, title, desc, h1, kicker, intro, cta_text, body, crumbs, faq=None, service=None, visual=None):
    r = rel(depth)
    graph = [org_schema(), breadcrumb(crumbs)]
    if service:
        graph.append({"@type": "Service", "name": service, "serviceType": service,
                      "provider": {"@id": BASE + "/#organizacion"},
                      "areaServed": [{"@type": "City", "name": z} for z in DATOS["zonas"]],
                      "url": BASE + "/" + path})
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    schema = {"@context": "https://schema.org", "@graph": graph}
    wa = wa_link(cta_text)
    crumbs_html = " › ".join(f'<a href="{r}{p}">{n}</a>' for n, p in crumbs[:-1]) + f" › {crumbs[-1][0]}"
    if visual:
        v = visual
        prim = v.get("primary")
        ext = prim and prim[1].startswith("http")
        btns = (f'<a class="btn btn-blue sv-primary" href="{prim[1]}"' + (' rel="noopener" target="_blank"' if ext else '') + f' data-servicio="{v.get("svc","")}">{prim[0]} ↗</a>' if prim else "")
        btns += f'<a class="btn {"btn-white" if prim else "btn-blue"}" href="{wa}" rel="noopener" target="_blank">Consultar por WhatsApp ↗</a>'
        chips = "".join(f"<li>{c}</li>" for c in v.get("chips", []))
        extra = v.get("cards", "")
        car = v.get("carousel")
        car_html = ""
        if car:
            cards = "".join(f'<li class="cr-card cr-{i % 3}"><span class="cr-n">{i + 1:02d}</span><strong>{a}</strong><p>{d}</p></li>' for i, (a, d) in enumerate(car))
            car_html = (f'<section class="cr-sec"><div class="wrap"><div class="cr-head"><div><span class="eyebrow">{v.get("car_eyebrow", "Qué hacemos")}</span>'
                        f'<h2>{v.get("car_title", "")}</h2></div><div class="cr-ctrl"><button aria-label="Anterior" class="cr-btn" data-d="-1" type="button">←</button>'
                        f'<button aria-label="Siguiente" class="cr-btn" data-d="1" type="button">→</button></div></div></div>'
                        f'<div class="cr-viewport"><ul class="cr-track">{cards}</ul></div><div class="wrap"><div class="cr-bar"><span></span></div>'
                        f'<p class="cr-hint">Deslizá para ver más →</p></div></section>')
        hero_html = (f'<section class="home-hero sv2"><div class="wrap"><div class="hh-shell sv2-shell"><span aria-hidden="true" class="hh-blob hh-b1"></span><span aria-hidden="true" class="hh-blob hh-b2"></span>'
                     f'<div class="hh-head"><div class="crumbs sv2-crumbs">{crumbs_html}</div><span class="eyebrow hh-kicker">{kicker}</span><h1 class="hh-title sv2-title">{h1}</h1>'
                     f'<p class="hh-sub">{intro}</p><div class="sv2-actions">{btns}</div></div>{extra}</div></div></section>' + car_html)
    else:
        hero_html = (f'<section class="svc-hero"><div class="wrap"><div class="svc-hero-inner"><div class="crumbs">{crumbs_html}</div><span class="eyebrow">{kicker}</span><h1>{h1}</h1><p>{intro}</p>'
                     f'<div class="hero-actions"><a class="btn btn-navy" href="{wa}" rel="noopener" target="_blank">Consultar por WhatsApp ↗</a><a class="btn btn-white" href="{r}#domicilio">Pedir presupuesto</a></div></div></div></section>')
    faq_html = ""
    if faq:
        faq_html = ('<section class="section" id="preguntas"><div class="wrap faq"><div class="faq-aside"><span class="eyebrow">Preguntas frecuentes</span>'
                    f'<h2>Lo que más<br/><em>nos consultan.</em></h2><p>¿Te queda alguna duda? Escribinos y te respondemos.</p><a class="btn btn-blue" href="{wa}" rel="noopener" target="_blank">Consultar por WhatsApp ↗</a></div><div class="faq-list">'
                    + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq) + "</div></div></section>")
    return f'''<!DOCTYPE html>
<html lang="es-AR"><head><meta charset="utf-8"/><meta content="width=device-width,initial-scale=1" name="viewport"/><meta content="#567ebd" name="theme-color"/>
<title>{title}</title><meta name="description" content="{html.escape(desc)}"/>
{head_extra(path, title, desc, depth, schema)}
<link href="https://fonts.googleapis.com" rel="preconnect"/><link crossorigin="" href="https://fonts.gstatic.com" rel="preconnect"/><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&amp;family=Nunito:wght@500;600;700;800;900&amp;display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="{r}assets/site.css"/><style>{PAGE_CSS}</style></head><body>
{NAV.format(r=r, wa=wa, dir=DATOS["direccion"] + ", " + DATOS["localidad"])}
<main>{hero_html}
{body}
{faq_html}
</main>
{FOOTER.format(r=r, wa=wa, wa_num=WA, wa_vis=DATOS["whatsapp_visible"], dir=DIR_COMPLETA, maps=MAPS, anio=date.today().year)}
{CR_JS}
</body></html>'''


def zonas_html():
    return '<div class="zonas">' + "".join(f"<span>{z}</span>" for z in DATOS["zonas"]) + "</div>"


def related(depth, excluir):
    r = rel(depth)
    items = [("domicilio/enfermeria/", "Enfermería a domicilio"), ("domicilio/cuidadores/", "Cuidadores a domicilio"),
             ("domicilio/acompanamiento-terapeutico/", "Acompañamiento terapéutico"), ("profesionales.html", "Consultorios en Hudson")]
    links = "".join(f'<a href="{r}{p}">{n}<span>↗</span></a>' for p, n in items if p != excluir)
    return f'<section class="section soft"><div class="wrap"><span class="eyebrow">También en KAIROS</span><h2 style="margin:14px 0 28px">Otros servicios.</h2><div class="related">{links}</div></div></section>'


AVISO = ('<div class="notice-box"><strong>No es un servicio de emergencias.</strong> Ante una urgencia médica, comunicate con el '
         'sistema de emergencias de tu zona. No envíes diagnósticos ni estudios por WhatsApp: la prestación se define después de evaluar la necesidad.</div>')

COMO = '''<div class="svc-card"><h2>Cómo coordinamos</h2><ol class="svc-steps"><li>Nos escribís por WhatsApp o completás el formulario con tu localidad y lo que necesitás.</li><li>Te contactamos para entender la situación y los horarios.</li><li>Te proponemos la persona y la modalidad indicadas.</li><li>Acordamos el inicio y hacemos seguimiento.</li></ol></div>'''


ZONAS_TXT = "Zona Sur, CABA y otras zonas"
ZONAS_LISTA = ", ".join(z for z in DATOS["zonas"] if z != "CABA") + " y CABA"


def tiles(items):
    return '<ul class="sv-tiles">' + "".join(f'<li><span>{i:02d}</span>{x}</li>' for i, x in enumerate(items, 1)) + '</ul>'


def sv_section(eyebrow, h2a, h2b, inner, cls=""):
    return (f'<section class="section sv-sec {cls}"><div class="wrap"><div class="sv-head"><span class="eyebrow">{eyebrow}</span>'
            f'<h2>{h2a}<br/><em>{h2b}</em></h2></div>{inner}</div></section>')


def flujo(primer_paso):
    pasos = [primer_paso, ("Te llamamos", "Una charla para conocernos y entender bien tus necesidades."),
             ("Armamos el presupuesto", "A la medida de lo que hablamos: días, horarios y tipo de cuidado."),
             ("Te lo enviamos por WhatsApp", "Con el detalle, para que decidas con tranquilidad.")]
    return '<ol class="care-flow">' + "".join(f'<li><span>{i:02d}</span><strong>{a}</strong><small>{b}</small></li>' for i, (a, b) in enumerate(pasos, 1)) + '</ol>'


def cuerpo_corto(depth, excluir, primer_paso, nota=""):
    r = rel(depth)
    items = [("domicilio/enfermeria/", "Enfermería"), ("domicilio/cuidadores/", "Cuidadores"),
             ("domicilio/acompanamiento-terapeutico/", "Acompañamiento terapéutico"), ("profesionales.html", "Consultorios en Hudson")]
    links = "".join(f'<a href="{r}{p}">{n}</a>' for p, n in items if p != excluir)
    return (f'<section class="sv2-band"><div class="wrap"><div class="sv2-row"><span class="eyebrow">Cómo sigue</span>{flujo(primer_paso)}{nota}</div>'
            f'<div class="sv2-meta"><p><span class="eyebrow">Dónde</span><strong>Zona Sur, CABA y otras zonas.</strong> Trabajamos en {ZONAS_LISTA}. Consultá disponibilidad según el domicilio.</p>'
            f'<p><span class="eyebrow">Otros servicios</span>{links}</p></div></div></section>')


def build_domicilio():
    pages = {}
    F_ENF = DATOS["form_enfermeria"] or wa_link("Hola KAIROS Salud, quiero consultar por enfermería a domicilio.")
    F_CUI = DATOS["form_cuidadores"] or wa_link("Hola KAIROS Salud, quiero consultar por cuidadores a domicilio.")
    WA_AT = wa_link("Hola KAIROS Salud, quiero consultar por acompañamiento terapéutico.")
    PASO_FORM = ("Completás el formulario", "Elegís el servicio y nos contás qué necesitás. Son unos 3 minutos.")

    # Hub
    r1 = rel(1)
    hub_cards = (f'<div class="sv-hub"><a class="sv-hub-card hub-a" href="enfermeria/"><span class="cq-tag">Servicio 01</span><span aria-hidden="true" class="svc-word">Enfermería</span><span class="svc-body"><strong>Enfermería a domicilio</strong><small>Prácticas puntuales o turnos de horas, días o noches.</small></span><span class="cq-cta">Ver servicio <b aria-hidden="true">→</b></span></a>'
                 f'<a class="sv-hub-card hub-b" href="cuidadores/"><span class="cq-tag">Servicio 02</span><span aria-hidden="true" class="svc-word">Cuidados</span><span class="svc-body"><strong>Cuidadores a domicilio</strong><small>Compañía, higiene, alimentación y asistencia diaria.</small></span><span class="cq-cta">Ver servicio <b aria-hidden="true">→</b></span></a>'
                 f'<a class="sv-hub-card hub-c" href="acompanamiento-terapeutico/"><span class="cq-tag">Servicio 03</span><span aria-hidden="true" class="svc-word">Acompañar</span><span class="svc-body"><strong>Acompañamiento terapéutico</strong><small>Apoyo en la vida cotidiana, junto al profesional tratante.</small></span><span class="cq-cta">Ver servicio <b aria-hidden="true">→</b></span></a></div>')
    body = cuerpo_corto(1, "", ("Nos contás qué necesitás", "Por formulario o WhatsApp, con la localidad y el tipo de cuidado."))
    pages["domicilio/index.html"] = page(
        "domicilio/", 1, "Salud a domicilio en Zona Sur y CABA · KAIROS Salud",
        "Enfermería, cuidadores y acompañamiento terapéutico a domicilio en Berazategui, Hudson, Quilmes y Zona Sur, y también en CABA y otras zonas.",
        "Salud a domicilio <em>en Zona Sur y CABA.</em>", "Cuidados en casa · " + ZONAS_TXT,
        "Enfermería, cuidadores y acompañamiento terapéutico para vos o tu familia, coordinados desde nuestra sede en Hudson.",
        "Hola KAIROS Salud, quiero consultar por atención a domicilio.", body,
        [("Inicio", ""), ("A domicilio", "domicilio/")],
        visual={"cards": hub_cards})

    # Enfermería
    faq = [("¿Qué diferencia hay entre una enfermera y una cuidadora?", "La enfermera realiza prestaciones propias de enfermería según su formación e indicación médica. La cuidadora acompaña y asiste en actividades de la vida diaria."),
           ("¿Necesito una indicación médica?", "Las prestaciones de enfermería se realizan según la indicación del médico tratante. Te pedimos esa información al coordinar, no por WhatsApp."),
           ("¿En qué zonas trabajan?", "Principalmente en Hudson, Berazategui y Zona Sur (Quilmes, Ezpeleta, Florencio Varela y alrededores), y también en CABA y otras zonas. Consultá disponibilidad según el domicilio."),
           ("¿Hacen prácticas puntuales o solo turnos?", "Las dos cosas. Una práctica puntual, como colocar una sonda o aplicar una vacuna, o turnos de horas, días o noches (por ejemplo, de 12 horas) para curaciones, medicación inyectable, higiene y controles."),
           ("¿Hacen vacunación a domicilio?", "Sí. Una enfermera va a tu casa a aplicar la vacuna, según la indicación médica."),
           ("¿Cuánto cuesta la enfermería a domicilio?", "Depende de la práctica, la cantidad de horas, los días y la zona. Te pasamos el valor por hora y armamos un presupuesto a medida, sin compromiso."),
           ("¿Qué pasa si la enfermera no puede ir un día?", "Hacemos el seguimiento del servicio y cubrimos faltas o imprevistos con otro profesional, para que el cuidado no se interrumpa."),
           ("¿Atienden urgencias?", "No. Ante una urgencia médica comunicate con el sistema de emergencias de tu zona.")]
    body = cuerpo_corto(2, "domicilio/enfermeria/", PASO_FORM)
    pages["domicilio/enfermeria/index.html"] = page(
        "domicilio/enfermeria/", 2, "Enfermería a domicilio en Zona Sur y CABA · KAIROS Salud",
        "Enfermería a domicilio en Berazategui, Hudson, Quilmes y Zona Sur, y también en CABA. Altas hospitalarias, postoperatorios y curaciones. Pedí tu presupuesto.",
        "Enfermería a domicilio <em>en Zona Sur y CABA.</em>", "Cuidados en casa · " + ZONAS_TXT,
        "Enfermeras y enfermeros que van a tu casa para acompañar una recuperación o un tratamiento, según la indicación de tu médico.",
        "Hola KAIROS Salud, quiero consultar por enfermería a domicilio.", body,
        [("Inicio", ""), ("A domicilio", "domicilio/"), ("Enfermería", "domicilio/enfermeria/")], faq, "Enfermería a domicilio",
        visual={"svc": "enfermeria", "primary": ("Pedir presupuesto", F_ENF),
                "car_title": "Lo que hace <em>una enfermera en casa.</em>", "carousel": [
                    ("Altas hospitalarias", "Acompañamos la recuperación en casa después de una internación."),
                    ("Postoperatorios", "Cuidados y controles en los días posteriores a una cirugía."),
                    ("Curaciones", "Curación de heridas según la indicación de tu médico."),
                    ("Inyecciones", "Aplicación de la medicación inyectable indicada."),
                    ("Vacunación", "Aplicación de vacunas en tu casa, según la indicación médica."),
                    ("Sondas", "Cuidado y manejo de sondas, según indicación médica."),
                    ("Seguimiento", "Controles en casa de personas mayores."),
                    ("Turnos", "Por horas, días o noches, según lo que necesites.")]})

    # Cuidadores
    faq = [("¿Qué hace una cuidadora a domicilio?", "Acompaña y asiste a la persona en actividades de la vida diaria: compañía, higiene y confort, alimentación, movilidad y acompañamiento a turnos o salidas."),
           ("¿Puedo contratar unas horas o fines de semana?", "Sí. Coordinamos según la necesidad: algunas horas, fines de semana o acompañamiento diario."),
           ("¿Pueden quedarse de noche o hacer turnos de 12 horas?", "Sí. Coordinamos turnos de día, de noche o de 12 horas, todos los días de la semana, incluidos sábados, domingos y feriados."),
           ("¿Cuánto cuesta una cuidadora a domicilio?", "Depende de la cantidad de horas, los días (de lunes a viernes o sábados, domingos y feriados) y la zona. Te pasamos el valor por hora y armamos un presupuesto a medida, sin compromiso."),
           ("¿Qué pasa si la cuidadora falta?", "Hacemos el seguimiento del servicio y cubrimos faltas o imprevistos con otra cuidadora, para que tu familiar no se quede sin acompañamiento."),
           ("¿Una cuidadora puede hacer prestaciones de enfermería?", "No. Para prestaciones de enfermería coordinamos una enfermera o enfermero."),
           ("¿En qué zonas trabajan?", "Principalmente en Hudson, Berazategui y Zona Sur, y también en CABA y otras zonas. Consultá disponibilidad según el domicilio.")]
    body = cuerpo_corto(2, "domicilio/cuidadores/", PASO_FORM)
    pages["domicilio/cuidadores/index.html"] = page(
        "domicilio/cuidadores/", 2, "Cuidadores a domicilio en Zona Sur y CABA · KAIROS Salud",
        "Cuidadoras y cuidadores a domicilio para adultos mayores en Berazategui, Hudson y Zona Sur, y también en CABA. Por horas, fines de semana o todos los días.",
        "Cuidadores a domicilio <em>en Zona Sur y CABA.</em>", "Cuidados en casa · " + ZONAS_TXT,
        "Cuidadoras y cuidadores que acompañan a tu familiar en su casa, con la frecuencia que necesites.",
        "Hola KAIROS Salud, quiero consultar por cuidadores a domicilio.", body,
        [("Inicio", ""), ("A domicilio", "domicilio/"), ("Cuidadores", "domicilio/cuidadores/")], faq, "Cuidadores a domicilio",
        visual={"svc": "cuidadores", "primary": ("Pedir presupuesto", F_CUI),
                "car_title": "Lo que hace <em>una cuidadora en casa.</em>", "carousel": [
                    ("Compañía", "Presencia, charla y contención en el día a día."),
                    ("Higiene y confort", "Ayuda con el aseo, el baño y el cambio de ropa."),
                    ("Alimentación", "Asistencia en las comidas del día."),
                    ("Movilidad", "Ayuda para moverse dentro y fuera de casa."),
                    ("Turnos y salidas", "Acompañamiento a consultas médicas y salidas."),
                    ("A tu medida", "Unas horas, fines de semana o todos los días.")]})

    # Acompañamiento terapéutico
    faq = [("¿Qué es el acompañamiento terapéutico?", "Es un dispositivo de apoyo en la vida cotidiana de una persona que está en tratamiento. El acompañante trabaja dentro de la estrategia definida por el profesional tratante."),
           ("¿Necesito una indicación profesional?", "Sí. El acompañamiento terapéutico se coordina con el psicólogo, psiquiatra u otro profesional a cargo del tratamiento."),
           ("¿Dónde se realiza?", "En el domicilio y en los espacios cotidianos de la persona, en Zona Sur, CABA y otras zonas, según lo que indique el tratamiento."),
           ("¿Cuánto cuesta el acompañamiento terapéutico?", "Depende de la cantidad de horas, los días y la zona. Te pasamos el valor por hora y armamos un presupuesto a medida, sin compromiso."),
           ("¿Qué pasa si el acompañante no puede ir un día?", "Hacemos el seguimiento del servicio y, ante una falta o un imprevisto, coordinamos el reemplazo con el profesional tratante.")]
    body = cuerpo_corto(2, "domicilio/acompanamiento-terapeutico/", ("Nos escribís por WhatsApp", "Solo tus datos de contacto y el tipo de acompañamiento."), '<p class="sv-small">La información del tratamiento se conversa después, de forma reservada.</p>')
    pages["domicilio/acompanamiento-terapeutico/index.html"] = page(
        "domicilio/acompanamiento-terapeutico/", 2, "Acompañamiento terapéutico en Zona Sur y CABA · KAIROS Salud",
        "Acompañantes terapéuticos a domicilio en Berazategui, Hudson y Zona Sur, y también en CABA, articulados con el profesional tratante.",
        "Acompañamiento terapéutico <em>en Zona Sur y CABA.</em>", "Salud mental · " + ZONAS_TXT,
        "Acompañantes terapéuticos que trabajan junto al profesional tratante, en la casa y la vida cotidiana de la persona.",
        "Hola KAIROS Salud, quiero consultar por acompañamiento terapéutico.", body,
        [("Inicio", ""), ("A domicilio", "domicilio/"), ("Acompañamiento terapéutico", "domicilio/acompanamiento-terapeutico/")], faq, "Acompañamiento terapéutico",
        visual={"car_title": "Lo que hace <em>un acompañante terapéutico.</em>", "carousel": [
                    ("Rutina diaria", "Acompaña a la persona en las actividades de todos los días."),
                    ("Espacios cotidianos", "En la casa y en los lugares de todos los días."),
                    ("Junto al tratante", "Trabaja dentro de la estrategia del profesional a cargo."),
                    ("Autonomía", "Favorece que la persona gane independencia."),
                    ("Familia", "Apoyo y orientación para la familia."),
                    ("Confidencialidad", "La información del tratamiento se maneja con reserva.")]})

    # Privacidad
    texto_formularios = ("Los formularios de consulta arman un mensaje que vos revisás y enviás desde tu WhatsApp. "
                         "La solicitud de alquiler de consultorios, además, se registra en una planilla privada de KAIROS (Google) "
                         "con tu nombre, especialidad, WhatsApp y los horarios elegidos, para preparar tu presupuesto. "
                         "Solo acceden las administradoras de KAIROS. "
                         "La agenda de turnos de la web está en fase de prueba y guarda la información solo en tu navegador."
                         if DATOS["presupuestos_url"] else
                         "Los formularios no envían datos a un servidor: arman un mensaje que vos revisás y enviás desde tu WhatsApp. "
                         "La agenda de turnos de la web está en fase de prueba y guarda la información solo en tu navegador.")
    body = f'''<section class="section"><div class="wrap" style="max-width:820px"><div class="svc-card">
<h2>Qué datos usamos</h2><p>Cuando nos escribís por WhatsApp o completás un formulario, usamos tu nombre, número de contacto, localidad y el servicio consultado únicamente para responderte y coordinar la atención.</p>
<h2 style="margin-top:28px">Qué no pedimos por la web</h2><p>No pedimos ni guardamos diagnósticos, estudios ni historia clínica a través de este sitio. Esa información se trata luego, de forma reservada, con el equipo que te atienda.</p>
<h2 style="margin-top:28px">Formularios de la web</h2><p>{texto_formularios}</p>
<h2 style="margin-top:28px">Estadísticas de visitas</h2><p>Usamos Google Analytics para saber cuántas personas visitan la web y qué secciones usan. No enviamos a Google nombres, teléfonos ni información de salud: solo datos agregados de navegación, como la página visitada o el tipo de dispositivo.</p>
<h2 style="margin-top:28px">Tus derechos</h2><p>Podés pedir acceso, rectificación o supresión de tus datos escribiéndonos por WhatsApp, conforme a la Ley 25.326 de Protección de Datos Personales.</p>
<p class="smallnote" style="margin-top:22px">Responsable: KAIROS Salud · {DIR_COMPLETA}. Última actualización: {HOY}.</p></div></div></section>'''
    pages["privacidad/index.html"] = page(
        "privacidad/", 1, "Política de privacidad · KAIROS Salud",
        "Cómo usa KAIROS Salud los datos que nos enviás por la web y WhatsApp.",
        "Política de privacidad", "KAIROS Salud",
        "Cuidamos tu información con el mismo criterio con el que cuidamos tu salud.",
        "Hola KAIROS Salud, tengo una consulta sobre mis datos.", body,
        [("Inicio", ""), ("Privacidad", "privacidad/")])
    return pages


def build_portal():
    """Entrada al panel interno: www.kairossalud.com.ar/portal
    No contiene datos: lleva al panel de Google, que pide la cuenta y solo deja entrar a las administradoras."""
    url = html.escape(DATOS["portal_url"])
    return f'''<!DOCTYPE html>
<html lang="es-AR"><head><meta charset="utf-8"/><meta content="width=device-width,initial-scale=1" name="viewport"/><meta content="#567ebd" name="theme-color"/>
<title>Portal interno · KAIROS Salud</title><meta name="robots" content="noindex,nofollow"/>
<meta http-equiv="refresh" content="2;url={url}"/>
<link rel="icon" href="../assets/brand/favicon.ico" sizes="any"/>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700;800&amp;family=Nunito:wght@900&amp;display=swap" rel="stylesheet"/>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#f4f6fc;font-family:'DM Sans',sans-serif;color:#203957}}.box{{background:#fff;border:1px solid #e1e6f0;border-radius:24px;padding:40px 34px;max-width:420px;margin:20px;text-align:center;box-shadow:0 20px 60px #1d3e7114}}.brand{{font:900 40px Nunito,sans-serif;color:#567ebd;letter-spacing:-.07em}}.brand i{{font:italic 700 20px 'DM Sans';margin-left:6px;letter-spacing:-.02em}}h1{{font-size:20px;margin:18px 0 8px}}p{{color:#62748a;line-height:1.55;font-size:14px}}a.btn{{display:inline-block;margin-top:14px;background:#1d3e71;color:#fff;text-decoration:none;font-weight:800;padding:14px 22px;border-radius:30px}}</style>
</head><body><main class="box"><div class="brand">kairos<i>salud</i></div><h1>Portal interno de presupuestos</h1>
<p>Acceso exclusivo para el equipo de KAIROS. Te vamos a pedir que inicies sesión con tu cuenta de Google autorizada.</p>
<a class="btn" href="{url}">Entrar al portal ↗</a></main>
<script>setTimeout(function(){{location.replace({json.dumps(DATOS["portal_url"])})}},800)</script></body></html>'''


def build_404():
    t = page("404.html", 0, "Página no encontrada · KAIROS Salud", "La página que buscás no existe.",
             "No encontramos esta página", "Error 404",
             "Puede que el enlace haya cambiado. Te dejamos los accesos principales.",
             "Hola KAIROS Salud, tengo una consulta.",
             f'<section class="section"><div class="wrap">{related(0, "")}</div></section>'.replace('section class="section soft"', 'div'),
             [("Inicio", ""), ("404", "404.html")])
    # en GitHub Pages el 404 se sirve en cualquier ruta: usar rutas absolutas desde la raíz del sitio
    import re
    t = re.sub(r'(href|src)="(?!https?:|#|mailto:)([^"]*)"', lambda m: f'{m.group(1)}="{BASE}/{m.group(2)}"', t)
    t = t.replace('href="#', 'href="' + BASE + '/#')
    return t.replace('<meta name="robots" content="index,follow"/>', '<meta name="robots" content="noindex"/>')


import re as _re_mod


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree("assets", f"{DIST}/assets")
    out = {"index.html": build_index(), "profesionales.html": build_profesionales(), "404.html": build_404()}
    out.update(build_domicilio())
    if DATOS.get("portal_url"):
        out["portal/index.html"] = build_portal()
    tema = open(f"{SRC}/tema.css", encoding="utf-8").read()
    import time as _time
    build_id = str(int(_time.time()))
    # Siempre la versión nueva: si la página quedó en caché, se recarga sola una vez
    fresco = ("<meta name=\"kairos-build\" content=\"" + build_id + "\"/><script>(function(){var b='" + build_id + "';"
              "try{var u=new URL(location.href);fetch('/version.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){"
              "if(!j||!j.v)return;if(j.v!==b){if(u.searchParams.get('_v')!==j.v){u.searchParams.set('_v',j.v);location.replace(u.toString())}}"
              "else if(u.searchParams.has('_v')){u.searchParams.delete('_v');history.replaceState(null,'',u.toString())}}).catch(function(){})}catch(e){}})();</script>")
    for p, content in out.items():
        i = content.rfind("</head>")
        if i != -1:
            content = content[:i] + "<style>" + tema + "</style>" + fresco + content[i:]
        content = _re_mod.sub(r'(assets/[\w\-./]+\.(?:css|js))"', lambda m: m.group(1) + "?v=" + build_id + '"', content)
        os.makedirs(os.path.dirname(f"{DIST}/{p}") or DIST, exist_ok=True)
        open(f"{DIST}/{p}", "w", encoding="utf-8").write(content)
    urls = ["", "domicilio/", "domicilio/enfermeria/", "domicilio/cuidadores/",
            "domicilio/acompanamiento-terapeutico/", "profesionales.html", "privacidad/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{BASE}/{u}</loc><lastmod>{HOY}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    open(f"{DIST}/sitemap.xml", "w").write("\n".join(sm) + "\n")
    robots = (f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n" if PROD
              else "User-agent: *\nDisallow: /\n")
    open(f"{DIST}/robots.txt", "w").write(robots)
    open(f"{DIST}/version.json", "w").write(json.dumps({"v": build_id}))
    if PROD and DATOS["dominio_final"]:
        open(f"{DIST}/CNAME", "w").write(DATOS["dominio_final"].split("//")[1] + "\n")
    open(f"{DIST}/.nojekyll", "w").write("")
    print(("PRODUCCIÓN" if PROD else "PRUEBA (noindex)"), "->", BASE, "|", len(out), "páginas")


if __name__ == "__main__":
    main()
