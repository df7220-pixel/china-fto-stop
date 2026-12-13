"""Only public seed data. Emit search suggestions, not a legal finding."""
import json,re,time,requests
from pathlib import Path
from bs4 import BeautifulSoup
def extract(pid,product):
    if not re.fullmatch('CN[0-9]+[ABCUY][0-9]?',pid):
        raise ValueError('bad number')
    r=requests.get('https://patents.google.com/patent/'+pid+'/zh',allow_redirects=False,timeout=20)
    r.raise_for_status()
    doc=BeautifulSoup(r.content,'html.parser')
    if doc.select_one('[itemprop=publicationNumber]').get_text(strip=True)!=pid:
        raise ValueError('identity')
    claim=doc.select_one('.claim-text')
    text=claim.get_text(' ',strip=True) if claim else ''
    parts=re.split(r'包括|所述|其特征在于|具有|设有|设置|安装|[:，；、。的（）\d\s]+',text)
    terms=list(dict.fromkeys(t for t in parts if 2<=len(t)<=7 and t not in product and not t.startswith(('其中','一种','至少','第一','第二'))))
    cls=[x.get_text(strip=True) for x in doc.select('[itemprop=classifications] [itemprop=Code], [itemprop=classifications] [itemprop=code]')]
    codes=list(dict.fromkeys(x for x in cls if re.fullmatch('[A-H][0-9]{2}[A-Z][0-9]+/[0-9]+',x)))
    def links(selector):
        return list(dict.fromkeys(x.get_text(strip=True) for x in doc.select(selector) if re.fullmatch(r'CN\d+[ABCUY]\d?',x.get_text(strip=True)) and x.get_text(strip=True)!=pid))
    cites=links('[itemprop=backwardReferencesOrig] [itemprop=publicationNumber], [itemprop=forwardReferencesOrig] [itemprop=publicationNumber], [itemprop=backwardReferencesFamily] [itemprop=publicationNumber], [itemprop=forwardReferencesFamily] [itemprop=publicationNumber]')
    return [' '.join([product]+terms[:3]) if terms else '',product+' '+codes[0] if codes else '',cites[:30],links('[itemprop=otherVersions] [itemprop=publicationNumber], [itemprop=otherVersions]')[:5]]
cards=json.loads(Path('eval/five-cards.json').read_text())
for i,row in enumerate(json.loads(Path('eval/five-results.json').read_text())):
    q=row['row'][1][0][0] or cards[i][0]
    pid=row['hits'][q][0][0]
    time.sleep(1)
    try:
        res=extract(pid,cards[i][0])
    except Exception as ex:
        res=['','',[],[],type(ex).__name__]
    print('FEED',json.dumps([i,pid,res],ensure_ascii=False),flush=True)
