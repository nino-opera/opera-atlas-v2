"""Run from project root with Playwright and its WebKit browser installed."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def external(route):
    # No third-party dependencies or real visitor traffic in CI.
    if route.request.resource_type == 'image':
        route.fulfill(content_type='image/svg+xml', body='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"/>')
    else:
        route.abort()


def check(browser, base, width, height):
    print('Testing', width, height)
    page = browser.new_page(viewport=dict(width=width, height=height),
                            has_touch=True, is_mobile=True, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append((page.url,str(e),e.stack)))
    page.set_default_timeout(6000)
    page.route('https://**', external)
    page.add_init_script("""Object.defineProperty(window,'localStorage',{
      get(){throw Error('Storage unavailable')}
    })""")
    if width == 320:
        page.add_init_script("HTMLDialogElement.prototype.showModal = undefined")
    page.goto(base)
    page.wait_for_selector('html.atlas-ready')

    def go(name):
        page.tap('#menu-toggle')
        page.tap('#nav a[href="'+name+'.html"]')
        expect(page.locator('#nav')).to_be_hidden()

    def layout():
        over = page.evaluate('document.documentElement.scrollWidth-innerWidth')
        if over > 1:
            details = page.evaluate("""[...document.querySelectorAll('header *,main *')]
                .filter(e=>e.getBoundingClientRect().right>innerWidth+1)
                .slice(0,6).map(e=>e.tagName+'.'+e.className)""")
            errors.append((page.url, over, details))

    layout()
    expect(page.locator('.hall-preview')).to_have_count(14)
    page.tap('[data-slide="1"]')
    page.locator('.production .save-show').first.tap()
    go('events')
    page.tap('#saved-filter')
    expect(page.locator('#results article')).to_have_count(1)
    page.locator('#results .save-show').first.tap()
    expect(page.locator('#results article')).to_have_count(0)
    page.tap('#saved-filter')
    expect(page.locator('#results article')).to_have_count(36)
    page.tap('.show-more')
    expect(page.locator('#results article')).to_have_count(72)
    layout()
    go('houses')
    expect(page.locator('.venue-card img')).to_have_count(14)
    page.tap('[data-inside="1"]')
    expect(page.locator('.inside-picture')).to_have_count(26)
    layout()
    page.fill('#query','თბილისის ოპერა')
    expect(page.locator('.inside-picture')).to_have_count(3)
    page.locator('.inside-picture button').first.tap()
    expect(page.locator('.photo-caption')).to_contain_text('1 / 3')
    page.tap('.photo-next')
    expect(page.locator('.photo-caption')).to_contain_text('2 / 3')
    page.tap('.photo-close')
    page.tap('[data-inside="0"]')
    expect(page.locator('.venue-card')).to_have_count(1)
    page.tap('.venue-card h3 a')
    expect(page.locator('.tbilisi-hall img')).to_have_count(3)
    layout()
    go('nino-surguladze')
    layout()
    page.tap('.hero .zoom-photo')
    expect(page.locator('.photo-caption')).to_contain_text('1 /')
    page.tap('.photo-next')
    expect(page.locator('.photo-caption')).to_contain_text('2 /')
    page.tap('.photo-close')
    expect(page.locator('dialog')).to_have_count(0)
    for name in ('events','calendar','singers','reviews','news','videos','map'):
        go(name)
        layout()
        if name == 'calendar':
            page.tap('#cal-next')
            page.tap('#cal-today')
    for language in ('en','it','ka'):
        page.tap('[data-lang="'+language+'"]')
        expect(page.locator('html')).to_have_attribute('lang', language)
        layout()
    page.wait_for_load_state('networkidle')
    page.goto(base+'maria-callas.html')
    expect(page.locator('#main .artist-card').first).to_be_visible()
    expect(page.locator('#main a[href*="youtube.com/results"]').first).to_be_visible()
    layout()
    page.goto(base+'theatre-tbs.html?lite=1')
    expect(page.locator('#lite figure img')).to_have_count(3)
    expect(page.locator('#lite a[href="nino-surguladze.html?lite=1"]')).to_have_count(1)
    page.goto(base+'nino-surguladze.html?lite=1')
    expect(page.locator('#lite figure img')).to_have_count(25)
    layout()
    if width==390:
        import json
        halls=json.loads(open('halls/credits.json').read())
        assert len(halls)==13
        for venue,pictures in halls.items():
            page.goto(base+'theatre-'+venue+'.html')
            if venue in ('car','oa','sca','onp','tre'):
                expect(page.locator('#main a[href*="artsandculture.google.com/streetview/"]')).to_have_count(1)
            if venue in ('reg','orw','roh','wso','met','eno','rgb','oam'):
                expect(page.locator('#main .tour-link a')).to_have_count(1)
            images=page.locator('#main .house-hall img')
            expect(images).to_have_count(len(pictures))
            for image in images.all():
                image.scroll_into_view_if_needed()
                image.evaluate('(image)=>image.decode()')
                assert image.evaluate('(image)=>image.naturalWidth')>0
            layout()
            images.first.tap()
            expect(page.locator('dialog img')).to_be_visible()
            page.tap('.photo-close')
            print('Gallery',venue,len(pictures))
        go('events')
        page.select_option('#venue','tbs')
        expect(page.locator('#results .source-note a')).to_have_count(1)
        for language in ('en','it','ka'):
            page.tap('[data-lang="'+language+'"]')
            page.select_option('#venue','tbs')
            expect(page.locator('#results .source-note a')).to_have_count(1)
            expect(page.locator('footer a')).to_have_text({'en':'Lite version','it':'Versione leggera','ka':'გამარტივებული ვერსია'}[language])
            layout()
        print('Tbilisi listings',page.locator('#results article').count())
    print('Results', width, errors)
    page.close()
    return errors


with ThreadingHTTPServer(('127.0.0.1',0),QuietHandler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser = pw.webkit.launch()
    persistent = browser.new_page()
    persistent.route('https://**',external)
    persistent.goto('http://127.0.0.1:%d/events.html' % server.server_port)
    persistent.locator('.production .save-show').first.click()
    persistent.reload()
    persistent.locator('#saved-filter').click()
    expect(persistent.locator('#results article')).to_have_count(1)
    persistent.locator('#saved-filter').click()
    persistent.select_option('#venue','tbs')
    from urllib.parse import urlsplit,parse_qs
    link=persistent.locator('a.gcal').first
    if link.count():
        url=urlsplit(link.get_attribute('href'))
        assert url.hostname=='calendar.google.com'
        query=parse_qs(url.query)
        assert query['action']==['TEMPLATE'] and query['dates'][0].count('/')==1
        if 'T' in query['dates'][0]:assert query['ctz']==['Asia/Tbilisi']
        print('Google Calendar draft',query['dates'])
    persistent.close()
    problems = []
    for width,height in [(320,568),(390,844),(844,390)]:
        problems.extend(check(browser,'http://127.0.0.1:%d/' % server.server_port,width,height))
    browser.close()
    server.shutdown()
    assert not problems, problems
