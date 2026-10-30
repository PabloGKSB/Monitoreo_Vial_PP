import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

export function drawSharedMap(element, collection) {
  const map = L.map(element);
  const routes = L.layerGroup().addTo(map);
  const reports = L.layerGroup().addTo(map);
  const candidates = L.layerGroup().addTo(map);
  const layers = L.geoJSON(collection, {
    style: {color: '#315d86', weight: 3},
    pointToLayer: (feature, point) => L.circleMarker(point, {
      radius: feature.properties?.kind === 'candidate' ? 9 : feature.properties?.kind === 'report' ? 7 : 3,
      color: '#fff', weight: 1, fillOpacity: .9,
      fillColor: feature.properties?.kind === 'candidate' ? '#bd293b' :
        feature.properties?.kind === 'report' ? '#d26b32' : '#315d86',
    }),
    onEachFeature: (feature, layer) => {
      const label = document.createElement('span');
      const kind = feature.properties?.kind;
      label.textContent = kind === 'candidate' ?
        `Posible bache · detección automática experimental · señal ${feature.properties.severity ?? 'sin clasificar'}` :
        kind === 'report' ? `${feature.properties.event_type} · marca manual por revisar` : 'Recorrido compartido';
      layer.bindTooltip(label, {sticky: true});
      layer.bindPopup(label.cloneNode(true));
      (kind === 'candidate' ? candidates : kind === 'report' ? reports : routes).addLayer(layer);
    },
  });
  if (layers.getBounds().isValid()) map.fitBounds(layers.getBounds(), {padding: [24, 24], maxZoom: 16});
  else map.setView([-35.5, -71], 5);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, referrerPolicy: 'origin',
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  L.control.layers(null, {'Posibles baches automáticos': candidates, 'Marcas manuales': reports,
    'Recorridos': routes}, {collapsed: true}).addTo(map);
  const legend = L.control({position: 'bottomleft'});
  legend.onAdd = () => {
    const box = L.DomUtil.create('div', 'shared-map-legend');
    box.style.cssText = 'background:#fff;color:#192431;padding:6px 9px;border-radius:4px;font:12px/1.5 sans-serif;box-shadow:0 1px 5px #0004';
    for (const [color, text] of [['#bd293b', 'Posible bache · automático'], ['#d26b32', 'Marca manual'], ['#315d86', 'Recorrido']]) {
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
  return map;
}

export class SharedMapView {
  constructor(api, report) {
    this.api = api; this.report = report; this.map = null; this.version = 0; this.offset = 0;
    document.getElementById('shared-reload').addEventListener('click', () => this.load().catch(report));
    document.getElementById('shared-more').addEventListener('click', () => this.load(false).catch(report));
  }
  clear() {
    this.version++; this.features = []; this.offset = 0; this.summary = {}; this.unlocated = 0;
    this.map?.remove(); this.map = null;
    document.getElementById('shared-note').textContent = '';
    document.getElementById('shared-more').hidden = true;
  }
  async load(reset = true) {
    const version = ++this.version, owner = this.api.userId;
    const offset = reset ? 0 : this.offset;
    if (offset == null) return;
    const data = await (await this.api.request(`/v1/map?limit=20&offset=${offset}`)).json();
    if (version !== this.version || owner !== this.api.userId) return;
    this.features = reset ? data.features : [...this.features, ...data.features];
    if (reset) { this.summary = {}; this.unlocated = 0; }
    for (const [key, value] of Object.entries(data.detection_summary ?? {}))
      this.summary[key] = (this.summary[key] ?? 0) + value;
    this.unlocated += data.unlocated_reports ?? 0;
    this.offset = data.next_offset;
    this.map?.remove();
    this.map = drawSharedMap('shared-map', {type: 'FeatureCollection', features: this.features});
    const marks = this.features.filter(feature => feature.properties.kind === 'report').length;
    const automatic = this.features.filter(feature => feature.properties.kind === 'candidate').length;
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
