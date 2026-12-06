// Chrome DevTools MCP duman testi (stdio JSON-RPC): initialize → tools/list → navigate_page → evaluate_script.
// Kullanım: node tools/mcp/chrome_devtools_smoke.js   (.mcp.json ile aynı sabit sürüm ve bayraklar)
const { spawn } = require('child_process'); const fs = require('fs'), os = require('os'), path = require('path');
const page = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'kmmcp-')), 'p.html');
fs.writeFileSync(page, '<title>KM</title><h1 id=x>Kirik Muhur MCP</h1>');
const p = spawn('npx', ['-y','chrome-devtools-mcp@1.15.0','--headless','--isolated','--no-usage-statistics','--executablePath','/opt/pw-browsers/chromium','--chromeArg=--no-sandbox'], { stdio: ['pipe','pipe','pipe'] });
let buf = '', id = 0; const wait = {};
p.stdout.on('data', d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { const l = buf.slice(0, i); buf = buf.slice(i + 1); try { const m = JSON.parse(l); if (wait[m.id]) wait[m.id](m); } catch (e) {} } });
const rpc = (method, params) => new Promise(r => { const n = ++id; wait[n] = r; p.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: n, method, params }) + '\n'); });
(async () => {
  const init = await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'km-test', version: '1' } });
  console.log('server', JSON.stringify(init.result.serverInfo));
  p.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n');
  const tl = await rpc('tools/list', {}); console.log('tools', tl.result.tools.length);
  const nav = await rpc('tools/call', { name: 'navigate_page', arguments: { pageId: 1, type: 'url', url: 'file://' + page } });
  console.log('navigate', JSON.stringify(nav.result?.content?.[0]?.text||nav.error).slice(0,200));
  const lp = await rpc('tools/call', { name: 'list_pages', arguments: {} }); console.log('pages', JSON.stringify(lp.result?.content?.[0]?.text).slice(0, 300));
  const ev = await rpc('tools/call', { name: 'evaluate_script', arguments: { pageId: 1, function: '() => document.title + " | " + (document.querySelector("h1")||{}).textContent' } });
  console.log('eval', JSON.stringify(ev.result?.content?.[0]?.text || ev.error).slice(0, 200));
  const ok = /KM \| Kirik Muhur MCP/.test(ev.result?.content?.[0]?.text || '');
  console.log(ok ? 'SONUC GECTI' : 'SONUC KALDI'); p.kill(); process.exit(ok ? 0 : 1);
})();
setTimeout(() => { console.log('TIMEOUT'); p.kill(); process.exit(1); }, 120000);
