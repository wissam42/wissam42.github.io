import os
_c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py"); exec(compile(open(_c).read(), _c, "exec"))
root = empty("root")
# toit en V (2 poutres) façon logo
def beam(p1, p2, r, m, parent):
    p1, p2 = mathutils.Vector(p1), mathutils.Vector(p2); d = p2-p1
    bpy.ops.mesh.primitive_cube_add(location=(p1+p2)/2); o = bpy.context.object
    o.scale = (d.length/2, r, r); o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    o.modifiers.new("b","BEVEL").width = r*0.4
    return link(o, m, parent)
roofL = empty("roofL"); roofL.parent = root; roofR = empty("roofR"); roofR.parent = root
beam((0,0,0),(-1.55,0,-1.15),0.11,M_gold,roofL); beam((0,0,0),(1.55,0,-1.15),0.11,M_gold,roofR)
roofL.location = roofR.location = (0,0,1.75)
# texte WZ
bpy.ops.object.text_add(location=(0,0,-0.4)); txt = bpy.context.object; txt.parent = root
txt.data.body = "WZ"; txt.data.font = bpy.data.fonts.load(HERE+"fraunces600.ttf")
txt.data.size = 1.35; txt.data.extrude = 0.12; txt.data.bevel_depth = 0.015; txt.data.align_x = 'CENTER'
txt.rotation_euler = (math.radians(90),0,0); txt.data.materials.append(M_cream)
# trait doré sous WZ
line = cube((0,0,-0.68),(0.6,0.05,0.035),M_gold,root,0.01)
# barres (cheminée-graphique)
bars = []
for i,(x,h) in enumerate([(0.75,0.28),(0.98,0.45),(1.21,0.65)]):
    bpy.ops.mesh.primitive_cube_add(location=(x,0,0.85+0.33*i*0)); b = bpy.context.object
    b.data.transform(mathutils.Matrix.Translation((0,0,1))); b.scale = (0.07,0.07,h/2)
    b.location.z = 1.75 - x*1.15/1.55 + 0.02; b.modifiers.new("b","BEVEL").width = 0.02
    link(b, M_gold, root); bars.append((b,h))
def anim(f, t):
    # toit : les deux pans tombent du haut
    for e, sgn, d in ((roofL,-1,0.0),(roofR,1,0.04)):
        k = eob((t-0.04-d)/0.14); e.location.z = 1.75 + (1-k)*3; e.keyframe_insert("location", index=2, frame=f)
    k = eob((t-0.2)/0.14); t_s = max(0.001,k); txt.scale = (t_s,t_s,t_s); txt.keyframe_insert("scale", frame=f)
    k = ease((t-0.3)/0.1); line.scale.x = max(0.001,0.6*k); line.keyframe_insert("scale", index=0, frame=f)
    for i,(b,h) in enumerate(bars):
        k = eob((t-0.38-i*0.06)/0.12); b.scale.z = max(0.001,(h/2)*k); b.keyframe_insert("scale", index=2, frame=f)
    out = ease((t-0.88)/0.1)  # disparition avant boucle
    root.scale = (1-out*0.999,)*3; root.keyframe_insert("scale", frame=f)
    root.rotation_euler.z = math.radians(22*math.sin(2*math.pi*t)); root.keyframe_insert("rotation_euler", index=2, frame=f)
keyall(anim)
std_lights(500)
camera((0,-7.5,1.4),(0,0,0.75),45)
finish()
