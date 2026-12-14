#!/usr/bin/env python3
"""Place trees whose matched photos (medium or high confidence) cluster tightly, at the median photo GPS,
status photo_gps: the method used for every other photo-placed tree. No pin is invented. Idempotent.
Run, then apply_board_list_2026_12_14.py (owns the summary counts), then build_inventory_page.py."""
import math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hca_data import load, save, set_flags

TAG = 'Dec 14 2026 placement'
d, P = load()
T = {t['number']: t for t in d['trees']}
dm = lambda a, b, c, e: math.hypot((a - c) * 82450, (b - e) * 110540)

for n in ('02', '07', '25'):  # 11 left out: its photos split into two groups about 16 m apart
    t = T[n]
    ps = [p for p in P if p.get('match_number') == n and p.get('lat') is not None and p.get('confidence') in ('medium', 'high')]
    lat = statistics.median(p['lat'] for p in ps); lon = statistics.median(p['lon'] for p in ps)
    spread = statistics.median(dm(p['lon'], p['lat'], lon, lat) for p in ps)
    assert spread <= 15, (n, spread)
    if t['location_status'] != 'photo_gps':
        moved = round(dm(lon, lat, t['lon'], t['lat']))
        prev = t['location_method']
        t.update(lat=round(lat, 7), lon=round(lon, 7), location_status='photo_gps', location_accuracy_m=10,
                 location_method=f'Placed from the median GPS of {len(ps)} matched photos ({", ".join(p["file"].rsplit(".", 1)[0] for p in ps[:4])}{"..." if len(ps) > 4 else ""})')
        set_flags(t, TAG, [f'moved {moved} m from the earlier approximate pin ({prev[:90]}) to where its photos were taken; photos agree within about {round(spread)} m.'],
                  drop_prefixes=('Photo GPS check',))
save(d, P)
print({n: (T[n]['location_status'], T[n]['lat'], T[n]['lon']) for n in ('02', '07', '25')})
