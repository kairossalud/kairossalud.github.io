/* KAIROS Salud · Presupuesto automático de la agenda de consultorios
 * ------------------------------------------------------------------
 * Al tocar "Enviar solicitud por WhatsApp", además de lo que ya hace la agenda
 * (abrir WhatsApp con la solicitud), registra la solicitud en la planilla de Kairos.
 * La planilla calcula el presupuesto, genera el PDF y lo deja "Pendiente de aprobación".
 * El profesional NO recibe nada automático: el envío lo hace una administradora desde el panel.
 *
 * No modifica el diseño de la agenda. Toma las elecciones de window.KAIROS_AGENDA_ESTADO()
 * (agenda-consultorios.js); si no existiera, las lee de la pantalla.
 */
(function () {
  'use strict';
  var URL_API = window.KAIROS_PRESUPUESTOS_URL;
  var form = document.getElementById('rentForm');
  if (!URL_API || !form || !window.fetch) return;

  var DIAS = { domingo: 'dom', lunes: 'lun', martes: 'mar', 'miércoles': 'mie', miercoles: 'mie', jueves: 'jue', viernes: 'vie', 'sábado': 'sab', sabado: 'sab' };
  var DIAS_CORTOS = { dom: 'dom', lun: 'lun', mar: 'mar', mie: 'mie', 'mié': 'mie', jue: 'jue', vie: 'vie', sab: 'sab', 'sáb': 'sab' };
  var MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

  // Trampa anti-spam: campo invisible que solo completan los robots
  var hp = document.createElement('input');
  hp.type = 'text'; hp.name = 'web_hp'; hp.tabIndex = -1; hp.autocomplete = 'off'; hp.setAttribute('aria-hidden', 'true');
  hp.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;opacity:0';
  form.appendChild(hp);

  // Mensaje propio (no pisa el estado que muestra la agenda)
  var aviso = document.createElement('p');
  aviso.className = 'status hidden'; aviso.id = 'presupuestoStatus'; aviso.setAttribute('role', 'status');
  form.appendChild(aviso);
  function mostrar(t) { aviso.textContent = t; aviso.classList.remove('hidden'); }

  function txt(el) { return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function elegido(el) { return el.classList.contains('chosen') || el.getAttribute('aria-pressed') === 'true'; }
  function dos(n) { return ('0' + n).slice(-2); }

  function horaDe(el) {
    var m = (el.dataset.time || el.dataset.hora || txt(el)).match(/(\d{1,2}):(\d{2})/);
    return m ? dos(Number(m[1])) + ':' + m[2] : '';
  }

  function anioPara(mes, dia) {
    var base = new Date(); base.setHours(0, 0, 0, 0);
    var desde = window.KAIROS_AGENDA && window.KAIROS_AGENDA.desde ? new Date(window.KAIROS_AGENDA.desde + 'T00:00:00') : base;
    var ref = desde > base ? desde : base, y = ref.getFullYear();
    if (new Date(y, mes - 1, dia) < ref) y++;
    return y;
  }

  /** "Martes 12 de enero", "mar 12/01", "2027-01-12" o "Martes" → {fecha} o {dia} */
  function leerTitulo(t) {
    var s = t.toLowerCase(), m;
    if ((m = s.match(/(\d{4})-(\d{2})-(\d{2})/))) return { fecha: m[0] };
    if ((m = s.match(/(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?/))) {
      var y = m[3] ? (m[3].length === 2 ? 2000 + Number(m[3]) : Number(m[3])) : anioPara(Number(m[2]), Number(m[1]));
      return { fecha: y + '-' + dos(m[2]) + '-' + dos(m[1]) };
    }
    if ((m = s.match(/(\d{1,2}) de ([a-záéíóú]+)(?: de (\d{4}))?/)) && MESES.indexOf(m[2]) >= 0) {
      var mes = MESES.indexOf(m[2]) + 1;
      return { fecha: (m[3] ? Number(m[3]) : anioPara(mes, Number(m[1]))) + '-' + dos(mes) + '-' + dos(m[1]) };
    }
    for (var k in DIAS) if (s.indexOf(k) >= 0) return { dia: DIAS[k] };
    var p = s.split(/[\s·,.-]+/)[0];
    if (DIAS_CORTOS[p]) return { dia: DIAS_CORTOS[p] };
    return null;
  }

  function leerMes() {
    var sel = document.getElementById('agMonthSel');
    if (!sel || !sel.value) return '';
    if (/^\d{4}-\d{2}$/.test(sel.value)) return sel.value;
    var t = (sel.options[sel.selectedIndex] ? sel.options[sel.selectedIndex].text : sel.value).toLowerCase();
    var m = t.match(/([a-záéíóú]+)\s+(?:de\s+)?(\d{4})/);
    return m && MESES.indexOf(m[1]) >= 0 ? m[2] + '-' + dos(MESES.indexOf(m[1]) + 1) : '';
  }

  /** Lee las elecciones de la agenda desde la pantalla. */
  function leerPantalla() {
    var room = [].filter.call(document.querySelectorAll('[data-room]'), elegido)[0];
    var mode = [].filter.call(document.querySelectorAll('.ag-mode[data-mode]'), elegido)[0];
    var dows = [].filter.call(document.querySelectorAll('[data-dow]'), elegido).map(function (b) { return b.dataset.dow; });
    var items = [];
    [].forEach.call(document.querySelectorAll('#agRows .ag-row'), function (row) {
      var horas = [].filter.call(row.querySelectorAll('.ag-slot'), elegido).map(horaDe).filter(Boolean);
      var it = leerTitulo(txt(row.querySelector('.ag-row-title')));
      if (it) { it.horas = horas; items.push(it); }
      else if (horas.length) items.push({ horas: horas, _sinDia: true });
    });
    // Una sola fila sin día (mismo horario para todos los días elegidos)
    var sueltas = items.filter(function (i) { return i._sinDia; });
    if (sueltas.length === 1 && dows.length) {
      items = dows.map(function (d) { return { dia: d, horas: sueltas[0].horas }; });
    }
    items = items.filter(function (i) { return !i._sinDia; });
    return {
      consultorio: room ? room.dataset.room : '',
      modalidad: mode ? mode.dataset.mode : '',
      items: items,
      desde: (document.getElementById('agStart') || {}).value || '',
      mes: leerMes()
    };
  }

  function resumen() {
    var partes = [txt(document.getElementById('agSummaryHead')), (document.getElementById('agSummaryBody') || {}).innerText || ''];
    if (partes[1]) return partes.join('\n').slice(0, 2000);
    [].forEach.call(document.querySelectorAll('#agRows .ag-row'), function (row) {
      var hs = [].filter.call(row.querySelectorAll('.ag-slot'), elegido).map(txt);
      partes.push(txt(row.querySelector('.ag-row-title')) + ': ' + (hs.join(', ') || 'sin horario'));
    });
    return partes.filter(Boolean).join('\n').slice(0, 2000);
  }

  var ultimo = { clave: '', t: 0 };

  document.addEventListener('submit', function (e) {
    if (e.target !== form || (form.checkValidity && !form.checkValidity())) return;
    var est;
    try { est = typeof window.KAIROS_AGENDA_ESTADO === 'function' ? window.KAIROS_AGENDA_ESTADO() : leerPantalla(); }
    catch (err) { est = leerPantalla(); }
    if (est.listo === false || !est.consultorio || !est.modalidad) return; // la agenda le avisa qué falta

    var datos = {
      nombre: (document.getElementById('rentName') || {}).value || '',
      especialidad: (document.getElementById('rentSpec') || {}).value || '',
      whatsapp: (document.getElementById('rentPhone') || {}).value || '',
      consultorio: est.consultorio, modalidad: est.modalidad, items: est.items || [],
      desde: est.desde || '', mes: est.mes || '', resumen: resumen(), web_hp: hp.value
    };
    var clave = JSON.stringify(datos);
    if (clave === ultimo.clave && Date.now() - ultimo.t < 60000) return; // doble clic
    ultimo = { clave: clave, t: Date.now() };

    mostrar('Registrando tu solicitud…');
    fetch(URL_API, { method: 'POST', body: clave, headers: { 'Content-Type': 'text/plain;charset=utf-8' }, keepalive: true, redirect: 'follow' })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        if (r && r.ok && r.numero) {
          mostrar('Recibimos tu solicitud N° ' + r.numero + '. Preparamos tu presupuesto y te lo enviamos por WhatsApp una vez revisado por nuestro equipo.');
          if (window.gtag) window.gtag('event', 'presupuesto_generado', { modalidad: datos.modalidad });
        } else {
          mostrar('No pudimos confirmar el registro automático. Enviá el mensaje de WhatsApp y te respondemos con el presupuesto.');
        }
      })
      .catch(function () { mostrar('No pudimos confirmar el registro automático. Enviá el mensaje de WhatsApp y te respondemos con el presupuesto.'); });
  }, true);
})();
