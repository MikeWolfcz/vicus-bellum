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
    rng = random.Random(58)
    tapered((0,0,0), (.02,0,2.49), .118, .017, BARK)
    shades = [mat("pine_shadow", (.018,.068,.035)), mat("pine_middle", (.044,.145,.074)),
              mat("pine_tip", (.105,.235,.100)), mat("pine_sun", (.17,.30,.125))]
    verts, faces, indices = [], [], []
    up = Vector((0,0,1))
    # Curved boughs, lateral shoots and folded, overlapping sprays of needles.
    for tier in range(12):
        height = .80 + tier*.15
        count = 10 - tier//2
        for arm in range(count):
            angle = tier*2.4 + (arm+rng.uniform(-.24,.24))*math.tau/count
            f = Vector((math.cos(angle), math.sin(angle), 0))
            side = up.cross(f)
            length = (.80-.057*tier)*rng.uniform(.77,1.08)
            base = Vector((0,0,height+rng.uniform(-.07,.07)))
            for j in range(9):
                t = (j+1)/10
                mid = base + length*(f*t + up*(.46*t*t-.69*t+.038*tier*t))
                for sign in (-1,1):
                    shoot = length*(f*.20 + sign*side*(.35-.31*t)) + up*rng.uniform(.015,.105)
                    for k in range(5):
                        c = mid + shoot*(k/5)
                        v = shoot*.58 + side*rng.uniform(-.07,.07) + up*rng.uniform(-.055,.052)
                        width = up.cross(v).normalized() * rng.uniform(.026,.054)
                        idx = len(verts)
                        verts.extend([c-up*.05, c+width, c+v, c-width, c+up*.028])
                        faces.extend([(idx+i,idx+(i+1)%4,idx+4) for i in range(4)])
                        indices.extend([min(3, int(.07*tier + .55*t + rng.random()*1.75))]*4)
    ob = mesh_surface(verts, faces, shades[0])
    for m in shades[1:]:
        ob.data.materials.append(m)
    for poly, idx in zip(ob.data.polygons, indices):
        poly.material_index = idx

def build_berries():
    rng = random.Random(72)
    for i in range(9):
        a = i*2.4
        x,y = .36*math.cos(a), .36*math.sin(a)
        z = rng.uniform(.28,.50)
        if i == 8:
            x,y,z = 0,0,.587
        tapered((0,0,.03), (x,y,z), .038,.013,BARK)
        sphere((x,y,z), (.22,.22,.21), LEAF_D)
        verts, faces = [], []
        for j in range(125):
            axis = Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.7,1))).normalized()
            c = Vector((x,y,z)) + axis*rng.uniform(.17,.25)
            w = axis.cross(Vector((0,0,1))).normalized()*.045
            k = len(verts)
            verts.extend([c-axis*.055,c+w,c+axis*.096,c-w,c+Vector((0,0,.023))])
            faces.extend([(k+l,k+(l+1)%4,k+4) for l in range(4)])
        mesh_surface(verts, faces, LEAF_L if i%3==0 else LEAF)
        for j in range(3):
            b = a + rng.uniform(-1.3,1.3)
            for dx,dy,dz in ((0,0,.02),(.06,0,-.02),(.025,.055,-.05)):
                sphere((x+.235*math.cos(b)+dx, y+.235*math.sin(b)+dy,z+.145+dz),
                       (.044,.044,.048), BERRY, 10)

def outcrop(ore):
    rng = random.Random(127 if ore else 5)
    rock = mat("stone_schist", (.24,.182,.123) if ore else (.265,.285,.28))
    face = mat("stone_face", (.405,.325,.215) if ore else (.47,.49,.46))
    seam = mat("gold_seam", (.97,.54,.037), .39,.38) if ore else STONE_L
    # Uneven planes around a common fault line. Veins follow the rock surface.
    def block(x,y,rx,ry,h):
        n = 9
        angles = [(j+rng.uniform(-.23,.23))*math.tau/n for j in range(n)]
        verts, faces, ids = [], [], []
        fault = [rng.uniform(.29,.64) for j in angles]
        for layer, r in enumerate((.95,1,.97,.85,.66)):
            for j,a in enumerate(angles):
                size = r*rng.uniform(.90,1.085)
                level = (.01, fault[j], fault[j]+rng.uniform(.04,.18 if ore else .065),
                         .826+.125*math.sin(a+x*8), .94+.119*math.sin(a+x*8))[layer]
                verts.append((x+rx*(size*math.cos(a)+level*.23), y+ry*size*math.sin(a), h*level))
                if layer:
                    k = (j+1)%n + layer*n
                    i = j + layer*n
                    faces.append((i-n,k-n,k,i))
                    ids.append(2 if layer==2 and h>.23 and (j+round(x*10))%4!=3 else rng.choice([0,0,1]))
        faces.append(tuple(range(4*n,5*n)))
        ids.append(1)
        obj = mesh_surface(verts,faces,rock)
        obj.data.materials.append(face)
        obj.data.materials.append(seam)
        for p,index in zip(obj.data.polygons,ids):
            p.use_smooth = False
            p.material_index = index
        bevel = obj.modifiers.new("Chipped edges","BEVEL")
        bevel.width = min(.016,h*.07)
        bevel.segments = 2
        if ore and h>.3:
            for i in range(5):
                ico((x+rx*(i*.23-.33),y+ry*rng.uniform(-.28,.27),h*.965),
                    (.074,.063,.050),seam)
    block(-.19,-.12,.34,.31,.64)
    block(.23,-.145,.28,.28,.45)
    block(-.22,.28,.25,.20,.27)
    block(.165,.23,.25,.21,.33)
    for j in range(16):
        a = j*2.4
        block(rng.uniform(.46,.57)*math.cos(a),rng.uniform(.405,.50)*math.sin(a),
              rng.uniform(.048,.107),rng.uniform(.047,.088),rng.uniform(.045,.137))

def build_stone():
    outcrop(False)

def build_gold():
    outcrop(True)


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
    hide = mat("boar_hide", (.215,.136,.083))
    mane = mat("boar_mane", (.093,.052,.026))
    sphere((-.09,0,.49),(.51,.28,.30),hide,24)
    sphere((.20,0,.55),(.32,.294,.345),hide,20)
    tapered((.27,0,.60),(.75,0,.32),.253,.087,hide,18)
    sphere((.754,0,.33),(.057,.104,.083),DARK)
    tapered((-.52,0,.57),(-.661,.04,.32),.032,.012,mane)
    for j in range(14):
        x = -.31+.054*j
        z = .77+.12*math.sin(j*.21)+.026*math.sin(j*17)
        tapered((x,0,z-.12),(x-.115,0,z+.049),.105,.006,mane,9)
    for side in (-1,1):
        sphere((.525,.148*side,.528),(.032,.024,.030),DARK)
        tapered((.39,.14*side,.67),(.31,.22*side,.86),.085,.004,hide,10)
        tapered((.62,.105*side,.304),(.70,.151*side,.426),.036,.005,CREAM)
        for x in (-.35,.265):
            ankle = (x+.046*side,.163*side,.085)
            tapered((x,.16*side,.445),ankle,.115,.049,hide)
            sphere(ankle,(.072,.053,.062),mane)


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
    "archer":      dict(tunic="red_d", legs="brown_c", helmet="cap", weapon="bow"),
    "slinger":     dict(tunic="cream", legs="brown_c", weapon="sling"),
    "centurion":   dict(tunic="red", legs="skin_d", armor="lorica", helmet="crest",
                        shield="scutum", weapon="gladius", cape="red_d"),
    "augur":       dict(tunic="white", legs="white", hood=True, weapon="staff", cape="cream"),
    "gaul":        dict(tunic="blue", legs="plaid",
                        shield="oval_blue", weapon="sword_long", hair="red", torc=True),
    "germanSpear": dict(tunic="brown_c", legs="brown_c", shield="round", weapon="spear",
                        hair="blond", beard=True),
    "axeman":      dict(tunic="blue", legs="brown_c", shield="round", weapon="axe",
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

def tool_axe(hand, angle):
    x,y,z = hand
    a = math.radians(angle-70)
    head = (x+math.sin(a)*.45,y,z-math.cos(a)*.45)
    tapered(hand,head,.028,.032,WOOD)
    box((head[0]+.07,y,head[2]),(.20,.04,.24),IRON,rot=(0,a,0))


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
    elif kind in ("oval", "oval_blue", "round"):
        ry,rz = (.36,.36) if kind=="round" else (.30,.475)
        paint = RED_D if kind=="oval" else BLUE
        sphere(pos,(.079,ry,rz),paint,24)
        sphere((x+.08,y,z),(.066,.099,.099),IRON,16)
        # Bound edge and tapered rays radiating from the boss.
        verts, faces = [], []
        for i in range(32):
            a = math.tau*i/32
            for scale,depth in ((1.01,-.02),(1.01,.023),(.91,.042)):
                verts.append((x+depth,y+ry*scale*math.cos(a),z+rz*scale*math.sin(a)))
            j,k = i*3, ((i+1)%32)*3
            faces.extend([(j,k,k+1,j+1),(j+1,k+1,k+2,j+2)])
        mesh_surface(verts,faces,BRONZE if kind=="oval" else WOOD_L)
        for i in range(6):
            a = math.tau*i/6+math.pi/6
            tapered((x+.079,y+.085*math.cos(a),z+.085*math.sin(a)),
                    (x+.051,y+.78*ry*math.cos(a),z+.78*rz*math.sin(a)),
                    .027,.006,GOLD if kind=="oval" else CREAM,8)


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
            for j in range(-7,8):
                t = j/7
                tapered((hx,.165*t,hz+.21-.059*t*t),(hx,.33*t,hz+.43-.132*t*t),
                        .035,.045,RED if j%3 else RED_D,8)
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
        ankle=(math.sin(a)*.61*big,ay,.10+.08*(pose.startswith("walk") and sgn*leg_a>0))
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
        ellipse_band((tx,0,hip_z+.17),.224*big,.274*big,.14,IRON,lean)
        for side in (-1,1):
            sphere((tx,side*.238*big,sho_z-.078),(.165,.109,.147),IRON,18)
    if cfg.get("pelt"):
        pelt = mat("pelt", (.225,.147,.088),1)
        sphere((-.09,0,sho_z-.068),(.257,.37,.22),pelt,18)
        for i in range(20):
            a = math.tau*i/20
            tapered((-.09+.194*math.cos(a),.31*math.sin(a),sho_z),
                    (-.11+.30*math.cos(a),.40*math.sin(a),sho_z-.25-.046*math.sin(a*7)),
                    .078,.009,pelt,9)
    if cfg.get("cape"):
        verts,faces = [],[]
        for j in range(6):
            t = j/5
            for i in range(17):
                v = i/8-1
                verts.append(((-.148-.29*t+.088*v*v+.036*math.cos(15*v))*big,
                              v*(.24+.104*t)*big,(1.483-t*(.871+.045*math.cos(4*v)))*big))
                k = len(verts)-1
                if i and j:
                    faces.append((k-18,k-17,k,k-1))
        mesh_surface(verts,faces,cfg["cape"])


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
    # Specific grips prevent an overhead generic attack from clipping polearms.
    kind = cfg["weapon"]
    hit = pose=="attack"
    roman = kind=="staff" or cfg.get("helmet") in ("cap","crest","galea") or cfg["tunic"]==CREAM
    trim = RED_D if roman else BLUE
    if kind!="axe_tool":
        ellipse_band((tx,0,sho_z-.021),.193*big,.255*big,.087,trim)
    sx = math.sin(math.radians(lean))*.50
    def arm(side, hand, elbow=None):
        shoulder = Vector((sx,side*.244*big,sho_z-.036))
        if elbow is None:
            elbow = shoulder.lerp(Vector(hand),.51) + Vector((-.059,.055*side,-.068))
        tapered(shoulder,elbow,.092*big,.072,trim if cfg.get("pelt") else cfg["tunic"])
        tapered(elbow,hand,.072,.054,SKIN)
        sphere(hand,(.074,.070,.075),SKIN)
    # A shield leaves the weapon hand clear on the other side.
    swing = math.sin(math.radians(arm_a))*.51
    right = (sx+swing,-.31,sho_z-.502)
    left = (sx-swing,.31,sho_z-.502)
    if cfg.get("shield"):
        left = (sx+.305,.30*big,sho_z-.431)
        shield(cfg["shield"], (left[0]+.10,left[1]-.041,.92*big))
    if kind=="bow":
        left = (.678,.12,1.396) if hit else (.248,.363,1.05)
        right = (.116,-.168,1.561) if hit else right
        x,y,z = left
        pull = right if hit else (x-.126,y,z)
        for sign in (-1,1):
            knuckle = (x+.037,y,z+sign*.243)
            tip = (x-.126,y,z+sign*.53)
            tapered(left,knuckle,.031,.023,WOOD)
            tapered(knuckle,tip,.023,.014,WOOD_L)
            tapered(tip,pull,.007,.007,CREAM,6)
        if hit:
            shaft(right,Vector(left)-Vector(right),.858,0)
        tapered((-.22,-.13,.91),(-.327,.17,1.522),.079,.106,DARK)
        for j in range(4):
            tapered((-.33,.116+j*.03,1.47),(-.411,.16+j*.033,1.75+.042*(j%2)),.012,.02,WOOD_L)
    elif kind=="spear":
        right = (.482,-.338,1.329) if hit else (.121+swing*.32,-.334,1.063)
        shaft(right,(1,0,.133) if hit else (.39,0,1),.638 if hit else .91,.815)
    elif kind=="staff":
        right = (.492 if hit else .218,-.324,1.26 if hit else 1.029)
        tip = (.622 if hit else .293,-.325,1.818)
        tapered((.103,-.325,.091),tip,.029,.035,WOOD)
        sphere(tip,(.092,.092,.092),GOLD)
        cone((tip[0],tip[1],1.928),.116,.016,.136,BRONZE)
    elif kind=="sling":
        right = (.31,-.339,1.825) if hit else right
        end = (-.24,-.58,1.942) if hit else (right[0]+.081,-.344,.577)
        for d in (-.035,.035):
            tapered((right[0]+d,right[1],right[2]),end,.012,.014,DARK)
        sphere(end,(.066,.054,.042),STONE)
    elif kind=="axe_tool":
        right = (sx+math.sin(math.radians(arm_a))*.58,-.30,
                 sho_z-math.cos(math.radians(arm_a))*.58)
        tool_axe(right,arm_a)
    else:
        right = (sx+.496,-.308,sho_z-.137) if hit else (.155+swing*.55,-.33,1.041)
        axis = Vector((1,0,-.116) if hit else (.545,0,.838)).normalized()
        grip = Vector(right)
        if kind.startswith("axe"):
            head = grip+axis*(.585 if kind=="axe_big" else .475)
            tapered(grip-axis*.156,head+axis*.075,.031,.036,WOOD)
            blade = sphere(head,(.16 if kind=="axe_big" else .125,.044,.182),IRON)
            blade.rotation_euler[1] = math.atan2(axis.x,axis.z)
            sphere(head,(.059,.063,.071),BRONZE)
        else:
            cross = Vector((axis.z,0,-axis.x))
            tip = grip+axis*(.63 if kind=="sword_long" else .465)
            tapered(grip-axis*.102,grip+axis*.065,.028,.026,DARK)
            tapered(grip+axis*.061-cross*.105,grip+axis*.061+cross*.105,.026,.026,BRONZE)
            tapered(grip+axis*.067,tip,.052,.016,IRON,6)
    arm(-1,right)
    arm(1,left)


def horse_rider(cfg, pose):
    phase = {"walk1":1, "walk2":-1}.get(pose,0)
    attack = pose=="attack"
    roman = bool(cfg.get("armor"))
    coat = mat("horse_bay",(.29,.115,.049)) if roman else mat("horse_dun",(.47,.32,.184))
    mane = mat("horse_mane",(.064,.037,.023))
    leather = mat("leather_tack",(.126,.052,.022))
    cloth = cfg["blanket"]
    z = 1.015+.028*abs(phase)
    sphere((-.05,0,z),(.816,.34,.373),coat,26)
    for end in (-1,1):
        sphere((end*.505,0,z+.022),(.361,.32,.389),coat,20)
        for side in (-1,1):
            # Diagonal pairs alternate. The knees and hocks flex in opposite directions.
            y = side*.175
            step = phase*end*side
            hip = (end*.513,y,z)
            knee = (end*.49+.123*step+.094*end,y,.505+.083*(step>0))
            ankle = (end*.551+step*.255+.04*side,y,.126+.108*(step>0))
            sphere(hip,(.234,.163,.327),coat,18)
            tapered(hip,knee,.158,.068,coat,16)
            sphere(knee,(.083,.076,.101),coat)
            tapered(knee,ankle,.067,.042,mane)
            sphere(ankle,(.06,.061,.061),mane)
            tapered(ankle,(ankle[0]+.043,y,ankle[2]-.107),.05,.076,DARK)
    for j in range(5):
        tapered((-.78,.03*(j-2),z+.12),(-1.04+.04*math.sin(j),.042*(j-2)+phase*.059,.27+.04*j),
                .07,.018,mane)
    poll = (.902,0,z+.73-.075*attack)
    nose = (1.328,0,poll[2]-.344)
    tapered((.483,0,z+.054),poll,.308,.154,coat,20,.84)
    sphere(poll,(.201,.164,.203),coat,20)
    tapered(poll,nose,.174,.091,coat,18)
    sphere(nose,(.114,.117,.103),mane,16)
    for j in range(10):
        t = j/10
        x,h = .40+.441*t,z+.29+(.55-.075*attack)*t
        tapered((x+.06,0,h),(x-.075,-.104,h-.094),.088,.025,mane)
    for side in (-1,1):
        tapered((.896,.087*side,poll[2]+.073),(.94,.122*side,poll[2]+.302),.061,.005,coat)
        sphere((1.024,.134*side,poll[2]+.008),(.035,.021,.028),mane)
        bit = (1.248,.118*side,nose[2]+.041)
        tapered((.881,.151*side,poll[2]+.144),bit,.018,.016,leather)
        sphere(bit,(.034,.024,.034),BRONZE)
        tapered(bit,(.34,side*.19,z+.651),.012,.013,leather,8)
        tapered((.34,side*.19,z+.651),(.375,.235,z+.71),.013,.013,leather,8)
        # Saddle cloth drapes over the barrel, edged in wool.
        sphere((-.103,side*.299,z+.112),(.381,.073,.27),cloth,20)
        tapered((-.416,side*.34,z-.059),(.192,side*.34,z-.059),.019,.019,CREAM)
    sphere((-.073,0,z+.354),(.34,.32,.115),leather,18)
    hip = z+.464
    x = .124 if attack else .014
    sphere((x,0,hip+.275),(.203,.229,.318),IRON if roman else cloth,20)
    ellipse_band((.012,0,hip+.10),.215,.235,.082,leather)
    ellipse_band((x,0,hip+.507),.20,.26,.091,cloth)
    hz = hip+.737
    sphere((x,0,hz),(.165,.157,.194),SKIN,18)
    sphere((x+.159,0,hz),(.044,.045,.053),SKIN)
    if roman:
        helmet("galea",x,hz)
    else:
        sphere((x-.055,0,hz+.072),(.185,.182,.177),HAIR_B)
        sphere((x+.085,0,hz-.139),(.112,.148,.113),HAIR)
    hand = (.494 if attack else .21,-.37,hip+(.467 if attack else .285))
    for side in (-1,1):
        knee = (.211,.372*side,hip-.31)
        foot = (.057,.398*side,hip-.61)
        tapered((0,.158*side,hip),knee,.123,.082,BROWN_C)
        tapered(knee,foot,.079,.063,leather)
        sphere((.111,foot[1],foot[2]),(.143,.079,.071),leather)
        target = hand if side<0 else (.375,.235,z+.71)
        elbow = (.22 if attack else .055,side*.338,hip+.286)
        tapered((x,side*.175,hip+.485),elbow,.092,.073,cloth)
        tapered(elbow,target,.072,.054,SKIN)
        sphere(target,(.078,.069,.076),SKIN)
    shield(cfg["shield"],(.392,.394,hip+.171))
    shaft(hand, (1,0,.063) if attack else (.635,0,1), .91 if attack else .838, .81)

def shaft(hand, direction, length, butt):
    grip, axis = Vector(hand), Vector(direction).normalized()
    tip = grip+axis*length
    tapered(grip-axis*butt,tip,.024,.024,WOOD_L)
    tapered(tip-axis*.105,tip,.033,.036,BRONZE)
    tapered(tip,tip+axis*.19,.056,.002,IRON,8)


def siege(kind, pose):
    is_ram = kind!="ballista"
    paint = BLUE if kind=="barbRam" else RED_D
    timber = mat("wood_oiled",(.234,.119,.052))
    metal = mat("iron_rim",(.23,.222,.201),.44,.68)
    release = pose=="attack"
    for sx in (-1,1):
        x = sx*(.69 if is_ram else .51)
        tapered((x,-.626,.31),(x,.626,.31),.075,.075,timber)
        for side in (-1,1):
            y = side*.535
            # Open spokes, iron tyre and pinned hub.
            for j in range(16):
                a = math.tau*j/16
                b = a+math.tau/16
                def rim(t):
                    return (x+.278*math.cos(t),y,.31+.278*math.sin(t))
                tapered(rim(a),rim(b),.039,.039,metal,8)
                if j%2==0:
                    tapered((x,y,.31),rim(a),.031,.026,WOOD_L,8)
            cyl((x,y,.31),.10,.14,timber,14,(math.pi/2,0,0))
            sphere((x,y+side*.078,.31),(.051,.031,.051),BRONZE)
    for i in range(6):
        box((0,(i-2.5)*.148,.445),(1.92 if is_ram else 1.37,.142,.117),WOOD if i%2 else WOOD_L)
    if is_ram:
        for x in (-.741,.741):
            for side in (-1,1):
                y = .416*side
                tapered((x,y,.51),(x,y,1.311),.075,.067,timber)
                tapered((x,y,1.235),(.25*x,y,.509),.04,.04,WOOD_L)
                tapered((x,y,1.201),(x,0,1.682),.067,.056,timber)
                box((x,y,1.08),(.153,.152,.113),metal)
        for side in (-1,1):
            for j in range(12):
                box((-.96+j*.174,side*.305,1.473),(.168,.765,.068),
                    paint if j in (2,9) else WOOD_L if j%3 else WOOD,
                    (-side*.669,0,0))
            box((0,.574*side,1.211),(2.09,.093,.132),timber)
        box((0,0,1.72),(2.124,.106,.091),metal)
        swing = .309 if release else -.067
        for x in (-.56,.54):
            tapered((x,0,1.62),(x+swing,0,.91),.034,.034,DARK)
        tapered((swing-.923,0,.899),(swing+1.084,0,.899),.162,.166,WOOD_L,16)
        for x in (-.77,.75,1.013):
            tapered((x+swing,0,.899),(x+swing+.093,0,.899),.19,.19,metal)
        tapered((1.081+swing,0,.899),(1.192+swing,0,.899),.191,.12,IRON,10)
    else:
        box((0,0,.629),(1.346,.284,.274),timber)
        box((.372,0,.86),(.243,1.095,.148),WOOD_L)
        for side in (-1,1):
            y = .451*side
            cyl((.371,y,.937),.14,.522,CREAM)
            for z in (.699,1.149):
                cyl((.371,y,z),.165,.081,metal)
            box((.371,y,.883),(.302,.281,.111),paint)
            outer = (.48 if release else -.13,side*1.117,1.001)
            tapered((.371,y,.99),outer,.079,.045,WOOD_L)
            tapered(outer,(.40 if release else -.615,0,.964),.019,.019,DARK)
            tapered((-.769,.163*side,.944),(.884,.163*side,.944),.061,.061,WOOD)
        if not release:
            shaft((-.617,0,.99),(1,0,0),1.552,0)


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
            siege(name, pose)
            aim(cam, (0, 0, 0.80), 3.45)
            render_strip(scene, cam, 256, os.path.join(ROOT, "assets", "units", f"{name}_{pose}.png"), colors=colors)
    print("DONE")

main()
