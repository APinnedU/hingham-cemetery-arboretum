#!/usr/bin/env python3
"""Build inventory.html: a one-page inventory list and status readout for the grounds committee,
generated from data/trees.json. Run after any data change: python3 -I tools/build_inventory_page.py"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
d = json.load(open('data/trees.json', encoding='utf-8'))
P = json.load(open('photos/photos.json', encoding='utf-8'))
S = d['summary']
AS_OF = 'December 14, 2026'
e = html.escape

VIEWRANK = {'whole tree': 0, 'canopy': 1, 'leaf': 2, 'flower': 2, 'fruit or nut': 3, 'cone': 3, 'plaque': 4, 'bark': 5,
            'root flare': 6, 'tape measure': 8, 'duplicate': 9}
CONFRANK = {'high': 0, 'medium': 1, 'low': 2}


def best_photo(n):
    """Same ranking as bestPhoto() in index.html (tools/add_table_thumbs_2026_12_14.py)."""
    ps = [p for p in P if p.get('match_number') == n]
    if not ps:
        return None
    return sorted(ps, key=lambda p: (VIEWRANK.get(p.get('view'), 7), CONFRANK.get(p.get('confidence'), 3)))[0]


photos = {}
for p in P:
    if p.get('match_number'):
        photos[p['match_number']] = photos.get(p['match_number'], 0) + 1

WHERE = {'photo_gps': ('Mapped', 'ok', 'from photo GPS, about 10 m'), 'field_verified': ('Mapped', 'ok', 'checked on the ground'),
         'reviewer_placed': ('Mapped', 'ok', 'placed by a reviewer'), 'official_map': ('Approximate', 'warn', 'from the official cemetery map'),
         'suggested': ('Approximate', 'warn', 'suggested from the inventory note'), 'section_only': ('Not mapped', 'no', '')}
ID = {'A': ('Confirmed', 'ok'), 'B': ('Likely', 'warn'), 'C': ('Needs ID', 'no')}


def row(t):
    n = t['number']
    w, wc, wn = WHERE.get(t['location_status'], ('Not mapped', 'no', ''))
    i, ic = ID.get(t.get('taxon_confidence') or 'C', ('Needs ID', 'no'))
    board = any(f.startswith('Board list Dec 9 2026') and 'Matches this record' in f for f in t.get('flags', [])) or t['kind'] == 'board_list'
    sec = t.get('section') or ''
    sec = 'V or E' if sec == 'V or E' else (sec or '–')
    src = {'inventory': 'Inventory', 'official_map': 'Official map', 'photo_proposed': 'Photo walk', 'board_list': 'Committee list'}.get(t['kind'], t['kind'])
    notes = []
    if t.get('individuals', 1) and t.get('individuals', 1) > 1:
        notes.append(f"{t['individuals']} trees")
    if t.get('memorial'):
        pass
    if 'platanoides' in (t.get('scientific_name') or ''):
        notes.append('Invasive in MA; off the tour')
    if t['number'] in ('54', '55'):
        notes.append('May be ' + ('06' if n == '54' else '21') + ' renamed')
    if t['number'] in ('06', '21'):
        notes.append('Board list may rename (' + ('54' if n == '06' else '55') + ')')
    if t['number'] in ('45', '49'):
        notes.append('Part of the 04 grove')
    if t.get('video_url'):
        notes.append(f'<a href="{e(t["video_url"])}">Video</a>')
    sci = e(t.get('scientific_name') or '')
    bp = best_photo(n)
    img = (f'<a href="index.html#t{e(n)}"><img class="th" loading="lazy" src="{e(bp.get("thumb") or "photos/thumb/" + bp["file"])}" alt="{e(t["common_name"])}"></a>'
           if bp else '<span class="th none" title="No photo yet"></span>')
    return (f'<tr><td class="num">{e(n)}</td><td class="ph">{img}</td><td><b>{e(t["common_name"])}</b><br><i>{sci}</i></td><td class="c">{e(sec)}</td>'
            f'<td><span class="pill {ic}">{i}</span>{" <span class=chk title=\"On the committee list\">board ✓</span>" if board else ""}</td>'
            f'<td><span class="pill {wc}">{w}</span>{"<br><small>" + e(wn) + "</small>" if wn else ""}</td>'
            f'<td class="c">{photos.get(n, 0) or "–"}</td><td><small>{src}{"; " if notes else ""}{"; ".join(notes)}</small></td></tr>')


trees = sorted(d['trees'], key=lambda t: t['number'])
mapped = sum(1 for t in trees if t['location_status'] in ('photo_gps', 'field_verified', 'reviewer_placed'))
needs_id = [t['number'] for t in trees if (t.get('taxon_confidence') or 'C') == 'C']
unplaced = [t['number'] for t in trees if t['location_status'] == 'section_only']
inv_taxa = S['distinct_taxa_inventory_today']
board_taxa = S['distinct_taxa_with_board_list']
placed_taxa = S['distinct_taxa_placed_from_photos']

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Ccircle cx=%2750%27 cy=%2750%27 r=%2748%27 fill=%27%23355a44%27/%3E%3Ctext x=%2750%27 y=%2768%27 font-size=%2752%27 text-anchor=%27middle%27%3E%F0%9F%8C%B3%3C/text%3E%3C/svg%3E"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arboretum inventory</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&display=swap">
<style>
:root{{--paper:#f1efe7;--card:#fbfaf6;--ink:#1f2622;--muted:#5b6961;--line:rgba(31,38,34,.16);--moss:#355a44;--moss-soft:#dfe8e0;--ok:#2e7d4f;--okbg:#e2efe6;--warn:#8a5f12;--warnbg:#f5ead2;--no:#9b3b22;--nobg:#f4e0d8}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--paper:#141915;--card:#1c231e;--ink:#e6ebe7;--muted:#9fb0a5;--line:rgba(230,235,231,.16);--moss:#9cc8ab;--moss-soft:#24332a;--ok:#8fd0a6;--okbg:#1f3427;--warn:#e2bd72;--warnbg:#3a2f18;--no:#eea48c;--nobg:#3d231b}}}}
:root[data-theme="dark"]{{--paper:#141915;--card:#1c231e;--ink:#e6ebe7;--muted:#9fb0a5;--line:rgba(230,235,231,.16);--moss:#9cc8ab;--moss-soft:#24332a;--ok:#8fd0a6;--okbg:#1f3427;--warn:#e2bd72;--warnbg:#3a2f18;--no:#eea48c;--nobg:#3d231b}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 "Source Sans 3",system-ui,sans-serif}}
main{{max-width:1040px;margin:0 auto;padding:28px 16px 60px}}
h1,h2{{font-family:Fraunces,Georgia,serif;font-weight:600;line-height:1.15;margin:0 0 .4em}}h1{{font-size:2rem}}h2{{font-size:1.3rem;margin-top:1.6em}}
.eyebrow{{color:var(--muted);font-size:.85rem;letter-spacing:.04em;text-transform:uppercase;margin:0 0 .3em}}
.lede{{font-size:1.1rem;max-width:62ch}}a{{color:var(--moss)}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}.stat b{{display:block;font-size:1.7rem;font-family:Fraunces,Georgia,serif}}.stat span{{color:var(--muted);font-size:.9rem}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px}}ol,ul{{padding-left:1.2em}}li{{margin:.25em 0}}
.tw{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;min-width:760px;font-size:.95rem}}th,td{{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}}
th{{position:sticky;top:0;background:var(--moss-soft);font-size:.8rem;text-transform:uppercase;letter-spacing:.03em}}td.num{{font-variant-numeric:tabular-nums;font-weight:700}}td.c,th.c{{text-align:center}}.th{{display:block;width:56px;height:56px;object-fit:cover;border-radius:8px;background:var(--moss-soft)}}.th.none{{opacity:.45}}td.ph{{width:60px}}
i{{color:var(--muted)}}small{{color:var(--muted)}}
.pill{{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.8rem;font-weight:600;white-space:nowrap}}.pill.ok{{background:var(--okbg);color:var(--ok)}}.pill.warn{{background:var(--warnbg);color:var(--warn)}}.pill.no{{background:var(--nobg);color:var(--no)}}
.chk{{font-size:.75rem;color:var(--ok);white-space:nowrap}}
@media print{{body{{background:#fff}}main{{padding:0}}.tw,.card,.stat{{border-color:#ccc}}th{{position:static}}a{{color:inherit}}}}
</style></head><body><main>
<p class="eyebrow">Hingham Cemetery Arboretum · as of {AS_OF}</p>
<h1>Tree inventory and status</h1>
<p class="lede">We have enough named and mapped trees for ArbNet Level I (25 taxa). What's left is mostly paperwork, plus placing the newest finds. <a href="./">Open the interactive map</a>.</p>
<div class="stats">
<div class="stat"><b>{len(trees)}</b><span>records on the list</span></div>
<div class="stat"><b>{inv_taxa}</b><span>taxa in the original inventory (25 needed)</span></div>
<div class="stat"><b>{board_taxa}</b><span>taxa with the official map, photo walks and committee list ({board_taxa - 2} to be safe)</span></div>
<div class="stat"><b>{placed_taxa}</b><span>taxa mapped from photo GPS</span></div>
</div>
<h2>Where we stand</h2>
<div class="card"><ul>
<li><b>Identification:</b> the grounds committee's Hills of Hingham list (Jennifer Burtner, Dec 14) matches 20 trees already on the map. It names the holly (18) as Chinese holly, confirms Alaskan yellow cedar for 10 and Turkey oak for 02 and 11, and adds seven: copper beech, panicle hydrangea, English yew, Brewer spruce, Nordmann fir, the autumn-flowering cherry Barbara found in bloom, and Austrian pine (51 to 57).</li>
<li><b>Settled from the photos:</b> 04 is the larch grove (the inventory says "11 in Section A"), European larch by cone and plaque. 45 and 49 belong to it. 01, the Bloodgood maple, stands left of the chapel front door and 27 to the right. 40 is an eastern white pine. 05 is a northern red oak.</li>
<li><b>Still unnamed:</b> {len(needs_id)} records are marked "Needs ID" ({", ".join(needs_id)}).</li>
<li><b>Not mapped yet:</b> {len(unplaced)} records have no pin ({", ".join(unplaced)}). Original photos or videos with location data will place most of them.</li>
</ul></div>
<h2>What's left before we apply</h2>
<div class="card"><ol>
<li><b>Map 25 or more taxa with scientific names.</b> {'Done: ' + str(placed_taxa) + ' taxa are mapped from photo GPS. The original photos and videos behind the Hills of Hingham reels will place the seven new trees as well.' if placed_taxa >= 25 else str(placed_taxa) + ' are mapped from photo GPS now. The original photos and videos behind the Hills of Hingham reels will add the rest.'}</li>
<li><b>Three checks on the next walk:</b> is 06 a Norway or a Brewer spruce, is 21 a balsam or a Nordmann fir, and which pine is the Austrian pine (42 or 22)? The needles answer all three.</li>
<li><b>Arboretum plan,</b> 2 to 4 pages, adopted by the board.</li>
<li><b>Name the arboretum manager</b> and the arborist we use.</li>
<li><b>One tree event a year,</b> such as an Arbor Day walk, scheduled and written up.</li>
<li><b>Two or three landscape photos,</b> at least 1920 px wide.</li>
<li><b>The board president signs</b> the application. There is no fee, and decisions usually come in about four weeks.</li>
</ol></div>
<h2>The list</h2>
<p><small>ID: <b>Confirmed</b>, <b>Likely</b>, or <b>Needs ID</b>. "board ✓" means the grounds committee's Dec 14 list names the same tree. Map: <b>Mapped</b> from photo GPS, <b>Approximate</b> from the official map or the inventory note, or <b>Not mapped</b>.</small></p>
<div class="tw"><table><thead><tr><th>#</th><th>Photo</th><th>Tree</th><th class="c">Section</th><th>ID</th><th>Map</th><th class="c">Photos</th><th>Source and notes</th></tr></thead><tbody>
{"".join(row(t) for t in trees)}
</tbody></table></div>
<p><small>Sources: the cemetery's tree inventory (B. Nicosia, Oct/Nov 2025), the official cemetery map, photo walks of Nov 2 2025 and Oct 24 2026, and the grounds committee's Hills of Hingham list of Dec 14 2026 with its Instagram reels. No map position is guessed; trees without evidence stay "Not mapped".</small></p>
</main></body></html>
'''
open('inventory.html', 'w', encoding='utf-8').write(page)
print('inventory.html', len(trees), 'rows | needs ID', len(needs_id), '| unplaced', len(unplaced), '| mapped', mapped)
