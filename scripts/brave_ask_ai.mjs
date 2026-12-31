// Keyless Brave Search "Ask AI" — проверка (протокол из beast-ofcourse/atom-proxy proxy.js)
import crypto from 'node:crypto';

const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36';

function parseTapData(raw) {
  const result = {};
  if (!raw || raw.type !== 'data' || !Array.isArray(raw.nodes)) return result;
  for (const node of raw.nodes) {
    if (!node || node.type !== 'data' || !Array.isArray(node.data) || node.data.length < 2) continue;
    const nd = node.data;
    const schema = nd[0];
    if (!schema || typeof schema !== 'object' || Array.isArray(schema)) continue;
    const pageIdx = schema.page;
    if (!(typeof pageIdx === 'number' && pageIdx > 0 && pageIdx < nd.length)) continue;
    if (nd[pageIdx] !== 'tap') continue;
    const tokenIdx = schema.token;
    if (typeof tokenIdx === 'number' && tokenIdx > 0 && tokenIdx < nd.length) {
      const token = nd[tokenIdx];
      if (token && typeof token === 'object' && !Array.isArray(token)) {
        for (const [k, vi] of Object.entries(token)) {
          if (typeof vi === 'number' && vi > 0 && vi < nd.length) result[k] = nd[vi];
        }
      }
    }
    break;
  }
  return result;
}

const prompt = process.argv[2] || 'Reply with exactly: OK';
const isDeep = process.argv.includes('--deep');

const dataParams = new URLSearchParams({ q: prompt, 'x-sveltekit-invalidated': '11' });
if (isDeep) dataParams.set('enable_research', 'true');
const dataUrl = `https://search.brave.com/ask/__data.json?${dataParams}`;
const r1 = await fetch(dataUrl, {
  headers: {
    accept: 'application/json', 'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache', pragma: 'no-cache', 'user-agent': UA,
    referer: 'https://search.brave.com/ask?q=&source=llmSuggest',
  },
});
console.log('__data.json ->', r1.status);
if (!r1.ok) { console.log((await r1.text()).slice(0, 300)); process.exit(1); }
const tapData = parseTapData(JSON.parse(await r1.text()));
console.log('nonce?', !!tapData.nonce, 'sig?', !!tapData.sig);
if (!tapData.nonce || !tapData.sig) { console.log(Object.keys(tapData).slice(0, 20)); process.exit(1); }

const symKey = crypto.randomBytes(32).toString('base64url').replace(/=+$/g, '');
const newParams = new URLSearchParams({
  language: 'en', country: 'us', ui_lang: 'en-us', safesearch: 'moderate',
  force_safesearch: '0', units_of_measurement: 'metric', use_location: '1',
  geoloc: '50.457x30.532', premium_cookie_name: '__Secure-sku#brave-search-premium',
  symmetric_key: symKey, source: isDeep ? 'newThread' : 'llmSuggest',
  enable_research: isDeep ? 'true' : 'false', q: prompt,
  nonce: tapData.nonce, sig: tapData.sig,
});
const r2 = await fetch(`https://search.brave.com/api/tap/v1/new?${newParams}`, {
  headers: {
    accept: 'application/json', 'user-agent': UA,
    referer: `https://search.brave.com/ask?q=${encodeURIComponent(prompt)}&source=newThread`,
  },
});
console.log('/new ->', r2.status);
const b2 = await r2.text();
let convId;
try { convId = JSON.parse(b2).id; } catch { console.log(b2.slice(0, 300)); process.exit(1); }
console.log('convId?', !!convId);

const streamParams = new URLSearchParams({
  language: 'en', country: 'us', ui_lang: 'en-us', safesearch: 'moderate',
  force_safesearch: '0', units_of_measurement: 'metric', use_location: '1',
  geoloc: '50.457x30.532', premium_cookie_name: '__Secure-sku#brave-search-premium',
  id: convId, query: prompt, symmetric_key: symKey, enable_inline_entities: 'true',
});
const r3 = await fetch(`https://search.brave.com/api/tap/v1/stream?${streamParams}`, {
  headers: {
    accept: 'text/event-stream', 'user-agent': UA, origin: 'https://search.brave.com',
    referer: `https://search.brave.com/ask?q=${encodeURIComponent(prompt)}&source=newThread&conversation=${convId}`,
  },
});
console.log('/stream ->', r3.status, r3.headers.get('content-type'));
const txt = await r3.text();
console.log('stream bytes:', txt.length);
console.log(txt.slice(0, 1200));
