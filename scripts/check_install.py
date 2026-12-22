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
 context.set_offline(True)
 page.goto(url+'events.html')
 expect(page.locator('#results article').first).to_be_visible()
 assert page.locator('#app-tools p').inner_text()
 page.goto(url+'calendar.html')
 expect(page.locator('.calendar-grid')).to_be_visible()
 print('Offline programme and calendar ready')
 browser.close()
