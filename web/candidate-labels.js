// Shared by the web map and the APK's credential-free map renderer.
export function candidatePresentation(properties = {}) {
  const prediction = properties.classification;
  const classified = prediction?.status === 'CLASSIFIED';
  const type = classified ? prediction.proposed_event_type : null;
  const title = type === 'BACHE' ? 'Posible bache' :
    type === 'LOMO_DE_TORO' ? 'Posible lomo de toro' : 'Anomalía V0 · sin tipo';
  const color = type === 'BACHE' ? '#bd293b' : type === 'LOMO_DE_TORO' ? '#7c3aed' : '#64748b';
  const context = prediction?.signal_context === 'CAMINO_MALO_REFERENCIADO' ? 'vibración sostenida referenciada' :
    prediction?.signal_context === 'TRANQUILA_PROVISIONAL' ? 'señal tranquila provisional' : null;
  const intensity = ['LEVE', 'MEDIA', 'ALTA'].includes(properties.severity) ? properties.severity : 'sin clasificar';
  const details = ['Experimental · requiere revisión', `Intensidad de señal V0: ${intensity}`];
  if (type === 'BACHE' || type === 'LOMO_DE_TORO') {
    details.push('Tipo propuesto por el modelo');
    if (context) details.push(`Contexto: ${context}`);
  } else details.push('Clasificación del modelo no disponible');
  return {title, color, description: [title, ...details].join(' · ')};
}
