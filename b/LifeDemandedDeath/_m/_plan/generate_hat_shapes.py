#!/usr/bin/env python3
"""Experimental generator for recursively centered Hat/metatile/n-supertile geometry.

Coordinates use the canonical hatviz lattice units: unit edges have length 1
and the basic diagonal is sqrt(3)/2. Output is JSON; each node's recursively
selected child anchor is translated to (0, 0), never its bbox center. Child slot
0 is nearest the mean of immediate child anchors; ties use descending constructor index,
which gives the requested H mapping: source H4,H3,H2,H1 -> slots 0,1,2,3.

Examples:
    python generate_hat_shapes.py --max-level 4 --out shapes.json
    python generate_hat_shapes.py --max-level 4 --type H --width 8 --height 6
    python generate_hat_shapes.py --max-level 3 --rotation-step 3

Hierarchy levels: 0 Hat, 1 metatile, 2 1-supertile, 3 2-supertile, etc.
The canonical eight Kite polygons and recursive center anchor are now included. IMPORTANT:
the encoded composite outlines/placements have not passed union validation and
must not be treated as certified metatiles or supertiles. See BLENDER_HANDOFF.md.
"""

import argparse
import json
import math
from pathlib import Path

SQRT3 = math.sqrt(3.0)
H = SQRT3 / 2.0
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
TYPE_ORDER = ("H", "T", "P", "F")
SUPER_RADIX = {"H": 10, "T": 1, "P": 5, "F": 6}
META_RADIX = {"H": 4, "T": 1, "P": 2, "F": 2}


def apply(m, p):
    return (m[0] * p[0] + m[1] * p[1] + m[2],
            m[3] * p[0] + m[4] * p[1] + m[5])


def multiply(a, b):
    return (a[0]*b[0]+a[1]*b[3], a[0]*b[1]+a[1]*b[4], a[0]*b[2]+a[1]*b[5]+a[2],
            a[3]*b[0]+a[4]*b[3], a[3]*b[1]+a[4]*b[4], a[3]*b[2]+a[4]*b[5]+a[5])


def inverse(m):
    d = m[0] * m[4] - m[1] * m[3]
    return (m[4]/d, -m[1]/d, (m[1]*m[5]-m[2]*m[4])/d,
            -m[3]/d, m[0]/d, (m[2]*m[3]-m[0]*m[5])/d)


def translation(x, y):
    return (1.0, 0.0, x, 0.0, 1.0, y)


def segment(p, q):
    dx, dy = q[0]-p[0], q[1]-p[1]
    return (dx, -dy, p[0], dy, dx, p[1])


def match(p1, q1, p2, q2):
    return multiply(segment(p2, q2), inverse(segment(p1, q1)))


def add(a, b): return (a[0]+b[0], a[1]+b[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])


def rotate(p, angle):
    c, s = math.cos(angle), math.sin(angle)
    return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)


def rotate_about(center, angle, point):
    return add(center, rotate(sub(point, center), angle))


def intersect(a, b, c, d):
    den = (d[1]-c[1])*(b[0]-a[0])-(d[0]-c[0])*(b[1]-a[1])
    u = ((d[0]-c[0])*(a[1]-c[1])-(d[1]-c[1])*(a[0]-c[0]))/den
    return (a[0]+u*(b[0]-a[0]), a[1]+u*(b[1]-a[1]))


HAT_QR = [(0,0),(-1,-1),(0,-2),(2,-2),(2,-1),(4,-2),(5,-1),(4,0),(3,0),(2,2),(0,3),(0,2),(-1,2)]
HAT = [(q+r/2.0, r*H) for q,r in HAT_QR]
# Eight unit-lattice kites from the published hat-monotile-kites.svg
# construction. Coordinates are rotated 180 degrees to match HAT_QR above.
_KITE_SVG = [
    [(-3, SQRT3), (-3, 0), (-4, 0), (-4.5, H)],
    [(-3, SQRT3), (-3, 0), (-2, 0), (-1.5, H)],
    [(-3, -SQRT3), (-1.5, -H), (-2, 0), (-3, 0)],
    [(-3, -SQRT3), (-1.5, -H), (-1, -SQRT3), (-1.5, -1.5*SQRT3)],
    [(0, 0), (-1.5, H), (-2, 0), (-1.5, -H)],
    [(0, 0), (0, SQRT3), (-1, SQRT3), (-1.5, H)],
    [(0, 0), (1.5, H), (1, SQRT3), (0, SQRT3)],
    [(0, 0), (0, -SQRT3), (-1, -SQRT3), (-1.5, -H)],
]
HAT_KITES = [[(-x, -y) for x,y in kite] for kite in _KITE_SVG]


def kite_center(points):
    """Center is the midpoint of the longer (tip-to-tip) kite diagonal."""
    d02=(points[0][0]-points[2][0])**2+(points[0][1]-points[2][1])**2
    d13=(points[1][0]-points[3][0])**2+(points[1][1]-points[3][1])**2
    i,j=(0,2) if d02 >= d13 else (1,3)
    return ((points[i][0]+points[j][0])/2,(points[i][1]+points[j][1])/2)


KITE_CENTERS = [kite_center(kite) for kite in HAT_KITES]
_KITE_MEAN = (sum(p[0] for p in KITE_CENTERS)/len(KITE_CENTERS),
              sum(p[1] for p in KITE_CENTERS)/len(KITE_CENTERS))
CENTRAL_KITE_INDEX = min(range(len(KITE_CENTERS)), key=lambda i:
                         ((KITE_CENTERS[i][0]-_KITE_MEAN[0])**2 +
                          (KITE_CENTERS[i][1]-_KITE_MEAN[1])**2, i))
HAT_CENTER = KITE_CENTERS[CENTRAL_KITE_INDEX]
H_OUT = [(0,0),(4,0),(4.5,H),(2.5,5*H),(1.5,5*H),(-.5,H)]
T_OUT = [(0,0),(3,0),(1.5,3*H)]
P_OUT = [(0,0),(4,0),(3,2*H),(-1,2*H)]
F_OUT = [(0,0),(3,0),(3.5,H),(3,2*H),(-1,2*H)]


def base_nodes():
    ha = match(HAT[5], HAT[7], H_OUT[5], H_OUT[0])
    hb = match(HAT[9], HAT[11], H_OUT[1], H_OUT[2])
    hc = match(HAT[5], HAT[7], H_OUT[3], H_OUT[4])
    hd = multiply(translation(2.5,H), multiply((-.5,-H,0,H,-.5,0),(.5,0,0,0,-.5,0)))
    pa = (.5,0,1.5,0,.5,H)
    pb = multiply(translation(0,2*H), multiply((.5,H,0,-H,.5,0),(.5,0,0,0,.5,0)))
    fa, fb = pa, pb
    return {
        "H": {"type":"H","level":0,"outline":H_OUT,"children":[{"type":"Hat","matrix":m} for m in (ha,hb,hc,hd)]},
        "T": {"type":"T","level":0,"outline":T_OUT,"children":[{"type":"Hat","matrix":(.5,0,.5,0,.5,H)}]},
        "P": {"type":"P","level":0,"outline":P_OUT,"children":[{"type":"Hat","matrix":pa},{"type":"Hat","matrix":pb}]},
        "F": {"type":"F","level":0,"outline":F_OUT,"children":[{"type":"Hat","matrix":fa},{"type":"Hat","matrix":fb}]},
    }


RULES = [
    ["H"], [0,0,"P",2], [1,0,"H",2], [2,0,"P",2], [3,0,"H",2], [4,4,"P",2],
    [0,4,"F",3], [2,4,"F",3], [4,1,3,2,"F",0], [8,3,"H",0], [9,2,"P",0],
    [10,2,"H",0], [11,4,"P",2], [12,0,"H",2], [13,0,"F",3], [14,2,"F",1],
    [15,3,"H",4], [8,2,"F",1], [17,3,"H",0], [18,2,"P",0], [19,2,"H",2],
    [20,4,"F",3], [20,0,"P",2], [22,0,"H",2], [23,4,"F",3], [23,0,"F",3],
    [16,0,"P",2], [9,4,0,2,"T",2], [4,0,"F",3],
]


def construct_patch(source):
    patch = {"children": []}
    for rule in RULES:
        if len(rule) == 1:
            t = rule[0]
            patch["children"].append({"type":t,"definition":source[t],"matrix":IDENTITY})
            continue
        if len(rule) == 4:
            parent, edge, t, target_edge = rule
            old = patch["children"][parent]
            outline = old["definition"]["outline"]
            p0 = apply(old["matrix"], outline[(edge+1) % len(outline)])
            q0 = apply(old["matrix"], outline[edge])
        else:
            ai, ae, bi, be, t, target_edge = rule
            a, b = patch["children"][ai], patch["children"][bi]
            p0 = apply(b["matrix"], b["definition"]["outline"][be])
            q0 = apply(a["matrix"], a["definition"]["outline"][ae])
        outline = source[t]["outline"]
        matrix = match(outline[target_edge], outline[(target_edge+1) % len(outline)], p0, q0)
        patch["children"].append({"type":t,"definition":source[t],"matrix":matrix})
    return patch


def make_super(tile_type, outline, indices, patch, level):
    children = [dict(patch["children"][i], sourceIndex=i) for i in indices]
    cx = sum(p[0] for p in outline)/len(outline)
    cy = sum(p[1] for p in outline)/len(outline)
    shift = translation(-cx, -cy)
    return {"type":tile_type,"level":level,"outline":[(x-cx,y-cy) for x,y in outline],
            "children":[dict(ch,matrix=multiply(shift,ch["matrix"])) for ch in children]}


def next_super_set(source, level):
    patch = construct_patch(source)
    def pt(i,j):
        child=patch["children"][i]
        return apply(child["matrix"],child["definition"]["outline"][j])
    bps1,bps2=pt(8,2),pt(21,2)
    rbps=rotate_about(bps1,-2*math.pi/3,bps2)
    p72,p252=pt(7,2),pt(25,2)
    llc=intersect(bps1,rbps,pt(6,2),p72)
    w=sub(pt(6,2),llc)
    h_outline=[llc,bps1]
    w=rotate(w,-math.pi/3);h_outline.append(add(h_outline[1],w));h_outline.append(pt(14,2))
    w=rotate(w,-math.pi/3);h_outline.append(sub(h_outline[3],w));h_outline.append(pt(6,2))
    p_outline=[p72,add(p72,sub(bps1,llc)),bps1,llc]
    f_outline=[bps2,pt(24,2),pt(25,0),p252,add(p252,sub(llc,bps1))]
    aaa=h_outline[2];bbb=add(h_outline[1],sub(h_outline[4],h_outline[5]))
    ccc=rotate_about(bbb,-math.pi/3,aaa);t_outline=[bbb,ccc,aaa]
    return {"H":make_super("H",h_outline,[0,9,16,27,26,6,1,8,10,15],patch,level),
            "T":make_super("T",t_outline,[11],patch,level),
            "P":make_super("P",p_outline,[7,2,3,4,28],patch,level),
            "F":make_super("F",f_outline,[21,20,22,23,24,25],patch,level)}


def leaf_hats(node, parent=IDENTITY, path=()):
    out=[]
    if node["level"] == 0:
        for slot,child in enumerate(node["children"]):
            out.append({"matrix":multiply(parent,child["matrix"]),"path":path+(slot,)})
    else:
        for slot,child in enumerate(node["children"]):
            out.extend(leaf_hats(child["definition"],multiply(parent,child["matrix"]),path+(slot,)))
    return out


def node_center(node):
    """Recursive anchor: follow central child (slot 0) down to central Kite."""
    child=node["children"][0]
    if "definition" in child:
        return apply(child["matrix"],node_center(child["definition"]))
    return apply(child["matrix"],HAT_CENTER)


def center_children(node):
    child_centers=[]
    for index,child in enumerate(node["children"]):
        center=(apply(child["matrix"],node_center(child["definition"]))
                if "definition" in child else apply(child["matrix"],HAT_CENTER))
        child_centers.append((index,center))
    target=(sum(c[0] for _,c in child_centers)/len(child_centers),
            sum(c[1] for _,c in child_centers)/len(child_centers))
    ranked=[]
    for index,child in enumerate(node["children"]):
        source_index=child.get("sourceIndex",index)
        center=child_centers[index][1]
        dist=(center[0]-target[0])**2+(center[1]-target[1])**2
        ranked.append((dist,-source_index,dict(child,sourceIndex=source_index)))
    ranked.sort(key=lambda item:(item[0],item[1]))
    node["children"]=[dict(item[2],slot=slot) for slot,item in enumerate(ranked)]


def main_hat(node):
    path=[]
    current=node
    while current["children"]:
        child=current["children"][0]
        path.append(child.get("slot",0))
        if "definition" not in child: break
        current=child["definition"]
    return {"path":path,"center":node_center(node)}


def rotate_point(p, step):
    return rotate(p,step*math.pi/6)


def centered(points, rotation_step, anchor=HAT_CENTER):
    turned=[rotate_point(p,rotation_step) for p in points]
    cx,cy=rotate_point(anchor,rotation_step)
    return [(x-cx,y-cy) for x,y in turned]


def export_node(node, rotation_step):
    turned_outline=[rotate_point(p,rotation_step) for p in node["outline"]]
    cx,cy=rotate_point(node_center(node),rotation_step)
    def in_node_frame(p):
        q=rotate_point(p,rotation_step)
        return (q[0]-cx,q[1]-cy)
    hats=[]
    for hat in leaf_hats(node):
        polygon=[apply(hat["matrix"],p) for p in HAT]
        hats.append({"id":list(hat["path"]),"vertices":[in_node_frame(p) for p in polygon]})
    return {"type":node["type"],"level":node["level"]+1,"orientationDegrees":rotation_step*30,
            "outline":[(x-cx,y-cy) for x,y in turned_outline],"hats":hats,
            "centerHatId":node["mainHat"]["path"],"centerMethod":"recursive slot-0 child anchor down to central Kite"}


def build_levels(max_level):
    levels=[base_nodes()]
    for node in levels[0].values():
        center_children(node)
        node["mainHat"]=main_hat(node)
    for level in range(1,max_level):
        current=next_super_set(levels[-1],level)
        levels.append(current)
        for node in current.values():
            center_children(node)
            node["mainHat"]=main_hat(node)
    return levels


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-level',type=int,default=4,help='highest hierarchy level (1=metatile, 2=1-super, ...)')
    parser.add_argument('--type',choices=TYPE_ORDER,help='when width/height is set, choose the covering level for this type')
    parser.add_argument('--width',type=float,help='requested axis-aligned width in lattice units')
    parser.add_argument('--height',type=float,help='requested axis-aligned height in lattice units')
    parser.add_argument('--rotation-step',type=int,default=0,choices=range(12),help='whole-node rotation in 30 degree increments')
    parser.add_argument('--out',type=Path,default=Path('hat_shapes.json'))
    args=parser.parse_args()
    if args.max_level<1:parser.error('--max-level must be at least 1')
    if (args.width is None)!=(args.height is None):parser.error('provide both --width and --height')
    levels=build_levels(args.max_level)
    first_level=0;last_level=args.max_level
    if args.width is not None:
        if args.width<=0 or args.height<=0:parser.error('width and height must be positive')
        tile_type=args.type or 'H';chosen=None
        for level in range(0,args.max_level+1):
            outline=HAT if level==0 else levels[level-1][tile_type]['outline']
            box=centered(outline,args.rotation_step)
            w=max(p[0] for p in box)-min(p[0] for p in box);h=max(p[1] for p in box)-min(p[1] for p in box)
            if w>=args.width and h>=args.height:chosen=level;break
        if chosen is None:chosen=args.max_level
        first_level=last_level=chosen
    shapes={} if args.width is not None else {"0:Hat":{"type":"Hat","level":0,"orientationDegrees":args.rotation_step*30,
                     "outline":centered(HAT,args.rotation_step),"hats":[{"id":[],"vertices":centered(HAT,args.rotation_step)}],"centerHatId":[]}}
    if args.width is not None and first_level==0:
        shapes["0:Hat"]={"type":"Hat","level":0,"orientationDegrees":args.rotation_step*30,
                         "outline":centered(HAT,args.rotation_step),"hats":[{"id":[],"vertices":centered(HAT,args.rotation_step)}],"centerHatId":[]}
    selected_type=args.type or 'H'
    for level in range(max(1,first_level),last_level+1):
        for tile_type,node in levels[level-1].items():
            if args.width is not None and tile_type!=selected_type:continue
            shapes[f'{level}:{tile_type}']=export_node(node,args.rotation_step)
    result={"validationStatus":"EXPERIMENTAL_UNVERIFIED: some composite child unions fail geometric checks",
            "units":{"edge":1,"diagonal":"sqrt(3)/2"},"center":"recursive slot-0 child anchor translated to (0,0)",
            "slot0":"child nearest mean of immediate recursive child anchors; ties use descending constructor index; follow slot 0 to central Kite",
            "maxHierarchyLevel":args.max_level,"selectedHierarchyLevel":first_level if first_level==last_level else None,
            "shapes":shapes}
    args.out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(f'Wrote {len(shapes)} shapes to {args.out}')


if __name__=='__main__':main()
