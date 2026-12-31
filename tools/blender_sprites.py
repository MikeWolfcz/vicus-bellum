# Vicus Bellum — Blender sprity přírody, zvířat a jednotek (5 směrů v pruhu = 8 se zrcadlením).
# Spuštění: blender -b --python tools/blender_sprites.py [-- --only=nature|units|jméno,... --samples=24 --threads=1 --colors=96]
# Výstup: assets/nature/<jméno>.png, assets/units/<typ>_<frame>.png
import bpy, math, os, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from realistic_art import surface, lighting

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(7)
MATS = {}

def mat(name, rgb, rough=0.85, metal=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    surface(m, rgb, rough, metal)
    MATS[name] = m
    return m

def palette():
    g = globals()
    g["SKIN"] = mat("skin", (0.65, 0.40, 0.25), 0.78)
    g["SKIN_D"] = mat("skin_d", (0.51, 0.29, 0.16), 0.78)
    g["IRON"] = mat("iron", (0.55, 0.57, 0.60), 0.4, 0.75)
    g["BRONZE"] = mat("bronze", (0.62, 0.42, 0.20), 0.4, 0.7)
    g["GOLD"] = mat("gold", (0.85, 0.62, 0.18), 0.35, 0.7)
    g["WOOD"] = mat("wood", (0.42, 0.27, 0.14))
    g["WOOD_L"] = mat("wood_l", (0.58, 0.40, 0.22))
    g["DARK"] = mat("dark", (0.12, 0.09, 0.07))
    g["RED"] = mat("red", (0.58, 0.13, 0.09), 0.8)
    g["RED_D"] = mat("red_d", (0.42, 0.10, 0.08), 0.8)
    g["CREAM"] = mat("cream", (0.72, 0.63, 0.48), 0.9)
    g["LINEN"] = mat("linen", (.40,.32,.20),.97)
    g["BLUE"] = mat("blue", (0.15, 0.27, 0.45), 0.85)
    g["GREEN_C"] = mat("green_c", (0.25, 0.38, 0.22), 0.85)
    g["BROWN_C"] = mat("brown_c", (0.45, 0.32, 0.20), 0.9)
    g["WHITE"] = mat("white", (0.92, 0.90, 0.85), 0.85)
    g["LEAF"] = mat("leaf", (0.075, 0.19, 0.055), 0.95)
    g["LEAF_L"] = mat("leaf_l", (0.14, 0.30, 0.075), 0.95)
    g["LEAF_D"] = mat("leaf_d", (0.035, 0.12, 0.035), 0.95)
    g["PINE"] = mat("pine", (0.13, 0.32, 0.20), 0.95)
    g["AUTUMN"] = mat("autumn", (0.68, 0.38, 0.12), 0.95)
    g["AUTUMN_L"] = mat("autumn_l", (0.80, 0.50, 0.16), 0.95)
    g["BARK"] = mat("bark", (0.32, 0.21, 0.12), 1.0)
    g["STONE"] = mat("stone", (0.52, 0.52, 0.54), 0.95)
    g["STONE_L"] = mat("stone_l", (0.64, 0.64, 0.66), 0.95)
    g["BERRY"] = mat("berry", (0.72, 0.10, 0.12), 0.5)
    g["WOOL"] = mat("wool", (0.90, 0.87, 0.80), 1.0)
    g["HORSE"] = mat("horse", (0.42, 0.27, 0.16), 0.8)
    g["HORSE_D"] = mat("horse_d", (0.28, 0.18, 0.11), 0.85)
    g["HAIR"] = mat("hair", (0.30, 0.19, 0.10), 0.95)
    g["HAIR_R"] = mat("hair_r", (0.62, 0.30, 0.12), 0.95)
    g["HAIR_B"] = mat("hair_b", (0.75, 0.58, 0.28), 0.95)
    g["PLAID"] = mat("plaid", (0.35, 0.30, 0.45), 0.9)

def box(loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.dimensions = scale
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    return o

def cyl(loc, r, depth, material, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    o = bpy.context.object
    o.rotation_euler = rot
    o.data.materials.append(material)
    return o

def cone(loc, r1, r2, depth, material, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.object
    o.rotation_euler = rot
    o.data.materials.append(material)
    return o

def sphere(loc, scale, material, seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), location=loc)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def ico(loc, scale, material, subdiv=1, flat=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if not flat:
        for p in o.data.polygons:
            p.use_smooth = True
    return o

def tapered(start, end, r_start, r_end, material, vertices=12, ellipse=1.0):
    a,b=Vector(start),Vector(end)
    d=b-a
    if d.length<.0001:return
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r_start,radius2=r_end,
                                  depth=d.length,location=(a+b)/2)
    o=bpy.context.object
    o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    o.scale.x=ellipse
    o.data.materials.append(material)
    for poly in o.data.polygons:
        if len(poly.vertices)==4:poly.use_smooth=True
    return o

def limb(pivot, length, thick, material, angle_deg, side=0.0, width=None):
    a=math.radians(angle_deg)
    start=(pivot[0],pivot[1]+side,pivot[2])
    end=(start[0]+math.sin(a)*length,start[1],start[2]-math.cos(a)*length)
    return tapered(start,end,thick*.57,thick*.39,material,12,(width or thick)/thick)

def mesh_surface(verts, faces, material):
    me=bpy.data.meshes.new("detail");me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new("detail",me);bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    for face in me.polygons:face.use_smooth=True
    return ob

def ellipse_band(loc,rx,ry,height,material,lean=0):
    ob=cyl(loc,1,height,material,28,rot=(0,math.radians(lean),0))
    ob.scale.x=rx;ob.scale.y=ry
    for face in ob.data.polygons:
        if len(face.vertices)==4:face.use_smooth=True
    return ob

# ---------------- příroda ----------------
def tree_oak(leaf, leaf_l, leaf_d):
    rr=random.Random(222)
    tapered((0,0,0),(.04,-.03,1.58),.19,.075,BARK,13)
    for i in range(5):
        a=i*math.tau/5
        end=(math.cos(a)*.40,math.sin(a)*.40,.035)
        tapered((0,0,.24),end,.12,.028,BARK,8)
    clusters=[]
    for i in range(8):
        a=i*math.tau/8+rr.uniform(-.25,.25)
        rad=rr.uniform(.44,.77)
        center=(math.cos(a)*rad,math.sin(a)*rad,rr.uniform(1.47,1.94))
        tapered((.02,0,1.0+rr.uniform(0,.35)),center,.08,.037,BARK,9)
        clusters.append(center)
    clusters.extend([(-.32,.03,2.1),(.26,-.12,2.18),(.05,.20,2.22)])
    mats=[leaf,leaf_l,leaf_d]
    verts=[];faces=[];indices=[]
    for i,(x,y,z) in enumerate(clusters):
        r=rr.uniform(.30,.39)
        # Smaller shadow core hidden behind individual leaf clusters.
        ico((x,y,z),(r*.65,r*.67,r*.6),leaf_d,subdiv=2,flat=False)
        for k in range(120):
            az=rr.uniform(0,math.tau);cos_el=rr.uniform(-1,1)
            sin_el=math.sqrt(1-cos_el*cos_el);d=r*rr.uniform(.65,1.10)
            center=Vector((x+d*math.cos(az)*sin_el,y+d*math.sin(az)*sin_el,z+d*cos_el*.75))
            # Leaf cards of varied orientation, pointed tips and crease.
            az2=rr.uniform(0,math.tau);tilt=rr.uniform(-.7,.7)
            f=Vector((math.cos(az2),math.sin(az2),tilt)).normalized()
            side=f.cross(Vector((0,0,1))).normalized()
            normal=side.cross(f).normalized()
            length=rr.uniform(.09,.17);width=length*rr.uniform(.36,.58)
            j=len(verts)
            verts.extend([tuple(center-f*length/2),tuple(center+side*width/2),
                          tuple(center+f*length/2),tuple(center-side*width/2),
                          tuple(center+normal*.012)])
            faces.extend([(j,j+1,j+4),(j+1,j+2,j+4),(j+2,j+3,j+4),(j+3,j,j+4)])
            indices.extend([rr.choices(range(3),weights=(5,2,2))[0]]*4)
    ob=mesh_surface(verts,faces,leaf)
    for m in mats[1:]:ob.data.materials.append(m)
    for face,idx in zip(ob.data.polygons,indices):face.material_index=idx;face.use_smooth=False

def build_tree_oak():
    tree_oak(LEAF, LEAF_L, LEAF_D)

def build_tree_autumn():
    tree_oak(AUTUMN, AUTUMN_L, mat("autumn_d", (0.55, 0.30, 0.10), 0.95))

def build_tree_pine():
    cyl((0, 0, 0.4), 0.11, 0.8, BARK, 9)
    for i, (z, r) in enumerate(((0.95, 0.72), (1.45, 0.58), (1.95, 0.43), (2.4, 0.28))):
        cone((0, 0, z), r, 0.06, 0.95, PINE if i % 2 else LEAF_D, 12)

def build_berries():
    for i, (x, y, z, r) in enumerate(((-0.28, 0.1, 0.34, 0.4), (0.3, -0.05, 0.36, 0.42),
                                      (0, 0.28, 0.48, 0.44), (0.02, -0.3, 0.3, 0.34))):
        ico((x, y, z), (r, r, r * 0.8), LEAF if i % 2 else LEAF_L, subdiv=2, flat=False)
    for _ in range(26):
        a, rr = random.uniform(0, 6.28), random.uniform(0.25, 0.62)
        sphere((math.cos(a) * rr, math.sin(a) * rr, random.uniform(0.25, 0.75)),
               (0.055, 0.055, 0.055), BERRY, 8)

def build_stone():
    ico((0, 0, 0.34), (0.62, 0.55, 0.45), STONE, subdiv=1)
    ico((-0.45, 0.3, 0.2), (0.34, 0.3, 0.26), STONE_L, subdiv=1)
    ico((0.48, -0.28, 0.16), (0.28, 0.26, 0.2), STONE, subdiv=1)

def build_gold():
    ico((0, 0, 0.36), (0.64, 0.56, 0.47), mat("goldrock", (0.48, 0.42, 0.34), 0.95), subdiv=1)
    ico((-0.45, 0.3, 0.2), (0.34, 0.3, 0.26), STONE, subdiv=1)
    for _ in range(14):
        a, rr = random.uniform(0, 6.28), random.uniform(0.2, 0.58)
        ico((math.cos(a) * rr, math.sin(a) * rr, random.uniform(0.15, 0.72)),
            (0.09, 0.09, 0.07), GOLD, subdiv=1)

# ---------------- zvířata ----------------
def sheep(graze=False, walk=False):
    sphere((0, 0, 0.52), (0.46, 0.34, 0.32), WOOL, 16)
    rr=random.Random(21)
    for i in range(44):
        a=rr.uniform(0,math.tau);h=rr.uniform(.42,.78)
        rx=.39*math.sqrt(max(.08,1-((h-.52)/.36)**2))
        r=rr.uniform(.085,.14)
        sphere((math.cos(a)*rx,math.sin(a)*rx*.74,h),(r,r*.92,r*.76),WOOL,12)
    hz = 0.34 if graze else 0.62
    hx = 0.62 if graze else 0.52
    sphere((hx, 0, hz), (0.17, 0.13, 0.14), DARK, 10)
    sphere((hx - 0.08, 0, hz + 0.13), (0.13, 0.13, 0.1), WOOL, 10)
    sphere((hx+.095,0,hz-.035),(.11,.085,.085),DARK,14)
    for side in (-1,1):
        sphere((hx+.035,side*.115,hz+.025),(.023,.014,.025),BRONZE,10)
    for sy in (-1, 1):
        box((hx - 0.1, sy * 0.16, hz + 0.05), (0.16, 0.05, 0.07), DARK,
            rot=(sy * 0.5, 0, 0))
    for i, (lx, ly) in enumerate(((0.3, 0.18), (0.3, -0.18), (-0.3, 0.18), (-0.3, -0.18))):
        ang = (18 if i % 2 else -18) if walk else 0
        limb((lx, ly, 0.36), 0.36, 0.07, DARK, ang)

def deer(graze=False):
    body=mat("deer",(0.33,.18,.085),.86)
    tan=mat("deer_tan",(.48,.29,.15),.88)
    muzzle=mat("deer_muzzle",(.12,.085,.065),.85)
    antler=mat("antler",(.52,.39,.24),.83)
    sphere((-.02,0,.83),(.60,.245,.285),body,28)
    sphere((-.38,0,.83),(.29,.238,.27),body,24)
    sphere((.39,0,.87),(.25,.234,.29),body,24)
    sphere((-.51,0,.87),(.14,.155,.16),CREAM,16)
    tapered((-.54,0,.97),(-.67,0,.83),.065,.025,body,10)
    if graze:
        neck=(.66,0,.82);head=(.94,0,.38)
    else:
        neck=(.59,0,1.17);head=(.78,0,1.42)
    tapered((.36,0,.84),neck,.215,.13,body,24)
    sphere(neck,(.14,.135,.17),body,20)
    tapered(neck,head,.125,.095,body,24)
    hx,hy,hz=head
    sphere(head,(.19,.105,.14),body,20)
    sphere((hx+.13,0,hz-.045),(.15,.077,.081),tan,16)
    sphere((hx+.24,0,hz-.065),(.045,.065,.044),muzzle,12)
    for side in (-1,1):
        sphere((hx+.025,side*.098,hz+.033),(.035,.015,.029),DARK,10)
        ear=sphere((hx-.105,side*.17,hz+.095),(.13,.046,.054),tan,14)
        ear.rotation_euler[2]=side*.52
        if not graze:
            base=(hx-.08,side*.065,hz+.10)
            joint=(hx-.10,side*.15,hz+.29)
            tip=(hx-.19,side*.23,hz+.49)
            tapered(base,joint,.032,.024,antler,10);tapered(joint,tip,.024,.008,antler,9)
            tapered(joint,(hx+.015,side*.19,hz+.41),.018,.006,antler,8)
            tapered((hx-.14,side*.19,hz+.39),(hx-.03,side*.23,hz+.54),.015,.004,antler,8)
    for lx,ly in ((.35,.15),(.35,-.15),(-.39,.15),(-.39,-.15)):
        knee=(lx+(.08 if lx<0 else -.035),ly,.36)
        ankle=(lx+(.015 if lx<0 else .03),ly,.065)
        tapered((lx,ly,.66),knee,.09,.045,body,12)
        sphere(knee,(.044,.045,.055),tan,12)
        tapered(knee,ankle,.043,.027,tan,10)
        box((ankle[0]+.025,ly,.047),(.09,.065,.085),muzzle)

def boar():
    body = mat("boar", (0.30, 0.23, 0.18), 1.0)
    sphere((0, 0, 0.46), (0.5, 0.32, 0.32), body, 14)
    sphere((0.52, 0, 0.42), (0.24, 0.20, 0.20), body, 12)
    cyl((0.74, 0, 0.38), 0.09, 0.14, mat("snout", (0.45, 0.33, 0.30), 0.9), 10,
        rot=(0, math.radians(90), 0))
    for sy in (-1, 1):
        cone((0.62, sy * 0.13, 0.30), 0.03, 0.0, 0.16, WHITE, 6,
             rot=(0, math.radians(-35), 0))
        cone((0.42, sy * 0.14, 0.66), 0.07, 0.0, 0.16, body, 6)
    for lx, ly in ((0.3, 0.18), (0.3, -0.18), (-0.3, 0.18), (-0.3, -0.18)):
        limb((lx, ly, 0.3), 0.3, 0.09, body, 0)

NATURE = {
    "tree_oak": (build_tree_oak, 3.1), "tree_autumn": (build_tree_autumn, 3.1),
    "tree_pine": (build_tree_pine, 3.1), "berries": (build_berries, 1.5),
    "stone": (build_stone, 1.5), "gold": (build_gold, 1.5),
    "sheep_idle": (lambda: sheep(), 1.5), "sheep_graze": (lambda: sheep(True), 1.5),
    "sheep_walk": (lambda: sheep(False, True), 1.5),
    "deer_idle": (lambda: deer(), 2.1), "deer_graze": (lambda: deer(True), 2.1),
    "boar": (boar, 1.6),
}

# ---------------- lidé ----------------
palette()
# konfigurace: tunika, kalhoty, zbroj, helma, štít, zbraň, plášť, vlasy
UNITS_CFG = {
    "villager":    dict(tunic="linen", legs="brown_c", hat="straw", weapon="axe_tool"),
    "legionary":   dict(tunic="red", legs="skin_d", armor="lorica", helmet="galea",
                        shield="scutum", weapon="gladius"),
    "spearman":    dict(tunic="green_c", legs="brown_c", armor="mail", helmet="galea",
                        shield="oval", weapon="spear"),
    "archer":      dict(tunic="green_c", legs="brown_c", helmet="cap", weapon="bow"),
    "slinger":     dict(tunic="cream", legs="brown_c", weapon="sling"),
    "centurion":   dict(tunic="red", legs="skin_d", armor="lorica", helmet="crest",
                        shield="scutum", weapon="gladius", cape="red_d"),
    "augur":       dict(tunic="white", legs="white", hood=True, weapon="staff", cape="cream"),
    "gaul":        dict(tunic="blue", legs="plaid",
                        shield="oval_blue", weapon="sword_long", hair="red", torc=True),
    "germanSpear": dict(tunic="brown_c", legs="brown_c", shield="round", weapon="spear",
                        hair="blond", beard=True),
    "axeman":      dict(tunic="green_c", legs="brown_c", shield="round", weapon="axe",
                        hair="blond", beard=True),
    "barbArcher":  dict(tunic="brown_c", legs="brown_c", weapon="bow", hair="brown"),
    "barbSlinger": dict(tunic="brown_c", legs="skin_d", weapon="sling", hair="brown"),
    "berserk":     dict(tunic="skin", legs="brown_c", weapon="axe_big", hair="red",
                        beard=True, pelt=True),
    "chief":       dict(tunic="blue", legs="brown_c", armor="mail", helmet="galea_bronze",
                        shield="oval_blue", weapon="sword_long", cape="blue", torc=True,
                        hair="red", beard=True, big=1.12),
}
CAVALRY_CFG = {
    "cavalry":     dict(tunic="red", armor="mail", helmet="galea", shield="oval",
                        weapon="spear", blanket="red"),
    "barbCavalry": dict(tunic="blue", shield="round", weapon="spear", blanket="blue",
                        hair="blond"),
}

def weapon(kind, hand, angle):
    """Zbraň v ruce; angle = úhel paže. Vrací nic, kreslí od ruky."""
    x, y, z = hand
    if kind in ("gladius", "sword_long"):
        L = 0.42 if kind == "gladius" else 0.62
        a = math.radians(angle - 90)
        box((x + math.sin(a) * L / 2, y, z - math.cos(a) * L / 2),
            (0.035, 0.07, L), IRON, rot=(0, a, 0))
        box((x, y, z), (0.05, 0.16, 0.05), WOOD)
    elif kind == "spear":
        a = math.radians(18)
        cyl((x + math.sin(a) * 0.55, y, z - math.cos(a) * 0.55 + 0.55), 0.025, 2.0,
            WOOD_L, 7, rot=(0, a, 0))
        cone((x + math.sin(a) * 1.55, y, z - math.cos(a) * 1.55 + 1.55 + 0.55),
             0.05, 0.0, 0.22, IRON, 7, rot=(0, a + math.pi, 0))
    elif kind in ("axe", "axe_big", "axe_tool"):
        L = 0.55 if kind == "axe_big" else 0.45
        a = math.radians(angle - 70)
        cyl((x + math.sin(a) * L / 2, y, z - math.cos(a) * L / 2), 0.03, L,
            WOOD, 7, rot=(0, a, 0))
        hx, hz = x + math.sin(a) * L, z - math.cos(a) * L
        box((hx + 0.07, y, hz), (0.20, 0.04, 0.24), IRON, rot=(0, a, 0))
    elif kind == "bow":
        for sgn in (-1, 1):
            cyl((x + 0.06, y, z + sgn * 0.30), 0.022, 0.62, WOOD, 6,
                rot=(0, math.radians(sgn * -16), 0))
        cyl((x - 0.035, y, z), 0.006, 1.16, DARK, 4)
    elif kind == "sling":
        cyl((x + 0.05, y, z - 0.16), 0.012, 0.34, DARK, 4, rot=(0, math.radians(20), 0))
        sphere((x + 0.12, y, z - 0.34), (0.05, 0.05, 0.05), STONE, 8)
    elif kind == "staff":
        cyl((x, y, z - 0.1), 0.028, 1.7, WOOD, 7)
        sphere((x, y, z + 0.78), (0.07, 0.07, 0.07), GOLD, 10)

def shield(kind, pos):
    x, y, z = pos
    if kind == "scutum":
        verts=[];faces=[]
        cols=14
        def front(yy):return x+.092-.09*(yy/.27)**2
        for layer in (0,-.045):
            for i in range(cols+1):
                yy=-.27+i*.54/cols
                trim=.045*(abs(yy)/.27)**6
                verts.extend([(front(yy)+layer,y+yy,z-.49+trim),(front(yy)+layer,y+yy,z+.49-trim)])
        offset=2*(cols+1)
        for i in range(cols):
            k=i*2
            faces += [(k,k+2,k+3,k+1),(offset+k+1,offset+k+3,offset+k+2,offset+k),
                      (k,offset+k,offset+k+2,k+2),(k+1,k+3,offset+k+3,offset+k+1)]
        faces += [(0,1,offset+1,offset),(offset-2,2*offset-2,2*offset-1,offset-1)]
        mesh_surface(verts,faces,RED_D)
        for sign in (-1,1):
            for i in range(cols):
                ya=-.27+i*.54/cols;yb=ya+.54/cols
                za=z+sign*(.49-.045*(abs(ya)/.27)**6)
                zb=z+sign*(.49-.045*(abs(yb)/.27)**6)
                tapered((front(ya)+.006,y+ya,za),(front(yb)+.006,y+yb,zb),.012,.012,BRONZE,8)
            tapered((front(sign*.27)+.006,y+sign*.27,z-.45),(front(sign*.27)+.006,y+sign*.27,z+.45),.012,.012,BRONZE,8)
        sphere((x+.10,y,z),(.075,.105,.105),BRONZE,20)
        sphere((x+.15,y,z),(.045,.062,.062),IRON,16)
        # Original decorative geometric motifs, visible at sprite scale.
        for sign in (-1,1):
            for i in range(3):
                y0=y+sign*(.08+i*.035);y1=y+sign*(.15+i*.028)
                for v in (-1,1):
                    tapered((front(y0-y)+.008,y0,z+v*.11),(front(y1-y)+.008,y1,z+v*(.18+i*.06)),.013,.009,GOLD,8)
    elif kind in ("oval", "oval_blue"):
        m = BLUE if kind == "oval_blue" else RED_D
        sphere((x, y, z), (0.09, 0.30, 0.48), m, 14)
        sphere((x + 0.06, y, z), (0.07, 0.11, 0.11), IRON, 10)
    elif kind == "round":
        cyl((x, y, z), 0.36, 0.06, WOOD_L, 18, rot=(0, math.radians(90), 0))
        sphere((x + 0.05, y, z), (0.07, 0.11, 0.11), IRON, 10)

def helmet(kind, hx, hz):
    if kind in ("galea", "galea_bronze", "crest"):
        m = BRONZE if kind == "galea_bronze" else IRON
        sphere((hx, 0, hz + 0.05), (0.20, 0.20, 0.17), m, 14)
        box((hx - 0.16, 0, hz - 0.10), (0.16, 0.34, 0.05), m, rot=(0, math.radians(28), 0))
        box((hx + 0.17, 0, hz + 0.02), (0.10, 0.30, 0.04), m)  # kšilt
        ellipse_band((hx,0,hz+.025),.20,.20,.025,BRONZE)
        for side in (-1,1):
            cheek=sphere((hx+.065,side*.16,hz-.082),(.105,.042,.14),m,16)
            cheek.rotation_euler[2]=side*.11
            sphere((hx+.07,side*.195,hz-.055),(.024,.012,.024),BRONZE,12)
        if kind == "crest":
            box((hx, 0, hz + 0.30), (0.10, 0.46, 0.22), RED)  # příčný hřeben centuriona
    elif kind == "cap":
        sphere((hx, 0, hz + 0.06), (0.19, 0.19, 0.14), BRONZE, 12)

def humanoid(cfg, pose):
    """Postava čelem +X. pose: idle/walk1/walk2/attack/gather."""
    big = cfg.get("big", 1.0)
    leg_a = {"idle": 6, "walk1": 30, "walk2": -30, "attack": 16, "gather": 10}[pose]
    arm_a = {"idle": 8, "walk1": -24, "walk2": 24, "attack": -135, "gather": 62}[pose]
    lean = {"idle": 0, "walk1": 6, "walk2": 6, "attack": 10, "gather": 26}[pose]
    hip_z, sho_z, head_z = 0.86 * big, 1.42 * big, 1.66 * big
    # Dvě spojité kónické končetiny, boty skutečně v místě kotníku.
    sandal=mat("leather_sandal",(.22,.115,.055),.9)
    for side,sgn in ((-.13,1),(.13,-1)):
        a=math.radians(leg_a*sgn)
        ay=side*big
        ankle=(math.sin(a)*.61*big,ay,.10+.08*(pose.startswith("walk") and sgn==1))
        knee=(ankle[0]*.49+.035,ay,hip_z*.50+.02)
        tapered((0,ay,hip_z),knee,.098*big,.063*big,cfg["legs"],16)
        sphere(knee,(.067*big,.068*big,.078*big),cfg["legs"],12)
        tapered(knee,ankle,.064*big,.044*big,cfg["legs"],14)
        boot=sphere((ankle[0]+.055,ay,ankle[2]-.047),(.137*big,.074*big,.058*big),sandal,16)
        for dz in (.035,.12):
            ellipse_band((ankle[0],ay,ankle[2]+dz),.053*big,.056*big,.026,sandal)
    # sukně tuniky
    cone((0, 0, hip_z + 0.02), 0.30 * big, 0.23 * big, 0.34 * big, cfg["tunic"], 12)
    # Trup a lorica segmentata: prostorová silueta místo pravoúhlého bloku.
    torso_m = IRON if cfg.get("armor") else cfg["tunic"]
    tx=math.sin(math.radians(lean))*.28
    chest=sphere((tx,0,(hip_z+sho_z)/2+.06),(.215*big,.262*big,.34*big),torso_m,24)
    chest.rotation_euler[1]=math.radians(lean)
    belt=mat("leather_belt",(.23,.105,.045),.86)
    ellipse_band((.02,0,hip_z+.075),.235*big,.282*big,.065*big,belt)
    box((.235*big,0,hip_z+.075),(.045,.11,.08),BRONZE)
    if cfg.get("armor") == "lorica":
        for i in range(5):
            zz=hip_z+.15+i*.105*big
            rx=(.205+min(i,3)*.008)*big
            ry=(.255+min(i,3)*.009)*big
            ellipse_band((math.sin(math.radians(lean))*(zz-hip_z)*.9,0,zz),
                         rx,ry,.09*big,IRON,lean)
        for side in (-1,1):
            shell=sphere((tx,side*.236*big,sho_z-.055),(.21*big,.113*big,.12*big),IRON,18)
            for z0 in (sho_z-.09,sho_z-.145):
                ellipse_band((tx,side*.247*big,z0),.19*big,.10*big,.035*big,BRONZE,lean)
        for side in (-1,1):
            box((.222*big,side*.11*big,hip_z+.37),(.045,.035,.25*big),belt,rot=(0,math.radians(lean),0))
            sphere((.25*big,side*.11*big,hip_z+.30),(.026,.028,.028),BRONZE,10)
    if cfg.get("armor") == "mail":
        box((0.02, 0, hip_z + 0.1), (0.38 * big, 0.50 * big, 0.30), mat("mail", (0.42, 0.44, 0.47), 0.5, 0.6))
    if cfg.get("pelt"):
        sphere((-0.10, 0, sho_z - 0.05), (0.26, 0.34, 0.30), mat("pelt", (0.38, 0.30, 0.22), 1.0), 12)
    if cfg.get("cape"):
        box((-0.26 * big, 0, 1.05 * big), (0.07, 0.48 * big, 0.95 * big), cfg["cape"],
            rot=(0, math.radians(-8), 0))
    # hlava
    hx = math.sin(math.radians(lean)) * 0.55
    sphere((hx, 0, head_z), (0.185 * big, 0.175 * big, 0.20 * big), SKIN, 14)
    hair_m = {"red": HAIR_R, "blond": HAIR_B, "brown": HAIR}.get(cfg.get("hair"), HAIR)
    if cfg.get("hat") == "straw":
        cyl((hx, 0, head_z + 0.13), 0.34, 0.035, mat("straw", (0.78, 0.64, 0.34), 0.95), 16)
        cone((hx, 0, head_z + 0.22), 0.19, 0.10, 0.18, mat("straw", (0.78, 0.64, 0.34), 0.95), 14)
    elif cfg.get("hood"):
        sphere((hx - 0.05, 0, head_z + 0.05), (0.23, 0.22, 0.24), CREAM, 12)
        sphere((hx + 0.05, 0, head_z), (0.17, 0.16, 0.185), SKIN, 12)
    elif cfg.get("helmet"):
        helmet(cfg["helmet"], hx, head_z)
    else:
        sphere((hx - 0.03, 0, head_z + 0.07), (0.19, 0.185, 0.17), hair_m, 12)
        sphere((hx + 0.06, 0, head_z - 0.02), (0.16, 0.16, 0.17), SKIN, 12)
    # Tvár, krk, ruce: drobné čitelné objemy místo anonymní koule.
    sphere((hx+.035,0,head_z-.18*big),(.10*big,.10*big,.10*big),SKIN_D,14)
    sphere((hx+.171*big,0,head_z-.012*big),(.048*big,.041*big,.044*big),SKIN,14)
    for side in (-1,1):
        sphere((hx+.133*big,side*.078*big,head_z+.045*big),(.025,.013,.018),DARK,10)
        if not cfg.get("helmet") and not cfg.get("hood"):
            sphere((hx,side*.163*big,head_z-.035),(.047,.025,.060),SKIN,12)
    sphere((hx+.145*big,0,head_z-.083*big),(.019,.043,.011),SKIN_D,12)
    if cfg.get("beard"):
        sphere((hx + 0.10, 0, head_z - 0.17), (0.13, 0.14, 0.16), hair_m, 10)
    if cfg.get("torc"):
        cyl((hx, 0, head_z - 0.24), 0.16, 0.055, GOLD, 14)
    # paže: pravá (zbraň) na straně -Y, levá (štít) +Y
    sho_x = math.sin(math.radians(lean)) * 0.5
    arm_len = 0.58 * big
    hand_r = (sho_x + math.sin(math.radians(arm_a)) * arm_len, -0.30 * big,
              sho_z - math.cos(math.radians(arm_a)) * arm_len)
    limb((sho_x, -0.28 * big, sho_z), arm_len, 0.12 * big,
         SKIN if cfg.get("armor") or cfg["tunic"] is SKIN else cfg["tunic"], arm_a)
    sphere(hand_r, (0.075, 0.075, 0.075), SKIN, 8)
    if cfg.get("weapon"):
        weapon(cfg["weapon"], hand_r, arm_a)
    arm_l_a = 34 if cfg.get("shield") else -arm_a * 0.8
    hand_l = (sho_x + math.sin(math.radians(arm_l_a)) * arm_len, 0.30 * big,
              sho_z - math.cos(math.radians(arm_l_a)) * arm_len)
    limb((sho_x, 0.28 * big, sho_z), arm_len, 0.12 * big,
         SKIN if cfg.get("armor") or cfg["tunic"] is SKIN else cfg["tunic"], arm_l_a)
    sphere(hand_l, (0.075, 0.075, 0.075), SKIN, 8)
    if cfg.get("shield"):
        shield(cfg["shield"], (hand_l[0] + 0.10, hand_l[1] - 0.05, 0.92 * big))

def horse_rider(cfg, pose):
    trot = pose in ("walk1", "walk2")
    bob = 0.05 if pose == "walk1" else 0.0
    bz = 1.02 + bob
    sphere((0, 0, bz), (0.72, 0.34, 0.36), HORSE, 16)
    sphere((0.55, 0, bz + 0.18), (0.34, 0.26, 0.30), HORSE, 12)   # plece
    cyl((0.82, 0, bz + 0.42), 0.17, 0.72, HORSE, 12, rot=(0, math.radians(-42), 0))
    box((1.14, 0, bz + 0.72), (0.50, 0.23, 0.26), HORSE, rot=(0, math.radians(30), 0))
    for sy in (-1, 1):
        cone((0.98, sy * 0.10, bz + 0.88), 0.06, 0.0, 0.20, HORSE_D, 7)
    box((0.72, 0, bz + 0.62), (0.55, 0.09, 0.30), HORSE_D, rot=(0, math.radians(-42), 0))  # hříva
    cyl((-0.78, 0, bz + 0.05), 0.07, 0.72, HORSE_D, 8, rot=(0, math.radians(24), 0))       # ocas
    for i, (lx, ly) in enumerate(((0.52, 0.20), (0.52, -0.20), (-0.52, 0.20), (-0.52, -0.20))):
        ang = (26 if (i % 2 == 0) == (pose == "walk1") else -26) if trot else (6 if i % 2 else -6)
        limb((lx, ly, bz - 0.22), bz - 0.22, 0.13, HORSE, ang)
    box((-0.02, 0, bz + 0.34), (0.62, 0.62, 0.10), cfg["blanket"])  # deka
    box((-0.02, 0, bz + 0.42), (0.5, 0.44, 0.10), WOOD)             # sedlo
    # jezdec
    hip_z = bz + 0.52
    for side in (-0.30, 0.30):
        limb((0, side * 0.8, hip_z), 0.62, 0.14, BROWN_C, 12, side=side * 0.35)
    box((0.02, 0, hip_z + 0.34), (0.34, 0.46, 0.62),
        IRON if cfg.get("armor") else cfg["tunic"])
    if cfg.get("armor") == "mail":
        box((0.02, 0, hip_z + 0.16), (0.38, 0.50, 0.3), mat("mail", (0.42, 0.44, 0.47), 0.5, 0.6))
    head_z = hip_z + 0.88
    sphere((0.04, 0, head_z), (0.185, 0.175, 0.20), SKIN, 14)
    if cfg.get("helmet"):
        # helma posunutá na hlavu jezdce
        sphere((0.04, 0, head_z + 0.05), (0.20, 0.20, 0.17), IRON, 14)
        box((-0.12, 0, head_z - 0.10), (0.16, 0.34, 0.05), IRON, rot=(0, math.radians(28), 0))
    else:
        sphere((0.01, 0, head_z + 0.07), (0.19, 0.185, 0.17), HAIR_B, 12)
        sphere((0.10, 0, head_z - 0.02), (0.16, 0.16, 0.17), SKIN, 12)
    arm_a = -120 if pose == "attack" else 26
    sho_z = hip_z + 0.60
    hand_r = (0.04 + math.sin(math.radians(arm_a)) * 0.58, -0.30,
              sho_z - math.cos(math.radians(arm_a)) * 0.58)
    limb((0.04, -0.28, sho_z), 0.58, 0.12, SKIN, arm_a)
    sphere(hand_r, (0.075, 0.075, 0.075), SKIN, 8)
    weapon(cfg["weapon"], hand_r, arm_a)
    limb((0.04, 0.28, sho_z), 0.58, 0.12, SKIN, 34)
    if cfg.get("shield"):
        shield(cfg["shield"], (0.42, 0.34, hip_z + 0.28))

def siege(kind, pose):
    if kind == "ram":
        for sx in (-0.75, 0.75):
            for sy in (-0.42, 0.42):
                cyl((sx, sy, 0.34), 0.34, 0.10, WOOD, 14, rot=(math.radians(90), 0, 0))
        box((0, 0, 0.52), (1.9, 0.95, 0.12), WOOD)
        for sx in (-0.8, 0.8):
            for sy in (-0.42, 0.42):
                box((sx, sy, 0.95), (0.11, 0.11, 0.85), WOOD)
        # střecha z prken (áčko)
        for sgn in (-1, 1):
            box((0, sgn * 0.30, 1.52), (2.05, 0.72, 0.07), WOOD_L,
                rot=(-sgn * math.radians(38), 0, 0))
        swing = 0.22 if pose == "attack" else 0.0
        cyl((swing, 0, 0.92), 0.17, 1.9, WOOD_L, 12, rot=(0, math.radians(90), 0))
        box((0.98 + swing, 0, 0.92), (0.22, 0.40, 0.40), IRON)
        for sx in (-0.55, 0.55):
            cyl((sx, 0, 1.22), 0.025, 0.55, DARK, 6)
    else:  # ballista
        for sx in (-0.5, 0.5):
            for sy in (-0.4, 0.4):
                cyl((sx, sy, 0.30), 0.30, 0.09, WOOD, 14, rot=(math.radians(90), 0, 0))
        box((0, 0, 0.52), (1.35, 0.85, 0.12), WOOD)
        box((0, 0, 0.78), (1.15, 0.24, 0.16), WOOD_L, rot=(0, math.radians(-7), 0))
        for sy in (-0.42, 0.42):
            cyl((0.42, sy, 0.86), 0.13, 0.30, WOOD, 10)
            back = 0.35 if pose == "attack" else 0.0
            cyl((0.62, sy * 1.55, 0.88), 0.045, 0.78, WOOD_L, 7,
                rot=(math.radians(90 if sy > 0 else -90), 0, 0))
        cyl((0.1, 0, 0.92), 0.035, 1.25, WOOD_L, 7, rot=(0, math.radians(90 - 7), 0))
        cone((0.78, 0, 1.0), 0.07, 0.0, 0.24, IRON, 8, rot=(0, math.radians(-90), 0))

# ---------------- render ----------------
# 5 unikátních směrů pro 2:1 izo kameru na (+0.612, +0.612, +0.5): S, SE, E, NE, N
# (NW, W, SW se ve hře zrcadlí z NE, E, SE)
STRIP_ANGLES_DEG = [45, 90, 135, 180, 225]
DIR_NATURE = {
    "sheep_idle": (lambda: sheep(), 1.85, 0.52),
    "sheep_graze": (lambda: sheep(True), 1.85, 0.52),
    "sheep_walk": (lambda: sheep(False, True), 1.85, 0.52),
    "deer_idle": (lambda: deer(), 3.05, 0.933),
    "deer_graze": (lambda: deer(True), 3.05, 0.933),
    "boar": (boar, 1.95, 0.45),
}

def setup(res, samples=24, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.device = "CPU"
    if threads > 0:
        scene.render.threads_mode = "FIXED"
        scene.render.threads = threads
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.75, 0.82, 0.95, 1)
    bg.inputs[1].default_value = 0.55
    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(8)
    sun = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), math.radians(18), math.radians(135))
    lighting(scene, sun, bg)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam

def aim(cam, target, span):
    direction = Vector((0.612, 0.612, 0.5)).normalized()
    cam.location = Vector(target) + direction * 30
    look = (Vector(target) - cam.location).normalized()
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = span
    cam.data.clip_start = 0.1
    cam.data.clip_end = 100

def render_to(scene, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", os.path.basename(path))

def render_strip(scene, cam, res, out_path, colors=96):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.context.view_layer.update()
    origin = world_to_camera_view(scene, cam, Vector((0, 0, 0)))
    anchor_y = round(1.0 - origin.y, 4)
    root = bpy.data.objects.new("Root", None)
    scene.collection.objects.link(root)
    for o in list(scene.objects):
        if o.type == "MESH" and o.parent is None:
            o.parent = root
    frames = []
    for i, deg in enumerate(STRIP_ANGLES_DEG):
        root.rotation_euler[2] = math.radians(deg)
        tmp = f"{out_path}.tmp{i}.png"
        scene.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = Image.open(tmp).convert("RGBA")
        frames.append(im.copy())
        im.close()
        os.remove(tmp)
    strip = Image.new("RGBA", (res * len(frames), res), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        strip.paste(im, (i * res, 0))
    if colors == 0:
        strip.save(out_path, optimize=True)
    else:
        q = strip.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q.save(out_path, optimize=True)
    print(f"RENDERED_STRIP {os.path.basename(out_path)} {strip.size[0]}x{strip.size[1]} anchorY={anchor_y}")

def parse_arg(prefix, default=None):
    for a in sys.argv:
        if a.startswith(prefix):
            return a.split("=", 1)[1]
    return default

def main():
    only_raw = parse_arg("--only=")
    only = [x.strip() for x in only_raw.split(",") if x.strip()] if only_raw else None
    samples = int(parse_arg("--samples=", "24"))
    threads = int(parse_arg("--threads=", "0"))
    colors = int(parse_arg("--colors=", "96"))
    def wanted(name, group):
        return only is None or group in only or name in only
    # statická příroda (jen na vyžádání --only=static_nature nebo konkrétní jméno)
    for name, (builder, span) in NATURE.items():
        if name in DIR_NATURE:
            continue
        if only is None or not ("static_nature" in only or name in only):
            continue
        scene, cam = setup(384, samples=max(samples, 32), threads=threads)
        MATS.clear(); palette()
        builder()
        aim(cam, (0, 0, span * 0.34), span)
        render_to(scene, os.path.join(ROOT, "assets", "nature", name + ".png"))
    # zvířata: 5směrný pruh, 192 px
    for name, (builder, span, tz) in DIR_NATURE.items():
        if not wanted(name, "animals") and not wanted(name, "nature"):
            continue
        scene, cam = setup(192, samples=samples, threads=threads)
        MATS.clear(); palette()
        builder()
        aim(cam, (0, 0, tz), span)
        render_strip(scene, cam, 192, os.path.join(ROOT, "assets", "nature", name + ".png"), colors=colors)
    # lidé: 5směrný pruh, 192 px, 4-5 framů
    for name, cfg in UNITS_CFG.items():
        if not wanted(name, "units"):
            continue
        poses = ["idle", "walk1", "walk2", "attack"] + (["gather"] if name == "villager" else [])
        for pose in poses:
            scene, cam = setup(192, samples=samples, threads=threads)
            MATS.clear(); palette()
            cfg2 = {k: (MATS[v] if isinstance(v, str) and v in MATS else v)
                    for k, v in cfg.items()}
            humanoid(cfg2, pose)
            aim(cam, (0, 0, 0.95), 2.80)
            render_strip(scene, cam, 192, os.path.join(ROOT, "assets", "units", f"{name}_{pose}.png"), colors=colors)
    # jízda: 5směrný pruh, 256 px
    for name, cfg in CAVALRY_CFG.items():
        if not wanted(name, "units"):
            continue
        for pose in ["idle", "walk1", "walk2", "attack"]:
            scene, cam = setup(256, samples=samples, threads=threads)
            MATS.clear(); palette()
            cfg2 = {k: (MATS[v] if isinstance(v, str) and v in MATS else v)
                    for k, v in cfg.items()}
            horse_rider(cfg2, pose)
            aim(cam, (0, 0, 1.05), 3.70)
            render_strip(scene, cam, 256, os.path.join(ROOT, "assets", "units", f"{name}_{pose}.png"), colors=colors)
    # obléhací stroje: 5směrný pruh, 256 px
    for name in ("ram", "ballista", "barbRam"):
        if not wanted(name, "units"):
            continue
        for pose in ["idle", "attack"]:
            scene, cam = setup(256, samples=samples, threads=threads)
            MATS.clear(); palette()
            siege("ram" if "am" in name else "ballista", pose)
            aim(cam, (0, 0, 0.80), 3.45)
            render_strip(scene, cam, 256, os.path.join(ROOT, "assets", "units", f"{name}_{pose}.png"), colors=colors)
    print("DONE")

main()
