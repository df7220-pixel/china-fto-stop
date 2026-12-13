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
    links=related(d)
    return application,links,bool(d.select_one('.claim-text'))

def related(d):
    # Only bibliographic version links. Citations are never evidence of identity.
    links=[]
    for a in d.select('[itemprop="directAssociations"] a[href]'):
        m=re.search(r'/patent/(CN[0-9]+[ABC])(?:/|$)',a['href'])
        if m and m[1] not in links:
            links.append(m[1])
    return links

def same_application(left,right):
    def split(v):
        if not re.fullmatch(r'(?:[0-9]{8}|[0-9]{12})[0-9X]?',v):
            raise ValueError('malformed application number')
        n=8 if len(v)<=9 else 12
        return v[:n],v[n:]
    a,x=split(left)
    b,y=split(right)
    return a==b and (not x or not y or x==y)

def grant(pid):
    if not re.fullmatch(r'CN[0-9]+A',pid):
        raise ValueError('expected CN application publication')
    app,links,_=page(pid)
    for candidate in links:
        if not candidate.endswith(('B','C')):
            continue
        other,reverse,claims=page(candidate)
        if pid in reverse and same_application(app,other) and claims:
            return candidate
    return None
