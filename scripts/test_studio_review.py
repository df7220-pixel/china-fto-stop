"""Run with python-docx and Playwright Chromium; all fixtures are fictional."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from docx import Document
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
shots = os.getenv('FTO_SHOTS')


def snap(i):
    if shots:
        p.locator('#desk').screenshot(path=str(Path(shots) / f'r{i}.png'))


def save(name, obj):
    path = Path(tmp) / name
    path.write_text(json.dumps(obj), encoding='utf8')
    return path


def sign(name, result='同意', stage='初审'):
    p.fill('#lawyer', name)
    p.select_option('#stage', label=stage)
    p.select_option('#vote', label=result)
    p.fill('#reason', '已核对限定及拆解位置' if result == '同意' else '尚需核实分档效果及授权文本')
    p.click('button[onclick="sign24()"]')


with sync_playwright() as pw, TemporaryDirectory() as tmp:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME') or None)
    p = b.new_page(viewport={'width': 1440, 'height': 1020})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(4000)
    p.goto((root / 'assets/FTO-Studio.html').as_uri())
    js = p.evaluate
    js("open24('argument')")
    p.fill('#author24', '律师甲')
    p.fill('#cite', '模拟 P1 · 权1、说明书第12段；样机 A 拆解表 §3')
    p.fill('#con', '销孔形成几何阻挡，摩擦片靠压紧产生阻力。尚需核实分档效果是否重要。')
    p.fill('#flip', '若原文只要求保持角度，须重新评估作用手段和替换难度。')
    js("go('B1');go('A1')")
    assert '几何阻挡' in p.input_value('#con')
    p.click('button[onclick="saveArg()"]')
    assert js("map.get('A1').argument.who==='律师甲' && status.get('S2')==='重审'")
    snap(1)
    old = js('data')
    old['project'] = '折叠支架 · 前一版（虚构）'
    old['nodes'][0]['text'] = '旧版为带定位孔的轴套，装配关系未核实。'
    old['nodes'].append(dict(id='OLD',type='产品事实',title='旧部件',text='旧限位挡块',deps=[]))
    js("open24('delta')")
    p.set_input_files('#old24', str(save('old.json',old)))
    p.wait_for_function('comparison!==null')
    assert js("comparison.affected.includes('S2')&&!comparison.affected.includes('C8') && comparison.rows.length===3")
    snap(2)
    p.once('dialog',lambda d:d.accept('律师甲'))
    js('applyDelta()')
    js("open24('team')")
    sign('律师甲')
    sign('律师甲',stage='复核')
    assert '不可重复' in p.inner_text('#msg24')
    sign('律师乙',stage='复核')
    assert js("result24(id)==='已复核'")
    snap(3)
    bad=js('data')
    bad['nodes'][0]['text']='外部误改文本'
    p.once('dialog',lambda d:d.accept())
    p.set_input_files('#file',str(save('changed.json',bad)))
    p.wait_for_function("$('err').textContent.includes('摘要')")
    assert js("id==='A1'")
    bad['project']='不同项目'
    p.set_input_files('#merge24',str(save('different.json',bad)))
    p.wait_for_function("$('msg24').textContent.includes('不一致')")
    other=js('data')
    other['votes']=other['votes'][:1]
    other['votes'][0].update(who='律师丙',vote='退回',note='需补充审查档案和技术资料')
    p.set_input_files('#merge24',str(save('other.json',other)))
    p.wait_for_function("result24(id)==='意见冲突'")
    snap(4)
    js("open24('word')")
    p.fill('#firm','演示单位')
    p.fill('#owner24','律师甲')
    snap(5)
    with p.expect_download() as d:
        js('word24()')
    path=Path(tmp)/'report.docx'
    d.value.save_as(path)
    doc=Document(path)
    assert len(doc.tables)>=3
    assert '意见冲突' in str([c.text for t in doc.tables for r in t.rows for c in r.cells])
    assert any('几何阻挡' in x.text for x in doc.paragraphs)
    js("evidence('测试改版',n=>n.text='已修订')")
    assert js("!data.votes.length && data.retired[0].votes.length===3")
    assert not errors,errors
    b.close()
    print('PASS: argument, delta, merge, DOCX, invalidation')
