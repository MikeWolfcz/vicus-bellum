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

def banner(x, y, z, material, h=0.85):
    cyl((x, y, z + h/2), 0.025, h, WOOD, 8)
    box((x + 0.17, y, z + h - 0.16), (0.34, 0.03, 0.30), material)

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
    # bedny a sudy
    box((0.95, 0.75, 0.22), (0.44, 0.44, 0.44), WOOD, rot_z=0.4)
    box((0.95, 0.75, 0.62), (0.36, 0.36, 0.36), WOOD_L, rot_z=0.15)
    cyl((-0.95, 0.8, 0.30), 0.24, 0.6, WOOD, 12)
    cyl((-0.95, 0.8, 0.30), 0.255, 0.08, IRON, 12)

def build_farm():
    box((0, 0, 0.05), (1.95, 1.95, 0.10), SOIL)
    for i in range(5):
        x = -0.76 + i * 0.38
        box((x, 0, 0.16), (0.20, 1.85, 0.14), WHEAT)
    # plot
    for i in range(6):
        t = -0.95 + i * 0.38
        box((t, 0.97, 0.22), (0.07, 0.07, 0.44), WOOD)
        box((0.97, t, 0.22), (0.07, 0.07, 0.44), WOOD)
    box((0, 0.97, 0.34), (1.95, 0.05, 0.07), WOOD_L)
    box((0.97, 0, 0.34), (0.05, 1.95, 0.07), WOOD_L)

def build_barracks():
    house(2.7, 1.8, 1.05, PLASTER, ROOF_RED, roof_h=0.8)
    banner(-1.15, 0.75, 1.15, RED, 1.0)
    banner(1.15, 0.75, 1.15, RED, 1.0)
    # stojan se štíty
    for i, x in enumerate((-0.75, -0.45, 0.55, 0.85)):
        box((x, 1.02, 0.34), (0.26, 0.05, 0.62), RED if i % 2 else STONE_D)

def build_range():
    house(2.7, 1.8, 0.95, PLASTER2, ROOF_BROWN, roof_h=0.75)
    # terč
    cyl((1.15, 1.05, 0.55), 0.34, 0.08, WHEAT, 18).rotation_euler[0] = math.radians(90)
    cyl((1.15, 1.10, 0.55), 0.20, 0.09, RED, 18).rotation_euler[0] = math.radians(90)
    box((1.15, 1.05, 0.18), (0.08, 0.08, 0.4), WOOD)
    banner(-1.15, 0.75, 1.05, GREEN, 0.95)

def build_stable():
    house(2.7, 1.8, 0.95, WOOD_L, ROOF_THATCH, roof_h=0.8)
    # ohrada
    for i in range(5):
        t = -1.3 + i * 0.65
        box((t, 1.35, 0.26), (0.08, 0.08, 0.52), WOOD)
    box((0, 1.35, 0.42), (2.7, 0.06, 0.08), WOOD)
    box((0, 1.35, 0.20), (2.7, 0.06, 0.08), WOOD)
    box((0.8, 1.1, 0.18), (0.7, 0.4, 0.36), WHEAT)  # seno

def build_workshop():
    house(2.6, 2.6, 1.15, STONE, ROOF_SLATE, roof_h=0.9, hip=True)
    chimney(0.8, -0.7, 2.1)
    # kovadlina a kola
    box((-1.15, 1.15, 0.22), (0.5, 0.28, 0.44), IRON)
    for x in (0.75, 1.15):
        cyl((x, 1.32, 0.34), 0.34, 0.07, WOOD, 16).rotation_euler[0] = math.radians(90)

def build_temple():
    box((0, 0, 0.14), (1.95, 1.95, 0.28), STONE)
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
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x, 1.45, 1.52))
        bpy.context.object.data.materials.append(MARBLE)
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
    cyl((0, 0, 2.08), 0.035, 0.30, WOOD, 8)
    box((0.30, 0.82, 0.44), (0.46, 0.22, 0.88), DARK, rot_z=-0.35)
    banner(0.75, 0.62, 0.05, BLUE, 0.85)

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
        aim_camera(cam, (0, 0, max_z * 0.42), span)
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
