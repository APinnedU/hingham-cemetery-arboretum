#!/usr/bin/env python3
"""Fold the board's Hills of Hingham identification list (update of Dec 9 2026, 27 names) and the
flowering-cherry reel into the data. Existing trees get a flag naming the board's identification;
taxa the site did not have become unplaced records (kind board_list, no pin, no section) until the
original photo or video with location arrives. No pin is invented. Idempotent.
Run: python3 -I tools/apply_board_list_2026_12_14.py
"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hca_data import load, save, set_flags

TAG = 'Board list Dec 9 2026'
d, P = load()
T = {t['number']: t for t in d['trees']}

matches = {
    'Alaskan yellow cedar, Callitropsis nootkatensis': ['10'],
    'American elm, Ulmus americana': ['15'],
    'Dogwood Appalachian Spring, Cornus florida \'Appalachian Spring\'': ['13'],
    'Eastern white pine, Pinus strobus': ['40'],
    'European beech, Fagus sylvatica': ['16', '35'],
    'European larch, Larix decidua': ['04', '45', '49'],
    'Ginkgo, Ginkgo biloba': ['20'],
    'Japanese maple, Acer palmatum': ['01', '27', '43'],
    'Japanese zelkova, Zelkova serrata': ['26'],
    'Norway spruce, Picea abies': ['47'],
    'Northern red oak, Quercus rubra': ['05', '41'],
    'Norway maple, Acer platanoides': ['29'],
    'Scots pine, Pinus sylvestris': ['44'],
    'Southern catalpa, Catalpa bignonioides': ['09'],
    'Sugar maple, Acer saccharum': ['07'],
    'Tulip poplar, Liriodendron tulipifera': ['25'],
    'Turkey oak, Quercus cerris': ['02', '11'],
    'Weeping green beech, Fagus sylvatica \'Pendula\'': ['30', '34'],
    'Redbud Appalachian Red, Cercis canadensis \'Appalachian Red\'': ['32'],
    'Eastern redbud, Cercis canadensis': ['31'],
}
for name, nums in matches.items():
    for n in nums:
        set_flags(T[n], TAG, [f'the board\'s Hills of Hingham list names {name} (video posted). Matches this record.'])

# Alaskan yellow cedar confirms the proposed rename of 10 (inventory: western red cedar, weeping).
T['10']['taxon_confidence'] = 'B'
T['10']['taxon_confidence_reason'] = 'Botanist desk review proposed Callitropsis nootkatensis; the board list of Dec 9 2026 identifies the same.'

# Chinese holly names the one holly on record (18), whose photo shows glossy, few-spined leaves.
t = T['18']
t.update(scientific_name='Ilex cornuta', common_name='Chinese holly', taxon_key='Ilex cornuta', taxon_confidence='B',
         taxon_confidence_reason='Board list of Dec 9 2026 names Chinese holly; 18 is the only holly on record and IMG_9425 shows glossy leaves with few spines, which fits.')
t['tags'] = [x for x in t.get('tags', []) if x != 'Needs field ID']
set_flags(t, TAG, ['the board list names Chinese holly (Ilex cornuta); assigned to 18, the only holly on record. Confirm with the original photo\'s location.'])

for n in ('28', '46'):
    set_flags(T[n], TAG, ['the board list names a European linden (Tilia x europaea). Two lindens are on record (28, 46); the original photo\'s location will say which one, then name it.'])
set_flags(T['06'], TAG, ['the board list names a Brewer spruce, "the weeping spruce" (record 54). It may be this tree. Needles flat and blunt = Brewer; four-sided and sharp = Norway.'])
for n in ('42', '22'):
    set_flags(T[n], TAG, ['the Dec 14 board list adds an Austrian pine (record 57). It may be this tree. Count the needles: 2 long stiff = Austrian or red; 3 = ponderosa.'])
set_flags(T['21'], TAG, ['the board list names a Nordmann (Caucasian) fir (record 55). It may be this tree. Resin blisters and fragrant needles = balsam; glossy dark needles notched at the tip = Nordmann.'])

template = copy.deepcopy(T['40'])
for k in list(template):
    if isinstance(template[k], list):
        template[k] = []
    elif isinstance(template[k], (int, float)) and k != 'individuals':
        template[k] = None
    elif isinstance(template[k], str):
        template[k] = ''
template.update(individuals=1, lat=None, lon=None, location_accuracy_m=None, kind='board_list',
                location_status='section_only', section='', section_note='Location not yet known',
                source='Board Hills of Hingham identification list (Jennifer Burtner), updates of Dec 9 and Dec 14 2026 (videos on Instagram @thehillsofhingham)')

new = [
    ('51', 'Fagus sylvatica f. purpurea', 'Copper beech', 'Fagaceae', 'Non-native', 'deciduous broadleaf', 'A', 'Named on the board list (Dec 9 2026).', []),
    ('52', 'Hydrangea paniculata', 'Panicle hydrangea', 'Hydrangeaceae', 'Non-native', 'deciduous shrub', 'A', 'Named on the board list (Dec 9 2026). A woody shrub, which ArbNet counts.', []),
    ('53', 'Taxus baccata', 'English yew', 'Taxaceae', 'Non-native', 'evergreen conifer', 'B', 'Named on the board list (Dec 9 2026). Yews are often hybrids (Taxus x media); check the needle tips and the bud scales.', []),
    ('54', 'Picea breweriana', 'Brewer spruce', 'Pinaceae', 'Non-native', 'evergreen conifer', 'B', 'Named on the board list (Dec 9 2026) as "the weeping spruce". May be the inventory\'s 06 weeping Norway spruce.', ['May be the same tree as 06 (inventory: weeping Norway spruce). Settle by the needles before counting both taxa.']),
    ('55', 'Abies nordmanniana', 'Nordmann fir (Caucasian fir)', 'Pinaceae', 'Non-native', 'evergreen conifer', 'B', 'Named on the board list (Dec 9 2026). May be the inventory\'s 21 balsam fir.', ['May be the same tree as 21 (inventory: balsam fir). Settle on the walk before counting both taxa.']),
    ('56', "Prunus x subhirtella 'Autumnalis'", 'Autumn-flowering cherry (single pink)', 'Rosaceae', 'Non-native', 'deciduous broadleaf', 'B',
     'On the board list of Dec 14 2026; Barbara found it in bloom in December (Larry, Dec 11). The reel cover shows pale pink flowers and deep pink buds on bare twigs, which fits.',
     ['Recent find, board reel: https://www.instagram.com/reel/Dg0c-OYPgAQ/']),
    ('57', 'Pinus nigra', 'Austrian pine', 'Pinaceae', 'Non-native', 'evergreen conifer', 'B',
     'Added on the board list of Dec 14 2026. Probably a tree already photographed: 42 (north area, read as red or Austrian), 22 (recorded as ponderosa) or the two-needle pine in IMG_2465 and IMG_2467. The taxon counts once either way.',
     ['May be the same tree as 42, 22 or the IMG_2467 pine. Austrian pine: two stiff needles 4 to 6 in, gray-brown buds; red pine: needles snap cleanly when bent, red-brown buds.']),
]
existing = {t['number'] for t in d['trees']}
for num, sci, com, fam, orig, growth, conf, reason, extra in new:
    r = copy.deepcopy(template)
    r.update(id=num, number=num, scientific_name=sci, common_name=com, family=fam, origin_tag=orig, growth_type=growth,
             taxon_confidence=conf, taxon_confidence_reason=reason,
             taxon_key=sci.replace(' (probable)', ''), tags=[orig, 'Board list', 'Not placed yet'])
    if num == '56':
        r['video_url'] = 'https://www.instagram.com/reel/Dg0c-OYPgAQ/'
    r['flags'] = [f'{TAG}: {x}' for x in extra] + [f'{TAG}: not yet placed. The original photo or video (not the Instagram copy, which drops the location) will place it.']
    if num in existing:
        T[num].clear(); T[num].update(r)
    else:
        d['trees'].append(r)
T = {t['number']: t for t in d['trees']}

# Taxa summary. Cultivars and forms count as separate taxa (ArbNet). Board-list taxa that may duplicate 06 and 21 are shown separately.
def keys(kinds, ok=lambda x: True):
    return {x['taxon_key'] for x in d['trees'] if x['kind'] in kinds and x.get('taxon_key') and ok(x)}
inv = keys({'inventory'})
offm = keys({'official_map'}) - inv
prop = keys({'photo_proposed'}, lambda x: x.get('taxon_confidence') in ('A', 'B') and not x['taxon_key'].endswith(' sp.')) - inv - offm
board = keys({'board_list'}, lambda x: True) - inv - offm - prop
placed = {x['taxon_key'] for x in d['trees'] if x.get('taxon_key') and x['location_status'] in ('photo_gps', 'field_verified', 'reviewer_placed')
          and x.get('taxon_confidence') in ('A', 'B')}
d['summary'].update(records=len(d['trees']), board_list_records=sum(1 for x in d['trees'] if x['kind'] == 'board_list'),
                    distinct_taxa_inventory_today=len(inv), distinct_taxa_with_official_map=len(inv | offm),
                    distinct_taxa_with_proposed_confirmed=len(inv | offm | prop),
                    distinct_taxa_with_board_list=len(inv | offm | prop | board),
                    distinct_taxa_placed_from_photos=len(placed),
                    taxa_count_note=f'{TAG}: inventory {len(inv)}; with official map {len(inv | offm)}; with photo-proposed (A or B) {len(inv | offm | prop)}; '
                                    f'with the board list {len(inv | offm | prop | board)} (Brewer spruce and Nordmann fir may be 06 and 21 renamed, so count 2 fewer to be safe; Austrian pine counts once whichever tree it is). '
                                    f'Taxa with a photo-GPS pin and confidence A or B: {len(placed)}.')

patch = ("r.kind==='added'?'Added in review · ':'Inventory tree · '",
         "r.kind==='added'?'Added in review · ':r.kind==='board_list'?'Board list, not yet placed · ':r.kind==='photo_proposed'?'Proposed from photos · ':'Inventory tree · '")
save(d, P, [patch])
print(d['summary']['taxa_count_note'])
print('records', len(d['trees']))
