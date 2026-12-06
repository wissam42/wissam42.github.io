import os
_c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py"); exec(compile(open(_c).read(), _c, "exec"))
root = empty("root")
# tête de clé : contour de maison (pentagone évidé)
def ring_house(parent):
    me = bpy.data.meshes.new("head"); bm = bmesh.new()
    outer = [(-0.8,-0.7),(0.8,-0.7),(0.8,0.2),(0,0.95),(-0.8,0.2)]
    inner = [(x*0.68, y*0.68-0.03) for x,y in outer]
    vo = [bm.verts.new((x,0,y)) for x,y in outer]; vi = [bm.verts.new((x,0,y)) for x,y in inner]
    n=len(outer)
    for i in range(n): bm.faces.new([vo[i],vo[(i+1)%n],vi[(i+1)%n],vi[i]])
    bm.to_mesh(me); o = bpy.data.objects.new("head", me); s.collection.objects.link(o)
    o.modifiers.new("s","SOLIDIFY").thickness = 0.22; o.modifiers.new("b","BEVEL").width = 0.03
    return link(o, M_gold, parent)
key = empty("key"); key.parent = root
head = ring_house(key); head.location = (0,0,1.2)
# "WZ" dans la tête
bpy.ops.object.text_add(location=(0,-0.02,0.95)); t = bpy.context.object; t.parent = key
t.data.body = "WZ"; t.data.font = bpy.data.fonts.load(HERE+"fraunces600.ttf"); t.data.size = 0.5
t.data.extrude = 0.08; t.data.align_x = 'CENTER'; t.rotation_euler = (math.radians(90),0,0); t.data.materials.append(M_cream)
# tige
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.1, depth=2.1, location=(0,0,-0.5)); link(bpy.context.object, M_gold, key)
# dents
cube((0.22,0,-1.35),(0.14,0.06,0.07),M_gold,key,0.01)
cube((0.18,0,-1.1),(0.1,0.06,0.06),M_gold,key,0.01)
cube((0.26,0,-0.85),(0.18,0.06,0.06),M_gold,key,0.01)
# anneau
bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.05, location=(0,0,2.3)); tor = bpy.context.object
tor.rotation_euler = (0, math.radians(90),0); link(tor, M_gold_dk, key)
# particules dorées (éclats)
sp = []
import random; random.seed(3)
for i in range(18):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.04, location=(0,0,0)); p = bpy.context.object
    link(p, mat(f"sp{i}", GOLD2, 0.3, 0, lin('FFE3A0'), 6), root)
    sp.append((p, random.uniform(0,2*math.pi), random.uniform(1.4,2.2), random.uniform(-1.4,2.2), random.random()))
key.rotation_euler = (math.radians(-10),0,0)
def anim(f, t):
    key.rotation_euler.z = 2*math.pi*t; key.keyframe_insert("rotation_euler", index=2, frame=f)
    key.location.z = 0.12*math.sin(2*math.pi*t*2); key.keyframe_insert("location", index=2, frame=f)
    for p,a,r,z,ph in sp:
        ang = a + 2*math.pi*t*0.5*(-1 if ph>0.5 else 1)
        p.location = (r*math.cos(ang), r*math.sin(ang), z + 0.15*math.sin(2*math.pi*(t+ph)))
        k = 0.5+0.5*math.sin(2*math.pi*(t*2+ph)); p.scale = (k,)*3
        p.keyframe_insert("location", frame=f); p.keyframe_insert("scale", frame=f)
keyall(anim)
for o in [key]:
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
std_lights(600)
camera((0,-8.0,1.0),(0,0,0.45),50)
finish()
