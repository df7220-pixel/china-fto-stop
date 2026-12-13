"""Compare to separately annotated source offsets. Does not import the splitter."""
# First offset starts the body. Later offsets mark new review units.
GOLD={
'CN203801006U':[
([], [2,29,48,75,91]),([1],[25]),([2],[25]),([2],[25,44]),
([1],[25]),([2],[25,37,42]),([1],[25]),([1],[25,41]),
([8],[25,39,51,63]),([1],[26]),([7],[26,58]),([10,11],[30,42]),
([12],[27,53]),([13],[27])],
'CN203797307U':[
([],[2,38,52,67,91,112,123,136,149]),([1],[23]),([2],[23]),([2,3],[25,39]),
([4],[23,32,45,67,76]),([5],[23,37,47]),([5],[23]),([1],[23,42]),([1],[23]),([4],[24])]}
# In claim 9, one shared predicate applies to two surfaces. Keep it together
# and require a human to expand the two checks instead of detaching the predicate.


def check(doc,n,line,proposal):
    parents,edges=GOLD[doc][n-1]
    issues=[]
    if proposal['number']!=n or proposal['parents']!=parents:
        issues.append('reference')
    pos=edges[0]
    if proposal['prefix']!=line[:pos]:
        issues.append('prefix')
    for p in proposal['parts']:
        a,b=p['start'],p['end']
        if a!=pos or not 0<=a<b<=len(line) or line[a:b]!=p['text']:
            issues.append('source')
        if p['alternatives']!=[i for i,x in enumerate(line[a:b],a) if x=='或']:
            issues.append('alternative')
        pos=b
    if pos!=len(line):
        issues.append('coverage')
    actual=[p['start'] for p in proposal['parts']]
    if set(edges)-set(actual):
        issues.append('missing-cut')
    if actual!=edges:
        issues.append('boundary')
    if '均' in line and '均' not in proposal['review']:
        issues.append('shared-predicate')
    return set(issues)
