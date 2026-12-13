"""Follow actual published links only; do not infer version numbers."""
import re,time,requests
from bs4 import BeautifulSoup

def page(pid):
    if not re.fullmatch(r'CN\d+[ABC]',pid):
        raise ValueError('invalid id')
    time.sleep(.7)
    r=requests.get('https://patents.google.com/patent/'+pid+'/zh',timeout=15,allow_redirects=False)
    r.raise_for_status()
    d=BeautifulSoup(r.content,'html.parser')
    get=lambda prop:d.select_one('[itemprop='+prop+']').get_text(strip=True)
    if get('publicationNumber')!=pid:
        raise ValueError('identity')
    application=re.sub('[^0-9X]','',get('applicationNumber').upper())
    if len(application)<8:
        raise ValueError('application')
    links=list(dict.fromkeys(m.group(1) for a in d.select('a[href]') if (m:=re.search(r'/patent/(CN\d+[BC])/',a['href'])) and m.group(1)[:-1]==pid[:-1]))
    return application,links,bool(d.select_one('.claim-text'))

def grant(pid):
    app,links,_=page(pid)
    for candidate in links:
        other,_,claims=page(candidate)
        if app==other and claims:
            return candidate
    return None
