import os
_c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py"); exec(compile(open(_c).read(), _c, "exec"))
root = empty("root")
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.7, depth=0.16, location=(0,0,0.08)); link(bpy.context.object, M_base, root)
H = 0.11; coins = []
stacks = [(-1.5,3),(-0.75,6),(0,9),(0.75,12),(1.5,15)]
proto = None
for si,(x,n) in enumerate(stacks):
    for j in range(n):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.3, depth=H*0.9, location=(x,0,0.16+H/2+j*H))
        c = bpy.context.object; c.modifiers.new("b","BEVEL").width = 0.015
        c.rotation_euler.z = j*0.7; link(c, M_gold if j%2 else M_gold_dk, root)
        coins.append((c, si, j, c.location.z))
# petite maison au sommet de la dernière pile
house = empty("house"); house.parent = root
topz = 0.16 + 15*H
cube((0,0,0.22),(0.26,0.22,0.22),M_cream,house,0.01)
me = bpy.data.meshes.new("r"); bm = bmesh.new(); L,Hh,D=0.34,0.26,0.27
v=[bm.verts.new(p) for p in [(-L,-D,0),(L,-D,0),(0,-D,Hh),(-L,D,0),(L,D,0),(0,D,Hh)]]
for f in [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]: bm.faces.new([v[i] for i in f])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me)
r = bpy.data.objects.new("roof", me); s.collection.objects.link(r); r.location=(0,0,0.44); link(r, M_gold, house)
cube((0,-0.225,0.15),(0.06,0.005,0.1),M_navy,house,0)
house.location = (1.5,0,topz)
total = len(coins)
def anim(f, t):
    for idx,(c,si,j,z) in enumerate(coins):
        order = sum(n for _,n in stacks[:si]) + j
        st = 0.03 + order/total*0.45
        k = ease((t-st)/0.06)
        out = ease((t-0.86)/0.1)
        c.location.z = z + (1-k)*2.5 - out*0.0
        sc = max(0.001, (1 if k>0 else 0.001)*(1-out))
        c.scale = (sc,sc,sc)
        c.keyframe_insert("location", index=2, frame=f); c.keyframe_insert("scale", frame=f)
    k = eob((t-0.52)/0.1); out = ease((t-0.86)/0.1)
    sc = max(0.001,k*(1-out)); house.scale=(sc,sc,sc); house.keyframe_insert("scale", frame=f)
    root.rotation_euler.z = math.radians(-15+12*math.sin(2*math.pi*t)); root.keyframe_insert("rotation_euler", index=2, frame=f)
keyall(anim)
std_lights(550)
camera((0,-7.4,3.0),(0,0,0.85),43)
finish()
