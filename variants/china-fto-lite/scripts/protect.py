"""Lite++: keep four primary slots and admit two independent challengers."""
from itertools import zip_longest

def protected(lists):
    if len(lists)!=3:
        raise ValueError('three routes required')
    primary,*others=lists
    out=list(dict.fromkeys(primary))[:4]
    for route in others:
        for p in route:
            if p not in out:
                out.append(p)
                break
    for row in zip_longest(*lists):
        for p in row:
            if p and p not in out:
                out.append(p)
    return out
