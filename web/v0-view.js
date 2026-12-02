import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {filterEvents} from './view-filters.js';
import {watchMapSize} from './shared-map-view.js';

const $ = id => document.getElementById(id);
const severityColors = {LEVE: '#d28b13', MEDIA: '#e3692d', ALTA: '#b6243a'};
const conditionColors = {BUENO: '#25855a', REGULAR: '#d28b13', MALO: '#c43d4b'};
const number = (value, digits = 1) => value == null || !Number.isFinite(Number(value)) ? '—' : Number(value).toFixed(digits);
const labels = {OK: 'Adecuada', WARNING: 'Con avisos', INVALID: 'No utilizable'};

function table(target, columns, rows, select) {
  target.replaceChildren();
  const head = document.createElement('thead'), tr = document.createElement('tr');
  for (const [, label] of columns) { const th = document.createElement('th'); th.textContent = label; tr.append(th); }
  if (select) { const th = document.createElement('th'); th.textContent = 'Inspeccionar'; tr.append(th); }
  head.append(tr);
  const body = document.createElement('tbody');
  for (const row of rows) {
    const line = document.createElement('tr');
    for (const [key, label] of columns) {
      const td = document.createElement('td');
      const value = row[key];
      td.dataset.label = label;
      if (key === 'severity') td.dataset.severity = value;
      td.textContent = typeof value === 'number' ? (Number.isInteger(value) ? String(value) : number(value, 2)) : String(value ?? '—');
      line.append(td);
    }
    if (select) {
      const cell = document.createElement('td'), button = document.createElement('button');
      button.type = 'button'; button.className = 'text-button'; button.textContent = 'Ver señal';
      button.addEventListener('click', () => select(row)); cell.append(button); line.append(cell);
    }
    body.append(line);
  }
  target.append(head, body);
  if (!rows.length) {
    const line = document.createElement('tr'), cell = document.createElement('td');
    cell.colSpan = columns.length + (select ? 1 : 0); cell.className = 'table-empty';
    cell.textContent = 'No hay registros para esta vista.'; line.append(cell); body.append(line);
  }
}

export function drawSignal(target, rows, series, center, unit) {
  target.replaceChildren();
  if (!rows.length) { target.textContent = 'No hay datos de este sensor en el intervalo.'; return; }
  const ns = 'http://www.w3.org/2000/svg';
  const element = (tag, attributes = {}, text = '') => {
    const item = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
    item.textContent = text; return item;
  };
  const svg = element('svg', {viewBox: '0 0 820 285', role: 'group', tabindex: '0', 'aria-label': `Señal ${unit}, cinco segundos antes y después del evento. Usa las flechas izquierda y derecha para recorrer las muestras.`});
  const values = rows.flatMap(row => series.map(([key]) => row[key])).filter(value => value != null && Number.isFinite(value));
  let low = Math.min(0, ...values), high = Math.max(1, ...values);
  const padding = Math.max((high - low) * .08, .01); low -= padding; high += padding;
  const x = time => 62 + (time - (center - 5)) / 10 * 735;
  const y = value => 225 - (value - low) / (high - low) * 190;
  for (let index = 0; index <= 4; index++) {
    const value = low + (high - low) * index / 4;
    svg.append(element('line', {x1: 62, x2: 797, y1: y(value), y2: y(value), stroke: '#dfe4e8'}),
      element('text', {x: 52, y: y(value) + 4, 'text-anchor': 'end'}, number(value, 2)));
  }
  for (let second = -5; second <= 5; second++) {
    svg.append(element('text', {x: x(center + second), y: 246, 'text-anchor': 'middle'}, number(center + second, 1)));
  }
  svg.append(element('text', {x: 62, y: 19}, unit), element('text', {x: 410, y: 275, 'text-anchor': 'middle'}, 'Segundos transcurridos'),
    element('line', {x1: x(center), x2: x(center), y1: 33, y2: 225, stroke: '#b6243a', 'stroke-dasharray': '5 4'}));
  for (const [key, label, color] of series) {
    let points = [], previous = null;
    const flush = () => {
      if (points.length) svg.append(element('polyline', {points: points.join(' '), fill: 'none', stroke: color, 'stroke-width': 1.7}));
      points = [];
    };
    for (const row of rows) {
      if (row[key] == null || !Number.isFinite(row[key])) { flush(); previous = null; continue; }
      if (previous && (row.continuous_block !== previous.continuous_block || row.seconds_elapsed - previous.seconds_elapsed > 1)) flush();
      points.push(`${x(row.seconds_elapsed)},${y(row[key])}`); previous = row;
    }
    flush();
    const legend = document.createElement('span'); legend.textContent = label; legend.style.color = color;
    target.append(legend, document.createTextNode('  '));
  }
  const cursor = element('line', {y1: 33, y2: 225, stroke: '#536779', visibility: 'hidden'});
  const tooltip = element('text', {x: 790, y: 19, 'text-anchor': 'end'});
  svg.append(cursor, tooltip);
  let cursorIndex = 0;
  const showRow = row => {
    cursorIndex = rows.indexOf(row);
    cursor.setAttribute('x1', x(row.seconds_elapsed)); cursor.setAttribute('x2', x(row.seconds_elapsed)); cursor.setAttribute('visibility', 'visible');
    tooltip.textContent = `${number(row.seconds_elapsed, 2)} s · ${series.map(([key, label]) => `${label}: ${number(row[key], 2)}`).join(' · ')}`;
  };
  svg.addEventListener('pointermove', event => {
    const time = center - 5 + ((event.clientX - svg.getBoundingClientRect().left) / svg.getBoundingClientRect().width * 820 - 62) / 735 * 10;
    const row = rows.reduce((best, item) => Math.abs(item.seconds_elapsed - time) < Math.abs(best.seconds_elapsed - time) ? item : best);
    showRow(row);
  });
  svg.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    cursorIndex = event.key === 'Home' ? 0 : event.key === 'End' ? rows.length - 1 : Math.max(0, Math.min(rows.length - 1, cursorIndex + (event.key === 'ArrowRight' ? 1 : -1)));
    showRow(rows[cursorIndex]);
  });
  svg.addEventListener('pointerleave', () => { cursor.setAttribute('visibility', 'hidden'); tooltip.textContent = ''; });
  target.append(svg);
}

export class V0View {
  constructor(api, current, report) {
    this.api = api; this.current = current; this.report = report; this.map = null; this.revision = 0;
    for (const button of document.querySelectorAll('[data-tab]')) button.addEventListener('click', () => this.tab(button.dataset.tab));
    $('analysis-form').addEventListener('submit', event => { event.preventDefault(); this.open(this.current().job).catch(report); });
    $('threshold').addEventListener('input', () => { $('threshold-value').textContent = number($('threshold').value); });
    for (const input of document.querySelectorAll('[name=severity]')) input.addEventListener('change', () => this.events());
    for (const id of ['event-search', 'event-from', 'event-until', 'event-score', 'event-speed', 'event-gps']) $(id).addEventListener('input', () => this.events());
    $('events-reset').addEventListener('click', () => { this.resetFilters(); this.events(); });
    $('signal-event').addEventListener('change', () => this.signal($('signal-event').value).catch(report));
    $('download-events').addEventListener('click', () => this.download('events.csv', 'eventos_detectados.csv').catch(report));
    $('download-map').addEventListener('click', () => this.download('map.html', 'mapa_v0.html').catch(report));
    const tabs = [...document.querySelectorAll('[data-tab]')];
    tabs.forEach((button, index) => button.addEventListener('keydown', event => {
      const next = event.key === 'ArrowRight' ? (index + 1) % tabs.length : event.key === 'ArrowLeft' ? (index + tabs.length - 1) % tabs.length : null;
      if (next !== null) { event.preventDefault(); this.tab(tabs[next].dataset.tab); tabs[next].focus(); }
    }));
  }
  clear() {
    this.revision++; this.data = null; this.parameters = null;
    if (this.map) { this.map.remove(); this.map = null; }
    for (const id of ['quality-table', 'gaps', 'events-table', 'annotations-table', 'acceleration-chart', 'gyro-chart', 'signal-event', 'summary-quality', 'summary-events']) $(id).replaceChildren();
    for (const id of ['analysis-policy', 'preprocessing-note', 'signal-note', 'events-note']) $(id).textContent = '';
    $('analysis-tools').hidden = true; $('v0-tabs').hidden = true; $('analysis-note').textContent = '';
    $('analysis-submit').disabled = true;
    $('analysis-policy').hidden = true;
    this.resetFilters();
    this.tab('summary', false);
  }
  resetFilters() {
    for (const id of ['event-search', 'event-from', 'event-until', 'event-score', 'event-speed', 'event-gps']) $(id).value = '';
    document.querySelectorAll('[name=severity]').forEach(input => { input.checked = true; });
  }
  tab(name, notify = true) {
    for (const button of document.querySelectorAll('[data-tab]')) {
      const active = button.dataset.tab === name;
      button.setAttribute('aria-selected', String(active)); button.tabIndex = active ? 0 : -1;
      $(`tab-${button.dataset.tab}`).hidden = !active;
    }
    if (name === 'map') setTimeout(() => this.map?.invalidateSize(), 0);
    if (notify) document.dispatchEvent(new CustomEvent('vial:tab', {detail: name}));
  }
  async open(job) {
    if (!job) return;
    const revision = ++this.revision, owner = this.api.userId;
    const valid = () => revision === this.revision && this.current().job === job && this.api.userId === owner;
    const parameters = {threshold: Number($('threshold').value), segment_meters: Number($('segment-metres').value)};
    $('analysis-submit').disabled = true;
    $('analysis-note').textContent = 'Analizando con el motor del V0…';
    try {
      const data = await (await this.api.request(`/v1/jobs/${job}/analysis`, {method: 'POST',
        headers: {'Content-Type': 'application/json'}, body: JSON.stringify(parameters)})).json();
      if (!valid()) return;
      this.data = data; this.parameters = parameters;
      this.render(); $('analysis-note').textContent = 'Análisis V0 disponible. Los parámetros se aplican a esta vista; el ZIP original se conserva.';
      document.getElementById('parameters-dialog').close();
    } catch (error) {
      if (valid()) { $('analysis-note').textContent = error.message; throw error; }
    } finally { if (valid()) $('analysis-submit').disabled = false; }
  }
  render() {
    const data = this.data, summary = data.summary;
    $('warnings').replaceChildren();
    for (const warning of data.warnings) { const item = document.createElement('li'); item.textContent = warning; $('warnings').append(item); }
    $('analysis-tools').hidden = false; $('v0-tabs').hidden = false;
    $('analysis-policy').hidden = false;
    $('metrics').replaceChildren();
    for (const [label, value] of [['Duración', `${number(summary.duration_seconds, 0)} s`], ['Distancia GPS observada', `${number(summary.distance_km, 2)} km`],
      ['Velocidad media', `${number(summary.mean_speed_kmh)} km/h`], ['Detecciones', summary.detection_status === 'EVALUATED' ? summary.event_count : 'No evaluadas'],
      ['Calidad', labels[summary.quality_status] ?? summary.quality_status]]) {
      const item = document.createElement('div'); item.className = 'metric'; const strong = document.createElement('strong'), text = document.createElement('span');
      strong.textContent = value; text.textContent = label; item.append(strong, text); $('metrics').append(item);
    }
    const reasons = summary.processing_policy?.reasons ?? [];
    $('analysis-policy').textContent = reasons.includes('NATIVE_DETECTOR_NOT_VALIDATED') ? 'Captura nativa: trayectoria, calidad y anotaciones disponibles. La detección automática y el procesamiento de señal siguen pendientes de validación.' :
      summary.detection_status === 'EVALUATED' ? 'Detección experimental V0. Las categorías de severidad y estado vial no constituyen una escala validada.' :
      'Detección no evaluada. Revisa la calidad de los datos y la cobertura continua de GPS.';
    const sensors = Object.entries(data.quality.sensors).map(([name, sensor]) => ({...sensor, sensor: name,
      status: labels[sensor.status] ?? sensor.status, gaps_count: sensor.gaps.length, issues_text: sensor.issues.join('; ') || 'Sin incidencias'}));
    table($('quality-table'), [['sensor', 'Sensor'], ['status', 'Estado'], ['record_count', 'Registros'], ['sampling_hz', 'Hz'], ['gaps_count', 'Cortes'], ['issues_text', 'Observaciones']], sensors);
    $('summary-quality').replaceChildren();
    for (const sensor of sensors) {
      const line = document.createElement('div'); line.className = 'summary-line';
      const name = document.createElement('span'), badge = document.createElement('span');
      name.textContent = sensor.sensor; badge.className = 'badge'; badge.textContent = sensor.status; line.append(name, badge); $('summary-quality').append(line);
    }
    $('summary-events').replaceChildren();
    for (const event of data.events.slice(0, 3)) {
      const line = document.createElement('div'); line.className = 'summary-line';
      const name = document.createElement('span'), button = document.createElement('button');
      name.textContent = `${event.event_id} · ${event.severity}`; button.type = 'button'; button.className = 'text-button'; button.textContent = 'Ver señal';
      button.addEventListener('click', () => { this.tab('signal'); this.signal(event.event_id).catch(this.report); });
      line.append(name, button); $('summary-events').append(line);
    }
    if (!data.events.length) $('summary-events').textContent = summary.detection_status === 'EVALUATED' ? 'No hay candidatos con estos parámetros.' : 'Detección no evaluada para este perfil.';
    $('gaps').replaceChildren();
    for (const [name, sensor] of Object.entries(data.quality.sensors)) if (sensor.gaps.length) {
      const details = document.createElement('details'), title = document.createElement('summary'), grid = document.createElement('table');
      title.textContent = `Cortes detectados · ${name} (${sensor.gaps.length})`;
      table(grid, [['start_seconds', 'Inicio (s)'], ['end_seconds', 'Fin (s)'], ['duration_seconds', 'Duración (s)']], sensor.gaps);
      details.append(title, grid); $('gaps').append(details);
    }
    $('preprocessing-note').textContent = data.preprocessing.sampling_hz > 0 ? `Gravedad: ${data.preprocessing.gravity_compensation}. Frecuencia usada: ${number(data.preprocessing.sampling_hz, 2)} Hz.` : 'Señal sin procesar: modo de inspección.';
    $('annotations-section').hidden = !data.annotations.length;
    table($('annotations-table'), [['timestamp', 'Fecha'], ['seconds_elapsed', 'Tiempo (s)'], ['event_type', 'Tipo']],
      data.annotations.map(row => ({...row, event_type: row.event_type ?? row.label ?? row.type})));
    const gpsSelect = $('event-gps'), priorGps = gpsSelect.value;
    gpsSelect.replaceChildren(new Option('Todos', ''));
    for (const status of new Set(data.events.map(event => event.gps_status).filter(Boolean))) gpsSelect.append(new Option(status, status));
    gpsSelect.value = [...gpsSelect.options].some(option => option.value === priorGps) ? priorGps : '';
    this.events();
    $('signal-event').replaceChildren();
    for (const event of data.events) { const option = document.createElement('option'); option.value = event.event_id; option.textContent = `${event.event_id} · ${event.severity} · ${number(event.seconds_elapsed, 2)} s`; $('signal-event').append(option); }
    $('signal-controls').hidden = !data.events.length;
    $('signal-note').textContent = data.events.length ? 'Selecciona un evento para revisar cinco segundos antes y después.' : 'No hay eventos evaluados para inspeccionar la señal con estos datos y parámetros.';
    $('acceleration-chart').replaceChildren(); $('gyro-chart').replaceChildren();
    this.drawMap();
    document.dispatchEvent(new CustomEvent('vial:analysis-ready'));
    if (data.events.length) this.signal(data.events[0].event_id).catch(this.report);
  }
  events() {
    if (!this.data) return;
    const severities = [...document.querySelectorAll('[name=severity]:checked')].map(input => input.value);
    const rows = filterEvents(this.data.events, {severities, query: $('event-search').value,
      from: $('event-from').value, until: $('event-until').value, score: $('event-score').value,
      speed: $('event-speed').value, gps: $('event-gps').value});
    table($('events-table'), [['event_id', 'Evento'], ['timestamp', 'Fecha'], ['severity', 'Severidad'], ['event_score', 'Puntaje'], ['speed_kmh', 'km/h'], ['gps_status', 'GPS']], rows,
      row => { this.tab('signal'); $('signal-event').value = row.event_id; this.signal(row.event_id).catch(this.report); });
    $('events-note').textContent = `${rows.length} eventos visibles de ${this.data.events_total}.` + (this.data.events_truncated ? ' La tabla muestra hasta 5.000; el CSV contiene el conjunto completo.' : '');
  }
  drawMap() {
    if (this.map) this.map.remove();
    $('map').hidden = false; $('map-note').hidden = false;
    this.map = L.map('map').setView([-33.45, -70.66], 5);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      // OSM requires a Referer. Send only our origin, never a page path or OAuth code.
      referrerPolicy: 'origin',
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(this.map);
    const route = L.geoJSON(this.data.trajectory, {style: {color: '#315d86', weight: 3}, pointToLayer: (_feature, position) => L.circleMarker(position, {radius: 4})}).addTo(this.map);
    const segments = L.layerGroup().addTo(this.map), candidates = L.layerGroup().addTo(this.map);
    for (const segment of this.data.segments) {
      const label = document.createElement('span'); label.textContent = `${segment.segment_id} · ${segment.condition} · ${number(segment.road_condition_score)}`;
      L.polyline([[segment.start_latitude, segment.start_longitude], [segment.end_latitude, segment.end_longitude]], {color: conditionColors[segment.condition] ?? '#777', weight: 7}).bindTooltip(label).addTo(segments);
    }
    for (const event of this.data.events) if (event.gps_status === 'OK' && event.latitude != null && event.longitude != null) {
      const label = document.createElement('span'); label.textContent = `${event.event_id} · ${event.severity} · ${number(event.event_score, 2)}`;
      L.circleMarker([event.latitude, event.longitude], {radius: 6, color: '#fff', weight: 1, fillOpacity: .95, fillColor: severityColors[event.severity]}).bindTooltip(label)
        .on('click', () => { this.tab('signal'); $('signal-event').value = event.event_id; this.signal(event.event_id).catch(this.report); }).addTo(candidates);
    }
    L.control.layers(null, {'Trayectoria GPS': route, 'Segmentos experimentales': segments, 'Candidatos por severidad': candidates}, {collapsed: true}).addTo(this.map);
    const legend = L.control({position: 'bottomleft'});
    legend.onAdd = () => {
      const box = L.DomUtil.create('div', 'shared-map-legend');
      for (const [key, color] of Object.entries(severityColors)) { const row = document.createElement('div'), dot = document.createElement('span'); dot.textContent = '● '; dot.style.color = color; row.append(dot, document.createTextNode(key)); box.append(row); }
      L.DomEvent.disableClickPropagation(box); return box;
    };
    legend.addTo(this.map);
    if (route.getBounds().isValid()) this.map.fitBounds(route.getBounds(), {padding: [24, 24], maxZoom: 16});
    watchMapSize(this.map, route.getBounds());
  }
  async signal(event) {
    if (!this.data || !event) return;
    const revision = this.revision, job = this.current().job, owner = this.api.userId, sequence = this.signalSequence = (this.signalSequence ?? 0) + 1;
    $('signal-event').value = event;
    const result = await (await this.api.request(`/v1/jobs/${job}/analysis/events/${encodeURIComponent(event)}/signal`, {method: 'POST',
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify(this.parameters)})).json();
    if (revision !== this.revision || sequence !== this.signalSequence || owner !== this.api.userId || job !== this.current().job) return;
    drawSignal($('acceleration-chart'), result.acceleration, [['dynamic_magnitude', 'Magnitud dinámica', '#315d86'], ['smoothed_magnitude', 'Suavizada', '#d26b32']], result.center_seconds, 'Aceleración (m/s²)');
    drawSignal($('gyro-chart'), result.gyroscope, [['magnitude', 'Magnitud angular', '#6b577b']], result.center_seconds, 'Giroscopio (rad/s)');
    $('signal-note').textContent = `${event}: intervalo de ±5 s.` + (result.sampled ? ' Vista reducida a 10.000 puntos por sensor.' : '');
  }
  async download(kind, name) {
    if (!this.parameters) return;
    const revision = this.revision, job = this.current().job, owner = this.api.userId;
    const response = await this.api.request(`/v1/jobs/${job}/analysis/${kind}`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(this.parameters)});
    const blob = await response.blob();
    if (revision !== this.revision || job !== this.current().job || owner !== this.api.userId) return;
    const url = URL.createObjectURL(blob), link = document.createElement('a'); link.href = url; link.download = name; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }
}
