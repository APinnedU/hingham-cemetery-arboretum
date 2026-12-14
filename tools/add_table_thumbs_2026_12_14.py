"""Dec 14 2026: add a photo thumbnail column to the map's Trees table.

The best photo for a tree is the one most likely to show the tree itself:
whole tree, then canopy, then leaf, flower or fruit, then bark; duplicates and
tape-measure shots last; higher match confidence first. The same ranking is
used by build_inventory_page.py (best_photo) so both tables show the same image.
Idempotent: each patch is skipped when already applied.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hca_data import load, save

JS_RANK = ("const VIEWRANK={'whole tree':0,'canopy':1,'leaf':2,'flower':2,'fruit or nut':3,'cone':3,'plaque':4,'bark':5,'root flare':6,'tape measure':8,'duplicate':9};"
           "const CONFRANK={high:0,medium:1,low:2};"
           "function bestPhoto(r){ const ps=treePhotos(r); if(!ps.length) return null; "
           "return ps.slice().sort((a,b)=>((VIEWRANK[a.view]??7)-(VIEWRANK[b.view]??7))||((CONFRANK[a.confidence]??3)-(CONFRANK[b.confidence]??3)))[0]; }")
PATCHES = [
    ('<th data-k="number">No.</th><th data-k="section">',
     '<th data-k="number">No.</th><th>Photo</th><th data-k="section">'),
    ('function treePhotos(r){ return PHOTOS.filter(p=>p.match_number===r.number); }',
     'function treePhotos(r){ return PHOTOS.filter(p=>p.match_number===r.number); }\n' + JS_RANK),
    ('<td class="num"><b>${esc(r.number)}</b></td><td><span class="sec-badge"',
     '<td class="num"><b>${esc(r.number)}</b></td><td>${(()=>{ const p=bestPhoto(r); return p?`<img class="tthumb" loading="lazy" src="${p.thumb||(\'photos/thumb/\'+p.file)}" alt="${esc(r.common_name)}">`:\'<span class="tthumb none" aria-label="No photo yet"></span>\'; })()}</td><td><span class="sec-badge"'),
    ('.tstrip img{height:72px;width:72px;object-fit:cover;border-radius:8px;cursor:pointer;flex:0 0 auto}',
     '.tstrip img{height:72px;width:72px;object-fit:cover;border-radius:8px;cursor:pointer;flex:0 0 auto}'
     '.tthumb{display:block;width:56px;height:56px;object-fit:cover;border-radius:8px;background:var(--line,#e3e0d6)}.tthumb.none{opacity:.5}'),
]

if __name__ == '__main__':
    d, P = load()
    save(d, P, html_patches=PATCHES)
    print('table thumbnails patched')
