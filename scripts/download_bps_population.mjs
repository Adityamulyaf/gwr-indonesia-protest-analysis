// Operate the public BPS year selector and archive its original table response.
import { spawn } from 'node:child_process';
import { mkdtemp, mkdir, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

const reconciliation = process.argv.includes('--reconciliation');
const destination = reconciliation ? 'data/raw/reconciliation/bps' : 'data/raw/indicators/bps_3b';
await mkdir(destination, { recursive: true });
const profile = await mkdtemp(path.join(tmpdir(), 'bps-browser-'));
const browser = spawn(process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  ['--headless=new', '--disable-gpu', '--no-first-run', '--remote-debugging-port=0',
   '--user-data-dir=' + profile, 'about:blank'], { windowsHide: true, stdio: 'ignore' });
const tables = reconciliation ? [
  [621,0,'persentase-penduduk-miskin'], [415,0,'rata-rata-lama-sekolah'],
  [2824,585,'tingkat-pengangguran-terbuka'], [416,0,'pengeluaran-per-kapita-disesuaikan'],
  [2790,23,'jumlah-penduduk-menurut-kelompok-umur'], [413,0,'-metode-baru--indeks-pembangunan-manusia--ipm-'],
].map(([v,t,slug]) => [String(v),Buffer.from(v+'#2').toString('base64'),slug,v,t]) : [
  ['male', 'Mjc5MSMy', 'jumlah-penduduk-laki-laki-menurut-kabupaten-kota-dan-kelompok-umur', 2791],
  ['female', 'Mjc5MiMy', 'jumlah-penduduk-perempuan-menurut-kabupaten-kota-dan-kelompok-umur', 2792],
];
let ws;
try {
  let port;
  for (let attempt = 0; attempt < 100 && !port; attempt++) {
    await delay(200);
    try { port = (await readFile(path.join(profile, 'DevToolsActivePort'), 'utf8')).split(/\s/)[0]; }
    catch { /* Browser is starting. */ }
  }
  const tabs = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
  ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = fail; });
  let sequence = 0;
  const pending = new Map();
  const responses = new Map();
  const finished = new Set();
  ws.onmessage = ({data}) => {
    const m = JSON.parse(data);
    if (pending.has(m.id)) {
      const {ok, fail} = pending.get(m.id);
      pending.delete(m.id);
      if (m.error) fail(Error(m.error.message)); else ok(m.result);
    }
    if (m.method === 'Network.responseReceived' && ['Fetch','XHR'].includes(m.params.type)) {
      responses.set(m.params.requestId, m.params.response.url);
    }
    if (m.method === 'Network.loadingFinished') finished.add(m.params.requestId);
  };
  function call(method, params = {}) {
    const id = ++sequence;
    return new Promise((ok, fail) => {
      pending.set(id, {ok, fail});
      ws.send(JSON.stringify({id, method, params}));
    });
  }
  async function evaluate(expression) {
    const r = await call('Runtime.evaluate', {expression, returnByValue:true});
    return r.result.value;
  }
  await call('Network.enable', {maxTotalBufferSize:30000000,maxResourceBufferSize:10000000});
  await call('Page.enable');
  for (const [sex, id, slug, variable, category=23] of tables) {
    if (reconciliation && variable === 413) {
      const html = await readFile(path.join(destination,sex+'.html'),'utf8')
        .catch(error => { if (error.code !== 'ENOENT') throw error; });
      if (html !== undefined) {
        if (!html.includes('110141301240')) throw Error('Arsip IPM tidak sesuai');
        await readFile(path.join(destination,sex+'.meta.json'),'utf8');
        continue;
      }
    }
    const existing = await readFile(path.join(destination,sex+'.response'),'utf8')
      .catch(error => { if (error.code !== 'ENOENT') throw error; });
    if (existing !== undefined) {
      if (!existing.includes('1101'+variable+String(category)+'1240')) throw Error('Arsip tidak sesuai: '+sex);
      await readFile(path.join(destination,sex+'.meta.json'),'utf8');
      continue;
    }
    const url = 'https://www.bps.go.id/id/statistics-table/2/' + id + '/' + slug + '.html';
    await call('Page.navigate', {url});
    let ready = false;
    for (let i=0; i<100 && !ready; i++) {
      await delay(400);
      if (await evaluate("[...document.querySelectorAll('button')].some(e=>e.textContent.trim()==='2024')")) { ready='button'; break; }
      ready = await evaluate("Boolean(document.querySelector('input[role=combobox]'))");
    }
    if (!ready) throw Error('Pemilih tahun belum tersedia');
    if (reconciliation && variable === 413) {
      const source = await evaluate("document.documentElement.outerHTML");
      if (source.includes('110141301240')) {
        await writeFile(path.join(destination,sex+'.html'),source,{flag:'wx'});
        await writeFile(path.join(destination,sex+'.meta.json'),JSON.stringify({url,downloaded:new Date().toISOString(),format:'initial page'},null,2),{flag:'wx'});
        console.log('413 tersimpan dari halaman awal');
        continue;
      }
    }
    if (ready === 'button') {
      // A table whose latest edition is 2024 can already have this tab active.
      await evaluate("[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='2023')?.click()");
      await delay(1500);
      await evaluate("[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='2024').click()");
    } else {
    await evaluate("document.querySelector('input[role=combobox]').focus()");
    await call('Input.insertText', {text:'2024'});
    await delay(400);
    const picked = await evaluate("(() => { const o=[...document.querySelectorAll('[role=option]')].find(e=>e.textContent.trim()==='2024'); if(o)o.click();return Boolean(o); })()");
    if (!picked) throw Error('Opsi tahun 2024 tidak ditemukan');
    }
    let saved = false;
    for (let i=0; i<100 && !saved; i++) {
      await delay(400);
      for (const [key, endpoint] of responses) {
        if (!finished.has(key)) continue;
        responses.delete(key);
        const {body} = await call('Network.getResponseBody', {requestId:key}).catch(()=>({body:''}));
        if (!body.includes('1101'+variable+String(category)+'1240')) continue;
        await writeFile(path.join(destination,sex+'.response'),body);
        await writeFile(path.join(destination,sex+'.meta.json'),JSON.stringify({url,endpoint,downloaded:new Date().toISOString()},null,2));
        saved = true;
        break;
      }
    }
    if (!saved) throw Error('Respons terverifikasi 2024 tidak ditemukan untuk '+sex);
    console.log(sex+' 2024 tersimpan');
  }
} finally {
  ws?.close();
  browser.kill();
}
