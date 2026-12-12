"""Run with Playwright Chromium. Pass --live for a real Google Patents smoke test."""
import os
import sys
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
live = '--live' in sys.argv
server = None
shots = os.getenv('FTO_SHOTS')


def shot(i):
    if shots:
        page.locator('#lab').screenshot(path=str(Path(shots) / f'p{i}.png'))


try:
    url = (root / 'assets/FTO-Studio.html').as_uri()
    if live:
        server = subprocess.Popen([sys.executable, str(root / 'scripts/fto_studio.py'), '--no-browser'],
                                  stdout=subprocess.PIPE, text=True)
        url = server.stdout.readline().strip()
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        browser = p.chromium.launch(executable_path=os.getenv('CHROME') or None)
        page = browser.new_page(viewport={'width': 1380, 'height': 1060})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_default_timeout(5000)
        page.goto(url)
        js = page.evaluate
        page.fill('#who', '复核律师（示例）')
        js("go('C1');panel('pat')")
        if live:
            page.fill('#pub', 'CN102000000A')
            page.click('#retrieve')
            page.wait_for_function("doc?.number==='CN102000000A'", timeout=40000)
            assert js("doc.rows.some(x=>x.label==='段落0001')")
        js("""loadDoc({number:'CN0000000A',title:'虚构支架 · 教学文本',rows:[
            {label:'权项0001',text:'一种折叠支架，包括底座、与底座铰接的支臂，弹性销插入定位孔以锁定支臂。'},
            {label:'段落0012',text:'转动支臂，使弹性销对准目标孔位。松开后，弹性销插入定位孔以锁定支臂。'}]})""")
        shot(1)
        page.locator('#paras button').last.click()
        js("go('B1');go('C1')")
        assert '0012' in page.inner_text('#paras')
        shot(2)
        js("panel('fig');exampleFig()")
        page.wait_for_function("$('pic').naturalWidth>0")
        for key, x, y, w, h in [('C1', .28, .41, .18, .36), ('B1', .12, .74, .76, .15)]:
            js(f"go('{key}');arm()")
            r = page.locator('#canvas').bounding_box()
            page.mouse.move(r['x']+x*r['width'], r['y']+y*r['height'])
            page.mouse.down()
            page.mouse.move(r['x']+(x+w)*r['width'], r['y']+(y+h)*r['height'])
            page.mouse.up()
        page.locator('#boxes button').first.click()
        assert js("id==='B1'")
        page.locator('#boxes button', has_text='C1').click()
        assert js("id==='C1' && map.get(id).marks.length===1")
        shot(3)
        js("panel('sample');sampleNow();sampleNow()")
        assert js("data.batches.every(b=>b.ids.length===3&&b.ids.includes('X1')) && data.batches[0].ids.join()==data.batches[1].ids.join()")
        shot(4)
        page.once('dialog', lambda d: d.accept('摘要未覆盖独立权项，重新核对全文'))
        page.locator('#pool button', has_text='重新纳入').first.click()
        assert js("status.get('X1')==='重检' && status.get('S2')==='重审'")
        shot(5)
        with page.expect_download() as download:
            js('download()')
        path = Path(tmp) / 'sample.json'
        download.value.save_as(path)
        page.set_input_files('#file', str(path))
        page.wait_for_function("id==='E1' && data.batches.length===2")
        assert js("map.get('C1').paragraph.label==='段落0012' && map.get('C1').marks.length===1 && status.get('X1')==='重检'")
        js("go('C1');panel('fig')")
        image = Path(tmp) / 'drawing.png'
        page.locator('#lab').screenshot(path=str(image))
        page.set_input_files('#picture', str(image))
        page.wait_for_function("picKey.startsWith('drawing.png|') && $('pic').naturalWidth>0")
        assert js("$('boxes').children.length===0")
        js("exampleFig()")
        assert js("$('boxes').children.length===2")
        assert not errors, errors
        browser.close()
        print('PASS', 'live' if live else 'offline')
finally:
    if server:
        server.terminate()
        server.wait()
