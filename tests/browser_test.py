"""Browser test over a local HTTP server: every page, both languages, and Collector -> ZIP -> private review.

Needs: pip install playwright, and Chromium (playwright install chromium) or CHROMIUM=/path/to/browser.
Map tiles are not requested. Set LEAFLET_DIR to a leaflet@1.9.4 dist folder to test maps without the CDN.
"""
import functools, http.server, json, os, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'openrest-dataset/tools'))
import candidates, dataset
data=root/'openrest-dataset/data';load=candidates.load
layers={n:load(data/(n+'.json'))['candidates'] for n in candidates.LAYERS};total=sum(map(len,layers.values()))
verified=load(data/'release.json')['record_count'];mapped=sum(c['coordinate_precision'] in('source_survey_point','mapped_point_unverified') for v in layers.values() for c in v)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://localhost:{server.server_port}/';leaflet=os.environ.get('LEAFLET_DIR');shots=os.environ.get('SCREENSHOTS')
def external(route):
    u=route.request.url
    if u.startswith(base) or u.startswith(('blob:','data:','file:')):return route.continue_()
    if leaflet and 'unpkg.com/leaflet@1.9.4/dist/' in u:return route.fulfill(path=str(Path(leaflet)/u.rsplit('/',1)[1]),headers={'Access-Control-Allow-Origin':'*'})
    return route.abort()
def text(pg,s):return pg.locator(s).inner_text()
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,geolocation={'latitude':34.6901,'longitude':135.1955,'accuracy':6},permissions=['geolocation'],accept_downloads=True);ctx.route('**/*',external)
    def shot(pg,name):
        if shots:pg.screenshot(path=f'{shots}/{name}.png')
    for path in ['openrest/','openrest-map/','openrest-dataset/','openrest-dataset/seed.html','openrest-ontology/','openrest-ai/','openrest-collector/']:
        pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(base+path);pg.wait_for_load_state('networkidle')
        assert pg.locator('.or-nav a').count()==6
        w=pg.evaluate('[document.documentElement.scrollWidth,innerWidth]');assert w[0]<=w[1]+1,(path,w)
        pg.locator('#lang').click();assert pg.locator('html').get_attribute('lang')=='ja';assert text(pg,'.or-nav a >> nth=0')=='ホーム';pg.locator('#lang').click()
        if path=='openrest/':assert text(pg,'#candidates')==str(total) and text(pg,'#verified')==str(verified)
        if path=='openrest-ontology/':assert 'In sync' in text(pg,'#status'),text(pg,'#status')
        if path=='openrest-map/':
            assert text(pg,'#total')==str(verified)
            pg.locator('#reference').click();pg.wait_for_function(f"document.querySelector('#total').textContent==='{mapped}'");assert 'UNVERIFIED' in text(pg,'#notice')
            assert pg.locator('#notice.live').count()==0
            if leaflet:assert pg.locator('.pin.reference').count()==mapped
            pg.locator('#features input[value=backrest]').check();want=sum(c.get('source_attributes',{}).get('backrest')=='yes' for v in layers.values() for c in v);assert text(pg,'#matches')==str(want)
            pg.locator('#search').fill('駅前公園');n=int(text(pg,'#matches'));assert 0<n<want
            pg.locator('.result').first.click();assert 'DATA for CITIZEN' in text(pg,'#detail') and pg.locator('#detail a[href*="?target=AIZU-"]').count()==1;pg.wait_for_timeout(500);shot(pg,'map-detail')
            pg.locator('#reset').click();pg.wait_for_timeout(500);shot(pg,'map-reference')
            pg.locator('#demo').click();assert text(pg,'#total')=='6';pg.locator('#demo').click();assert text(pg,'#total')==str(verified)
        if path.endswith('seed.html'):
            assert text(pg,'#seed-count')==str(total);assert pg.locator('#seed-list article').count()==len(layers['seed-candidates'])+1
            pg.locator('#seed-area').select_option('Aizuwakamatsu, Fukushima, Japan');assert pg.locator('#seed-list article').count()==24;pg.locator('#seed-more').click();assert pg.locator('#seed-list article').count()==48
            pg.wait_for_timeout(400);shot(pg,'seed-aizu');pg.locator('#seed-search').fill('AIZU-S025');assert pg.locator('#seed-list article').count()==1
        assert not errors,(path,errors);print('PASS',path,flush=True);pg.close()
    # Full field workflow with a generated image; the record exists only in this temporary browser profile.
    pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(base+'openrest-collector/?target=KOBE-P01');pg.wait_for_selector('#or-clear-target')
    assert pg.locator('#lat').input_value()==''
    png=pg.evaluate("()=>{const c=document.createElement('canvas');c.width=c.height=64;c.getContext('2d').fillRect(0,0,64,64);return c.toDataURL('image/png').split(',')[1]}")
    import base64
    pg.locator('#photoInput').set_input_files({'name':'x.png','mimeType':'image/png','buffer':base64.b64decode(png)});pg.wait_for_selector('.photo img')
    pg.locator('#gps').click();pg.wait_for_function("document.querySelector('#lat').value!==''")
    pg.locator('#free_access').select_option('yes');pg.locator('input[name=consent]').check();pg.locator('#save').click();pg.wait_for_selector('.record');pg.reload();pg.locator('[data-tab=records]').click();pg.wait_for_selector('.record')
    with pg.expect_download() as dl:pg.locator('#export').click()
    z=Path(tmp)/'survey.zip';dl.value.save_as(z);assert not errors,errors
    review=Path(tmp)/'review';dataset.prepare([z],review,data/'openrest.json');rec=dataset.read_json(review/'private_records.json')[0];dataset.validate_record(rec);assert rec['survey_target_id']=='KOBE-P01' and rec['location_source']=='device_gps'
    rp=ctx.new_page();rp.goto((review/'review.html').as_uri());assert 'Structural checks passed' in rp.content()
    print('PASS Collector save -> reload -> ZIP export -> Dataset review');b.close()
server.shutdown()
