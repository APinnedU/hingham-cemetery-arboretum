"""Dec 14 2026: group crowded tree pins into a count bubble until zoomed in.

Uses Leaflet.markercluster 1.5.3 (cdnjs, same CDN as Leaflet). Pins within ~40 px
merge into a green circle showing how many trees it holds; tapping it zooms in.
At zoom 20 and closer every pin shows on its own (selecting a tree flies to 20).
If the plugin fails to load, the map falls back to plain pins.
Phone layout (same commit): on screens 860 px and narrower the header was 355 px
tall and pinned over the map, and the open legend covered most of what was left.
The header now scrolls away, tabs and the status line each take one swipeable row,
and the legend starts collapsed.
Idempotent.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hca_data import load, save

LEAFLET = '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>'
CLUSTER_JS = '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/leaflet.markercluster.js"></script>'
CSS = ('.leaflet-cluster-anim .leaflet-marker-icon,.leaflet-cluster-anim .leaflet-marker-shadow{transition:transform .3s ease-out,opacity .3s ease-in}'
       '.leaflet-cluster-spider-leg{transition:stroke-dashoffset .3s ease-out,stroke-opacity .3s ease-in}'
       '.tcluster{width:38px;height:38px;border-radius:50%;background:#355a44;color:#fff;border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.45);'
       'display:flex;align-items:center;justify-content:center;font:700 15px/1 "Source Sans 3",system-ui,sans-serif;cursor:pointer}'
       '.tcluster.big{width:46px;height:46px;font-size:17px}')
LAYER = ("const treeLayer=(L.markerClusterGroup?L.markerClusterGroup({maxClusterRadius:40,disableClusteringAtZoom:20,showCoverageOnHover:false,"
         "spiderfyOnMaxZoom:true,iconCreateFunction:c=>{ const n=c.getChildCount(); return L.divIcon({className:'',"
         "html:`<div class=\"tcluster${n>=10?' big':''}\" title=\"${n} trees here. Tap or zoom in to see them.\">${n}</div>`,"
         "iconSize:n>=10?[46,46]:[38,38]}); }}):L.layerGroup()).addTo(map);")
PHONE_CSS = ('.mast{position:static}nav.tabs{flex-wrap:nowrap;overflow-x:auto;margin-left:0;width:100%;-webkit-overflow-scrolling:touch}'
             'nav.tabs a{white-space:nowrap}.status-strip{flex-wrap:nowrap;overflow-x:auto;white-space:nowrap}'
             '.credit{max-width:58%;text-align:right}')
PHONE_JS = "if(matchMedia('(max-width:860px)').matches){ const lg=document.querySelector('.legend-card details'); if(lg) lg.open=false; }\nroute();"
PATCHES = [
    (LEAFLET, LEAFLET + '\n' + CLUSTER_JS),
    ('const treeLayer=L.layerGroup().addTo(map);', LAYER),
    ('map.flyTo([r.lat,r.lon],Math.max(map.getZoom(),19),{duration:.5})',
     'map.flyTo([r.lat,r.lon],Math.max(map.getZoom(),20),{duration:.5})'),
    ('.tthumb.none{opacity:.5}', '.tthumb.none{opacity:.5}' + CSS),
    ('<div class="lrow"><span class="mis">pin in B</span>Pin and inventory section differ</div>',
     '<div class="lrow"><span class="tcluster" style="width:22px;height:22px;font-size:11px;border-width:2px;margin-right:2px">5</span>Trees close together; tap or zoom in</div>'
     '<div class="lrow"><span class="mis">pin in B</span>Pin and inventory section differ</div>'),
    ('  nav.tabs a{padding:7px 9px;font-size:.86rem}\n}', '  nav.tabs a{padding:7px 9px;font-size:.86rem}\n  ' + PHONE_CSS + '\n}'),
]

if __name__ == '__main__':
    d, P = load()
    h = open('index.html', encoding='utf-8').read()
    if PHONE_JS not in h:
        assert h.count('\nroute();') == 1 or h.count('route();') >= 1
        i = h.rfind('route();'); h = h[:i] + PHONE_JS + h[i + len('route();'):]
        open('index.html', 'w', encoding='utf-8').write(h)
    save(d, P, html_patches=PATCHES)
    print('pin clustering patched')
