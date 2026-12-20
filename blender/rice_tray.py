# GrainTrust-BD app prototype: photoreal tray of milled rice (Blender 5.x, Cycles).
# Sample: claimed BRRI dhan50 (atap), 10% BRRI dhan28 added, ~3% foreign matter.
# 1 Blender unit = 1 cm. Orthographic top-down camera so grain positions map linearly to pixels.
# Run: Blender -b -P rice_tray.py -- OUTDIR [samples]
import bpy, bmesh, random, math, json, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.dirname(__file__)
SAMPLES = int(argv[1]) if len(argv) > 1 else 160
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print("GPU setup failed", e)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.view_settings.exposure = 1.25
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
RX, RY = 1500, 2000
sc.render.resolution_x, sc.render.resolution_y = RX, RY

TW, TH = 14.0, 18.6   # tray size, cm

def mat(name, base, sss=0.0, rough=0.5, sss_rad=(1, .9, .7), sss_scale=0.04, coat=0.0, var=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = sss_rad
        b.inputs['Subsurface Scale'].default_value = sss_scale
    if coat:
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.12
    if var:
        oi = nt.nodes.new('ShaderNodeObjectInfo')
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        c0 = [max(0, x - var) for x in base]; c1 = [min(1, x + var * 0.4) for x in base]
        ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
        nt.links.new(oi.outputs['Random'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*base, 1)
    return m

def grain_mesh(name, L, W, T, taper=0.12, seg=48, rings=24, flat=1.0, bend=None, notch=0.35):
    bend = random.uniform(-0.06, 0.06) if bend is None else bend
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        r0 = math.sqrt(max(1e-6, 1 - x * x)); p = 2.7
        r1 = (max(0.0, 1 - abs(x) ** p)) ** (1 / p)          # capsule-like profile
        y, z = y / r0 * r1, z / r0 * r1
        k = 1.0 - taper * max(0.0, x) ** 2
        y *= k; z *= k * flat
        if z > 0: z *= 0.88                                  # flatter top face
        if x > 0.72 and y > 0:                               # embryo notch at one end
            y -= notch * ((x - 0.72) / 0.28) ** 1.5 * y
        y += bend * (x * x - 0.35)
        v.co = Vector((x * L / 2, y * W / 2, z * T / 2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    return me

def rice_detail(m, chalk=0.35, ridge=0.04):
    """chalky belly + fine longitudinal ridges, in object space"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[1].position = 0.75
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    if src: nt.links.new(src, mix.inputs[6])
    else: mix.inputs[6].default_value = b.inputs['Base Color'].default_value
    mix.inputs[7].default_value = (0.99, 0.985, 0.97, 1)
    mf = nt.nodes.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = chalk
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], mf.inputs[0])
    nt.links.new(mf.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    # chalky areas scatter less light
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = b.inputs['Subsurface Weight'].default_value
    nt.links.new(mf.outputs[0], inv.inputs[1]); nt.links.new(inv.outputs[0], b.inputs['Subsurface Weight'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 14
    wv.inputs['Distortion'].default_value = 2; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = ridge
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])

def stone_mesh(name, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts:
        v.co *= 1 + random.uniform(-0.22, 0.22)
        v.co.z *= 0.55
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

# materials
M50 = mat('dhan50', (0.97, 0.95, 0.89), sss=0.95, rough=0.16, coat=0.6, var=0.05, sss_scale=0.06)
M28 = mat('dhan28', (0.98, 0.97, 0.93), sss=0.75, rough=0.26, coat=0.4, var=0.05, sss_scale=0.05)
MW  = mat('wheat',  (0.45, 0.24, 0.10), sss=0.2, rough=0.55, sss_rad=(1, .5, .3), var=0.06)
MH  = mat('husk',   (0.62, 0.46, 0.24), rough=0.75, var=0.08)
MS  = mat('stone',  (0.30, 0.29, 0.27), rough=0.85, var=0.08)
rice_detail(M50, chalk=0.30); rice_detail(M28, chalk=0.45); rice_detail(MH, chalk=0.0, ridge=0.6); rice_detail(MW, chalk=0.0, ridge=0.05)

meshes = {
    'dhan50': [grain_mesh('g50_%d' % i, random.uniform(.63, .70), random.uniform(.18, .20), .16) for i in range(8)],
    'dhan28': [grain_mesh('g28_%d' % i, random.uniform(.56, .61), random.uniform(.21, .23), .175) for i in range(8)],
    'wheat':  [grain_mesh('gw_%d' % i, .62, .32, .27, taper=.05) for i in range(2)],
    'husk':   [grain_mesh('gh_%d' % i, .74, .30, .07, taper=.25, notch=0) for i in range(3)],
    'stone':  [stone_mesh('gs_%d' % i, .11) for i in range(3)],
}
mats = {'dhan50': M50, 'dhan28': M28, 'wheat': MW, 'husk': MH, 'stone': MS}
for k, lst in meshes.items():
    for me in lst: me.materials.append(mats[k])

# tray (matte charcoal) and table
def plane(name, sx, sy, z, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z))
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); o.data.materials.append(m); return o
MT = bpy.data.materials.new('tray'); MT.use_nodes = True
tb = MT.node_tree.nodes['Principled BSDF']
tb.inputs['Base Color'].default_value = (0.028, 0.030, 0.032, 1); tb.inputs['Roughness'].default_value = 0.88
nz = MT.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300
bump = MT.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08
MT.node_tree.links.new(nz.outputs['Fac'], bump.inputs['Height']); MT.node_tree.links.new(bump.outputs['Normal'], tb.inputs['Normal'])
plane('Tray', TW, TH, 0, MT)
# tray rim
MR = mat('rim', (0.05, 0.05, 0.055), rough=0.6)
for (x, y, sx, sy) in [(0, TH/2+.25, TW+1, .5), (0, -TH/2-.25, TW+1, .5), (TW/2+.25, 0, .5, TH), (-TW/2-.25, 0, .5, TH)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, .25)); r = bpy.context.object
    r.scale = (sx, sy, .5); r.data.materials.append(MR)
    bv = r.modifiers.new('b', 'BEVEL'); bv.width = .08; bv.segments = 4
MTab = mat('table', (0.78, 0.76, 0.72), rough=0.7, var=0.0)
plane('Table', 80, 80, -0.05, MTab)

# scale card (top-left corner)
MC = bpy.data.materials.new('card'); MC.use_nodes = True
cb = MC.node_tree.nodes['Principled BSDF']; cb.inputs['Roughness'].default_value = 0.55
tex = MC.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(os.path.join(HERE, 'marker.png'))
MC.node_tree.links.new(tex.outputs['Color'], cb.inputs['Base Color'])
CARD = 3.2
bpy.ops.mesh.primitive_plane_add(size=CARD, location=(-TW/2 + CARD/2 + .4, TH/2 - CARD/2 - .4, 0.006))
bpy.context.object.data.materials.append(MC)

# place objects without overlap (each grain = 3 circles along its axis)
counts = {'dhan50': 418, 'dhan28': 48, 'wheat': 5, 'husk': 6, 'stone': 3}
RP = random.Random(2024)
order = [k for k, n in counts.items() for _ in range(n)]; RP.shuffle(order)
dims = {'dhan50': (.67, .19), 'dhan28': (.59, .22), 'wheat': (.62, .32), 'husk': (.74, .30), 'stone': (.26, .26)}
placed = []; circles = []; GAP = 0.06
def free(cs):
    for (x, y, r) in cs:
        if x - r < -TW/2 + .35 or x + r > TW/2 - .35 or y - r < -TH/2 + .35 or y + r > TH/2 - .35: return False
        if x - r < -TW/2 + CARD + .7 and y + r > TH/2 - CARD - .7: return False   # keep card clear
        for (a, b, s) in circles:
            if (x - a) ** 2 + (y - b) ** 2 < (r + s + GAP) ** 2: return False
    return True
for k in order:
    L, W = dims[k]
    for _ in range(4000):
        x = RP.uniform(-TW/2, TW/2); y = RP.uniform(-TH/2, TH/2); th = RP.uniform(0, math.pi)
        ux, uy = math.cos(th), math.sin(th); r = W / 2
        off = max(0.0, L / 2 - r)
        cs = [(x + t * ux * off, y + t * uy * off, r) for t in (-1, -0.5, 0, 0.5, 1)]
        if free(cs):
            circles += cs; placed.append((k, x, y, th, L, W)); break

grains = []
for i, (k, x, y, th, L, W) in enumerate(placed):
    me = random.choice(meshes[k])
    o = bpy.data.objects.new('%s_%03d' % (k, i), me); sc.collection.objects.link(o)
    z = {'husk': .035, 'stone': .05, 'dhan50': .08, 'dhan28': .087, 'wheat': .135}[k]
    o.location = (x, y, z)
    o.rotation_euler = (random.uniform(-.06, .06), random.uniform(-.06, .06), th + (math.pi if random.random() < .5 else 0))
    grains.append(dict(id=i, cls=k, x=x, y=y, angle=th, L=L, W=W))

# lights: LED panel above + soft grazing fill
def area(name, loc, size, power, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = power
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
area('Panel', (0, 0, 30), 22, 2600)
area('Fill', (-26, 14, 16), 14, 1400, rot=(math.radians(-38), math.radians(-55), 0))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.15

# orthographic camera; ortho_scale spans the longer (vertical) image side
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; OS = TH + 1.6; cam.ortho_scale = OS
co = bpy.data.objects.new('cam', cam); co.location = (0, 0, 50); sc.collection.objects.link(co); sc.camera = co
ppc = RY / OS  # pixels per cm
for g in grains:
    g['px'] = RX / 2 + g['x'] * ppc; g['py'] = RY / 2 - g['y'] * ppc
json.dump(dict(width=RX, height=RY, px_per_cm=ppc, counts={k: sum(1 for g in grains if g['cls'] == k) for k in counts}, grains=grains),
          open(os.path.join(OUT, 'tray_grains.json'), 'w'))
print("PLACED", {k: sum(1 for g in grains if g['cls'] == k) for k in counts})
sc.render.filepath = os.path.join(OUT, 'tray.png')
bpy.ops.render.render(write_still=True)
