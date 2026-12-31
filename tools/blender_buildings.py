# Vicus Bellum — Blender modely budov renderované jako izometrické sprity.
# Spuštění: blender -b --python tools/blender_buildings.py
# Výstup: assets/buildings/<typ>.png + assets/buildings/manifest.json
import bpy, math, os, json, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from realistic_art import surface, lighting
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "buildings")
os.makedirs(OUT, exist_ok=True)
RES = 512

MATS = {}
def mat(name, rgb, rough=0.85):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    surface(m, rgb, rough)
    MATS[name] = m
    return m

def make_materials():
    global PLASTER,PLASTER2,STONE,STONE_D,WOOD,WOOD_L,ROOF_RED,ROOF_BROWN,ROOF_THATCH,ROOF_SLATE,MARBLE,GOLD,DARK,RED,BLUE,GREEN,WHEAT,SOIL,CANVAS,IRON
    # paleta
    PLASTER = mat("plaster", (0.87, 0.78, 0.62))
    PLASTER2 = mat("plaster2", (0.80, 0.68, 0.50))
    STONE = mat("stone", (0.55, 0.54, 0.52))
    STONE_D = mat("stone_dark", (0.40, 0.40, 0.42))
    WOOD = mat("wood", (0.42, 0.27, 0.14))
    WOOD_L = mat("wood_light", (0.58, 0.40, 0.22))
    ROOF_RED = mat("roof_red", (0.58, 0.20, 0.13), 0.75)
    ROOF_BROWN = mat("roof_brown", (0.45, 0.28, 0.15), 0.9)
    ROOF_THATCH = mat("thatch", (0.62, 0.48, 0.24), 0.95)
    ROOF_SLATE = mat("slate", (0.25, 0.28, 0.34), 0.7)
    MARBLE = mat("marble", (0.92, 0.90, 0.84), 0.55)
    GOLD = mat("gold", (0.83, 0.62, 0.20), 0.35)
    DARK = mat("dark", (0.10, 0.07, 0.05))
    RED = mat("roman_red", (0.55, 0.14, 0.10), 0.8)
    BLUE = mat("barb_blue", (0.13, 0.25, 0.42), 0.8)
    GREEN = mat("green", (0.25, 0.42, 0.20))
    WHEAT = mat("wheat", (0.78, 0.62, 0.24), 0.95)
    SOIL = mat("soil", (0.36, 0.25, 0.15), 1.0)
    CANVAS = mat("canvas", (0.72, 0.60, 0.42), 0.95)
    IRON = mat("iron", (0.30, 0.31, 0.34), 0.45)


def box(loc, scale, material, rot_z=0.0, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.dimensions = scale
    o.rotation_euler[2] = rot_z
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new("bev", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    o.data.materials.append(material)
    return o

def cyl(loc, radius, depth, material, vertices=14):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.data.materials.append(material)
    return o

def cone(loc, r1, r2, depth, material, vertices=14):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.object
    o.data.materials.append(material)
    return o

def mesh_obj(verts, faces, material):
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new("m", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(material)
    return o

def terracotta_tiles(cx, cy, w, d, z, height, ridge_along_x, material):
    # Rows of imbrices: half-round ribs over the flat tegula roof. Combined mesh.
    ridge, run = (w, d/2) if ridge_along_x else (d, w/2)
    cols=max(5,round(ridge/.15)); rows=max(3,round(run/.23))
    verts=[]; faces=[]; mids=[]
    shades=[material,mat("tile_dark",(.34,.105,.052),.82),
            mat("tile_mid",(.44,.15,.07),.80),mat("tile_light",(.52,.20,.10),.80)]
    rng=random.Random(23)
    def world(u,v,h):
        return (cx+u,cy+v,h) if ridge_along_x else (cx+v,cy+u,h)
    for sign in (-1,1):
        for i in range(cols+1):
            u=-ridge/2+i*ridge/cols
            for j in range(rows):
                v0=sign*(j*run/rows);v1=sign*((j+1)*run/rows+.025)
                base=len(verts)
                for v in (v0,v1):
                    zz=z+height*(1-abs(v)/run)+.018
                    for k in range(5):
                        a=math.pi*k/4
                        verts.append(world(u+math.cos(a)*.045,v,zz+math.sin(a)*.052))
                for k in range(4):
                    faces.append((base+k,base+k+1,base+k+6,base+k+5))
                    mids.append(rng.choices(range(4),weights=(6,1,3,2))[0])
    # Ridge tiles shield the seam between both sloping rows.
    for i in range(cols):
        u0=-ridge/2+i*ridge/cols;u1=-ridge/2+(i+1)*ridge/cols+.02
        base=len(verts)
        for u in (u0,u1):
            for k in range(7):
                ang=math.pi*k/6
                verts.append(world(u,math.cos(ang)*.075,z+height+.05+math.sin(ang)*.06))
        for k in range(6):
            faces.append((base+k,base+k+1,base+k+8,base+k+7));mids.append(2)
    ob=mesh_obj(verts,faces,material)
    for m in shades[1:]:ob.data.materials.append(m)
    for poly,mi in zip(ob.data.polygons,mids):poly.material_index=mi;poly.use_smooth=True

def gable_roof(cx, cy, w, d, z, height, material, ridge_along_x=True, overhang=0.14):
    """Sedlová střecha; hřeben podél X (nebo Y)."""
    w2, d2 = w / 2 + overhang, d / 2 + overhang
    if ridge_along_x:
        v = [(cx-w2, cy-d2, z), (cx+w2, cy-d2, z), (cx+w2, cy+d2, z), (cx-w2, cy+d2, z),
             (cx-w2, cy, z+height), (cx+w2, cy, z+height)]
        f = [(0, 1, 5, 4), (3, 2, 5, 4), (0, 4, 3), (1, 2, 5)]
    else:
        v = [(cx-w2, cy-d2, z), (cx+w2, cy-d2, z), (cx+w2, cy+d2, z), (cx-w2, cy+d2, z),
             (cx, cy-d2, z+height), (cx, cy+d2, z+height)]
        f = [(0, 1, 4), (3, 2, 5), (1, 2, 5, 4), (0, 4, 5, 3)]
    roof=mesh_obj(v, f, material)
    if material is ROOF_RED:
        terracotta_tiles(cx,cy,w+2*overhang,d+2*overhang,z,height,ridge_along_x,material)
    elif material is ROOF_THATCH and ridge_along_x:
        thatch(cx,cy,w+2*overhang,d+2*overhang,z,height)
    return roof

def hip_roof(cx, cy, w, d, z, height, material, overhang=0.14):
    w2, d2 = w / 2 + overhang, d / 2 + overhang
    v = [(cx-w2, cy-d2, z), (cx+w2, cy-d2, z), (cx+w2, cy+d2, z), (cx-w2, cy+d2, z),
         (cx, cy, z + height)]
    f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    return mesh_obj(v, f, material)

def door_windows(w, d, wall_h, door=True):
    """Dveře na +Y stěně, okna na +Y a +X stěně (viditelné strany)."""
    if door:
        box((0, d/2 + 0.015, 0.42), (0.42, 0.05, 0.84), DARK)
        box((0, d/2 + 0.03, 0.88), (0.54, 0.06, 0.09), WOOD)
        for i in range(4):
            box((-.15+i*.10,d/2+.035,.41),(.088,.045,.78),WOOD_L if i%2 else WOOD,bevel=.008)
        for k in (.24,.62):
            box((0,d/2+.067,k),(.43,.025,.048),IRON)
        cyl((.13,d/2+.085,.43),.025,.035,IRON,10).rotation_euler[0]=math.pi/2
        box((0,d/2+.14,.045),(.66,.27,.09),STONE,bevel=.015)
    for x in (-w/4, w/4):
        if abs(x) > 0.35:
            box((x, d/2 + 0.015, wall_h * 0.62), (0.30, 0.05, 0.38), DARK)
            box((x,d/2+.045,wall_h*.62-.205),(.39,.12,.065),STONE,bevel=.008)
            for dx in (-.14,.14):
                box((x+dx,d/2+.045,wall_h*.62),(.055,.055,.42),WOOD)
    for y in (-d/4, d/4):
        if abs(y) > 0.35:
            box((w/2 + 0.015, y, wall_h * 0.62), (0.05, 0.30, 0.38), DARK)
            box((w/2+.045,y,wall_h*.62-.205),(.12,.39,.065),STONE,bevel=.008)
            for dy in (-.14,.14):
                box((w/2+.045,y+dy,wall_h*.62),(.055,.055,.42),WOOD)

def beam(a,b,r,material):
    delta = Vector(b)-Vector(a)
    obj = cyl((Vector(a)+Vector(b))*.5,r,delta.length,material,9)
    obj.rotation_euler = delta.to_track_quat("Z","Y").to_euler()
    return obj

def straw(starts):
    # Combine many tapered bundles in one mesh with a few shared straw tones.
    rng = random.Random(43)
    verts,faces,indices = [],[],[]
    for start,end,radius in starts:
        a,b = Vector(start),Vector(end)
        axis = (b-a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        j = len(verts)
        for t,r in ((0,.45),(.83,1),(1,.81)):
            for k in range(5):
                angle = math.tau*k/5
                verts.append(a.lerp(b,t)+(u*math.cos(angle)+v*math.sin(angle))*radius*r)
        for k in range(5):
            n = (k+1)%5
            for off in (j,j+5):
                faces.append((off+k,off+n,off+n+5,off+k+5))
        faces.append(tuple(range(j+10,j+15)))
        indices.extend([rng.choice([0,0,1,1,2])]*11)
    obj = mesh_obj(verts,faces,ROOF_THATCH)
    obj.data.materials.append(mat("straw_shade",(.43,.265,.098)))
    obj.data.materials.append(mat("straw_light",(.76,.576,.245)))
    for face,idx in zip(obj.data.polygons,indices):
        face.material_index = idx

def thatch(cx,cy,w,d,z,h):
    rng = random.Random(346)
    bundles = []
    for side in (-1,1):
        for i in range(round(w/.023)):
            x = cx-w/2+.023*i
            for row in range(3):
                t = row/3
                end = t+.34+rng.uniform(0,.044)
                bundles.append(((x,cy+side*d*t/2,z+h*(1-t)+.069),
                                (x+rng.uniform(-.016,.016),cy+side*d*end/2,z+h*(1-end)+.017),
                                rng.uniform(.020,.034)))
        beam((cx-w/2,cy+side*.063,z+h+.047),(cx+w/2,cy+side*.063,z+h+.047),.041,WOOD)
    straw(bundles)

def banner(x, y, z, material, h=0.85):
    cyl((x,y,z+h/2),.024,h,WOOD,10)
    cone((x,y,z+h+.042),.044,.004,.106,GOLD,10)
    verts,faces = [],[]
    for i in range(17):
        t = i/16
        for j in range(5):
            v = j/4
            verts.append((x+.53*t,y-.126*t+.077*math.sin(9*t+v*.54),
                          z+h-.041-.31*v-.057*math.sin(math.pi*t)+.024*math.sin(8*t)))
            k = len(verts)-1
            if i and j:
                faces.append((k-6,k-1,k,k-5))
    ob = mesh_obj(verts,faces,material)
    ob.data.materials.append(GOLD if material==RED else CANVAS)
    for k,f in enumerate(ob.data.polygons):
        f.material_index = int(k//4 in (3,4))
        f.use_smooth = True

def wheel(x,y,z,r):
    for i in range(14):
        def point(j):
            a = math.tau*j/14
            return (x+r*math.cos(a),y,z+r*math.sin(a))
        beam(point(i),point(i+1),.033,WOOD)
        if i%2==0:
            beam((x,y,z),point(i),.022,WOOD_L)
    beam((x,y-.068,z),(x,y+.068,z),.066,IRON)

def barrel(x,y):
    for sign in (-1,1):
        z = .241+.117*sign
        cone((x,y,z),.182+.024*sign,.182-.024*sign,.234,WOOD,18)
        cyl((x,y,z),.196,.036,IRON,18)
    cyl((x,y,.481),.152,.018,WOOD_L)
    for i in range(4):
        box((x,y+(i-1.5)*.064,.492),(.209,.008,.003),WOOD)



def chimney(x, y, z):
    box((x, y, z), (0.22, 0.22, 0.55), STONE_D)
    box((x, y, z + 0.30), (0.30, 0.30, 0.09), STONE)

def house(w, d, wall_h, wall, roof, roof_h=0.75, ridge_x=True, hip=False, door=True):
    box((0, 0, 0.09), (w + 0.12, d + 0.12, 0.18), STONE)          # sokl
    box((0, 0, wall_h/2 + 0.12), (w, d, wall_h), wall, bevel=0.02)
    # Sokl z nepravidelně členěných kvádrů, viditelné fasády.
    for j in range(max(3,round(w/.28))):
        x=-w/2+(j+.5)*w/max(3,round(w/.28))
        box((x,d/2+.065,.10),(w/max(3,round(w/.28))-.018,.07,.155),STONE if j%3 else STONE_D,bevel=.012)
    for j in range(max(3,round(d/.28))):
        y=-d/2+(j+.5)*d/max(3,round(d/.28))
        box((w/2+.065,y,.10),(.07,d/max(3,round(d/.28))-.018,.155),STONE if j%3 else STONE_D,bevel=.012)
    # rohové trámy
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((sx*(w/2-0.05), sy*(d/2-0.05), wall_h/2 + 0.12), (0.13, 0.13, wall_h), WOOD)
    box((0, d/2 - 0.02, wall_h + 0.10), (w + 0.06, 0.12, 0.12), WOOD)  # římsa
    box((w/2 - 0.02, 0, wall_h + 0.10), (0.12, d + 0.06, 0.12), WOOD)
    if hip:
        hip_roof(0, 0, w, d, wall_h + 0.14, roof_h, roof)
    else:
        gable_roof(0, 0, w, d, wall_h + 0.14, roof_h, roof, ridge_x)
    door_windows(w, d, wall_h + 0.12, door)

def columns_row(y, xs, z0, h, r=0.09, material=None):
    material = material or MARBLE
    for x in xs:
        cone((x,y,z0+h/2),r*1.04,r*.88,h,material,24)
        for dz,rr in ((.035,r*1.24),(.09,r*1.15),(h-.07,r*1.14),(h-.025,r*1.28)):
            cyl((x,y,z0+dz),rr,.045,material,20)
        box((x, y, z0 + h + 0.04), (r*2.6, r*2.6, 0.09), material)
        box((x, y, z0 + 0.04), (r*2.6, r*2.6, 0.09), material)

# ---------- jednotlivé budovy (rozměry v dlaždicích, 1 dlaždice = 1 jednotka) ----------
def build_tc():
    house(2.7, 2.4, 1.25, PLASTER, ROOF_RED, roof_h=0.95, ridge_x=True, door=False)
    # portikus na +Y
    box((0, 1.42, 0.10), (2.5, 0.62, 0.20), STONE)
    for i in range(3):
        box((0,1.58+i*.10,.075-i*.018),(1.15+i*.11,.28,.10-i*.025),STONE,bevel=.01)
    columns_row(1.62, [-1.05, -0.53, 0, 0.53, 1.05], 0.20, 1.15)
    box((0, 1.42, 1.44), (2.6, 0.72, 0.14), MARBLE)
    box((0,1.78,1.45),(2.62,.055,.12),RED)
    for x in (-1.10,-.73,-.36,0,.36,.73,1.10):
        box((x,1.815,1.45),(.16,.035,.075),GOLD,bevel=.004)
    gable_roof(0, 1.42, 2.6, 0.72, 1.51, 0.42, ROOF_RED, ridge_along_x=True, overhang=0.06)
    box((0, 1.21, 0.55), (0.55, 0.06, 1.1), DARK)
    banner(0, 0, 2.45, RED, 0.9)
    chimney(0.95, -0.55, 2.05)

def build_house():
    house(1.7, 1.7, 0.95, PLASTER, ROOF_RED, roof_h=0.8, ridge_x=False)
    chimney(0.45, -0.4, 1.85)

def build_storehouse():
    house(1.8, 1.8, 1.0, WOOD_L, ROOF_THATCH, roof_h=0.85)
    barrel(-.84,.986)
    barrel(-1.014,.609)
    for i in range(2):
        x,y,z = .748,.99,.204+.377*i
        box((x,y,z),(.39,.362,.366),WOOD_L,bevel=.014)
        for side in (-1,1):
            box((x,y+.18,z+side*.149),(.39,.051,.041),WOOD)
            beam((x-.14,y+.185,z+side*.143),(x+.14,y+.185,z-side*.143),.021,WOOD)
    for side in (-1,1):
        for j in range(4):
            box((side*.526,.919,.24+j*.162),(.45,.034,.029),WOOD)
    banner(.725,.938,.878,RED,.811)

def build_farm():
    box((0,0,.052),(1.95,1.95,.104),SOIL,bevel=.045)
    rng = random.Random(799)
    corn = []
    for i in range(6):
        x = -.765+i*.298
        box((x,0,.098),(.227,1.767,.065),mat("soil_furrow",(.27,.151,.056)),bevel=.03)
        for j in range(186):
            y = rng.uniform(-.863,.863)
            px = x+rng.uniform(-.092,.092)
            h = rng.uniform(.26,.425)
            corn.append(((px,y,.132),(px+.031,y+.022,h),.011))
            corn.append(((px+.023,y+.017,h-.05),(px+.064,y+.038,h+.046),.022))
    straw(corn)
    for i in range(6):
        t = -.95+i*.38
        for x,y in ((t,.97),(.97,t)):
            cyl((x,y,.216),.042,.432,WOOD)
            cone((x,y,.458),.041,.014,.057,WOOD_L)
    for h in (.18,.333):
        box((0,.97,h),(1.95,.05,.058),WOOD_L)
        box((.97,0,h),(.05,1.95,.058),WOOD_L)


def build_barracks():
    house(2.7, 1.8, 1.05, PLASTER, ROOF_RED, roof_h=0.8)
    banner(-1.15, 0.75, 1.15, RED, 1.0)
    banner(1.15, 0.75, 1.15, RED, 1.0)
    # stojan se štíty
    for i, x in enumerate((-0.75, -0.45, 0.55, 0.85)):
        box((x, 1.02, 0.34), (0.26, 0.05, 0.62), RED if i % 2 else STONE_D)

def build_range():
    house(2.7, 1.8, 0.95, PLASTER2, ROOF_RED, roof_h=0.75)
    for x in (-.936,.947):
        for side in (-1,1):
            beam((x+side*.22,1.119,.018),(x,1.051,.706),.033,WOOD)
        for i,col in enumerate((WOOD,WHEAT,RED,MARBLE,RED)):
            beam((x,1.053+i*.028,.584),(x,1.109+i*.028,.584),.344-.068*i,col)
    banner(-1.223,.92,1.061,RED,.826)


def build_stable():
    house(2.7, 1.8, 0.95, WOOD_L, ROOF_THATCH, roof_h=0.8)
    for x in (-.86,.86):
        box((x,.937,.577),(.553,.093,.764),DARK)
        for j in range(6):
            box((x-.23+.092*j,1.009,.357),(.081,.061,.419),WOOD)
        beam((x-.26,1.048,.184),(x+.263,1.048,.546),.032,WOOD_L)
    banner(.0,1.064,.899,RED,.838)
    # ohrada
    for i in range(5):
        t = -1.3 + i * 0.65
        box((t, 1.35, 0.26), (0.08, 0.08, 0.52), WOOD)
    box((0, 1.35, 0.42), (2.7, 0.06, 0.08), WOOD)
    box((0, 1.35, 0.20), (2.7, 0.06, 0.08), WOOD)
    barrel(-1.29,1.05)
    for x in (.46,.74,.995):
        cone((x,1.161,.213),.164,.096,.426,WHEAT)
        cyl((x,1.161,.232),.136,.045,WOOD)

def build_workshop():
    house(2.6, 2.6, 1.15, STONE, ROOF_SLATE, roof_h=0.9, hip=True)
    chimney(0.8, -0.7, 2.1)
    # Slate courses, smith's anvil, spare wheels and chimney cap.
    for j in range(1,7):
        r = 1.447*(1-j/7)
        for axis in (0,1):
            box((r if axis else 0,0 if axis else r,1.309+j*.9/7),
                (.041,2*r,.047) if axis else (2*r,.041,.047),ROOF_SLATE,bevel=.009)
    barrel(-1.329,1.32)
    cyl((-.831,1.43,.169),.204,.333,WOOD)
    cone((-.831,1.43,.39),.175,.087,.134,IRON)
    box((-.831,1.43,.504),(.403,.179,.104),IRON,bevel=.014)
    for x in (.567,1.116):
        wheel(x,1.409,.35,.316)
    banner(-1.213,1.37,1.091,RED,.776)


def build_temple():
    for j in range(3):
        box((0,0,.05+j*.093),(2.08-.12*j,2.08-.12*j,.1),MARBLE if j else STONE,bevel=.013)
    for j in range(13):
        t = -.899+j*.15
        box((t,.984,1.391),(.096,.065,.105),GOLD if j%3==0 else STONE)
        box((.984,t,1.391),(.065,.096,.105),GOLD if j%3==0 else STONE)
    for x in (-.525,.525):
        box((x,.401,.884),(.202,.05,.746),RED)
        box((x,.434,.595),(.218,.026,.057),GOLD)
    box((0, -0.25, 0.75), (1.25, 1.15, 0.95), MARBLE)
    columns_row(0.72, [-0.72, -0.24, 0.24, 0.72], 0.28, 1.05)
    for y in (-0.72, -0.24, 0.24):
        cyl((0.82, y, 0.28 + 0.525), 0.09, 1.05, MARBLE, 12)
    box((0, 0, 1.40), (1.95, 1.95, 0.14), MARBLE)
    gable_roof(0, 0, 1.95, 1.95, 1.47, 0.55, ROOF_RED, ridge_along_x=True, overhang=0.08)
    cone((0, 0, 2.18), 0.16, 0.02, 0.34, GOLD, 10)
    box((0, 0.34, 0.62), (0.45, 0.06, 0.7), DARK)

def tower(w, wall, roof, banner_mat, h=2.3):
    box((0, 0, 0.10), (w + 0.16, w + 0.16, 0.20), STONE_D)
    box((0, 0, h/2 + 0.15), (w, w, h), wall, bevel=0.02)
    for row in range(11):
        for j in range(3+row%2):
            width = w/(3+row%2)
            t = -w/2 + width*(j+.5)
            if abs(t)<.189 and (row<4 or row in (6,7,8)):
                continue
            for side in (0,1):
                box((w/2 if side else t,t if side else w/2,.247+row*.207),
                    (.049,width-.013,.198) if side else (width-.013,.049,.198),
                    wall if (row+j)%5 else STONE_D,bevel=.009)
    for x in (-.325,.325):
        box((x,.509,2.112),(.168,.05,.597),RED)
        box((x,.539,1.893),(.175,.021,.036),GOLD)
    # kamenné pásy
    for i in range(1, 4):
        z = 0.15 + h * i / 4
        box((0, w/2 + 0.01, z), (w + 0.04, 0.05, 0.09), STONE_D)
        box((w/2 + 0.01, 0, z), (0.05, w + 0.04, 0.09), STONE_D)
    box((0, w/2 + 0.02, h * 0.72), (0.16, 0.05, 0.34), DARK)   # střílna
    box((w/2 + 0.02, 0, h * 0.72), (0.05, 0.16, 0.34), DARK)
    box((0, w/2 + 0.02, 0.45), (0.36, 0.05, 0.72), DARK)      # dveře
    # cimbuří
    top = h + 0.15
    box((0, 0, top + 0.07), (w + 0.22, w + 0.22, 0.14), STONE_D)
    n = 4
    for i in range(n):
        t = -w/2 + (i + 0.5) * w / n
        box((t, w/2 + 0.06, top + 0.28), (0.18, 0.14, 0.28), wall)
        box((w/2 + 0.06, t, top + 0.28), (0.14, 0.18, 0.28), wall)
    hip_roof(0, 0, w * 0.72, w * 0.72, top + 0.14, 0.62, roof, overhang=0.05)
    banner(0, 0, top + 0.72, banner_mat, 0.75)

def build_tower():
    tower(0.92, STONE, ROOF_RED, RED)

def build_barb_tower():
    # dřevěná strážní věž na čtyřech nohách s doškovou stříškou
    for sx in (-0.34, 0.34):
        for sy in (-0.34, 0.34):
            cyl((sx, sy, 0.95), 0.075, 1.9, WOOD, 9)
    for z in (.143,.966):
        for sign in (-1,1):
            beam((-.334*sign,.38,z),(.334*sign,.38,z+.791),.046,WOOD)
            beam((.38,-.334*sign,z),(.38,.334*sign,z+.791),.046,WOOD)
    for t in (-.31,.31):
        box((t,.471,1.788),(.221,.031,.645),BLUE)
        box((t,.491,1.537),(.225,.021,.052),CANVAS)
    for z in (0.55, 1.25):
        box((0, 0.36, z), (0.82, 0.06, 0.09), WOOD_L)
        box((0.36, 0, z), (0.06, 0.82, 0.09), WOOD_L)
    box((0, 0, 1.94), (1.02, 1.02, 0.12), WOOD_L)
    for i in range(4):
        t = -0.38 + i * 0.25
        box((t, 0.47, 2.18), (0.13, 0.07, 0.38), WOOD)
        box((0.47, t, 2.18), (0.07, 0.13, 0.38), WOOD)
    box((0, 0.47, 2.02), (1.0, 0.06, 0.08), WOOD)
    box((0.47, 0, 2.02), (0.06, 1.0, 0.08), WOOD)
    for sx in (-0.4, 0.4):
        for sy in (-0.4, 0.4):
            cyl((sx, sy, 2.45), 0.05, 0.9, WOOD, 8)
    hip_roof(0, 0, 0.95, 0.95, 2.82, 0.55, ROOF_THATCH, overhang=0.16)
    for i in range(4):
        r = .653-i*.157
        hip_roof(0,0,2*r,2*r,2.815+i*.14,.556-i*.126,ROOF_THATCH,overhang=.018)
    banner(0, 0, 3.32, BLUE, 0.65)

def palisade(gate=False):
    # kůly podél osy X, aby segment v izometrii vypadal jako kus hradby
    for i in range(6):
        t = -0.46 + i * 0.185
        if gate and i in (2, 3):
            continue
        h = 0.95 + (0.08 if i % 2 else 0)
        cyl((t, 0, h/2), 0.10, h, WOOD, 9)
        cone((t, 0, h + 0.09), 0.10, 0.0, 0.18, WOOD_L, 9)
    for z in (0.32, 0.68):
        box((0, 0.10, z), (1.08, 0.06, 0.09), WOOD_L)
    for x in (-.46,.465):
        for z in (.325,.695):
            cyl((x,0,z),.108,.039,IRON)
    if gate:
        for sx in (-0.30, 0.30):
            cyl((sx, 0, 0.62), 0.13, 1.24, WOOD, 10)
            cone((sx, 0, 1.33), 0.13, 0.0, 0.18, WOOD_L, 10)
        box((0, 0, 1.18), (0.85, 0.09, 0.11), WOOD)
        banner(0, 0, 1.24, RED, 0.6)

def build_wall():
    palisade(False)

def build_gate():
    palisade(True)

def build_chief_hall():
    # germánský dlouhý dům: nízké proutěné stěny, strmá došková střecha
    wattle = mat("wattle", (0.52, 0.38, 0.24), 0.95)
    box((0, 0, 0.08), (2.85, 2.35, 0.16), STONE_D)
    box((0, 0, 0.62), (2.7, 2.2, 0.95), wattle, bevel=0.03)
    for i in range(7):
        x = -1.2 + i * 0.4
        box((x, 1.11, 0.62), (0.09, 0.05, 0.95), WOOD)
        box((x, -1.11, 0.62), (0.09, 0.05, 0.95), WOOD)
    gable_roof(0, 0, 2.7, 2.2, 1.10, 1.25, ROOF_THATCH, ridge_along_x=True, overhang=0.22)
    # zkřížené štítové trámy (germánské "rohy")
    for sx in (-1.42, 1.42):
        for sgn in (-1, 1):
            b = box((sx, sgn * 0.18, 2.52), (0.09, 0.09, 0.85), WOOD)
            b.rotation_euler[0] = sgn * 0.62
    box((0, 1.12, 0.52), (0.62, 0.06, 1.04), DARK)
    box((0, 1.14, 1.10), (0.78, 0.07, 0.12), WOOD)
    for x in (-0.85, 0.85):
        box((x, 1.12, 0.72), (0.30, 0.05, 0.34), DARK)
    # totemové kůly s lebkami u vchodu
    for x in (-0.62, 0.62):
        cyl((x, 1.45, 0.70), 0.09, 1.4, WOOD, 10)
        # Carved ox heads with curved horns, eye sockets and a narrow muzzle.
        cone((x,1.482,1.486),.069,.148,.258,CANVAS)
        for side in (-1,1):
            beam((x+side*.099,1.477,1.561),(x+side*.226,1.474,1.64),.034,MARBLE)
            horn = cone((x+side*.254,1.474,1.719),.036,.003,.195,MARBLE)
            horn.rotation_euler[1] = side*.34
            beam((x+side*.062,1.558,1.519),(x+side*.062,1.596,1.519),.032,DARK)
    for i in range(3):
        box((0,1.205+.117*i,.128-.044*i),(.764,.252,.129),STONE_D,bevel=.014)
    for i in range(7):
        y = (i-3)*.255
        box((1.579,y,1.104+(.954-.86*abs(y))*.5),
            (.039,.056,.954-.86*abs(y)),WOOD)
    beam((1.597,-1.28,1.125),(1.597,1.28,1.125),.062,WOOD)


    for sign in (-1,1):
        for j in range(3):
            y = sign*(.281+j*.31)
            beam((1.374,y,.648),(1.459,y,.648),.205,WOOD_L)
            beam((1.459,y,.648),(1.483,y,.648),.169,BLUE)
            beam((1.483,y,.648),(1.519,y,.648),.064,IRON)
        beam((1.583,sign*1.314,1.093),(1.583,0,2.362),.066,WOOD)
    banner(0, 0, 2.42, BLUE, 0.95)
    chimney(0.95, -0.5, 1.95)

def build_tent():
    # galský kulatý dům: proutěné stěny, kuželová došková střecha
    wattle = mat("wattle", (0.52, 0.38, 0.24), 0.95)
    cyl((0, 0, 0.10), 0.98, 0.20, STONE_D, 18)
    cyl((0, 0, 0.58), 0.88, 0.78, wattle, 18)
    for i in range(10):
        a = i * math.tau / 10
        box((math.cos(a) * 0.89, math.sin(a) * 0.89, 0.58), (0.09, 0.09, 0.78), WOOD,
            rot_z=-a)
    cone((0, 0, 1.48), 1.12, 0.05, 1.05, ROOF_THATCH, 18)
    bundles = []
    rng = random.Random(33)
    for i in range(187):
        a = i*math.tau/187
        for j in range(3):
            t = j/3
            end = t+rng.uniform(.34,.405)
            def roof_point(f,height):
                r = .052+1.079*f
                return (r*math.cos(a),r*math.sin(a),2.006-1.05*f+height)
            bundles.append((roof_point(t,.067),roof_point(end,.018),.027))
    straw(bundles)
    for j in range(4):
        cyl((0,0,.306+j*.169),.894,.035,WOOD_L,32)
    cyl((0, 0, 2.08), 0.035, 0.30, WOOD, 8)
    box((0.30, 0.82, 0.44), (0.46, 0.22, 0.88), DARK, rot_z=-0.35)
    for a in (.369,1.897):
        side = Vector((math.cos(a),math.sin(a),0))
        c = Vector((0,0,.566))
        for d,r,m in ((.915,.227,WOOD_L),(.952,.194,BLUE),(.983,.078,IRON)):
            beam(c+side*d,c+side*(d+.047),r,m)
    for x in (.064,.552):
        beam((x,.994-.38*x,.051),(x,.994-.38*x,1.006),.058,WOOD)
    beam((.012,1.001,.948),(.603,.789,.948),.065,WOOD)
    for j in range(2):
        box((.372,1.01,.11-.062*j),(.58+.142*j,.262+.14*j,.112),WOOD_L,rot_z=-.35,bevel=.016)
    banner(.0,0,1.955,BLUE,.633)

BUILDERS = {
    "tc": (build_tc, 3, 3), "house": (build_house, 2, 2),
    "storehouse": (build_storehouse, 2, 2), "farm": (build_farm, 2, 2),
    "barracks": (build_barracks, 2, 3), "range": (build_range, 2, 3),
    "stable": (build_stable, 2, 3), "workshop": (build_workshop, 3, 3),
    "temple": (build_temple, 2, 2), "tower": (build_tower, 1, 1),
    "wall": (build_wall, 1, 1), "gate": (build_gate, 1, 1),
    "chiefHall": (build_chief_hall, 3, 3), "tent": (build_tent, 2, 2),
    "barbTower": (build_barb_tower, 1, 1),
}

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(next((a.split("=",1)[1] for a in sys.argv if a.startswith("--samples=")), "48"))
    scene.render.threads_mode = "FIXED"
    scene.render.threads = int(next((a.split("=",1)[1] for a in sys.argv if a.startswith("--threads=")), "4"))
    scene.cycles.use_denoising = False
    scene.cycles.device = "CPU"
    scene.render.resolution_x = RES
    scene.render.resolution_y = RES
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    # svět: měkké ambientní světlo
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.75, 0.82, 0.95, 1)
    bg.inputs[1].default_value = 0.55
    # slunce
    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(8)
    sun = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), math.radians(18), math.radians(135))
    lighting(scene, sun, bg)
    # kamera: 2:1 izometrie jako ve hře (sklon dlaždice 32x16)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam

def aim_camera(cam, target, ortho_scale):
    direction = Vector((0.612, 0.612, 0.5)).normalized()
    cam.location = Vector(target) + direction * 30
    look = (Vector(target) - cam.location).normalized()
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = ortho_scale
    cam.data.clip_start = 0.1
    cam.data.clip_end = 100

def main():
    only = [a for a in __import__("sys").argv if a.startswith("--only=")]
    names = only[0].split("=")[1].split(",") if only else list(BUILDERS)
    manifest = {}
    if os.path.exists(os.path.join(OUT, "manifest.json")):
        with open(os.path.join(OUT, "manifest.json")) as f:
            manifest = json.load(f)
    for name in names:
        builder, w, h = BUILDERS[name]
        scene, cam = setup_scene()
        MATS.clear()
        make_materials()
        builder()
        # kamera: cíl mírně nad zemí, měřítko podle půdorysu
        max_z = max((o.matrix_world @ Vector(c)).z
                    for o in scene.objects if o.type == "MESH"
                    for c in o.bound_box)
        span = max((w + h) * 0.72 + 1.15, (max_z + 0.7) * 1.28)
        target_z = max_z*.42
        # Keep the original framing even when details change the highest point.
        if name in manifest:
            ref = manifest[name]
            dz = Vector((.612,.612,.5)).normalized().z
            span = (w+h)*RES/(math.sqrt(2)*ref["footW"])
            origin = ref["anchorY"] - ref["footW"]*dz/2
            target_z = (origin / RES - .5)*span/math.sqrt(1-dz*dz)
        aim_camera(cam, (0, 0, target_z), span)
        bpy.context.view_layer.update()
        # kamera (+0.612, +0.612, +0.5): Blender +X = hra +Y (h), Blender +Y = hra +X (w)
        corners = [Vector((sx * h/2, sy * w/2, 0)) for sx in (-1, 1) for sy in (-1, 1)]
        pts = [world_to_camera_view(scene, cam, c) for c in corners]
        south = world_to_camera_view(scene, cam, Vector((h/2, w/2, 0)))
        foot_w = (max(p.x for p in pts) - min(p.x for p in pts)) * RES
        manifest[name] = {
            "anchorX": round(south.x * RES, 1),
            "anchorY": round((1 - south.y) * RES, 1),
            "footW": round(foot_w, 1),
            "w": w, "h": h,
        }
        scene.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, manifest[name])
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("DONE", len(names))

main()
