import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'

const source = readFileSync(new URL('../static/assets/engineering-replays.js', import.meta.url), 'utf8')
const model = runInNewContext(source + ';EngineeringReplays')

let markup = model.render()
const rewrite = (target, replacement, label) => {
  const next = markup.replaceAll(target, replacement)
  assert.notEqual(next, markup, `expected replacement did not match: ${label}`)
  markup = next
}
rewrite('href="/labs/chat-analytics/', 'href="https://dramdass.com/labs/chat-analytics/', 'chat-analytics link')
rewrite('href="/labs/fpl-eval/', 'href="https://dramdass.com/labs/fpl-eval/', 'fpl-eval link')
rewrite('<script src="/assets/engineering-replays.js" defer></script>', '<script src="./static/assets/engineering-replays.js" defer></script>', 'replays script tag')
const strippedAtif = markup.replace(/<script src="\/assets\/atif-replay-v[^"]+\/atif-replay\.js" defer><\/script>/, '')
assert.notEqual(strippedAtif, markup, 'expected ATIF replay script tag to strip')
markup = strippedAtif

const link = '<p>View the <a href="https://dramdass.com/labs/engineering-replays/">live engineering replays</a> or run the <a href="https://github.com/dramdass/atif-visuals/tree/v0.1.9/examples/replay">standalone ATIF replay</a>. The ATIF demo is maintained separately.</p>'
const injected = markup.replace('<div class="replay-workbench"', link + '<div class="replay-workbench"')
assert.notEqual(injected, markup, 'expected replay-workbench container')

const html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Engineering replays · Dennis Ramdass</title><link rel="stylesheet" href="./static/assets/engineering-replays.css"><style>:root{color-scheme:light;--accent:#b0461e;--line:#e6e2d8;--quiet:#524e47}*{box-sizing:border-box}body{margin:0;background:#faf9f6;color:#171614;font:16px/1.6 system-ui,sans-serif}main{max-width:68rem;margin:auto;padding:1.25rem}a{color:#903e21;text-underline-offset:.16em}button,select,input{font:inherit}button,select{color:inherit;background:#fff;border:1px solid #cfc9bc}a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}.skip{position:absolute;left:1rem;top:-100px;background:white;padding:.5rem}.skip:focus{top:1rem}h1{margin:.6rem 0}p{margin:.6rem 0}img,svg{max-width:100%}</style></head><body><a class="skip" href="#main-content">Skip to content</a><main id="main-content" tabindex="-1">' + injected + '</main></body></html>\n'

assert.doesNotMatch(html, /\b(?:href|src)="\//, 'generated standalone index.html must not contain root-relative URLs')
writeFileSync(new URL('../index.html', import.meta.url), html)
console.log('Built standalone replay page with ' + model.ids.length + ' replay cards')
