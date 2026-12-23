import osmium, json, pathlib
from collections import Counter
clat, clon, dlat, dlon = 23.99, 97.90, 0.45, 0.49
S,N,W,E = clat-dlat, clat+dlat, clon-dlon, clon+dlon
HW = {"motorway","trunk","primary","secondary","tertiary","unclassified","residential","service","track","path"}
class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.ways=[]; self.c=Counter()
    def way(self, w):
        t = w.tags
        kind = None
        if t.get("highway") in HW: kind = t.get("highway")
        elif t.get("waterway") in ("river","stream","canal"): kind = t.get("waterway")
        elif t.get("natural") == "water": kind = "water"
        if not kind: return
        pts = []
        inside = False
        for n in w.nodes:
            if not n.location.valid(): continue
            lat, lon = n.location.lat, n.location.lon
            pts.append([round(lat,6), round(lon,6)])
            if S<=lat<=N and W<=lon<=E: inside = True
        if inside and len(pts) >= 2:
            self.ways.append({"kind": kind, "name": t.get("name",""), "pts": pts})
            self.c[kind] += 1
h = H()
h.apply_file(str(pathlib.Path.home()/"workspace/thuta-bike/offline-map/myanmar-latest.osm.pbf"), locations=True)
out = pathlib.Path.home()/"workspace/thuta-bike/offline-map/muse_ways.json"
out.write_text(json.dumps(h.ways))
print(h.c); print("ways", len(h.ways), "points", sum(len(w['pts']) for w in h.ways), "json MB", out.stat().st_size//1048576)
