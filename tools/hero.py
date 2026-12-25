import bpy,sys,os
from mathutils import Matrix,Vector
R='/home/claude/rb/r/Assets/Avatars/'
def imp(p):
    a=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); return [o for o in bpy.data.objects if o not in a]
head=sys.argv[-1]; HP={'h12':'Adults/Male_Adult_12','h04':'Adults/Male_Adult_04'}[head]
bpy.ops.wm.read_factory_settings(use_empty=True)
B=imp(R+'Professions/Sports_Male_01/Export/Sports_Male_01.fbx'); H=imp(R+HP+'/Export/'+HP.split('/')[1]+'.fbx')
get=lambda L,t:next(o for o in L if o.type==t)
Ab,Mb,Ah,Mh=get(B,'ARMATURE'),get(B,'MESH'),get(H,'ARMATURE'),get(H,'MESH')
for A in (Ab,Ah): A.animation_data_clear(); [setattr(p,'matrix_basis',Matrix()) for p in A.pose.bones]
bpy.context.view_layer.update()
def bw(A,n): return (A.matrix_world@A.data.bones[n].matrix_local).translation
print([m.name for m in Mb.data.materials],[m.name for m in Mh.data.materials],len(Mb.data.vertices),len(Mh.data.vertices),Mb.matrix_world.to_scale())
for n in ('Bip01 Pelvis','Bip01 Neck','Bip01 Head','Bip01 L UpperArm','Bip01 L Hand','Bip01 L Foot'): print(n,[round(c,3) for c in bw(Ab,n)],[round(c,3) for c in bw(Ah,n)])
def keep(M,pred):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(M.data); d=[f for f in bm.faces if not pred(M.data.materials[f.material_index].name)]
    bmesh.ops.delete(bm,geom=d,context='FACES'); bm.to_mesh(M.data); bm.free()

import bmesh
bi=[i for i,m in enumerate(Mb.data.materials) if 'body' in m.name][0]
bm=bmesh.new(); bm.from_mesh(Mb.data); uv=bm.loops.layers.uv.active; W=Mb.matrix_world; dl=[]; kept=0
for f in bm.faces:
    if 'body' in Mb.data.materials[f.material_index].name: continue
    if max((W@v.co).z for v in f.verts)<1.507 and 'head' in Mb.data.materials[f.material_index].name:
        f.material_index=bi; kept+=1
        for l in f.loops: l[uv].uv=(.03,.25)
    else: dl.append(f)

bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(Mb.data); bm.free(); print('collar faces',kept)

keep(Mh,lambda n:'body' not in n)
off=bw(Ab,'Bip01 Head')-bw(Ah,'Bip01 Head')
wm=Mh.matrix_world.copy(); Mh.parent=None
inv=Mb.matrix_world.inverted()
for v in Mh.data.vertices: v.co=inv@((wm@v.co)+off)
Mh.matrix_world=Mb.matrix_world.copy()
for m in list(Mh.modifiers): Mh.modifiers.remove(m)
bpy.ops.object.select_all(action='DESELECT'); Mh.select_set(True); Mb.select_set(True); bpy.context.view_layer.objects.active=Mb; bpy.ops.object.join()
for o in list(bpy.data.objects):
    if o not in (Ab,Mb): bpy.data.objects.remove(o)
# boots: a smooth shell round each foot, moved by the same bones as the foot inside it
W=Mb.matrix_world; Wi=W.inverted(); bmat=[i for i,m in enumerate(Mb.data.materials) if 'body' in m.name][0]; made=[]
for sd in (-1,1):
    src=[v for v in Mb.data.vertices if (W@v.co).z<.125 and (W@v.co).x*sd>0]; P=[W@v.co for v in src]
    cx=sum(q.x for q in P)/len(P); bm=bmesh.new()
    def put(lo,hi,grow,test=lambda q:True):
        pts=[q for q in P if lo<=q.z<=hi and test(q)]; b2=bmesh.new(); c=sum(pts,Vector())/len(pts)
        for q in pts:
            d=q-c; d.z=0; d=d.normalized()*grow if d.length>1e-6 else d; b2.verts.new((q.x+d.x,q.y+d.y,max(q.z,0) if q.z>.02 else -.004))
        r=bmesh.ops.convex_hull(b2,input=b2.verts); bmesh.ops.delete(b2,geom=list({g for g in r['geom_interior'] if isinstance(g,bmesh.types.BMVert)}|{v for v in b2.verts if not v.link_faces}),context='VERTS')
        me=bpy.data.meshes.new('t'); b2.to_mesh(me); b2.free(); bm.from_mesh(me)
    put(0,.07,.006); put(0,.125,.007,lambda q:q.y>-.045)   # the foot, then heel and ankle
    me=bpy.data.meshes.new('boot'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('boot',me); bpy.context.collection.objects.link(o)
    for m in Mb.data.materials: me.materials.append(m)
    uvl=me.uv_layers.new(name=Mb.data.uv_layers.active.name)
    for f in me.polygons: f.material_index=bmat; f.use_smooth=True
    for l in uvl.data: l.uv=(.03,.25)
    for v in me.vertices:
        n=min(range(len(P)),key=lambda i:(P[i]-v.co).length_squared)
        for g in src[n].groups:
            nm=Mb.vertex_groups[g.group].name; (o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)).add([v.index],g.weight,'REPLACE')
    for v in me.vertices: v.co=Wi@v.co
    o.matrix_world=W; made.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in made]; Mb.select_set(True); bpy.context.view_layer.objects.active=Mb; bpy.ops.object.join()
ys=[(Mb.matrix_world@v.co) for v in Mb.data.vertices]; print('bbox',[ (round(min(c[i] for c in ys),2),round(max(c[i] for c in ys),2)) for i in range(3)])
bpy.ops.export_scene.gltf(filepath=f'/tmp/hero_{head}.glb',export_format='GLB',export_image_format='NONE',export_animations=False,export_yup=True,export_tangents=False)
