import bpy, math, sys, bmesh, mathutils
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "still"; OUT = argv[1] if len(argv) > 1 else "rendu"
import os; HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x/12.92) if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c) + (1,)
NAVY, GOLD, GOLD2, CREAM = lin('0F1B2D'), lin('8A6A2B'), lin('D9C28F'), lin('F7F4EC')
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
FR = 192
s.frame_start, s.frame_end, s.render.fps = 1, FR, 24
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True
def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    return m
M_gold = mat("gold", GOLD2, 0.28, 1.0)
M_gold_dk = mat("golddk", lin('B08A45'), 0.35, 1.0)
M_cream = mat("cream", CREAM, 0.6)
M_base = mat("base", lin('1B2A42'), 0.7)
M_navy = mat("navy", lin('16243A'), 0.4)
def ease(t): t = max(0,min(1,t)); return 0.5-0.5*math.cos(math.pi*t)
def eob(t):  # ease out back (petit rebond)
    t = max(0,min(1,t)); c=1.7; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def link(o, m=None, parent=None):
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name):
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e); return e
def cube(loc, sc, m, parent=None, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = sc
    if bevel: o.modifiers.new("b","BEVEL").width = bevel
    return link(o, m, parent)
def light(kind, loc, rot, e, col=(1,1,1), size=1):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); l = bpy.context.object
    l.data.energy = e; l.data.color = col
    if kind == 'AREA': l.data.size = size
    return l
def std_lights(k=550):
    light('AREA',(4,-4,6),(math.radians(50),0,math.radians(45)),k,(1,0.95,0.88),4)
    light('AREA',(-5,2,3),(math.radians(70),0,math.radians(-110)),250,(0.6,0.7,1.0),5)
    light('AREA',(0,5,4),(math.radians(-60),0,0),300,(1,0.9,0.7),3)
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = lin('22324C')
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
def camera(loc, target, lens=50):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; s.camera = cam; cam.data.lens = lens
    t = empty("tgt"); t.location = target; c = cam.constraints.new('TRACK_TO'); c.target = t
    return cam
def keyall(fn):
    for f in range(1, FR+2):
        s.frame_set(f) if False else None
        fn(f, (f-1)/FR)
def finish():
    s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); ao = nt.nodes.new('CompositorNodeAlphaOver')
    out = nt.nodes.new('CompositorNodeComposite'); ao.inputs[1].default_value = NAVY
    nt.links.new(rl.outputs['Image'], ao.inputs[2]); nt.links.new(ao.outputs[0], out.inputs[0])
    R = s.render
    if MODE == "still":
        R.resolution_x = R.resolution_y = 600; s.cycles.samples = 32; R.image_settings.file_format = 'PNG'
        for f in (1, 60, 120): s.frame_set(f); R.filepath = f"{OUT}_{f}.png"; bpy.ops.render.render(write_still=True)
    else:
        sz = 400 if MODE == "draft" else 900
        R.resolution_x = R.resolution_y = sz
        s.cycles.samples = 24 if MODE == "draft" else 96
        if MODE == "draft": s.frame_step = 2
        R.image_settings.file_format = 'PNG'; R.filepath = OUT + "/f_"
        bpy.ops.render.render(animation=True)
