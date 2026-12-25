// From site root with Playwright and Chromium installed:
// node _reptrail/check.cjs https://127.0.0.1:8443 /path/to/screenshots
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const [base, output] = process.argv.slice(2)
assert.equal(new URL(base).protocol, 'https:')
fs.mkdirSync(output, { recursive: true })
const langs = ['en', 'fr-CA', 'zh-Hans', 'zh-Hant', 'ja', 'ko']
const pages = ['support', 'privacy', 'terms', 'health']
const pathFor = (lang, page) => '/reptrail/' + (lang === 'en' ? '' : lang + '/') + page + '/'

async function checkNavigation(tab) {
  for (const width of [320, 740, 768, 1050, 1051, 1440]) {
    await tab.setViewportSize({width, height: 900})
    for (const lang of langs) {
      for (const page of pages) {
        const source = pathFor(lang, page)
        await tab.goto(base + source)
        assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          `Overflow at ${width} ${source}`)
        assert.equal(await tab.locator('nav a').count(), pages.length)
        for (const target of pages) {
          const path = pathFor(lang, target)
          const link = tab.locator(`nav a[href="${path}"]`)
          const label = `${width} ${source} -> ${path}`
          assert.equal(tab.url(), base + source)
          assert.ok(await link.isVisible(), label)
          const box = await link.boundingBox()
          assert.ok(box.width >= 44 && box.height >= 44 && box.x >= 0 &&
            box.x + box.width <= width, label)
          if (width === 1440 && page === 'support') {
            await link.hover()
            assert.equal(await link.evaluate(a => getComputedStyle(a).color), 'rgb(16, 44, 70)', label)
          }
          const title = await link.innerText()
          // Even clicking the current page must cause a real document load.
          const [response] = await Promise.all([
            tab.waitForResponse(r => r.request().isNavigationRequest() && r.url() === base + path),
            link.click()
          ])
          assert.equal(response.status(), 200, label)
          assert.equal(tab.url(), base + path)
          const stamp = await tab.locator('aside').innerText()
          assert.match(stamp, /2026/)
          assert.match(stamp, /25/)
          assert.doesNotMatch(stamp, /draft|审阅稿|審閱稿|確認用草案|검토용 초안|Projet à réviser/i)
          assert.equal(await tab.locator('html').getAttribute('lang'), lang)
          assert.equal(await tab.locator('h1').innerText(), title)
          assert.equal(await tab.locator('nav [aria-current="page"]').getAttribute('href'), path)
          assert.ok(await tab.locator('aside').isVisible(), label)
          console.log('CLICK', label, box.width, box.height, response.status())
          if (target !== page) await tab.goBack()
        }
      }
    }
  }
}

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
          const stamp = await tab.locator('aside').innerText()
          assert.match(stamp, /2026/)
          assert.match(stamp, /25/)
          assert.doesNotMatch(stamp, /draft|审阅稿|審閱稿|確認用草案|검토용 초안|Projet à réviser/i)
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
    await checkNavigation(tab)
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
    // The corporate homepage uses external fonts. Keep this test offline.
    await tab.route('**/*', route => new URL(route.request().url()).origin === base
      ? route.continue() : route.abort())
    for (const width of [320, 740, 768, 1050, 1051, 1440]) {
      await tab.setViewportSize({width, height: 900})
      await tab.goto(base + '/')
      const health = tab.locator('footer a[href="/reptrail/health/"]')
      assert.equal(await health.count(), 1)
      assert.ok(await health.isVisible())
      assert.match(await health.innerText(), /Consumer Health Data Privacy Policy/)
      assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Homepage ' + width)
      await health.click()
      assert.equal(tab.url(), base + '/reptrail/health/')
      assert.match(await tab.locator('h1').innerText(), /Consumer Health Data Privacy Policy/)
      console.log('HOME', width)
    }
    console.log('PASS')
  } finally {
    await browser.close()
  }
}
run().catch(err => { console.error(err); process.exitCode = 1 })
