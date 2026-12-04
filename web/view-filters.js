/** Presentation-only filters over returned rows; never change analysis or server data. */
export function filterJobs(rows, query = '', status = '') {
  const search = query.trim().toLocaleLowerCase('es');
  return rows.filter(row => (!status || row.status === status) && (!search || row.filename.toLocaleLowerCase('es').includes(search)));
}

export function filterEvents(rows, filters = {}) {
  const lower = filters.from ? new Date(filters.from).getTime() : null;
  const upper = filters.until ? new Date(filters.until).getTime() : null;
  const search = (filters.query ?? '').trim().toLocaleLowerCase('es');
  return rows.filter(row => {
    if (filters.severities && !filters.severities.includes(row.severity)) return false;
    if (search && !String(row.event_id).toLocaleLowerCase('es').includes(search)) return false;
    const time = row.timestamp == null ? NaN : new Date(row.timestamp).getTime();
    if (lower != null && (!Number.isFinite(time) || time < lower)) return false;
    if (upper != null && (!Number.isFinite(time) || time > upper)) return false;
    if (filters.score !== '' && filters.score != null && (row.event_score == null || row.event_score < Number(filters.score))) return false;
    if (filters.speed !== '' && filters.speed != null && (row.speed_kmh == null || row.speed_kmh < Number(filters.speed))) return false;
    return !filters.gps || row.gps_status === filters.gps;
  });
}
