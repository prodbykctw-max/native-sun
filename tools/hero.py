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
ys=[(Mb.matrix_world@v.co) for v in Mb.data.vertices]; print('bbox',[ (round(min(c[i] for c in ys),2),round(max(c[i] for c in ys),2)) for i in range(3)])
bpy.ops.export_scene.gltf(filepath=f'/home/claude/native-sun/src/hero_{head}.glb',export_format='GLB',export_image_format='NONE',export_animations=False,export_yup=True,export_tangents=False)
