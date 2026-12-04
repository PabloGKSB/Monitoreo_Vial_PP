import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {candidatePresentation} from './candidate-labels.js';

export function watchMapSize(map, bounds) {
  if (typeof ResizeObserver === 'undefined') return;
  let fitted = false;
  const observer = new ResizeObserver(entries => {
    if (!entries[0].contentRect.width || !entries[0].contentRect.height) return;
    map.invalidateSize();
    if (!fitted && bounds?.isValid()) { map.fitBounds(bounds, {padding: [24, 24], maxZoom: 16}); fitted = true; }
  });
  observer.observe(map.getContainer()); map.on('unload', () => observer.disconnect());
}

export function drawSharedMap(element, collection, {privateView = false} = {}) {
  const map = L.map(element);
  const routes = L.layerGroup().addTo(map);
  const reports = L.layerGroup().addTo(map);
  const candidates = L.layerGroup().addTo(map);
  const layers = L.geoJSON(collection, {
    style: {color: '#315d86', weight: 3},
    pointToLayer: (feature, point) => L.circleMarker(point, {
      radius: feature.properties?.kind === 'candidate' ? 9 : feature.properties?.kind === 'report' ? 7 : 3,
      color: '#fff', weight: 1, fillOpacity: .9,
      fillColor: feature.properties?.kind === 'candidate' ? candidatePresentation(feature.properties).color :
        feature.properties?.kind === 'report' ? '#d26b32' : '#315d86',
    }),
    onEachFeature: (feature, layer) => {
      const label = document.createElement('span');
      const kind = feature.properties?.kind;
      label.textContent = kind === 'candidate' ?
        candidatePresentation(feature.properties).description :
        kind === 'report' ? `${feature.properties.event_type} · marca manual por revisar` : privateView ? 'Trayectoria GPS del recorrido seleccionado' : 'Recorrido compartido';
      layer.bindTooltip(label, {sticky: true});
      layer.bindPopup(label.cloneNode(true), {maxWidth: 280,
        autoPanPaddingTopLeft: [16, 64], autoPanPaddingBottomRight: [16, 150]});
      (kind === 'candidate' ? candidates : kind === 'report' ? reports : routes).addLayer(layer);
    },
  });
  if (layers.getBounds().isValid()) map.fitBounds(layers.getBounds(), {padding: [24, 24], maxZoom: 16});
  else map.setView([-35.5, -71], 5);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, referrerPolicy: 'origin',
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  L.control.layers(null, privateView ? {'Trayectoria GPS': routes} : {'Candidatos automáticos': candidates, 'Marcas manuales': reports,
    'Recorridos': routes}, {collapsed: true}).addTo(map);
  const legend = L.control({position: 'bottomleft'});
  legend.onAdd = () => {
    const box = L.DomUtil.create('div', 'shared-map-legend');
    box.style.cssText = 'background:#fff;color:#29415f;padding:8px 12px;border:1px solid #dce4ee;border-radius:8px;font:12px/1.7 sans-serif';
    for (const [color, text] of (privateView ? [['#315d86', 'Trayectoria GPS observada']] : [['#bd293b', 'Posible bache · modelo'], ['#7c3aed', 'Posible lomo · modelo'], ['#64748b', 'Anomalía V0 · sin tipo'], ['#d26b32', 'Marca manual'], ['#315d86', 'Recorrido']])) {
      const row = document.createElement('div'), dot = document.createElement('span');
      dot.textContent = '● '; dot.style.color = color;
      row.append(dot, document.createTextNode(text)); box.append(row);
    }
    L.DomEvent.disableClickPropagation(box);
    return box;
  };
  legend.addTo(map);
  reports.eachLayer(layer => layer.bringToFront?.());
  candidates.eachLayer(layer => layer.bringToFront?.());
  watchMapSize(map, layers.getBounds());
  return map;
}

export class SharedMapView {
  constructor(api, report) {
    this.api = api; this.report = report; this.map = null; this.version = 0; this.offset = 0;
    document.getElementById('shared-reload').addEventListener('click', () => this.load().catch(report));
    document.getElementById('shared-more').addEventListener('click', () => this.load(false).catch(report));
    this.filters = new URLSearchParams();
    document.getElementById('shared-filters')?.addEventListener('submit', event => {
      event.preventDefault(); this.applyFilters().catch(report);
    });
    document.getElementById('shared-reset')?.addEventListener('click', () => {
      document.getElementById('shared-filters').reset(); this.bbox = null; this.applyFilters().catch(report);
    });
    document.getElementById('shared-area')?.addEventListener('click', () => {
      if (!this.map) return;
      const bounds = this.map.getBounds(); this.bbox = [bounds.getWest(), bounds.getSouth(), bounds.getEast(), bounds.getNorth()].join(',');
      this.applyFilters().catch(report);
    });
  }
  async applyFilters() {
    const read = id => document.getElementById(id)?.value ?? '';
    if (read('shared-since') && read('shared-until') && new Date(read('shared-since')) > new Date(read('shared-until'))) throw new Error('La fecha inicial debe ser anterior a la final.');
    const filters = new URLSearchParams();
    if (read('shared-since')) filters.set('since', new Date(read('shared-since')).toISOString());
    if (read('shared-until')) filters.set('until', new Date(read('shared-until')).toISOString());
    if (read('shared-kind')) filters.set('kind', read('shared-kind'));
    if (read('shared-event-type')) filters.set('event_type', read('shared-event-type'));
    if (this.bbox) filters.set('bbox', this.bbox);
    this.filters = filters;
    const note = document.getElementById('shared-filter-note');
    if (note) note.textContent = 'Fechas de carga.' + (this.bbox ? ' Área visible aplicada; «Limpiar» elimina el límite geográfico.' : ' Sin límite de área.');
    await this.load();
  }
  clear() {
    this.version++; this.features = []; this.offset = 0; this.summary = {}; this.unlocated = 0;
    this.map?.remove(); this.map = null;
    document.getElementById('shared-note').textContent = '';
    document.getElementById('shared-more').hidden = true;
    this.filters = new URLSearchParams(); this.bbox = null;
    document.getElementById('shared-filters')?.reset();
    for (const id of ['shared-candidates', 'shared-reports', 'shared-trips']) { const node = document.getElementById(id); if (node) node.textContent = '—'; }
  }
  async load(reset = true) {
    const version = ++this.version, owner = this.api.userId;
    const offset = reset ? 0 : this.offset;
    if (offset == null) return;
    const parameters = new URLSearchParams(this.filters); parameters.set('limit', '20'); parameters.set('offset', String(offset));
    const data = await (await this.api.request(`/v1/map?${parameters}`)).json();
    if (version !== this.version || owner !== this.api.userId) return;
    this.features = reset ? data.features : [...this.features, ...data.features];
    if (reset) { this.summary = {}; this.unlocated = 0; this.trips = 0; }
    this.trips = (this.trips ?? 0) + (data.trips_in_page ?? 0);
    for (const [key, value] of Object.entries(data.detection_summary ?? {}))
      this.summary[key] = (this.summary[key] ?? 0) + value;
    this.unlocated += data.unlocated_reports ?? 0;
    this.offset = data.next_offset;
    this.map?.remove();
    this.map = drawSharedMap('shared-map', {type: 'FeatureCollection', features: this.features});
    const marks = this.features.filter(feature => feature.properties.kind === 'report').length;
    const automatic = this.features.filter(feature => feature.properties.kind === 'candidate').length;
    for (const [id, value] of [['shared-candidates', automatic], ['shared-reports', marks], ['shared-trips', this.trips]]) { const node = document.getElementById(id); if (node) node.textContent = String(value); }
    const types = document.getElementById('shared-event-type');
    if (types) for (const feature of this.features) {
      const value = feature.properties?.event_type;
      if (value && ![...types.options].some(option => option.value === value)) types.append(new Option(value, value));
    }
    document.getElementById('shared-note').textContent = `${automatic} posibles baches automáticos (rojo) · ${marks} marcas manuales (naranja). Requieren revisión; no son baches confirmados. ` +
      `${this.summary.evaluated_trips ?? 0} recorridos evaluados. ` +
      ((this.summary.not_evaluated_trips ?? 0) ? `${this.summary.not_evaluated_trips} sin datos suficientes para evaluar. ` : '') +
      ((this.summary.pending_trips ?? 0) ? `${this.summary.pending_trips} pendientes de análisis automático. ` : '') +
      ((this.summary.failed_trips ?? 0) ? `${this.summary.failed_trips} no pudieron analizarse; revisa el original. ` : '') +
      ((this.summary.unlocated_candidates ?? 0) ? `${this.summary.unlocated_candidates} detecciones sin GPS cercano se omiten. ` : '') +
      (this.unlocated ? `${this.unlocated} marcas manuales sin GPS cercano se omiten. ` : '') +
      ((this.summary.truncated_trips ?? 0) ? 'Se muestran hasta 5000 detecciones por recorrido.' : '');
    document.getElementById('shared-more').hidden = data.next_offset == null;
  }
}
