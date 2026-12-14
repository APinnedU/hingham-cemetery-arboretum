#!/usr/bin/env python3
"""Dec 14 2026 identification review: apply desk findings to the data and re-embed them in index.html.

Reads and writes data/trees.json and photos/photos.json, then rewrites the
<script id="d-trees"> and <script id="d-photos"> blocks in index.html (they are
byte-for-byte copies of those two files) and regenerates the two exports
data/trees.csv and data/trees.geojson from trees.json.

No pin is invented: the only coordinate change (tree 01) is the median GPS of
its own Oct 24 2026 photos, status photo_gps, the same method used for the
other photo-placed trees. Idempotent: running it twice gives the same output.
Run: python3 -I tools/apply_id_review_2026_12_14.py
Order: run apply_board_list_2026_12_14.py after this one; it owns the summary counts.
"""
import csv, json, os, re, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TAG = 'Dec 14 2026 review'

d = json.load(open('data/trees.json', encoding='utf-8'))
P = json.load(open('photos/photos.json', encoding='utf-8'))
T = {t['number']: t for t in d['trees']}
PF = {p['file']: p for p in P}


def set_flags(t, drop_prefixes, add):
    keep = [f for f in t.get('flags', []) if not any(f.startswith(x) for x in drop_prefixes) and not f.startswith(TAG)]
    t['flags'] = keep + [f'{TAG}: {a}' for a in add]


# 04: the inventory note "11 in Section A" is a count (same form as 07 "3 in Section D" and 14 "2 in Section V").
t = T['04']
t['scientific_name'] = 'Larix decidua'
t['common_name'] = 'European larch (grove of 11 in Section A)'
t['taxon_key'] = 'Larix decidua'
t['taxon_confidence'] = 'B'
t['taxon_confidence_reason'] = ('Inventory says tamarack, but the cone photographed 17 m from this pin (IMG_9283) is a 3 cm rosette '
                                'with 30+ scales, and the two plaqued trees nearby read "Larix decidua, European larch" (IMG_2518, '
                                'Derby Academy Class 1998). One tamarack in the grove is still possible until each tree is checked.')
t['individuals'] = 11
set_flags(t, ['Species unresolved'], [
    '04 is the grove, not one tree: the inventory reads "Tamarack, American Larch, 11 in Section A" on both sheets.',
    '45 and 49 are members of this grove, not alternatives to it. Their pins sit 15 m and 26 m outside the traced Section A line, and Section A is the nearest section to both; the traced lines are schematic.',
    'Field: count the larches in the grove (expect 11) and pick up a cone under each; any thumbnail-sized cone with 10 to 20 scales is a tamarack.'])
for n in ('45', '49'):
    x = T[n]
    x['common_name'] = 'European larch (one of the 04 grove)'
    set_flags(x, ['Alternatives named by the readers'], [
        'Member of the 04 larch grove ("11 in Section A"); keep its own number only if the board wants plaqued trees numbered individually.'])

# 01 vs 27: IMG_0014 (Oct 24 2026) looks at the chapel front door (1886 gable): the deep purple-red maple stands to its LEFT.
t = T['01']
west = [p for p in P if p.get('match_number') == '01' and p.get('walk', '').startswith('Oct')
        and p.get('lon') is not None and p['lon'] < -70.88722]
t['lat'] = round(statistics.median(p['lat'] for p in west), 7)
t['lon'] = round(statistics.median(p['lon'] for p in west), 7)
t['location_status'] = 'photo_gps'
t['location_method'] = f'Placed from the median GPS of {len(west)} Oct 24 2026 photos of the purple-red maple left of the chapel door (IMG_0014, IMG_0296, IMG_9148)'
t['location_accuracy_m'] = 10
set_flags(t, ['Distinct from row 27', 'Photo GPS check'], [
    '01 vs 27 settled: facing the chapel front door (IMG_0014), the deep purple-red maple is on the left, which is the inventory\'s "01 Left of Ames Chapel" (Bloodgood). On Oct 24 it still held dark red-purple leaves with red samaras (IMG_0296).',
    'Cultivar stays B: Bloodgood fits, but other purple Japanese maples look alike. A July check that the leaves hold deep red all summer closes it.'])
t = T['27']
set_flags(t, [], [
    '27 is the maple on the right of the chapel door, by the side steps. Its Oct 24 leaves were green on red stalks (IMG_9236 to 9238); the Nov 2 2025 photos at the same spot show bright scarlet-orange fall color, not Bloodgood purple. Name the cultivar from July leaf color and habit.'])
for f in ('IMG_7600.jpg', 'IMG_9841.jpg', 'IMG_9233.jpg', 'IMG_9234.jpg', 'IMG_9235.jpg'):
    p = PF[f]
    p['match_number'] = '27'
    p['confidence'] = 'medium'
    p['match_reason'] = (f'{TAG}: moved from 01 to 27 by position. The GPS is on the right (east) side of the chapel door, '
                         'where 27 stands; 01 is the purple tree on the left of the door (IMG_0014).')

# 40: white pine stands. The small-cone, plated-bark photos are a neighbouring two-needle pine.
t = T['40']
t['taxon_confidence'] = 'B'
t['taxon_confidence_reason'] = 'Five-needle bundles held in hand (IMG_9220, IMG_9221) and 5 to 6 in slender hanging cones (IMG_2412, IMG_2413). Swiss stone pine cones are 2 to 3 in and egg-shaped; red pine has two needles.'
set_flags(t, [], [
    'Pine species settled: eastern white pine. The "small egg-shaped cones" conflict came from IMG_2465 and IMG_2467, a trunk 21 m from this pin with reddish flat-plated bark, which is a two-needle pine (probably one of the knoll pines with 44). Those two photos are unlinked from 40.'])
for f in ('IMG_2465.jpg', 'IMG_2467.jpg'):
    p = PF[f]
    p['match_number'] = ''
    p['species_common'] = 'Pine, two-needle type (by bark and cones)'
    p['species_sci'] = 'Pinus sp.'
    p['confidence'] = 'low'
    p['match_reason'] = (f'{TAG}: unlinked from 40. Reddish flat-plated bark and small cones on the ground do not fit white pine; '
                         'probably one of the three knoll pines beside 44 Scots pine (30 m). Needs a needle count.')

# 05: the one leaf photo supports red oak over pin or scarlet oak.
t = T['05']
set_flags(t, [], [
    'Red oak vs pin or scarlet oak: IMG_4610 shows large broad blades with sinuses reaching about halfway to the midrib, which is northern red oak. Pin and scarlet oak cut past two-thirds in deep C-shaped sinuses. An acorn cap (shallow saucer = red, deep bowl with concentric rings = scarlet) would make it certain.'])

# 06: the GPS is not wrong so much as the traced Section A line is short on the hill side.
t = T['06']
set_flags(t, [], [
    'Section check: both photos (IMG_3103, IMG_9584) agree within 2 m. The spot is 44 m beyond the traced Section A line, with A the nearest section. 05 (red oak, Section A) is 3 m outside the same line, and the 45 and 49 larches are 15 m and 26 m outside it, so the traced A boundary on the Lincoln tomb hill is probably drawn too tight. Keep the photo position; confirm the section on the next walk.'])

# Genus-only rows with photos: narrowed, not named (no taxa gain claimed).
set_flags(T['18'], [], ['IMG_9425: leaves very glossy, dark, narrow, with few spines, and a heavy berry set. American holly (Ilex opaca) leaves are matte, so this is more likely English holly or a hybrid such as Foster or Nellie R. Stevens. Bring a leaf: count the spines and check the gloss.'])
set_flags(T['22'], [], ['IMG_1918: long needles in tufts with small cones, which does not fit ponderosa\'s big 3 to 6 in cones. Count the needles per bundle: 2 = red or Austrian pine, 3 = ponderosa.'])
set_flags(T['28'], [], ['IMG_0028: heart-shaped, finely toothed leaves of modest size. Measure a leaf: under 3 in across = littleleaf linden (Tilia cordata), 4 to 6 in = American basswood (Tilia americana).'])

# Taxa count for the record (cultivars count as taxa, as the inventory author frames it: "25 + taxa/species").
inv = {x['taxon_key'] for x in d['trees'] if x['kind'] == 'inventory' and x.get('taxon_key')}
offm = {x['taxon_key'] for x in d['trees'] if x['kind'] == 'official_map' and x.get('taxon_key')} - inv
prop = {x['taxon_key'] for x in d['trees'] if x['kind'] == 'photo_proposed' and x.get('taxon_key')
        and x.get('taxon_confidence') in ('A', 'B') and not x['taxon_key'].endswith(' sp.')} - inv - offm
d['summary'].update({
    'records': len(d['trees']),
    'distinct_taxa_inventory_today': len(inv),
    'distinct_taxa_with_official_map': len(inv | offm),
    'distinct_taxa_with_proposed_confirmed': len(inv | offm | prop),
    'taxa_count_note': f'{TAG}: inventory {len(inv)}, plus official map {len(inv | offm)}, plus photo-proposed trees read at confidence A or B {len(inv | offm | prop)} ({", ".join(sorted(prop))}).',
})

# Write data files in the formats already on disk (checked to round-trip byte for byte).
open('data/trees.json', 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False))
open('photos/photos.json', 'w', encoding='utf-8').write(json.dumps(P, indent=1))

# Re-embed in index.html (compact, ensure_ascii=False, as the page had it).
s = open('index.html', encoding='utf-8').read()
for bid, obj in (('d-trees', d), ('d-photos', P)):
    txt = json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')
    pat = re.compile(r'(<script id="' + bid + r'" type="application/json">)(.*?)(</script>)', re.S)
    assert len(pat.findall(s)) == 1, bid
    s = pat.sub(lambda m: m.group(1) + txt + m.group(3), s)
open('index.html', 'w', encoding='utf-8').write(s)

# Regenerate exports from trees.json.
cols = open('data/trees.csv', encoding='utf-8').readline().strip().split(',')
with open('data/trees.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(cols)
    for x in d['trees']:
        w.writerow(['; '.join(x.get(c) or []) if isinstance(x.get(c), list) else ('' if x.get(c) is None else x.get(c)) for c in cols])
gj_props = ['id', 'number', 'kind', 'section', 'section_note', 'as_written', 'notes_as_written', 'scientific_name', 'common_name', 'family',
            'origin', 'origin_tag', 'growth_type', 'id_tip', 'story', 'season', 'taxon_confidence', 'taxon_confidence_reason', 'flags',
            'rename_from', 'individuals', 'memorial', 'source', 'location_status', 'location_method', 'location_accuracy_m',
            'suggested_icon', 'suggestion_strength', 'tags', 'taxon_key', 'maintenance']
feats = [{'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [x['lon'], x['lat']]},
          'properties': {k: x.get(k) for k in gj_props}} for x in d['trees'] if x.get('lat') is not None]
json.dump({'type': 'FeatureCollection', 'features': feats}, open('data/trees.geojson', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

print('trees', len(d['trees']), '| geojson points', len(feats), '| photos', len(P), '| photos linked', sum(1 for p in P if p['match_number']))
print(d['summary']['taxa_count_note'])
print('01 now', T['01']['lat'], T['01']['lon'], 'from', len(west), 'photos')
