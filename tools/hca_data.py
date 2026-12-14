"""Shared load/save for the arboretum data.

index.html carries byte copies of data/trees.json (<script id="d-trees">) and
photos/photos.json (<script id="d-photos">), compact with ensure_ascii=False.
save() writes both files in their on-disk formats, re-embeds them, and
regenerates the exports data/trees.csv and data/trees.geojson.
"""
import csv, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    d = json.load(open(os.path.join(ROOT, 'data/trees.json'), encoding='utf-8'))
    P = json.load(open(os.path.join(ROOT, 'photos/photos.json'), encoding='utf-8'))
    return d, P


def set_flags(t, tag, add, drop_prefixes=()):
    keep = [f for f in t.get('flags', []) if not f.startswith(tag) and not any(f.startswith(x) for x in drop_prefixes)]
    t['flags'] = keep + [f'{tag}: {a}' for a in add]


def save(d, P, html_patches=()):
    os.chdir(ROOT)
    open('data/trees.json', 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False))
    open('photos/photos.json', 'w', encoding='utf-8').write(json.dumps(P, indent=1))
    s = open('index.html', encoding='utf-8').read()
    for bid, obj in (('d-trees', d), ('d-photos', P)):
        txt = json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')
        pat = re.compile(r'(<script id="' + bid + r'" type="application/json">)(.*?)(</script>)', re.S)
        assert len(pat.findall(s)) == 1, bid
        s = pat.sub(lambda m: m.group(1) + txt + m.group(3), s)
    for old, new in html_patches:
        if new in s:
            continue
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    open('index.html', 'w', encoding='utf-8').write(s)
    cols = open('data/trees.csv', encoding='utf-8').readline().strip().split(',')
    with open('data/trees.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for x in d['trees']:
            w.writerow(['; '.join(x.get(c) or []) if isinstance(x.get(c), list) else ('' if x.get(c) is None else x.get(c)) for c in cols])
    props = ['id', 'number', 'kind', 'section', 'section_note', 'as_written', 'notes_as_written', 'scientific_name', 'common_name',
             'family', 'origin', 'origin_tag', 'growth_type', 'id_tip', 'story', 'season', 'taxon_confidence', 'taxon_confidence_reason',
             'flags', 'rename_from', 'individuals', 'memorial', 'source', 'location_status', 'location_method', 'location_accuracy_m',
             'suggested_icon', 'suggestion_strength', 'tags', 'taxon_key', 'maintenance', 'video_url']
    feats = [{'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [x['lon'], x['lat']]},
              'properties': {k: x.get(k) for k in props}} for x in d['trees'] if x.get('lat') is not None]
    json.dump({'type': 'FeatureCollection', 'features': feats}, open('data/trees.geojson', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
