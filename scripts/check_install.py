from playwright.sync_api import sync_playwright,expect
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
import json
for url in Path('sitemap.txt').read_text().splitlines():
 html=Path(url.split('/')[-1] or 'index.html').read_text()
 for token in ('rel="manifest"','rel="apple-touch-icon"','property="og:image"','name="twitter:card"'):
  assert html.count(token)==1,(url,token)
manifest=json.loads(Path('manifest.webmanifest').read_text())
for icon in manifest['icons']:
 assert Path(icon['src']).is_file()
with ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler) as server,sync_playwright() as pw:
 Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch()
 context=browser.new_context()
 context.route('https://**',lambda route:route.abort())
 page=context.new_page()
 page.set_default_timeout(15000)
 url='http://127.0.0.1:%s/'%server.server_port
 page.goto(url)
 page.wait_for_selector('html.atlas-ready')
 page.wait_for_function('!!navigator.serviceWorker.controller')
 expect(page.locator('.hall-preview')).to_have_count(14)
 expect(page.locator('#share-page')).to_be_visible()
 expect(page.locator('#install-app')).to_be_visible()
 cached=page.evaluate("async()=>{const c=await caches.open((await caches.keys()).find(k=>k.startsWith('opera-atlas-v2-shell-')));return (await c.keys()).filter(r=>r.url.includes('/archive/')).length}")
 print('Offline archive cache entries',cached)
 assert cached>=40
 server.shutdown()
 server.server_close()
 context.set_offline(True)
 page.goto(url+'events.html')
 expect(page.locator('#results article').first).to_be_visible()
 assert page.locator('#app-tools p').inner_text()
 page.goto(url+'calendar.html')
 expect(page.locator('.calendar-grid')).to_be_visible()
 page.goto(url+'houses.html?view=interiors')
 halls=page.locator('#main .inside-picture img')
 expect(halls).to_have_count(26)
 expect(page.locator('.inside-picture img[src^="archive/tbilisi-"]')).to_have_count(3)
 for photo in halls.all():
  photo.scroll_into_view_if_needed()
  page.wait_for_function('(im)=>im.complete && im.naturalWidth>0',arg=photo.element_handle(),timeout=5000)
  photo.evaluate('(image)=>image.decode()')
 halls.first.click()
 expect(page.locator('.photo-caption')).to_contain_text('1 / 26')
 page.locator('.photo-next').click()
 expect(page.locator('.photo-caption')).to_contain_text('2 / 26')
 print('Offline interiors verified',halls.count())
 page.goto(url+'nino-surguladze.html')
 photos=page.locator('#main .zoom-photo img[src^="archive/"]')
 expect(photos).to_have_count(25)
 for photo in photos.all():
  print('Opening',photo.get_attribute('src'))
  photo.scroll_into_view_if_needed()
  page.wait_for_function('(im)=>im.complete && im.naturalWidth>0',arg=photo.element_handle(),timeout=5000)
  photo.evaluate('(image)=>image.decode()')
  assert photo.evaluate('(image)=>image.naturalWidth')>0
 photos.first.click()
 expect(page.locator('dialog img')).to_be_visible()
 page.locator('.photo-next').click()
 expect(page.locator('.photo-caption')).to_contain_text('2 / 25')
 print('Offline programme, calendar and 25 Nino photos ready')
 browser.close()
