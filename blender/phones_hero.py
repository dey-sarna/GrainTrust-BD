# GrainTrust app hero render: three phones on a soft cyclorama with milled rice in the foreground.
# Run: Blender -b -P phones_hero.py -- OUT.png SAMPLES left.png centre.png right.png
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SAMPLES = argv[0], int(argv[1])
SCREENS = argv[2:5]
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = True
sc.cycles.device = 'GPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y = 3200, 1900
sc.render.film_transparent = False

# ---------- geometry helpers (1 unit = 1 cm) ----------
def rrect(w, h, r, n=24):
    pts = []
    for cx, cy, a0 in [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

def slab(name, w, h, r, depth, bevel, mat):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, -depth/2)) for x, y in rrect(w, h, r)]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 8; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(60)
    o.modifiers.new('ws', 'WEIGHTED_NORMAL')
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); return o

def screen_plane(name, w, h, r, z, mat):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in rrect(w, h, r, 32)]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + w/2) / w, (l.vert.co.y + h/2) / h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat); return o

def principled(name, base, metal=0.0, rough=0.4, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat
    return m

def screen_mat(path):
    m = bpy.data.materials.new('scr_' + os.path.basename(path)); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.interpolation = 'Cubic'
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.04
    b.inputs['Specular IOR Level'].default_value = 0.18
    return m

FRAME = principled('frame', (0.34, 0.36, 0.35), metal=1.0, rough=0.2)
BACKGLASS = principled('back', (0.02, 0.025, 0.024), rough=0.2, coat=0.6)
BLACK = principled('bezel', (0.003, 0.003, 0.003), rough=0.35)
LENS = principled('lens', (0.0, 0.0, 0.0), rough=0.02, coat=1.0)

SW = 7.0; SH = SW * 2532 / 1170          # screen matches 1170x2532 renders
BW, BH, BR, BD = SW + 0.30, SH + 0.30, 1.0, 0.80

def phone(screen_path, loc, rot):
    body = slab('body', BW, BH, BR, BD, 0.22, FRAME)
    face = slab('face', BW - 0.08, BH - 0.08, BR - 0.04, 0.04, 0.02, BLACK); face.location.z = BD/2 - 0.005
    scr = screen_plane('screen', SW, SH, BR - 0.15, BD/2 + 0.02, screen_mat(screen_path))
    # punch-hole camera
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.02, location=(0, SH/2 - 0.42, BD/2 + 0.026))
    cam = bpy.context.object; cam.data.materials.append(LENS)
    # side buttons
    btns = []
    for (y, l) in [(3.2, 1.6), (0.9, 1.0)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(BW/2 + 0.03, y, 0)); bt = bpy.context.object
        bt.scale = (0.12, l, 0.32); bt.data.materials.append(FRAME)
        bv = bt.modifiers.new('b', 'BEVEL'); bv.width = 0.05; bv.segments = 4; btns.append(bt)
    root = bpy.data.objects.new('phone', None); sc.collection.objects.link(root)
    for o in [body, face, scr, cam] + btns: o.parent = root
    root.location = loc; root.rotation_euler = rot
    return root

# three phones: centre upright facing camera, sides turned inward and set back
phone(SCREENS[1], (0, 0, 1.2), (math.radians(82), 0, 0))
phone(SCREENS[0], (-9.4, 3.6, 0.2), (math.radians(82), 0, math.radians(22)))
phone(SCREENS[2], (9.4, 3.6, 0.2), (math.radians(82), 0, math.radians(-22)))
for o in sc.objects:
    if o.name.startswith('phone'): o.location.z += SH/2 + 0.6 if o.parent is None else 0

# cyclorama: floor curving up into a backdrop
bm = bmesh.new()
prof = []
for i in range(40):
    t = i / 39
    if t < 0.5: prof.append((-30 + 50 * t * 2 * 0.6, 0))
    else:
        a = (t - 0.5) * 2 * math.pi / 2; R = 18
        prof.append((0 + R * math.sin(a), R - R * math.cos(a)))
cols = []
for xx in (-60, 60):
    cols.append([bm.verts.new((xx, y, z)) for (y, z) in [(-35, 0), (-10, 0), (5, 0)] + [(5 + 18*math.sin(math.radians(a)), 18 - 18*math.cos(math.radians(a))) for a in range(6, 91, 6)] + [(23, 45)]])
for i in range(len(cols[0]) - 1):
    bm.faces.new([cols[0][i], cols[0][i+1], cols[1][i+1], cols[1][i]])
me = bpy.data.meshes.new('cyc'); bm.to_mesh(me); bm.free()
cyc = bpy.data.objects.new('cyc', me); sc.collection.objects.link(cyc)
for p in me.polygons: p.use_smooth = True
CYC = principled('cyc', (0.74, 0.78, 0.74), rough=0.8)
me.materials.append(CYC)

# milled rice scattered in the foreground (same grain model as the tray render)
def grain_mesh(L, W, T, bend):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        r0 = math.sqrt(max(1e-6, 1 - x*x)); r1 = (max(0.0, 1 - abs(x) ** 2.7)) ** (1/2.7)
        y, z = y / r0 * r1, z / r0 * r1
        k = 1 - 0.12 * max(0.0, x) ** 2; y *= k; z *= k
        if z > 0: z *= 0.88
        if x > 0.72 and y > 0: y -= 0.35 * ((x - 0.72) / 0.28) ** 1.5 * y
        y += bend * (x*x - 0.35)
        v.co = Vector((x*L/2, y*W/2, z*T/2))
    me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me
def rice_mat(name, base, rough, sss):
    m = principled(name, base, rough=rough)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = 0.05
    b.inputs['Subsurface Radius'].default_value = (1, .78, .5)
    return m
RICE = rice_mat('rice', (0.953, 0.933, 0.878), 0.40, 0.18)        # #F3EEE0, matte, warm SSS, no clearcoat
CHALK = rice_mat('rice_chalk', (0.975, 0.965, 0.935), 0.55, 0.08)  # chalky-belly grains
gms = [grain_mesh(random.uniform(.6, .7), random.uniform(.18, .21), .16, random.uniform(-.06, .06)) for _ in range(10)]
for k, m_ in enumerate(gms): m_.materials.append(CHALK if k < 2 else RICE)
spots = [(random.gauss(-2, 8), random.uniform(-7.5, 1.5)) for _ in range(300)]
spots += [(random.gauss(-11, 2.2), random.gauss(-8.5, 1.3)) for _ in range(200)]   # soft-focus pile near the lens
spots += [(random.gauss(11, 1.7), random.gauss(-7.5, 1.1)) for _ in range(110)]
for i, (x, y) in enumerate(spots):
    if abs(x) > 30: continue
    o = bpy.data.objects.new('rice%d' % i, random.choice(gms)); sc.collection.objects.link(o)
    o.location = (x, y, 0.08 + (0.12*random.random() if y < -6.5 else 0)); o.rotation_euler = (random.uniform(-.1, .1), random.uniform(-.1, .1), random.uniform(0, math.pi))

# lights
def area(name, loc, size, power, target=(0, 0, 8), color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = power; ld.color = color
    o = bpy.data.objects.new(name, ld); o.location = loc; sc.collection.objects.link(o)
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
area('Key', (-30, -26, 32), 20, 15000, color=(1, .97, .93))
area('Rim', (22, 8, 22), 6, 3500, target=(9, 3, 9), color=(.92, .97, 1))
area('Fill', (20, -38, 12), 26, 3000, color=(1, 1, 1))
area('Sky', (0, 4, 42), 46, 9000, target=(0, 22, 18), color=(1, 1, 1))   # even backdrop gradient
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.92, 0.9, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25

# camera
cd = bpy.data.cameras.new('cam'); cd.lens = 65
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.5
co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -60, 21)
tgt = Vector((0, 0, 8.6)); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
cd.dof.focus_distance = (tgt - co.location).length
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
