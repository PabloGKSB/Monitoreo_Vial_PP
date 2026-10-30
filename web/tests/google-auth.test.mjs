import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {createClient} from '@supabase/supabase-js';
import {finishGoogle, oauthStorage, startGoogle} from '../google-auth.js';

const config = {supabase_url: 'https://oauth-fixture.supabase.co', publishable_key: 'fixture-public-key'};
const origin = 'https://vial.example';
const now = () => 1000000;

function tabStorage() {
  const entries = new Map();
  return {
    get length() { return entries.size; },
    key: index => [...entries.keys()][index],
    getItem: key => entries.get(key) ?? null,
    setItem: (key, value) => entries.set(key, String(value)),
    removeItem: key => entries.delete(key),
  };
}

function sdk(fetcher) {
  return (url, key, options) => createClient(url, key, {...options, global: {fetch: fetcher}});
}

test('PKCE survives navigation; a real SDK exchanges the verifier and never stores tokens in the tab', async () => {
  const storage = tabStorage();
  storage.setItem('unrelated', 'preserved');
  const requests = [];
  const token = {access_token: 'fixture-access', refresh_token: 'fixture-refresh',
    token_type: 'bearer', expires_in: 3600, user: {id: 'fixture-user'}};
  const factory = sdk(async (url, options) => {
    requests.push({url, options});
    return new Response(JSON.stringify(token), {headers: {'Content-Type': 'application/json'}});
  });
  const target = new URL(await startGoogle(config, {createClient: factory, storage, origin, now}));
  assert.equal(target.origin, config.supabase_url);
  assert.equal(target.searchParams.get('provider'), 'google');
  assert.equal(target.searchParams.get('redirect_to'), `${origin}/`);
  assert.equal(target.searchParams.get('code_challenge_method'), 's256');
  assert.ok(target.searchParams.get('code_challenge'));
  assert.equal(requests.length, 0);
  const verifier = JSON.parse(JSON.parse(storage.getItem('mv-google-oauth-code-verifier')).value);
  assert.equal(target.searchParams.get('code_challenge'),
    createHash('sha256').update(verifier).digest('base64url'));
  let cleaned;
  const session = await finishGoogle(config, {createClient: factory, storage, now,
    url: `${origin}/?code=single-use-fixture&keep=yes`, replaceUrl: value => { cleaned = value; }});
  assert.equal(cleaned, '/?keep=yes');
  assert.equal(session.access_token, token.access_token);
  assert.equal(requests.length, 1);
  assert.ok(String(requests[0].url).includes('/token?grant_type=pkce'));
  const body = JSON.parse(requests[0].options.body);
  assert.equal(body.auth_code, 'single-use-fixture');
  assert.equal(body.code_verifier, verifier);
  assert.equal(storage.length, 1);
  assert.equal(storage.getItem('unrelated'), 'preserved');
});

test('the storage adapter retains session tokens only in its own memory', () => {
  const storage = tabStorage();
  const first = oauthStorage(storage, now);
  first.setItem('mv-google-oauth', 'private-session');
  first.setItem('mv-google-oauth-user', 'private-user');
  first.setItem('mv-google-oauth-code-verifier', 'temporary-verifier');
  assert.equal(storage.length, 1);
  assert.equal(first.getItem('mv-google-oauth'), 'private-session');
  const reloaded = oauthStorage(storage, now);
  assert.equal(reloaded.getItem('mv-google-oauth'), null);
  assert.equal(reloaded.getItem('mv-google-oauth-user'), null);
  assert.equal(reloaded.getItem('mv-google-oauth-code-verifier'), 'temporary-verifier');
  assert.equal(oauthStorage(storage, () => now() + 600000).getItem('mv-google-oauth-code-verifier'), null);
  assert.equal(storage.length, 0);
});

test('a cancelled sign-in cleans the URL and attempt without exposing provider details', async () => {
  const storage = tabStorage();
  storage.setItem('mv-google-oauth-pending', now());
  let cleaned;
  await assert.rejects(finishGoogle(config, {storage, now,
    createClient: () => assert.fail('must not create a client'),
    url: `${origin}/?error=access_denied&error_description=private-provider-detail`,
    replaceUrl: value => { cleaned = value; }}), /Cancelaste/);
  assert.equal(cleaned, '/');
  assert.equal(storage.length, 0);
});

test('unsolicited, expired and cross-tab callbacks are rejected before sending their codes', async () => {
  for (const started of [null, now() - 600000, now() + 1]) {
    const storage = tabStorage();
    if (started !== null) storage.setItem('mv-google-oauth-pending', started);
    let cleaned;
    await assert.rejects(finishGoogle(config, {storage, now,
      createClient: () => assert.fail('must not create a client'),
      url: `${origin}/?code=unsolicited`, replaceUrl: value => { cleaned = value; }}), /venció/);
    assert.equal(cleaned, '/');
    assert.equal(storage.length, 0);
  }
});

test('a failed code exchange erases the attempt and only returns a generic error', async () => {
  const storage = tabStorage();
  const factory = sdk(async () => new Response(JSON.stringify({error: 'invalid_grant',
    error_description: 'private-detail'}), {status: 400, headers: {'Content-Type': 'application/json'}}));
  await startGoogle(config, {createClient: factory, storage, origin, now});
  await assert.rejects(finishGoogle(config, {createClient: factory, storage, now,
    url: `${origin}/?code=reused`, replaceUrl: () => {}}), /No se pudo confirmar/);
  assert.equal(storage.length, 0);
});

test('a denied storage write prevents leaving for Google', async () => {
  const storage = tabStorage();
  storage.setItem = () => { throw new Error('SecurityError'); };
  await assert.rejects(startGoogle(config, {storage, origin, now,
    createClient: () => assert.fail('must not create a client')}), /almacenamiento/);
});

test('a normal visit never creates an OAuth client', async () => {
  const session = await finishGoogle(config, {storage: tabStorage(), now,
    url: `${origin}/`, replaceUrl: () => assert.fail('must not rewrite a normal URL'),
    createClient: () => assert.fail('must not create a client')});
  assert.equal(session, null);
});
