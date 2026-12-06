import bpy, math, sys
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "still"   # still | draft | final
OUT = argv[1] if len(argv) > 1 else "rendu"

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x/12.92) if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c) + (1,)
NAVY, GOLD, GOLD2, CREAM = lin('0F1B2D'), lin('8A6A2B'), lin('D9C28F'), lin('F7F4EC')

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
FR = 192
s.frame_start, s.frame_end, s.render.fps = 1, FR, 24
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
s.view_settings.view_transform = 'Standard'
s.render.film_transparent = True

def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    return m
M_wall = mat("wall", CREAM, 0.6)
M_roof = mat("roof", GOLD2, 0.35, 0.8)
M_bar = mat("bar", GOLD2, 0.3, 0.9)
M_door = mat("door", NAVY, 0.4)
M_win = mat("win", lin('F2D38A'), 0.4, 0, lin('FFD98A'), 4)
M_base = mat("base", lin('1B2A42'), 0.7)

pivot = bpy.data.objects.new("pivot", None); s.collection.objects.link(pivot)
def add(obj, m):
    obj.data.materials.append(m); obj.parent = pivot
    bpy.ops.object.shade_flat() if False else None
    return obj

# socle
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.6, depth=0.18, location=(0,0,0.09)); add(bpy.context.object, M_base)
bpy.ops.object.modifier_add(type='BEVEL'); bpy.context.object.modifiers[-1].width = 0.03
# murs
bpy.ops.mesh.primitive_cube_add(location=(-0.35,0,0.18+0.7)); w = bpy.context.object
w.scale = (1.0,0.85,0.7); add(w, M_wall)
bpy.ops.object.modifier_add(type='BEVEL'); w.modifiers[-1].width = 0.02
# toit (prisme)
import bmesh
me = bpy.data.meshes.new("roof"); bm = bmesh.new()
L, H, D = 1.25, 0.85, 1.0
pts = [(-L,-D,0),(L,-D,0),(0,-D,H),(-L,D,0),(L,D,0),(0,D,H)]
v = [bm.verts.new(p) for p in pts]
for f in [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]: bm.faces.new([v[i] for i in f])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me)
roof = bpy.data.objects.new("roof", me); s.collection.objects.link(roof)
roof.location = (-0.35,0,1.58); add(roof, M_roof)
sol = roof.modifiers.new("sol","SOLIDIFY"); sol.thickness = 0.06
# porte et fenêtres (face -Y)
def box(loc, sc, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = sc; return add(o, m)
box((-0.35,-0.86,0.55),(0.17,0.02,0.36),M_door)
box((-0.95,-0.86,1.0),(0.16,0.02,0.16),M_win)
box((0.25,-0.86,1.0),(0.16,0.02,0.16),M_win)
box((0.66,0.0,1.0),(0.02,0.18,0.16),M_win)   # côté
box((-1.36,0.3,1.0),(0.02,0.18,0.16),M_win)
box((-0.35,0.86,1.0),(0.16,0.02,0.16),M_win)
# barres (graphe en croissance)
bars = []
for i,(x,h) in enumerate([(1.35,0.9),(1.75,1.4),(2.15,2.0)]):
    bpy.ops.mesh.primitive_cube_add(location=(x,-0.6,0.18)); b = bpy.context.object
    b.data.transform(__import__('mathutils').Matrix.Translation((0,0,1)))  # origine en bas
    b.scale = (0.14,0.14,h/2); add(b, M_bar)
    bpy.ops.object.modifier_add(type='BEVEL'); b.modifiers[-1].width = 0.02
    bars.append((b,h))

# animation : rotation continue + barres qui montent en cascade (boucle parfaite)
for f in range(1, FR+2):
    pivot.rotation_euler.z = math.radians(-18 + 26*math.sin(2*math.pi*(f-1)/FR))
    pivot.keyframe_insert("rotation_euler", index=2, frame=f)
def ease(t): return 0.5-0.5*math.cos(math.pi*max(0,min(1,t)))
for f in range(1, FR+2):
    t = (f-1)/FR
    for i,(b,h) in enumerate(bars):
        up = ease((t - 0.05 - i*0.08)/0.18)       # monte
        down = ease((t - 0.82)/0.14)              # redescend avant la boucle
        k = 0.12 + 0.88*up*(1-down)
        b.scale.z = (h/2)*k; b.keyframe_insert("scale", index=2, frame=f)

# lumières
def light(kind, loc, rot, e, col=(1,1,1), size=1):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); l = bpy.context.object
    l.data.energy = e; l.data.color = col
    if kind == 'AREA': l.data.size = size
    return l
light('AREA',(4,-4,6),(math.radians(50),0,math.radians(45)),550,(1,0.95,0.88),4)
light('AREA',(-5,2,3),(math.radians(70),0,math.radians(-110)),250,(0.6,0.7,1.0),5)
light('AREA',(0,5,4),(math.radians(-60),0,0),300,(1,0.9,0.7),3)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = lin('22324C'); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6

# caméra
bpy.ops.object.camera_add(location=(0,-7.6,3.4)); cam = bpy.context.object; s.camera = cam
cam.data.lens = 50
tgt = bpy.data.objects.new("tgt", None); s.collection.objects.link(tgt); tgt.location = (0.2,0,1.05)
c = cam.constraints.new('TRACK_TO'); c.target = tgt

# compositing : fond navy exact
s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
rl = nt.nodes.new('CompositorNodeRLayers'); ao = nt.nodes.new('CompositorNodeAlphaOver')
out = nt.nodes.new('CompositorNodeComposite')
ao.inputs[1].default_value = NAVY
nt.links.new(rl.outputs['Image'], ao.inputs[2]); nt.links.new(ao.outputs[0], out.inputs[0])
s.render.film_transparent = True

R = s.render
if MODE == "still":
    R.resolution_x = R.resolution_y = 720; s.cycles.samples = 48
    R.image_settings.file_format = 'PNG'
    for f in (1, 70): s.frame_set(f); R.filepath = f"{OUT}_{f}.png"; bpy.ops.render.render(write_still=True)
else:
    sz = 400 if MODE == "draft" else 900
    R.resolution_x = R.resolution_y = sz
    s.cycles.samples = 24 if MODE == "draft" else 96
    if MODE == "draft": s.frame_step = 2
    R.image_settings.file_format = 'PNG'; R.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
