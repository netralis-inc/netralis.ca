// From site root with Playwright and Chromium installed:
// node _reptrail/check.cjs https://preview.example.org /path/to/screenshots
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const [base, output] = process.argv.slice(2)
assert.equal(new URL(base).protocol, 'https:')
fs.mkdirSync(output, { recursive: true })
const langs = ['en', 'fr-CA', 'zh-Hans', 'zh-Hant', 'ja', 'ko']
const pages = ['support', 'privacy', 'terms', 'health']
const pathFor = (lang, page) => '/reptrail/' + (lang === 'en' ? '' : lang + '/') + page + '/'

async function run() {
  const browser = await chromium.launch({ executablePath: process.env.CHROME })
  try {
    const context = await browser.newContext({
      ignoreHTTPSErrors: new URL(base).hostname === '127.0.0.1'
    })
    const tab = await context.newPage()
    const errors = []
    tab.on('request', req => {
      if (new URL(req.url()).origin !== base) errors.push(req.url())
    })
    tab.on('pageerror', err => errors.push(err.message))
    for (const width of [320, 1440]) {
      await tab.setViewportSize({width, height: 900})
      for (const lang of langs) {
        for (const page of pages) {
          const path = pathFor(lang, page)
          const response = await tab.goto(base + path.slice(0, -1))
          assert.equal(response.status(), 200)
          assert.equal(tab.url(), base + path)
          assert.equal(await tab.locator('html').getAttribute('lang'), lang)
          assert.equal(await tab.locator('h1').innerText(), await tab.locator('nav [aria-current]').innerText())
          assert.equal(await tab.locator('header div [aria-current]').getAttribute('lang'), lang)
          assert.equal(await tab.locator('h2').count(), {privacy:8, terms:8, support:6, health:4}[page])
          assert.ok(await tab.locator('a[href="mailto:info@netralis.ca"]').count())
          assert.equal(await tab.locator('script,iframe,form').count(), 0)
          assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth &&
            !localStorage.length && !sessionStorage.length &&
            [...document.images].every(img => img.naturalWidth > 0)))
          assert.deepEqual(await tab.locator('nav a').evaluateAll(as => as.map(a => a.pathname)),
            pages.map(p => pathFor(lang, p)))
          assert.deepEqual(await tab.locator('[hreflang]').evaluateAll(as => as.map(a => a.pathname)),
            langs.map(l => pathFor(l, page)))
          await tab.screenshot({ path: output + '/' + width + '-' + lang + '-' + page + '.png', fullPage:true })
          const next = langs[(langs.indexOf(lang)+1)%langs.length]
          await tab.locator('[hreflang="' + next + '"]').click()
          await tab.waitForURL(base + pathFor(next, page))
          assert.equal(await tab.locator('html').getAttribute('lang'), next)
          await tab.goBack()
          assert.equal(tab.url(), base + path)
          console.log(width, path, response.status(), next)
        }
      }
    }
    assert.deepEqual(await context.cookies(), [])
    assert.deepEqual(errors, [])
    for (const path of ['/reptrail/unknown', '/reptrail/de/privacy', '/missing-site-page']) {
      assert.equal((await tab.goto(base + path)).status(), 404)
      await tab.goBack()
    }
    for (const suffix of ['?lang=', '?lang=fr&lang=ko', '?lang=%FF#top']) {
      assert.equal((await tab.goto(base + '/reptrail/ja/support/' + suffix)).status(), 200)
      assert.equal(await tab.locator('html').getAttribute('lang'), 'ja')
    }
    for (const path of ['/', '/privacy.html', '/terms.html', '/styles.css', '/reptrail/docs.css']) {
      assert.equal((await context.request.get(base + path)).status(), 200)
    }
    console.log('PASS')
  } finally {
    await browser.close()
  }
}
run().catch(err => { console.error(err); process.exitCode = 1 })
