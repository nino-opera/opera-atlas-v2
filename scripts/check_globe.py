from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
import os
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
base=os.environ.get('ATLAS_URL',f'http://127.0.0.1:{server.server_port}/globe/')
def check(browser, width, height, fallback=False):
    p=browser.new_page(viewport={'width':width,'height':height},has_touch=width<500)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda m:print(m.text[:160]) if m.type=='error' else None)
    p.goto(base+('?lite=1' if fallback else ''))
    p.wait_for_selector('#catalogue button, #ui-overlay.visible .sidebar-item',state='attached',timeout=45000)
    grid=p.locator('#catalogue button')
    if grid.count():
        print(browser.browser_type.name,width,'gallery mode',grid.count())
        assert fallback or browser.browser_type.name=='webkit'
        assert grid.count()==14
        grid.first.click()
    else:
        print(browser.browser_type.name,width,'3D mode')
        assert not fallback
        assert p.locator('.sidebar-item').count()==14
        assert p.evaluate('app.arcs.length')==13
        if width<500:p.locator('#sidebar-toggle').click()
        p.locator('[data-id=tbilisi]').click()
        p.locator('#info-panel.visible').wait_for()
        assert 'თბილისის' in p.locator('#panel-title').inner_text()
        assert 'theatre-tbs.html' in p.locator('#programme').get_attribute('href')
        p.locator('#enlarge').click()
    p.locator('#viewer[open] [data-step="1"]').click()
    p.wait_for_function("document.querySelector('#large-photo').src.endsWith('tbilisi_interior.jpg') && document.querySelector('#large-photo').naturalWidth>0")
    p.locator('#dismiss').click()
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert not errors,errors
    p.close()
    print('Gallery OK',width)
with sync_playwright() as pw:
    with pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-angle=swiftshader']) as b:
        check(b,1440,900)
        check(b,390,844)
    with pw.webkit.launch() as b:
        check(b,390,844)
        check(b,320,568,True)
