"""Conservative source spans for numbered Chinese claims, no legal inference."""
import re
import unicodedata


def parse(line):
    text=unicodedata.normalize('NFC',line)
    head=re.match(r'([0-9]+)[.．、]\s*',text)
    if not head or not text.endswith('。'):
        raise ValueError('check numbering and completeness')
    n=int(head[1])
    dep=re.match(r'根据权利要求(\d+(?:或\d+)*)所述',text[head.end():])
    parents=list(map(int,dep[1].split('或'))) if dep else []
    if len(set(parents))!=len(parents) or ('权利要求' in text and not dep) or any(not 0<i<n for i in parents):
        raise ValueError('manual reference review')
    marker=re.search(r'[,，]其特征在于[:：]',text)
    if not marker:
        raise ValueError('manual preamble review')
    start=marker.end() if dep else head.end()
    cuts={start}
    if not dep:
        cuts.add(marker.end())
    for m in re.finditer(r'[,，;；]|、|以及|并|及(?=设置)',text):
        if m.start()<start or marker.start()<=m.start()<marker.end():
            continue
        if m.group() in ('、','以及','并','及'):
            if text[m.start()-1] not in ',，' and (dep or m.start()>marker.end()):
                cuts.add(m.start())
        elif not (not dep and m.start()==text.index(m.group(),start) and m.start()<marker.start()):
            cuts.add(m.end())
    edges=sorted(cuts)+[len(text)]
    parts=[]
    for a,b in zip(edges,edges[1:]):
        parts.append(dict(start=a,end=b,text=text[a:b],alternatives=[j for j in range(a,b) if text[j]=='或']))
    flags=[word for word in ('和','均','分别','以及','至少','或','并') if word in text[start:]]
    return dict(number=n,parents=parents,prefix=text[:start],parts=parts,review=flags)


def split_document(lines):
    result=[]
    for n,line in enumerate(lines,1):
        row=parse(line)
        if row['number']!=n:
            raise ValueError('nonconsecutive claim numbers')
        result.append(row)
    if not result:
        raise ValueError('empty claim set')
    return result


if __name__=='__main__':
    import json
    import sys
    from pathlib import Path
    lines=Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines()
    print(json.dumps(split_document(lines),ensure_ascii=False,indent=2))
