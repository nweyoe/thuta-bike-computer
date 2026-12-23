import json, struct, pathlib, math
from collections import defaultdict
base = pathlib.Path.home()/"workspace/thuta-bike/offline-map"
ways = json.loads((base/"muse_ways.json").read_text())
CLAT, CLON, DLAT, DLON = 23.99, 97.90, 0.45, 0.49
S, W = CLAT-DLAT, CLON-DLON
CELL = 0.02  # degrees ~2.2km
COLS = math.ceil(2*DLON/CELL); ROWS = math.ceil(2*DLAT/CELL)
CLS = {"motorway":0,"trunk":0,"primary":1,"secondary":2,"tertiary":3,
       "unclassified":4,"residential":4,"service":5,"track":5,"path":5,
       "river":6,"stream":6,"canal":6,"water":6}
def simplify(pts, tol):
    if len(pts) <= 2: return pts
    keep = [False]*len(pts); keep[0]=keep[-1]=True
    stack=[(0,len(pts)-1)]
    while stack:
        a,b = stack.pop()
        ax,ay = pts[a][1],pts[a][0]; bx,by = pts[b][1],pts[b][0]
        dx,dy = bx-ax,by-ay; L = math.hypot(dx,dy) or 1e-12
        dmax, imax = 0, -1
        for i in range(a+1,b):
            px,py = pts[i][1],pts[i][0]
            d = abs(dy*px-dx*py+bx*ay-by*ax)/L
            if d>dmax: dmax,imax = d,i
        if dmax>tol and imax>0:
            keep[imax]=True; stack.append((a,imax)); stack.append((imax,b))
    return [p for p,k in zip(pts,keep) if k]
cells = defaultdict(list)
seg_total = 0
for w in ways:
    cls = CLS[w["kind"]]
    tol = 0.00003 if cls<=3 else 0.00006  # ~3m / ~6m
    pts = simplify(w["pts"], tol)
    for (la1,lo1),(la2,lo2) in zip(pts,pts[1:]):
        # clip segment to bbox roughly: skip if both outside same side
        if max(la1,la2)<S or min(la1,la2)>S+2*DLAT or max(lo1,lo2)<W or min(lo1,lo2)>W+2*DLON: continue
        r1 = int((min(la1,la2)-S)//CELL); r2 = int((max(la1,la2)-S)//CELL)
        c1 = int((min(lo1,lo2)-W)//CELL); c2 = int((max(lo1,lo2)-W)//CELL)
        for r in range(max(0,r1), min(ROWS-1,r2)+1):
            for c in range(max(0,c1), min(COLS-1,c2)+1):
                oy, ox = S+r*CELL, W+c*CELL
                rec = (cls,
                       max(-32768,min(32767,round((lo1-ox)*1e6))),
                       max(-32768,min(32767,round((la1-oy)*1e6))),
                       max(-32768,min(32767,round((lo2-ox)*1e6))),
                       max(-32768,min(32767,round((la2-oy)*1e6))))
                cells[(r,c)].append(rec); seg_total += 1
print("cells", COLS, ROWS, "segment records", seg_total)
# Layout: header 64B, index ROWS*COLS*(offset u32,count u16,pad u16), then cell data
header_size = 64
index_size = ROWS*COLS*8
offset = header_size + index_size
index = bytearray(); data = bytearray()
for r in range(ROWS):
    for c in range(COLS):
        recs = cells.get((r,c),[])
        index += struct.pack("<IHH", offset if recs else 0, len(recs), 0)
        for cls,x1,y1,x2,y2 in recs:
            data += struct.pack("<Bhhhh", cls, x1, y1, x2, y2) + b"\x00\x00\x00"
        offset += len(recs)*12
hdr = struct.pack("<6siiiiiHHI", b"THMAP1", round(CLAT*1e6), round(CLON*1e6),
                  round(S*1e6), round(W*1e6), round(CELL*1e6), COLS, ROWS, seg_total)
hdr = hdr + b"\x00"*(header_size-len(hdr))
out = pathlib.Path.home()/"workspace/your_files/MAP.BIN"
out.write_bytes(hdr+index+data)
print("MAP.BIN MB", round(out.stat().st_size/1048576,2))
# Preview render: Muse center, 4km view width
from PIL import Image, ImageDraw
img = Image.new("RGB",(720,960),(8,10,14)); d = ImageDraw.Draw(img)
view_m = 4000; m_per_deg_lon = 111320*math.cos(math.radians(CLAT)); m_per_deg_lat = 110540
def px(lat,lon):
    x = 360 + (lon-CLON)*m_per_deg_lon/view_m*720
    y = 480 - (lat-CLAT)*m_per_deg_lat/view_m*720
    return x,y
colors = {0:(255,170,0),1:(255,210,80),2:(240,240,240),3:(190,195,200),4:(120,128,138),5:(80,86,94),6:(40,110,200)}
for cls in (6,5,4,3,2,1,0):
    for w in ways:
        if CLS[w["kind"]]!=cls: continue
        pts=[px(la,lo) for la,lo in w["pts"]]
        if all(not(-50<x<770 and -50<y<1010) for x,y in pts): continue
        d.line(pts, fill=colors[cls], width=5 if cls<=1 else 3 if cls<=3 else 2)
d.ellipse([352,472,368,488], fill=(0,230,120), outline=(255,255,255), width=3)
img.save(base/"map-preview.png"); print("preview saved")
