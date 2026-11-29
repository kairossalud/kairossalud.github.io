/* Agenda de alquiler de consultorios · KAIROS Salud
   Tres modalidades: por hora (días sueltos), días y horarios fijos por semana, mes completo.
   Lee la disponibilidad de window.KAIROS_AGENDA (src/disponibilidad.json). No reserva nada:
   arma un mensaje de WhatsApp para que KAIROS confirme. */
(function () {
  const A = window.KAIROS_AGENDA, WA = window.KAIROS_WA;
  if (!A) return;
  const $ = id => document.getElementById(id);
  const DIAS = ['dom', 'lun', 'mar', 'mie', 'jue', 'vie', 'sab'];
  const NOMBRE_DIA = { lun: 'Lunes', mar: 'Martes', mie: 'Miércoles', jue: 'Jueves', vie: 'Viernes', sab: 'Sábado' };
  const SEMANA = ['lun', 'mar', 'mie', 'jue', 'vie', 'sab'];
  const CUALQUIERA = 'Cualquier consultorio';
  const MODOS = {
    hora: 'Por hora (día suelto)',
    semanal: 'Días y horarios fijos por semana',
    mes: 'Mes completo'
  };
  const pad = n => String(n).padStart(2, '0');
  const key = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const parse = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d, 12); };
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const fmtDia = d => new Intl.DateTimeFormat('es-AR', { weekday: 'long', day: 'numeric', month: 'long' }).format(d);
  const fmtMes = d => cap(new Intl.DateTimeFormat('es-AR', { month: 'long', year: 'numeric' }).format(d));

  const hoy = new Date(); hoy.setHours(12, 0, 0, 0);
  const desde = A.desde && parse(A.desde) > hoy ? parse(A.desde) : hoy;
  const hasta = new Date(desde); hasta.setDate(hasta.getDate() + 7 * (A.semanas_visibles || 10));

  const S = { room: '', mode: '', dates: [], weekdays: [], start: '', month: '', hours: {} };
  let calMonth = new Date(desde.getFullYear(), desde.getMonth(), 1);

  /* ---------- disponibilidad ---------- */
  function horas(r) { if (!r) return []; const o = []; for (let h = parseInt(r[0], 10); h < parseInt(r[1], 10); h++) o.push(pad(h) + ':00'); return o; }
  const rooms = () => S.room === CUALQUIERA ? A.consultorios : [S.room];
  const semOcc = (r, dow) => ((A.ocupado_semanal || {})[r] || {})[dow] || [];
  const fecOcc = (r, k) => ((A.ocupado_fechas || {})[r] || {})[k] || [];
  function libresFecha(d) {
    if (d < desde || d > hasta || (A.cerrado || []).includes(key(d))) return [];
    const dow = DIAS[d.getDay()], base = horas(A.horario[dow]), set = new Set();
    rooms().forEach(r => base.forEach(h => { if (!semOcc(r, dow).includes(h) && !fecOcc(r, key(d)).includes(h)) set.add(h); }));
    return [...set].sort();
  }
  function libresSemana(dow) {
    const base = horas(A.horario[dow]), set = new Set();
    rooms().forEach(r => base.forEach(h => { if (!semOcc(r, dow).includes(h)) set.add(h); }));
    return [...set].sort();
  }
  function libresMes() {
    // horario diario libre todos los días que abre la sede (en al menos un consultorio)
    const abiertos = SEMANA.filter(d => A.horario[d]);
    const todas = [...new Set(abiertos.flatMap(d => horas(A.horario[d])))].sort();
    return todas.filter(h => rooms().some(r => abiertos.every(d => !horas(A.horario[d]).includes(h) || !semOcc(r, d).includes(h))));
  }
  function rangos(list) {
    const hs = list.map(h => parseInt(h, 10)).sort((a, b) => a - b), out = [];
    hs.forEach(h => { const l = out[out.length - 1]; if (l && l[1] === h) l[1] = h + 1; else out.push([h, h + 1]); });
    return out.map(([a, b]) => pad(a) + ':00 a ' + pad(b) + ':00').join(', ');
  }

  /* ---------- filas de días ---------- */
  function filas() {
    if (S.mode === 'hora') return S.dates.slice().sort().map(k => ({ id: k, label: cap(fmtDia(parse(k))), free: libresFecha(parse(k)) }));
    if (S.mode === 'semanal') return SEMANA.filter(d => S.weekdays.includes(d)).map(d => ({ id: d, label: NOMBRE_DIA[d], free: libresSemana(d) }));
    if (S.mode === 'mes' && S.month) return [{ id: 'mes', label: 'Todos los días de ' + fmtMes(parse(S.month + '-01')).toLowerCase(), free: libresMes(), note: A.horario.sab ? 'Los sábados la sede abre de ' + A.horario.sab[0] + ' a ' + A.horario.sab[1] + ' h.' : '' }];
    return [];
  }

  /* ---------- render ---------- */
  function setPressed(sel, attr, val) {
    document.querySelectorAll(sel).forEach(b => { const on = Array.isArray(val) ? val.includes(b.dataset[attr]) : b.dataset[attr] === val; b.classList.toggle('chosen', on); b.setAttribute('aria-pressed', String(on)); });
  }
  function renderStep3() {
    ['agHora', 'agSemanal', 'agMes'].forEach(id => $(id).hidden = true);
    $('agStep3Title').textContent = S.mode === 'semanal' ? 'Días de la semana' : S.mode === 'mes' ? 'Mes' : 'Días';
    $('agStep3Empty').hidden = !!(S.room && S.mode);
    if (!S.room || !S.mode) { $('agStep3Empty').textContent = !S.room ? 'Primero elegí un consultorio.' : 'Elegí cómo querés alquilar.'; return; }
    if (S.mode === 'hora') { $('agHora').hidden = false; renderCalendar(); }
    if (S.mode === 'semanal') {
      $('agSemanal').hidden = false; setPressed('[data-dow]', 'dow', S.weekdays);
      document.querySelectorAll('[data-dow]').forEach(b => b.disabled = !A.horario[b.dataset.dow]);
      $('agStart').min = key(desde); $('agStart').max = key(hasta);
    }
    if (S.mode === 'mes') $('agMes').hidden = false;
  }
  function renderCalendar() {
    $('agMonth').textContent = fmtMes(calMonth);
    const g = $('agDays'); g.replaceChildren();
    ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'].forEach(w => { const e = document.createElement('div'); e.className = 'ag-weekday'; e.textContent = w; g.append(e); });
    const y = calMonth.getFullYear(), m = calMonth.getMonth();
    for (let i = 0; i < new Date(y, m, 1).getDay(); i++) { const s = document.createElement('span'); s.className = 'ag-cell empty'; g.append(s); }
    for (let n = 1; n <= new Date(y, m + 1, 0).getDate(); n++) {
      const d = new Date(y, m, n, 12), k = key(d), free = libresFecha(d), open = !!A.horario[DIAS[d.getDay()]] && d >= desde && d <= hasta;
      const b = document.createElement('button'); b.type = 'button'; b.textContent = n;
      b.className = 'ag-cell' + (open ? (free.length ? ' available' : ' full') : '');
      const on = S.dates.includes(k); if (on) b.classList.add('selected');
      b.setAttribute('aria-pressed', String(on));
      b.disabled = !free.length;
      b.setAttribute('aria-label', fmtDia(d) + (b.disabled ? ', sin horarios disponibles' : on ? ', elegido' : ', con horarios libres'));
      if (!b.disabled) b.onclick = () => { S.dates = on ? S.dates.filter(x => x !== k) : [...S.dates, k]; if (on) delete S.hours[k]; renderAll(); };
      g.append(b);
    }
    $('agPrev').disabled = y === desde.getFullYear() && m === desde.getMonth();
    $('agNext').disabled = new Date(y, m + 1, 1) > hasta;
  }
  function renderHours() {
    const box = $('agRows'), rows = filas(); box.replaceChildren();
    $('agCopy').hidden = rows.length < 2 || !(S.hours[rows[0].id] || []).length;
    if (!rows.length) {
      const p = document.createElement('p'); p.className = 'notice';
      p.textContent = !S.mode ? 'Acá vas a marcar los horarios.' : 'Cuando elijas ' + (S.mode === 'semanal' ? 'los días de la semana' : S.mode === 'mes' ? 'el mes' : 'uno o más días') + ', acá vas a poder marcar los horarios.';
      box.append(p); return;
    }
    rows.forEach(row => {
      S.hours[row.id] = (S.hours[row.id] || []).filter(h => row.free.includes(h));
      const wrap = document.createElement('div'); wrap.className = 'ag-row';
      const t = document.createElement('p'); t.className = 'ag-row-title'; t.textContent = row.label; wrap.append(t);
      if (row.note) { const n = document.createElement('p'); n.className = 'notice'; n.style.margin = '0 0 8px'; n.textContent = row.note; wrap.append(n); }
      const chips = document.createElement('div'); chips.className = 'ag-slots';
      if (!row.free.length) { const n = document.createElement('p'); n.className = 'notice'; n.textContent = 'Sin horarios libres. Probá otro día o consultorio.'; chips.append(n); }
      row.free.forEach(h => {
        const b = document.createElement('button'); b.type = 'button'; b.className = 'ag-slot';
        b.textContent = h.slice(0, 2) + ' a ' + pad(parseInt(h, 10) + 1) + ' h';
        const on = S.hours[row.id].includes(h); b.classList.toggle('chosen', on); b.setAttribute('aria-pressed', String(on));
        b.onclick = () => { S.hours[row.id] = on ? S.hours[row.id].filter(x => x !== h) : [...S.hours[row.id], h]; renderHours(); renderSummary(); };
        chips.append(b);
      });
      wrap.append(chips); box.append(wrap);
    });
  }
  const detalle = () => filas().map(r => r.label + ': ' + ((S.hours[r.id] || []).length ? rangos(S.hours[r.id]) : 'sin horario')).join('\n');
  function completo() {
    const rows = filas();
    if (!S.room || !S.mode || !rows.length) return false;
    if (S.mode === 'semanal' && !S.start) return false;
    return rows.every(r => (S.hours[r.id] || []).length);
  }
  function renderSummary() {
    const parts = [];
    if (S.room) parts.push(S.room);
    if (S.mode) parts.push(MODOS[S.mode]);
    if (S.mode === 'semanal' && S.start) parts.push('desde el ' + fmtDia(parse(S.start)));
    $('agSummaryHead').textContent = parts.join(' · ') || 'Todavía no elegiste nada.';
    $('agSummaryBody').textContent = filas().length ? detalle() : '';
    const ok = completo();
    $('rentForm').hidden = !ok;
    $('agMissing').textContent = ok ? '' : S.mode === 'semanal' && filas().length && !S.start ? 'Elegí desde qué fecha empezás.' : filas().length ? 'Marcá al menos un horario en cada día.' : '';
  }
  function renderAll() {
    setPressed('[data-room]', 'room', S.room);
    setPressed('[data-mode]', 'mode', S.mode);
    document.querySelectorAll('[data-mode]').forEach(b => b.disabled = !S.room);
    renderStep3(); renderHours(); renderSummary();
  }

  /* ---------- eventos ---------- */
  function setRoom(r) { S.room = r; S.hours = {}; renderAll(); }
  document.querySelectorAll('[data-room]').forEach(b => b.addEventListener('click', () => setRoom(b.dataset.room)));
  document.querySelectorAll('.consultorio-select').forEach(l => l.addEventListener('click', () => setRoom(l.dataset.consultorio)));
  document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => {
    S.mode = b.dataset.mode; S.dates = []; S.weekdays = []; S.start = ''; S.month = ''; S.hours = {};
    $('agStart').value = ''; $('agMonthSel').value = ''; renderAll();
  }));
  document.querySelectorAll('[data-dow]').forEach(b => b.addEventListener('click', () => {
    const d = b.dataset.dow;
    S.weekdays = S.weekdays.includes(d) ? S.weekdays.filter(x => x !== d) : [...S.weekdays, d];
    if (!S.weekdays.includes(d)) delete S.hours[d];
    renderAll();
  }));
  $('agStart').addEventListener('change', e => { S.start = e.target.value; renderSummary(); });
  const ms = $('agMonthSel');
  for (let i = 0; i < 6; i++) { const d = new Date(desde.getFullYear(), desde.getMonth() + i, 1, 12); ms.add(new Option(fmtMes(d), key(d).slice(0, 7))); }
  ms.addEventListener('change', e => { S.month = e.target.value; S.hours = {}; renderAll(); });
  $('agPrev').onclick = () => { calMonth = new Date(calMonth.getFullYear(), calMonth.getMonth() - 1, 1); renderCalendar(); };
  $('agNext').onclick = () => { calMonth = new Date(calMonth.getFullYear(), calMonth.getMonth() + 1, 1); renderCalendar(); };
  $('agCopy').onclick = () => { const rows = filas(), first = S.hours[rows[0].id] || []; rows.forEach(r => { S.hours[r.id] = first.filter(h => r.free.includes(h)); }); renderHours(); renderSummary(); };

  $('rentForm').addEventListener('submit', e => {
    e.preventDefault();
    if (!completo()) return;
    const v = id => $(id).value.trim();
    let msg = 'Hola KAIROS Salud. CONSULTA: ALQUILER DE CONSULTORIO\nConsultorio: ' + S.room + '\nModalidad: ' + MODOS[S.mode];
    if (S.mode === 'semanal') msg += '\nDesde: ' + fmtDia(parse(S.start));
    msg += '\nDías y horarios:\n' + detalle() + '\nNombre: ' + v('rentName') + '\nEspecialidad: ' + v('rentSpec') + '\nWhatsApp: ' + v('rentPhone');
    $('rentStatus').classList.remove('hidden');
    $('rentStatus').textContent = 'Se abrirá WhatsApp con tu solicitud. La disponibilidad y el valor quedan sujetos a confirmación de KAIROS.';
    window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(msg), '_blank', 'noopener,noreferrer');
  });

  /* ---------- presupuesto automático ----------
     Expone las elecciones para assets/presupuesto-consultorios.js, que registra la solicitud
     en la planilla de KAIROS (presupuesto "Pendiente de aprobación"). */
  window.KAIROS_AGENDA_ESTADO = () => {
    let items = [];
    if (S.mode === 'hora') items = S.dates.slice().sort().map(k => ({ fecha: k, horas: (S.hours[k] || []).slice().sort() }));
    if (S.mode === 'semanal') items = SEMANA.filter(d => S.weekdays.includes(d)).map(d => ({ dia: d, horas: (S.hours[d] || []).slice().sort() }));
    if (S.mode === 'mes') items = SEMANA.filter(d => A.horario[d]).map(d => ({ dia: d, horas: (S.hours.mes || []).filter(h => horas(A.horario[d]).includes(h)).sort() }));
    return { listo: completo(), consultorio: S.room, modalidad: S.mode, items, desde: S.start, mes: S.month };
  };

  renderAll();
})();
