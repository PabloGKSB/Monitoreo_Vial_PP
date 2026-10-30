// Only the temporary PKCE verifier survives the trip to Google. Sessions stay
// in memory, including the session returned by the short-lived OAuth client.
const KEY = 'mv-google-oauth';
const PENDING = `${KEY}-pending`;
const MAX_AGE = 10 * 60 * 1000;
const AUTH_PARAMS = ['code', 'sb_flow_id', 'error', 'error_code', 'error_description'];
const EXPIRED = 'El acceso con Google venció o se abrió en otra pestaña. Pulsa Continuar con Google nuevamente.';

export function clearGoogleAttempt(storage) {
  for (let index = storage.length - 1; index >= 0; index--) {
    const key = storage.key(index);
    if (key?.startsWith(`${KEY}-`)) storage.removeItem(key);
  }
}

export function oauthStorage(storage, now = Date.now) {
  const memory = new Map();
  const verifier = key => key.startsWith(`${KEY}-`) && key.endsWith('-code-verifier');
  return {
    getItem(key) {
      if (!verifier(key)) return memory.get(key) ?? null;
      try {
        const entry = JSON.parse(storage.getItem(key));
        if (entry && now() >= entry.created && now() - entry.created < MAX_AGE) return entry.value;
      } catch { /* An interrupted or expired attempt is discarded. */ }
      storage.removeItem(key);
      return null;
    },
    setItem(key, value) {
      if (verifier(key)) storage.setItem(key, JSON.stringify({value, created: now()}));
      else memory.set(key, value);
    },
    removeItem(key) {
      memory.delete(key);
      if (verifier(key)) storage.removeItem(key);
    },
  };
}

function oauthClient(config, createClient, storage, now) {
  return createClient(config.supabase_url, config.publishable_key, {auth: {
    flowType: 'pkce', storageKey: KEY, storage: oauthStorage(storage, now),
    persistSession: true, autoRefreshToken: false, detectSessionInUrl: false,
  }});
}

export async function startGoogle(config, {createClient, storage, origin, now = Date.now}) {
  clearGoogleAttempt(storage);
  let client;
  try {
    storage.setItem(PENDING, String(now()));
    client = oauthClient(config, createClient, storage, now);
    const {data, error} = await client.auth.signInWithOAuth({provider: 'google', options: {
      redirectTo: `${origin}/`, skipBrowserRedirect: true, queryParams: {prompt: 'select_account'},
    }});
    if (error || !data?.url) throw new Error();
    return data.url;
  } catch {
    clearGoogleAttempt(storage);
    throw new Error('No se pudo abrir Google. Permite el almacenamiento de esta pestaña e inténtalo nuevamente.');
  } finally {
    await client?.auth.dispose();
  }
}

export async function finishGoogle(config, {createClient, storage, url, replaceUrl, now = Date.now}) {
  const current = new URL(url);
  const fragment = new URLSearchParams(current.hash.slice(1));
  const callback = AUTH_PARAMS.some(key => current.searchParams.has(key)) ||
    ['error', 'access_token', 'refresh_token'].some(key => fragment.has(key));
  if (!callback) return null;
  const code = current.searchParams.get('code');
  const flowId = current.searchParams.get('sb_flow_id');
  const denied = (current.searchParams.get('error') ?? fragment.get('error')) === 'access_denied';
  const failed = current.searchParams.has('error') || fragment.has('error');
  for (const key of AUTH_PARAMS) current.searchParams.delete(key);
  current.hash = '';
  // Remove the single-use code and provider errors before making any requests.
  replaceUrl(`${current.pathname}${current.search}`);
  let client;
  try {
    const started = Number(storage.getItem(PENDING));
    if (!started || now() < started || now() - started >= MAX_AGE) throw new Error(EXPIRED);
    if (denied) throw new Error('Cancelaste el acceso con Google. Puedes volver a intentarlo.');
    if (failed || !code) throw new Error('Google no pudo completar el acceso. Inténtalo nuevamente.');
    client = oauthClient(config, createClient, storage, now);
    const {data, error} = await client.auth.exchangeCodeForSession(code, flowId ? {flowId} : undefined);
    if (error || !data?.session) throw new Error('No se pudo confirmar la sesión de Google. Inténtalo nuevamente.');
    return data.session;
  } finally {
    clearGoogleAttempt(storage);
    await client?.auth.dispose();
  }
}
