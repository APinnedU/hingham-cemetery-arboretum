"""Dec 14 2026 site QA fixes.

1. "Placed from photo GPS" (27 of 43 pins) was missing from the location filter,
   the map's mini legend and the Legend tab.
2. Header taxa counts: taxaCount(withMap) counted every taxon key, including
   Needs-ID genus records, plus a hard-coded Tilia cultivar, giving "46 reachable".
   It now counts taxa identified at confidence A or B (41), and the header leads with
   the ArbNet figure: taxa mapped from photo GPS (26).
3. A favicon, so the browser stops requesting a missing /favicon.ico.
Idempotent.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hca_data import load, save

ICON = ('<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E'
        '%3Ccircle cx=%2750%27 cy=%2750%27 r=%2748%27 fill=%27%23355a44%27/%3E%3Ctext x=%2750%27 y=%2768%27 font-size=%2752%27 '
        'text-anchor=%27middle%27%3E%F0%9F%8C%B3%3C/text%3E%3C/svg%3E">')
PATCHES = [
    ('<option value="official_map">On official map</option>',
     '<option value="photo_gps">Placed from photo GPS</option>\n            <option value="official_map">On official map</option>'),
    ("$('#legendMini').innerHTML=`<div class=\"lrow\"><span class=\"ls official\"",
     "$('#legendMini').innerHTML=`<div class=\"lrow\"><span class=\"ls photo\" style=\"color:var(--sA)\"><i></i></span>Placed from photo GPS (about 10 m)</div><div class=\"lrow\"><span class=\"ls official\""),
    ('<div class="lrow" style="margin:8px 0"><span class="ls official" style="color:var(--sA)"><i></i>Official map</span></div>',
     '<div class="lrow" style="margin:8px 0"><span class="ls photo" style="color:var(--sA)"><i></i>Placed from photo GPS</span></div>'
     '<p style="font-size:.88rem;margin:0 0 10px">Placed where our own photos of the tree were taken, from the location the phone recorded '
     '(the middle of several photos where we have them). Good to about 10 m. Most pins are placed this way.</p>\n        '
     '<div class="lrow" style="margin:8px 0"><span class="ls official" style="color:var(--sA)"><i></i>Official map</span></div>'),
    ("""function taxaCount(recs,withMap){ const s=new Set(); recs.forEach(r=>{ if(!withMap&&r.kind!=='inventory') return; if(r.taxon_key) s.add(r.taxon_key); }); if(withMap) s.add("Tilia tomentosa 'Petiolaris'"); return s.size; }""",
     """function taxaCount(recs,withMap){ const s=new Set(); recs.forEach(r=>{ if(!withMap&&r.kind!=='inventory') return; if(withMap&&!['A','B'].includes(r.taxon_confidence)) return; if(r.taxon_key) s.add(r.taxon_key); }); return s.size; }
function taxaMapped(recs){ const s=new Set(); recs.forEach(r=>{ if(r.location_status==='photo_gps'&&['A','B'].includes(r.taxon_confidence)&&r.taxon_key) s.add(r.taxon_key); }); return s.size; }"""),
    ('<span><b class="num">${t}</b> taxa named · <b class="num">25</b> needed for ArbNet Level I · <b class="num">${tm}</b> reachable</span>',
     '<span><b class="num">${taxaMapped(recs)}</b> taxa mapped from photo GPS · <b class="num">25</b> needed for ArbNet Level I · <b class="num">${tm}</b> identified</span>'),
    ('<meta charset="utf-8">', '<meta charset="utf-8">\n' + ICON),
]

if __name__ == '__main__':
    d, P = load()
    save(d, P, html_patches=PATCHES)
    print('index.html patched')
