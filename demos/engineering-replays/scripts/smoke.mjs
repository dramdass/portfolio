import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { spawn } from 'node:child_process'
import { mkdtemp, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const root = new URL('../', import.meta.url)
const chromeBin = process.env.CHROME_BIN || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const assets = {
  '/': 'index.html',
  '/index.html': 'index.html',
  '/static/assets/engineering-replays.js': 'static/assets/engineering-replays.js',
  '/static/assets/engineering-replays.css': 'static/assets/engineering-replays.css',
}
const pause = ms => new Promise(r => setTimeout(r, ms))

async function stopProcess(proc, timeoutMs = 1500) {
  if (!proc || proc.exitCode !== null || proc.signalCode !== null) return
  await new Promise(resolve => {
    const timer = setTimeout(() => {
      try { proc.kill('SIGKILL') } catch {}
      resolve()
    }, timeoutMs)
    proc.once('exit', () => { clearTimeout(timer); resolve() })
    try { proc.kill('SIGTERM') } catch { clearTimeout(timer); resolve() }
  })
}

const serverErrors = [], httpErrors = [], pageErrors = [], consoleErrors = [], externalRequests = []
let temp, server, chrome, ws
const pending = new Map()
const loadWaiters = []
const rejectAll = reason => {
  const err = reason instanceof Error ? reason : new Error(String(reason))
  for (const op of pending.values()) {
    clearTimeout(op.timer)
    op.reject(err)
  }
  pending.clear()
  while (loadWaiters.length) {
    const waiter = loadWaiters.shift()
    clearTimeout(waiter.timer)
    waiter.reject(err)
  }
}

try {
  temp = await mkdtemp(join(tmpdir(), 'portfolio-replay-smoke-'))
  server = createServer(async (req, res) => {
    const path = new URL(req.url, 'http://localhost').pathname
    if (path === '/favicon.ico') { res.writeHead(200, {'Content-Type': 'image/x-icon'}); res.end(); return }
    const file = assets[path]
    if (!file) { serverErrors.push(`HTTP 404 ${path}`); res.writeHead(404); res.end(); return }
    try {
      const data = await readFile(new URL(file, root))
      res.writeHead(200, {'Content-Type': file.endsWith('.js') ? 'text/javascript; charset=utf-8' : file.endsWith('.css') ? 'text/css; charset=utf-8' : 'text/html; charset=utf-8'})
      res.end(data)
    } catch (e) {
      serverErrors.push(`HTTP 500 ${path}: ${e}`)
      if (!res.headersSent) res.writeHead(500).end(String(e))
      else res.end()
    }
  })
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  const origin = 'http://127.0.0.1:' + server.address().port

  let log = '', spawnError = null
  chrome = spawn(chromeBin, [
    '--headless=new', '--disable-gpu', '--disable-dev-shm-usage', '--no-first-run',
    '--disable-background-networking', '--disable-extensions', '--disable-sync',
    '--no-default-browser-check', '--disable-component-update',
    '--remote-debugging-port=0', '--user-data-dir=' + join(temp, 'profile'), 'about:blank',
  ], {stdio: ['ignore', 'ignore', 'pipe']})
  chrome.stderr.on('data', chunk => { log = (log + String(chunk)).slice(-4096) })
  chrome.on('error', err => { spawnError = err; rejectAll(err) })
  chrome.on('exit', (code, signal) => {
    if (pending.size > 0 || loadWaiters.length > 0) {
      rejectAll(new Error(`Chromium exited unexpectedly (code=${code}, signal=${signal}): ${log.slice(-600)}`))
    }
  })

  let port
  for (let i = 0; i < 300 && !port && !spawnError && chrome.exitCode === null; i++) {
    try { port = (await readFile(join(temp, 'profile', 'DevToolsActivePort'), 'utf8')).split('\n')[0] } catch {}
    if (!port) await pause(100)
  }
  if (spawnError) throw spawnError
  assert.ok(port, 'Browser startup failed ' + log.slice(-600))
  const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()
  const page = pages.find(p => p.type === 'page')
  assert.ok(page, 'No browser page target found')
  ws = new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, {once: true})
    ws.addEventListener('error', () => reject(new Error('WebSocket CDP connection failed')), {once: true})
  })
  ws.addEventListener('close', () => rejectAll('Chromium CDP WebSocket closed'))
  ws.addEventListener('error', () => rejectAll('Chromium CDP WebSocket error'))

  let seq = 0
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data)
    if (m.id) {
      const op = pending.get(m.id)
      if (!op) return
      pending.delete(m.id)
      clearTimeout(op.timer)
      if (m.error) op.reject(Error(JSON.stringify(m.error)))
      else op.resolve(m.result)
      return
    }
    if (m.method === 'Page.loadEventFired') {
      while (loadWaiters.length) {
        const waiter = loadWaiters.shift()
        clearTimeout(waiter.timer)
        waiter.resolve()
      }
    } else if (m.method === 'Runtime.exceptionThrown') {
      pageErrors.push(JSON.stringify(m.params?.exceptionDetails || m.params))
    } else if (m.method === 'Runtime.consoleAPICalled' && m.params?.type === 'error') {
      consoleErrors.push(JSON.stringify(m.params.args || m.params))
    } else if (m.method === 'Log.entryAdded' && m.params?.entry?.level === 'error') {
      consoleErrors.push(JSON.stringify(m.params.entry))
    } else if (m.method === 'Network.requestWillBeSent') {
      const reqUrl = m.params?.request?.url || ''
      if (reqUrl && !reqUrl.startsWith(origin) && !reqUrl.startsWith('about:') && !reqUrl.startsWith('data:')) {
        externalRequests.push(reqUrl)
      }
    } else if (m.method === 'Network.responseReceived') {
      const r = m.params?.response
      if (r && typeof r.url === 'string' && r.url.startsWith(origin) && r.status !== 200) {
        httpErrors.push(`HTTP ${r.status} ${r.url}`)
      }
    } else if (m.method === 'Network.loadingFailed' && !m.params?.canceled) {
      httpErrors.push(`Network.loadingFailed ${JSON.stringify(m.params)}`)
    }
  })

  const call = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++seq
    const timer = setTimeout(() => {
      pending.delete(id)
      reject(new Error(`CDP call timed out after 15000ms: ${method}`))
    }, 15000)
    pending.set(id, {resolve, reject, timer})
    ws.send(JSON.stringify({id, method, params}))
  })
  const evaluate = async expression => {
    const r = await call('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true})
    if (r.exceptionDetails) throw Error(JSON.stringify(r.exceptionDetails))
    return r.result.value
  }
  const waitLoad = (url, timeoutMs = 15000) => new Promise((resolve, reject) => {
    const waiter = {resolve, reject, timer: null}
    waiter.timer = setTimeout(() => {
      const idx = loadWaiters.indexOf(waiter)
      if (idx !== -1) loadWaiters.splice(idx, 1)
      reject(new Error(`Page.loadEventFired timed out for ${url}`))
    }, timeoutMs)
    loadWaiters.push(waiter)
  })
  const navigate = async (fragment = '') => {
    const url = origin + '/' + fragment
    const blank = waitLoad('about:blank')
    await call('Page.navigate', {url: 'about:blank'})
    await blank
    const loaded = waitLoad(url)
    await call('Page.navigate', {url})
    await loaded
  }

  await call('Page.enable')
  await call('Runtime.enable')
  await call('Log.enable')
  await call('Network.enable')

  for (const width of [320, 390, 768, 1440]) {
    await call('Emulation.setDeviceMetricsOverride', {width, height: 800, deviceScaleFactor: 1, mobile: false})
    await navigate()
    await evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    const layout = await evaluate("({outerWidth:window.innerWidth,width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,h1:document.querySelectorAll('h1').length,cards:document.querySelectorAll('details[data-replay]').length,unbound:document.querySelectorAll('details[data-replay]:not([data-replay-bound=true])').length})")
    assert.equal(layout.outerWidth, width)
    assert.ok(layout.width <= width && layout.width > 0, JSON.stringify(layout))
    assert.ok(layout.scroll <= layout.width, JSON.stringify(layout))
    assert.equal(layout.h1, 1)
    assert.equal(layout.cards, 10)
    assert.equal(layout.unbound, 0)
    console.log('Viewport', width, 'no page overflow; cards', layout.cards)
  }

  await navigate('#modelplane')
  assert.equal(await evaluate("document.querySelector('#modelplane').open"), true)
  assert.equal(await evaluate("document.querySelector('#evals-start a').href"), 'https://dramdass.com/labs/engineering-replays/#atif-replay')

  await evaluate("let card=document.querySelector('#modelplane');card.querySelector('[data-action=start]').click();card.querySelector('[data-action=next]').focus()")
  await call('Input.dispatchKeyEvent', {type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, nativeVirtualKeyCode: 13, text: '\r', unmodifiedText: '\r'})
  await call('Input.dispatchKeyEvent', {type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13})
  assert.equal(await evaluate("document.querySelector('#modelplane [data-step]').value"), '1')
  assert.ok(await evaluate("document.querySelector('#modelplane [role=status]').textContent.includes('Step 2')"))
  await evaluate("let c=document.querySelector('#modelplane [data-control=identity]');c.value='reuse';c.dispatchEvent(new Event('change',{bubbles:true}));let s=document.querySelector('#modelplane [data-step]');s.value=s.max;s.dispatchEvent(new Event('input',{bubbles:true}))")
  assert.match(await evaluate("document.querySelector('#modelplane [data-frame]').textContent"), /Immutable claim mismatch/)
  console.log('Keyboard progression, announcement, control and slider verified')

  await navigate('#tako-analyst')
  assert.equal(await evaluate("document.querySelector('#tako-analyst').open"), true)
  await navigate('#inference-sre')
  assert.equal(await evaluate("document.querySelector('#inference-sre').open"), true)
  assert.match(await evaluate("document.querySelector('#inference-sre [data-frame]').textContent"), /Verified recovery/)
  await evaluate("(()=>{let e=document.querySelector('#inference-sre [data-control=approval]');e.value='deny';e.dispatchEvent(new Event('change',{bubbles:true}))})()")
  assert.match(await evaluate("document.querySelector('#inference-sre [data-frame]').textContent"), /Safe escalation: no mutation/)
  await evaluate("(()=>{let e=document.querySelector('#inference-sre [data-control=claim]');e.value='premature';e.dispatchEvent(new Event('change',{bubbles:true}))})()")
  assert.match(await evaluate("document.querySelector('#inference-sre [data-frame]').textContent"), /False completion/)
  assert.ok(await evaluate("document.querySelector('#inference-sre [role=status]').textContent.includes('False completion')"))
  await evaluate("location.hash='serving-capacity'")
  await pause(70)
  assert.equal(await evaluate("document.querySelector('#serving-capacity').open"), true)
  await evaluate("(()=>{const el=document.querySelector('#serving-capacity [data-control=recipe]');el.value='vllm2';el.dispatchEvent(new Event('change',{bubbles:true}))})()")
  assert.match(await evaluate("document.querySelector('#serving-capacity [data-frame]').textContent"), /Too close to call/)
  console.log('Inference incident direct anchor, approval denial and false terminal claim verified')

  await call('Emulation.setScriptExecutionDisabled', {value: true})
  await navigate()
  const fallback = await evaluate("({controls:document.querySelector('#modelplane [data-control]').disabled,frame:document.querySelector('#modelplane [data-frame]').textContent,links:document.querySelector('#modelplane .replay-evidence').textContent})")
  assert.equal(fallback.controls, true)
  assert.match(fallback.frame, /New layout converged/)
  assert.match(fallback.links, /Evidence and limits/)
  console.log('Static default and evidence survive without scripts')

  assert.deepEqual(externalRequests, [], 'Unexpected non-origin network requests')
  assert.deepEqual(serverErrors, [], 'Unexpected non-200 HTTP responses served')
  assert.deepEqual(httpErrors, [], 'Unexpected browser network/HTTP errors')
  assert.deepEqual(pageErrors, [], 'Unexpected uncaught page errors')
  assert.deepEqual(consoleErrors, [], 'Unexpected browser console errors')
} finally {
  rejectAll('Smoke session closed')
  try { ws?.close() } catch {}
  await stopProcess(chrome)
  server?.closeAllConnections?.()
  server?.close()
  if (temp) await rm(temp, {recursive: true, force: true, maxRetries: 5, retryDelay: 100}).catch(() => {})
}
