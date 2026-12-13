"""Offline browser checks on a synthetic Studio project."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

page=Path(__file__).resolve().parents[1]/'assets/FTO-Studio.html'
out=page.parents[1]/'quality-output'
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    t=browser.new_page(viewport={'width':1440,'height':1050})
    errors=[]
    t.on('pageerror',lambda e:errors.append(str(e)))
    t.set_default_timeout(5000)
    t.goto(page.as_uri())
    t.click('#jstart')
    def pick(k):
        t.locator('.jr').filter(has_text=k+' ·').first.click()
        expect(t.locator('#jhead')).to_contain_text(k)
    pick('C1')
    t.locator('#jgraph button').first.click()
    expect(t.locator('#jfact')).to_contain_text('L3')
    t.click('#jopen')
    def document(number):
        obj=dict(number=number,rows=[dict(label='权项1',text='演示：弹性销插入定位孔以锁定支臂。')])
        t.set_input_files('#importDoc',dict(name='doc.json',mimeType='application/json',buffer=json.dumps(obj).encode()))
        expect(t.locator('#meta')).to_contain_text(number)
    document('CN1234567U')
    t.fill('#who','测试员')
    t.locator('#paras button').first.click()
    t.click('#jstart')
    expect(t.locator('#jtext mark')).to_contain_text('弹性销')
    before=t.evaluate('JSON.stringify(data)')
    for i,name in enumerate(['承托','限位']):
        t.fill('#jname'+str(i),name)
        t.select_option('#je'+str(i),'支持')
        t.fill('#js'+str(i),'图1 / 01')
    t.select_option('#jlayout','同件不同区域')
    expect(t.locator('#jout')).to_contain_text('重复')
    t.fill('#js1','图1 / 02')
    expect(t.locator('#jout')).to_contain_text('随解释变化')
    t.select_option('#jrule','要求不同位置')
    expect(t.locator('#jout .active')).to_contain_text('记录齐备')
    t.fill('#jnote','仅为模拟')
    t.screenshot(path=out/'studio-joint.png')
    pick('C8')
    assert t.input_value('#jnote')==''
    assert '弹性销' not in t.inner_text('#jtext')
    pick('C1')
    assert t.input_value('#jnote')=='仅为模拟'
    with t.expect_download() as dl:
        t.click('#jexport')
    rows=json.loads(dl.value.path().read_text())['rows']
    assert len(rows)==1 and rows[0]['simulation']['result']['sensitive']
    assert before==t.evaluate('JSON.stringify(data)')
    t.click('#jopen')
    document('CN7654321U')
    t.click('#jstart')
    expect(t.locator('#jtext')).to_contain_text('不匹配')
    t.set_viewport_size({'width':390,'height':844})
    pick('B1')
    assert t.eval_on_selector('#joint','e=>e.scrollWidth<=e.clientWidth+1')
    t.screenshot(path=out/'studio-narrow.png')
    t.click('#jpdf')
    expect(t.locator('#reader')).to_be_visible()
    assert not errors,errors
    browser.close()
