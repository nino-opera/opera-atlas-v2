from pathlib import Path
from urllib.parse import urljoin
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
    if width==390:p.goto('data:text/html,<title>Previous</title>')
    p.goto(base+('?lite=1' if fallback else ''))
    p.wait_for_selector('#catalogue button, #ui-overlay.visible .sidebar-item',state='attached',timeout=45000)
    grid=p.locator('#catalogue button')
    if grid.count():
        print(browser.browser_type.name,width,'gallery mode',grid.count())
        assert fallback or browser.browser_type.name=='webkit'
        assert grid.count()==30
        assert p.locator('#catalogue [data-creative]').count()==4
        if fallback:
            assert p.evaluate(r"""performance.getEntriesByType('resource').every(e=>
                !/\/(three[.]js|gsap[.]min[.]js|textures\/)/.test(e.name))""")
            print('Photo mode skips all 3D downloads')
        grid.first.click()
    else:
        print(browser.browser_type.name,width,'3D mode')
        assert not fallback
        assert p.locator('#sidebar #creative-nav [data-creative]').count()==4
        assert p.locator('#lighting-controls #creative-nav').count()==0
        if width>=900:
            assert p.locator('#desktop-glide').is_visible()
            assert p.evaluate("app.glideMode==='normal'")
            p.locator('#desktop-glide').click()
            assert p.evaluate("app.glideMode==='strong'")
            p.locator('#desktop-glide').click()
            assert p.evaluate("app.glideMode==='off'")
            p.locator('#desktop-glide').click()
            assert p.evaluate("app.glideMode==='normal'")
            assert p.evaluate("""async()=>{
              const event=(x,t,type)=>({target:app.renderer.domElement,button:0,clientX:x,clientY:300,timeStamp:t,type});
              const drag=()=>{app.onMouseDown(event(400,0,'mousedown'));app.onMouseMove(event(445,25,'mousemove'));app.onMouseMove(event(490,50,'mousemove'));app.onMouseUp(event(490,65,'mouseup'));};
              drag(); if(!app.glide)return false;
              const y=app.targetRotation.y;
              await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
              if(app.targetRotation.y<=y)return false;
              app.onMouseDown(event(490,100,'mousedown'));
              if(app.glide)return false;
              app.onMouseUp(event(490,105,'mouseup'));
              app.setGlideMode('off');drag();if(app.glide)return false;
              app.setGlideMode('strong');drag();if(!app.glide||app.glide.drag!==1.65)return false;
              app.setGlideMode('normal');
              app.reducedMotion=true;drag();if(!app.glide)return false;
              app.reducedMotion=false;app.resetView();
              return localStorage.getItem('atlas.glide')==='normal';
            }""")
            print('Desktop mouse inertia, modes and reduced-motion override OK',width)
        assert p.locator('.sidebar-item:not([style*="display: none"])').count()==35
        assert p.evaluate('app.markers.filter(m=>m.opera.archive!=null).length===72')
        assert p.evaluate('app.arcs.length')==29
        assert p.evaluate("app.markers.filter(m=>m.opera.zone).length===16")
        assert p.evaluate("performance.getEntriesByType('resource').every(e=>!e.name.includes('/photos/world/'))")
        p.evaluate("app.targetZoom=200")
        p.locator('#reset-view').click()
        assert p.evaluate("Math.abs(app.targetZoom-app.overviewDistance())<0.1")
        assert p.evaluate("""()=>{
          const r=document.querySelector('.legend').getBoundingClientRect();
          const radius=120*innerHeight/(2*Math.tan(Math.PI/8)*Math.sqrt(app.targetZoom**2-120**2));
          return r.left>=0 && r.right<=innerWidth+1 && radius<innerWidth/2 && radius+innerHeight/2<r.top
        }""")
        print('Globe framing and reset OK',width)
        if width>=900:
            for w,h in [(1920,930),(1440,900),(1024,768),(820,700)]:
                p.set_viewport_size({'width':w,'height':h})
                p.locator('#day').click()
                p.evaluate("app.resetView()")
                assert p.evaluate("""()=>{
                    const logo=document.querySelector('.header .logo').getBoundingClientRect();
                    const controls=document.querySelector('#lighting-options').getBoundingClientRect();
                    const lang=document.querySelector('.header .language-selector').getBoundingClientRect();
                    const radius=120*innerHeight/(2*Math.tan(Math.PI/8)*Math.sqrt(app.targetZoom**2-120**2));
                    return controls.top>=0 && controls.bottom<=innerHeight/2-radius-4 &&
                           logo.right<=controls.left && controls.right<=lang.left && lang.right<=innerWidth;
                }"""),f'Lighting overlaps globe or header at {w}×{h}'
                p.locator('#real-time').click()
                assert p.evaluate("""()=>{
                    const clock=document.querySelector('#solar-clock').getBoundingClientRect();
                    const radius=120*innerHeight/(2*Math.tan(Math.PI/8)*Math.sqrt(app.targetZoom**2-120**2));
                    return clock.height>0 && clock.bottom<=innerHeight/2-radius-2;
                }"""),f'Clock overlaps globe at {w}×{h}'
                print('Desktop lighting and UTC clock clear of globe and header',w,h)
            p.set_viewport_size({'width':width,'height':height})
            p.locator('#day').click()
            p.locator('#reset-view').click()
        if width==390:
            assert p.evaluate("""async()=>{
              const point=x=>({clientX:x,clientY:300});
              const gesture=(timeStamp,...xs)=>({target:app.renderer.domElement,timeStamp,
                touches:xs.map(point),type:'touchend',preventDefault(){}});
              const swipe=()=>{
                app.onTouchStart(gesture(0,100));
                app.onTouchMove(gesture(20,135));
                app.onTouchMove(gesture(40,170));
              };
              swipe();
              app.onTouchEnd(gesture(55));
              const y=app.targetRotation.y;
              if(!app.glide)return false;
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
              if(app.targetRotation.y<=y)return false;
              app.onTouchStart(gesture(100,170));
              if(app.glide||app.targetRotation.y!==app.currentRotation.y)return false;
              app.onTouchEnd(gesture(110));
              swipe();
              app.onTouchEnd(gesture(240));
              if(app.glide)return false;
              swipe();
              app.onTouchStart(gesture(50,170,240));
              app.onTouchMove(gesture(65,150,250));
              app.onTouchEnd(gesture(80));
              if(app.glide)return false;
              const slow=()=>{
                app.onTouchStart(gesture(0,70));
                app.onTouchMove(gesture(320,105));
                app.onTouchMove(gesture(620,140));
                app.onTouchEnd(gesture(900));
              };
              slow();
              if(!app.glide || app.glide.y<.5)return false;
              const drag=app.glide.drag;
              app.onMouseDown({sourceCapabilities:{firesTouchEvents:true}});
              if(!app.glide)return false;
              const setMode=value=>document.querySelector('[data-glide='+value+']').click();
              setMode('strong');
              slow();
              if(!app.glide||app.glide.drag>=drag)return false;
              setMode('off');
              slow();
              if(app.glide)return false;
              setMode('normal');
              app.resetView();
              return true;
            }""")
            print('Touch inertia, interruption, hold and pinch OK')
            assert not p.locator('#creative-nav').is_visible()
            p.locator('#sidebar-toggle').tap()
            assert p.locator('#creative-nav').is_visible()
            for mode in ['off','strong','normal']:
                button=p.locator('[data-glide='+mode+']')
                button.tap()
                assert button.get_attribute('aria-pressed')=='true'
                assert p.evaluate('app.glideMode')==mode
            p.locator('#sidebar-close').tap()
            print('Touch selection of all three inertia levels OK')
        assert p.evaluate("performance.getEntriesByType('resource').every(e=>!e.name.includes('singers.json'))")
        p.locator('#open-singers').click()
        p.locator('.show-stages').first.wait_for()
        assert p.locator('.show-stages').count()==20
        assert p.locator('#singer-directory article').count()==56
        p.locator('#singer-directory input').fill('Lise Davidsen')
        assert p.locator('#singer-directory article').count()==1
        assert 'Pace, pace, mio Dio!' in p.locator('#singer-directory article').inner_text()
        p.locator('#singer-directory input').fill('')
        p.locator('#singer-directory input').fill('La Scala')
        assert p.locator('.show-stages').count()>=4
        p.locator('#singer-directory input').fill('სურგულაძე')
        p.locator('.show-stages').click()
        assert p.evaluate('app.journey.ids.size===72 && app.journey.stops.length===72')
        assert p.locator('.sidebar-item:not([style*="display: none"])').count()==72
        assert p.locator('#tour-dates option').count()==72
        assert p.locator('#tour-country option').count()==23
        assert p.locator('#tour-dates optgroup').count()==23
        p.locator('#journey button').last.click()
        assert 'ბათუმი' in p.locator('#journey').inner_text()
        # Retain compatibility for the internal selected-performance itinerary.
        p.evaluate('app.openSelectedNino()')
        assert p.evaluate('app.journey.ids.size>=15 && app.legs.length===15')
        p.locator('#journey button').last.click()
        assert 'Olga' in p.locator('#journey').inner_text()
        p.locator('#tour-dates').select_option('8')
        assert 'Nabucco' in p.locator('#journey').inner_text()
        p.locator('#journey button').nth(1).click()
        p.locator('#venue-artists').click()
        assert p.locator('.show-stages').count()==1
        p.locator('.dismiss-singers').click()
        p.locator('.panel-close').click()
        p.locator('#reset-view').click()
        assert p.evaluate('!app.journey && !app.legs.length && app.arcs.every(a=>a.line.visible)')
        p.locator('#nino-world').click()
        assert p.evaluate('app.journey.nino && !app.playing')
        p.locator('#tour-play').click()
        assert p.evaluate('app.playing')
        if width==390:
            p.wait_for_function('app.journey.index===1',timeout=15000)
        p.locator('#tour-play').click()
        assert p.evaluate('!app.playing')
        p.locator('#reset-view').click()
        p.locator('#nino-world').click()
        assert p.evaluate("['archive-5','archive-8','archive-44','archive-45','archive-46','archive-70','archive-71'].every(id=>app.journey.ids.has(id))")
        p.locator('#tour-dates').select_option('5')
        assert 'ტოკიო' in p.locator('#journey').inner_text()
        p.locator('#tour-country').select_option('New Zealand')
        assert p.evaluate('app.journey.index===44')
        for city,index in [('ველინგტონი',44),('კრაისტჩერჩი',45),('ოკლენდი',46),('ბეით-მერი',70),('ბეირუთი',71)]:
            if index==70:
                p.locator('#tour-country').select_option('Lebanon')
                assert p.evaluate('app.journey.index===70')
            else:
                p.locator('#tour-dates').select_option(str(index))
            assert city in p.locator('#journey').inner_text()
            if browser.browser_type.name=='chromium':
                p.wait_for_function(f'app.journey.stops[{index}].marker.group.visible && app.journey.stops[{index}].marker.placed && !app.isAnimating',timeout=30000)
        assert p.locator('#tour-country').input_value()=='Lebanon'
        p.locator('#journey button').nth(1).click()
        p.wait_for_selector('main article')
        assert '2 / 394' in p.locator('#count').inner_text()
        p.locator('#back').click()
        p.wait_for_function('window.app?.journey?.stops.length===72 && app.journey.index===71')
        p.locator('#reset-view').click()
        print('Artist map, timeline, theatre directory and reset OK')
        if browser.browser_type.name=='chromium':
            p.locator("#night").click()
            assert p.locator("#night").get_attribute("aria-pressed")=="true"
            p.wait_for_function("!!app.cityLightsMesh && !!app.cloudsMesh")
            p.locator('#real-time').click()
            assert p.locator('#real-time').get_attribute('aria-pressed')=='true'
            p.wait_for_function('app.shadingMaterial.uniforms.uRealtime.value===1 && app.cityLightsMaterial.uniforms.uRealtime.value===1 && app.cloudRealtime.value===1')
            p.wait_for_function('app.sunLight.position.clone().normalize().applyQuaternion(app.earthGroup.quaternion.clone().invert()).distanceTo(app.solarLocal)<1e-6')
            assert p.evaluate("Math.abs(app.solarPosition(Date.parse('2026-03-20T12:00:00Z')).lat)<1 && app.solarPosition(Date.parse('2026-06-21T12:00:00Z')).lat>23 && app.solarPosition(Date.parse('2026-12-21T12:00:00Z')).lat<-23")
            assert p.locator('#solar-clock').is_visible()
            p.locator('#nino-world').click()
            assert p.locator('#real-time').is_visible()
            p.locator('#tour-country').select_option('New Zealand')
            p.wait_for_function('app.journey.index===44 && app.journey.stops[44].marker.placed')
            p.wait_for_function('app.sunLight.position.clone().normalize().applyQuaternion(app.earthGroup.quaternion.clone().invert()).distanceTo(app.solarLocal)<1e-6')
            p.locator('#reset-view').click()
            p.locator('#day').click()
            assert p.locator('#day').get_attribute('aria-pressed')=='true'
            assert p.locator('#solar-clock').is_hidden()
            print('Day, night and geographic real-time terminator OK',width)
        p.locator('#world-bill').click()
        p.locator('#season .place').first.wait_for()
        p.wait_for_function("app.frame===null",timeout=8000)
        p.evaluate("window.oldOptions=document.querySelector('#season select').firstElementChild")
        p.locator('#season input').fill('თბილისი')
        assert p.locator('#season article').count()>0
        p.locator('#season input').fill('')
        assert p.evaluate("window.oldOptions===document.querySelector('#season select').firstElementChild")
        p.locator('.artist-only').click()
        assert p.locator('#season article strong').count()>0
        p.locator('.pin').first.click()
        p.locator('.dismiss-season').click()
        p.wait_for_function("app.frame!=null",timeout=8000)
        print("Globe pause/resume and filter reuse OK",width)
        p.locator('#world-bill').click()
        p.locator('.saved-only').click()
        assert p.locator('#season article').count()==1
        p.locator('.pin').first.click()
        assert p.locator('#season article').count()==0
        p.locator('.saved-only').click()
        p.locator('#season input').fill('თბილისი')
        assert p.locator('#season article').count()>0
        p.locator('#season .place').first.click()
        p.locator('#info-panel.visible').wait_for()
        assert 'venue=tbilisi' in p.url
        print('Global search, favourites and map OK',width)
        p.locator('.panel-close').click()
        p.locator('#info-panel').wait_for(state='hidden')
        if width<500 and not p.evaluate('app.sidebarOpen'):p.locator('#sidebar-toggle').click()
        p.locator('[data-id=tbilisi]').click()
        p.locator('#info-panel.visible').wait_for()
        assert 'თბილისის' in p.locator('#panel-title').inner_text()
        assert p.locator('button#programme').count()==1
        assert 'venue=tbilisi' in p.url
        assert p.locator('#count').inner_text()=='1 / 4'
        p.wait_for_function("app.shows.length>0")
        assert p.evaluate("Object.keys(app.international.checked).length>=10")
        print('World calendars',p.evaluate('app.international.events.length'))
        original=p.url
        p.locator('#programme').click()
        p.locator('#season article').first.wait_for()
        assert p.url==original and len(p.context.pages)==1
        assert p.evaluate("document.querySelector('#season').scrollWidth<=document.querySelector('#season').clientWidth+1")
        p.locator('#season select').select_option(index=1)
        assert p.locator('#season article').count()>0
        p.locator('#season input').fill('ZZZmissing')
        assert p.locator('#season article').count()==0
        p.locator('#season .dismiss-season').click()
        assert p.locator('#info-panel.visible').count()==1
        print('Programme filters OK',width)
        print("Artist halls",p.evaluate("Array.from(app.artistHalls)"))
        assert p.locator('.sidebar-item.guest').count()==p.evaluate('app.artistHalls.size')
        if width==1440:
            print('Venues, photos, direct tickets',p.evaluate("""async()=>{
              const photos=app.markers.flatMap(m=>m.opera.photos);
              if(photos.length!==80) throw Error('Missing gallery images');
              for(let i=0;i<photos.length;i+=4){
                await Promise.all(photos.slice(i,i+4).map(photo=>{
                  const img=new Image();img.src=photo.src;return img.decode();
                }));
              }
              return [app.markers.length,photos.length,app.shows.filter(e=>e.ticket).length]
            }"""))
            assert p.evaluate("app.markers.some(m=>m.label.style.opacity==='1')")
        p.locator('#enlarge').click()
    p.locator('#viewer[open] #plus').click()
    assert p.locator('#zoom-level').inner_text()=='150%'
    assert p.locator('#viewer-count').inner_text()=='1 / 4'
    assert p.evaluate("document.querySelector('#viewer nav').scrollWidth<=document.querySelector('#viewer').clientWidth")
    p.locator('#viewer[open] [data-step="1"]').click()
    assert p.locator('#zoom-level').inner_text()=='100%'
    assert p.locator('#viewer-count').inner_text()=='2 / 4'
    p.wait_for_function("document.querySelector('#large-photo').src.endsWith('tbilisi_interior.jpg') && document.querySelector('#large-photo').naturalWidth>0")
    p.locator('#dismiss').click()
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert not errors,errors
    if width==1440:
        p.goto(base+'?venue=carnegie&lang=en')
        p.locator('#info-panel.visible').wait_for()
        p.locator('#shows article').first.wait_for()
        assert p.locator('#panel-title').inner_text()=='Carnegie Hall'
        assert p.locator('#share').inner_text()=='Share'
        p.locator('#programme').click()
        p.locator('#season input').fill('Surguladze')
        p.locator('#season article strong').first.wait_for()
        assert 'Orbelian' in p.locator('#season .season-list').inner_text()
        p.locator('#season .back-map').click()
        assert 'venue=' not in p.url and not p.locator('#info-panel.visible').count()
        print('Programme and globe return OK')
        print('Shared link OK')
        p.goto(base+'?venue=venice&lang=it')
        p.locator('#info-panel.visible').wait_for()
        assert 'La Fenice' in p.locator('#panel-title').inner_text()
        p.wait_for_function("document.querySelector('#panel-image').naturalWidth>0")
        p.locator('#programme').click()
        p.locator('#season .selected-note').wait_for()
        p.locator('#season .back-map').click()
        print('Venice, Italian programme and return OK')
        assert not errors,errors
    if width==390 and not grid.count():
        length=p.evaluate('history.length')
        p.go_back(wait_until='commit')
        p.wait_for_function("!app.selectedMarker && history.state?.atlasBack==='globe' && !app.viewMoved")
        assert 'venue=' not in p.url and p.locator('#exit-hint').is_hidden()
        p.locator('#sidebar-toggle').click()
        p.go_back(wait_until='commit')
        p.wait_for_function("!app.sidebarOpen && history.state?.atlasBack==='globe'")
        p.go_back(wait_until='commit')
        p.locator('#exit-hint').wait_for(timeout=5000)
        p.wait_for_function("history.state?.atlasBack==='globe' && document.querySelector('#exit-hint').hidden")
        assert p.evaluate('history.length')==length
        print("Back to globe and exit timeout OK")
    if width==390 and not grid.count() and browser.browser_type.name=='chromium':
        p.evaluate("window.loss=app.renderer.getContext().getExtension('WEBGL_lose_context'); loss.loseContext()")
        p.locator('#recovery[open]').wait_for()
        assert grid.count()==0
        p.wait_for_timeout(500)
        p.evaluate("loss.restoreContext()")
        p.wait_for_function("!app.stopped && !document.querySelector('#recovery').open")
        p.locator('#sidebar-toggle').wait_for(state="attached")
        print("WebGL recovery OK")
        p.go_back(wait_until='commit')
        p.locator('#exit-hint').wait_for(timeout=5000)
        p.go_back(wait_until='commit')
        print('Returned to',p.url)
        p.wait_for_url(lambda url:url.startswith('data:text/html,'),timeout=5000)
        assert p.title()=='Previous'
        print('Double Back exits to previous page OK')
        p.goto(base+'?lite=1&lang=ka')
        p.locator('#back-globe').click()
        p.locator('#ui-overlay.visible .sidebar-item').first.wait_for(state='attached')
        assert 'lite=' not in p.url and grid.count()==0
        print("Return from gallery OK")
        assert not errors,errors
    p.close()
    print('Gallery OK',width)
def check_public_maps():
    import xml.etree.ElementTree as ET
    from urllib.parse import urljoin
    from urllib.request import urlopen
    expected=Path('sitemap.txt').read_text().splitlines()
    for name in ('sitemap.xml','sitemap.txt'):
        url=urljoin(base,'../'+name)
        with urlopen(url,timeout=20) as response:
            raw=response.read()
            print(name,response.status,response.headers.get('Content-Type'),response.geturl())
        if name.endswith('.xml'):
            found=[e.text for e in ET.fromstring(raw).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        else:
            found=raw.decode('utf-8-sig').splitlines()
        assert len(found)==len(expected) and set(found)==set(expected),name
        print(name,len(set(found)),'unique published URLs match repository')

def check_creative(browser,width,height):
    p=browser.new_page(viewport={'width':width,'height':height},has_touch=width<500)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    # External image delivery is not a condition for the layout/filter test.
    p.route('https://upload.wikimedia.org/**',lambda route:route.abort())
    root=urljoin(base,'../')
    for kind,total,collabs,photos in [('conductors',34,25,18),('directors',21,11,11)]:
        p.goto(root+kind+'.html?lang=ka')
        assert p.locator('.card:not([hidden])').count()==total
        assert p.locator('.collaboration').count()==collabs
        assert p.locator('.portrait img').count()==photos
        p.locator('[data-mode=nino]').click()
        assert p.locator('.card:not([hidden])').count()==collabs
        p.locator('[data-mode=other]').click()
        assert p.locator('.card:not([hidden])').count()==total-collabs
        p.locator('[data-mode=all]').click()
        p.locator('#country').select_option('GE')
        assert p.locator('.card:not([hidden])').count()==(2 if kind=='conductors' else 1)
        p.locator('#country').select_option('')
        p.locator('[data-lang=en]').click()
        assert p.locator('h1').inner_text()==('Great conductors' if kind=='conductors' else 'Great stage directors')
        p.locator('#search').fill('Muti' if kind=='conductors' else 'Wilson')
        assert p.locator('.card:not([hidden])').count()==1
        p.locator('[data-lang=it]').click()
        assert p.locator('h1').inner_text()==('Grandi direttori d’orchestra' if kind=='conductors' else 'Grandi registi d’opera')
        p.locator('#search').fill('')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors,errors
        print(kind,width,total,collabs,'catalogue filters, navigation and languages OK')
    p.goto(root+'productions.html?lang=ka')
    p.wait_for_selector('.production-card')
    assert p.locator('.production-card').count()==40
    assert p.locator('#archive-total').inner_text()=='109'
    assert p.locator('#people-total').inner_text()=='36'
    p.locator('#artist').select_option('lindy-hume')
    assert p.locator('.production-card').count()==3
    p.locator('#artist').select_option('gianluca-marciano')
    assert p.locator('.production-card').count()==2
    p.locator('#artist').select_option('roberto-abbado')
    assert p.locator('.production-card').count()==1
    assert p.locator('#parma-trouvere-2018').is_visible()
    p.locator('[data-lang=en]').click()
    assert p.locator('h1').inner_text()=='Productions & artistic collaborators'
    assert p.locator('#artist').input_value()=='roberto-abbado'
    p.locator('#parma-trouvere-2018 a[href*="archive.html"]').click()
    p.wait_for_selector('main article')
    assert '6 / 394' in p.locator('#count').inner_text()
    assert p.locator('main article').count()==6
    assert 'Roberto Abbado' in p.locator('main article').first.inner_text()
    assert 'Robert Wilson' in p.locator('main article').first.inner_text()
    p.locator('main article a[href*="productions.html"]').first.click()
    p.wait_for_selector('#parma-trouvere-2018')
    assert p.url.endswith('#parma-trouvere-2018')
    p.locator('#status').select_option('upcoming')
    assert p.locator('.production-card').count()==1
    assert p.locator('#liege-lohengrin-2027').is_visible()
    p.locator('#reset').click()
    assert p.locator('.production-card').count()==40
    p.locator('#media-toggle').click()
    assert p.locator('.production-card').count()==20
    assert p.locator('#madrid-fiery-angel-2022 .media-block a').first.is_visible()
    p.locator('#reset').click()
    p.goto(root+'partners.html?lang=ka')
    p.wait_for_selector('.partner-card')
    assert p.locator('.partner-card').count()==147
    assert p.locator('#past-total').inner_text()=='144'
    p.locator('#search').fill('გია გაგნიძე')
    assert p.locator('.partner-card').count()==1
    p.locator('[data-lang=en]').click()
    assert p.locator('#george-gagnidze h2').inner_text()=='George Gagnidze'
    p.locator('#george-gagnidze a[href*="productions.html"]').first.click()
    p.wait_for_selector('#verona-nabucco-2017')
    p.locator('#verona-nabucco-2017 details').first.locator('summary').click()
    p.locator('#verona-nabucco-2017 a[href*="partners.html"][href$="#george-gagnidze"]').click()
    p.wait_for_selector('#george-gagnidze')
    p.locator('#period').select_option('future')
    assert p.locator('.partner-card').count()==4
    p.locator('[data-lang=it]').click()
    assert p.locator('h1').inner_text()=='Partner di scena e di concerto'
    p.locator('#reset').click()
    assert p.locator('.partner-card').count()==147

    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert not errors,errors
    p.close()


def check_photos(browser,width,height):
    p=browser.new_page(viewport={'width':width,'height':height},has_touch=width<500)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(urljoin(base,'../photo-chronology.html?lang=ka'))
    p.wait_for_selector('.year-group')
    assert p.locator('.year-group').count()==30
    assert p.locator('.photo-button').count()==25
    assert p.locator('.source').count()==41
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    p.locator('#search').fill('ახალი ზელანდია')
    assert p.locator('.year-group').count()==3
    p.locator('#reset').click()
    p.locator('#year').select_option('2026')
    assert p.locator('.year-group').count()==1
    assert p.locator('.photo-button').count()==9
    p.locator('.photo-button').first.click()
    assert p.locator('#viewer').is_visible()
    p.locator('#viewer-next').click()
    assert p.locator('#viewer-count').inner_text()=='2 / 9'
    p.locator('#viewer-close').click()
    p.locator('#year').select_option('unknown')
    assert p.locator('.photo-button').count()==15
    p.locator('#kind').select_option('portrait')
    assert p.locator('.source').count()==0
    p.locator('[data-lang=en]').click()
    assert p.locator('h1').inner_text()=='Nino’s photo chronology'
    p.locator('[data-lang=it]').click()
    assert p.locator('h1').inner_text()=='Cronologia fotografica di Nino'
    assert not errors,errors
    print('Photo chronology',browser.browser_type.name,width,'search, date, type, viewer and translations OK')
    p.goto(urljoin(base,'../honours.html?lang=ka'))
    assert p.locator('.award:not([hidden])').count()==7
    for category,count in [('state',2),('opera',3),('culture',1),('film',1),('all',7)]:
        p.locator('[data-filter='+category+']').click()
        assert p.locator('.award:not([hidden])').count()==count
    assert p.locator('.hero img').evaluate('img=>img.complete&&img.naturalWidth>0')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    p.locator('[data-lang=en]').click()
    assert p.locator('h1').inner_text()=='Honours & recognition'
    p.locator('[data-lang=it]').click()
    assert p.locator('h1').inner_text()=='Premi e riconoscimenti'
    assert not errors,errors
    print('Honours',browser.browser_type.name,width,'filters, translations and responsive layout OK')
    p.close()

with sync_playwright() as pw:
    with pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-angle=swiftshader']) as b:
        if not os.environ.get("ATLAS_URL"):
            p=b.new_page()
            p.route('**/earth_day_4096.jpg',lambda route:route.abort())
            p.goto(base)
            p.locator('#recovery[open]').wait_for()
            assert not p.locator('#catalogue').count()
            p.locator('#open-gallery').click()
            p.locator('#back-globe').wait_for()
            p.close()
            print("Missing texture recovery options OK")
        check_photos(b,1440,900)
        check_photos(b,390,844)
        check(b,1440,900)
        check(b,390,844)
        check_creative(b,1440,900)
        check_creative(b,390,844)
    with pw.webkit.launch() as b:
        check_photos(b,390,844)
        check(b,390,844)
        check(b,320,568,True)

if os.environ.get('ATLAS_URL') and Path('sitemap.txt').is_file():
    check_public_maps()
