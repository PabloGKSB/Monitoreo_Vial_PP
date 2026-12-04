const $ = id => document.getElementById(id);
const views = {
  shared: ['Mapa general', 'Explora las capturas compartidas por las cuentas del piloto.'],
  history: ['Mis recorridos', 'Consulta tu historial, selecciona una captura o carga un nuevo ZIP.'],
  summary: ['Resumen del recorrido', 'Una mirada a la trayectoria, la calidad y los resultados de tu captura.'],
  map: ['Mapa del recorrido', 'Trayectoria observada, segmentos y candidatos del análisis individual.'],
  quality: ['Calidad de sensores', 'Revisa frecuencias, registros, cortes y observaciones de adquisición.'],
  events: ['Detecciones experimentales', 'Filtra los eventos reales del análisis e inspecciona su señal.'],
  signal: ['Análisis de señales', 'Explora cinco segundos antes y después del evento seleccionado.'],
};
const paths = {
  map: 'm3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6m6-3v15m6-12v15',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  globe: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M3 12h18m-9-9c5 5 5 13 0 18-5-5-5-13 0-18',
  routes: 'M6 4h14M6 12h14M6 20h14M2 4h.1M2 12h.1M2 20h.1',
  route: 'M6 3v5c0 3 12 5 12 8v5M3 3h6M15 21h6',
  signal: 'M2 12h4l3-8 5 16 3-8h5', activity: 'M3 17V7m6 10V3m6 14v-7m6 7V5',
  target: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0m-5 0a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  sliders: 'M4 3v8m0 4v6m8-18v3m0 4v11m8-18v11m0 4v3M1 11h6M9 6h6m2 8h6',
  lock: 'M5 10h14v11H5zM8 10V6a4 4 0 0 1 8 0v4',
  logout: 'M9 3H3v18h6m6-14 5 5-5 5m-6-5h11', plus: 'M12 5v14M5 12h14',
  close: 'm6 6 12 12M6 18 18 6', menu: 'M3 6h18M3 12h18M3 18h18',
  download: 'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
  upload: 'M12 16V4m-5 5 5-5 5 5M4 16v5h16v-5',
  refresh: 'M20 7a8 8 0 1 0 1 8m-1-12v5h-5', info: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0m-9-1v6m0-10v.1',
};

export class WorkspaceView {
  constructor(onViewChange) {
    this.onViewChange = onViewChange; this.view = 'shared'; this.hasSelection = false; this.analyst = false;
    for (const node of document.querySelectorAll('[data-icon]')) {
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      for (const [key, value] of Object.entries({viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.7', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true'})) svg.setAttribute(key, value);
      const path = document.createElementNS(svg.namespaceURI, 'path'); path.setAttribute('d', paths[node.dataset.icon] ?? paths.info); svg.append(path); node.replaceChildren(svg);
    }
    document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => this.navigate(button.dataset.view, true)));
    document.querySelectorAll('[data-open]').forEach(button => button.addEventListener('click', () => {
      if (button.hasAttribute('data-analyst') && !this.analyst) return;
      this.menu(false); const dialog = $(button.dataset.open); this.returnFocus = button;
      if (!dialog.open) dialog.showModal();
    }));
    document.querySelectorAll('dialog').forEach(dialog => {
      dialog.querySelectorAll('[data-close]').forEach(button => button.addEventListener('click', () => dialog.close()));
      dialog.addEventListener('close', () => {
        if (this.returnFocus?.getClientRects().length) this.returnFocus.focus();
        else if (matchMedia('(max-width:767px)').matches) $('menu-toggle').focus();
      });
      const feedback = document.createElement('p'); feedback.dataset.dialogStatus = ''; feedback.role = 'status'; feedback.hidden = true;
      dialog.querySelector('.dialog-heading').after(feedback);
    });
    $('menu-toggle').addEventListener('click', () => this.menu(true));
    $('menu-close').addEventListener('click', () => this.menu(false));
    $('menu-backdrop').addEventListener('click', () => this.menu(false));
    $('sidebar').addEventListener('keydown', event => {
      if (!$('sidebar').classList.contains('is-open')) return;
      if (event.key === 'Escape') { event.preventDefault(); this.menu(false); }
      if (event.key !== 'Tab') return;
      const nodes = [...$('sidebar').querySelectorAll('button,a')].filter(node => node.getClientRects().length && !node.disabled);
      const index = nodes.indexOf(document.activeElement);
      if (event.shiftKey && index <= 0) { event.preventDefault(); nodes.at(-1)?.focus(); }
      else if (!event.shiftKey && index === nodes.length - 1) { event.preventDefault(); nodes[0]?.focus(); }
    });
    matchMedia('(min-width:768px)').addEventListener('change', () => this.menu(false));
    document.addEventListener('vial:tab', event => this.navigate(event.detail));
    document.addEventListener('vial:analysis-ready', () => this.render());
    $('archive').addEventListener('change', () => { $('upload-file-name').textContent = $('archive').files[0]?.name ?? ''; });
    const drop = document.querySelector('.upload-drop');
    drop.addEventListener('dragover', event => event.preventDefault());
    drop.addEventListener('drop', event => {
      event.preventDefault(); if (!event.dataTransfer.files.length) return;
      const transfer = new DataTransfer(); transfer.items.add(event.dataTransfer.files[0]); $('archive').files = transfer.files;
      $('archive').dispatchEvent(new Event('change'));
    });
  }
  menu(open) {
    const active = open && matchMedia('(max-width:767px)').matches;
    $('sidebar').classList.toggle('is-open', active); $('workspace-body').inert = active;
    $('menu-backdrop').hidden = !active; $('menu-toggle').setAttribute('aria-expanded', String(active));
    if (active) { $('sidebar').setAttribute('role', 'dialog'); $('sidebar').setAttribute('aria-modal', 'true'); $('menu-close').focus(); }
    else { $('sidebar').removeAttribute('role'); $('sidebar').removeAttribute('aria-modal'); if (document.activeElement?.closest('#sidebar') && matchMedia('(max-width:767px)').matches) $('menu-toggle').focus(); }
  }
  setSession(analyst) { this.analyst = analyst; this.hasSelection = false; document.querySelector('.skip-link').href = '#workspace-content'; this.navigate('shared'); }
  select() { this.hasSelection = true; this.navigate('summary', true); }
  clear() {
    document.querySelector('.skip-link').href = '#main-content';
    this.hasSelection = false; this.analyst = false; this.menu(false);
    document.querySelectorAll('dialog[open]').forEach(dialog => dialog.close());
    $('history-search').value = ''; $('history-status').value = ''; this.render();
  }
  navigate(view, focus = false) {
    if (!views[view]) return;
    this.view = !this.analyst && ['map', 'quality', 'events', 'signal'].includes(view) ? 'summary' : view;
    this.menu(false); this.render();
    if (focus) $('view-title').focus({preventScroll: true});
  }
  render() {
    const [title, description] = views[this.view];
    $('view-title').textContent = title; $('breadcrumb-view').textContent = title; $('view-description').textContent = description;
    for (const node of document.querySelectorAll('[data-analyst]')) node.hidden = !this.analyst;
    for (const node of document.querySelectorAll('[data-view-section]')) node.hidden = node.dataset.viewSection !== this.view;
    for (const button of document.querySelectorAll('.main-nav [data-view]')) {
      if (button.dataset.view === this.view) button.setAttribute('aria-current', 'page'); else button.removeAttribute('aria-current');
    }
    const resultView = !['shared', 'history'].includes(this.view);
    $('result-panel').hidden = !this.hasSelection || !resultView;
    $('selection-empty').hidden = this.hasSelection || !resultView;
    $('summary-content').hidden = this.view !== 'summary';
    $('v0-tabs').hidden = !this.hasSelection || !this.analyst || this.view === 'summary';
    for (const node of document.querySelectorAll('[data-selected]')) node.disabled = !this.hasSelection;
    this.onViewChange?.(this.view);
  }
}
