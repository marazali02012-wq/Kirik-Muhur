import bpy,math,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,rough=.55,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
bronze=mat('Eskitilmis bronz',(.58,.31,.125),.43,.55)
jade=mat('Islenmis yesim',(.08,.32,.235),.45,.2)
dark=mat('Koyu metal',(.15,.075,.041),.55,.45)
gold=mat('Rün kabartmasi',(.82,.57,.27),.42,.45)
rope=mat('Bordo orgu',(.32,.09,.11),.81)
def mesh(n,v,f,m):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def frame(name,rings,material):
 vs=[]
 for w,h,c,y in rings:
  vs.extend([(x,y,z) for x,z in [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]])
 fs=[]
 for i in range(len(rings)):
  for j in range(8):
   k=(i+1)%len(rings);l=(j+1)%8;fs.append((i*8+j,i*8+l,k*8+l,k*8+j))
 return mesh(name,vs,fs,material)
def slab(n,w,h,c,t,y,m):
 v=[]
 for q in (y-t,y+t):
  v.extend([(x,q,z) for x,z in [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]])
 f=[(0,1,2,3,4,5,6,7),(15,14,13,12,11,10,9,8)]+[(8+i,8+(i+1)%8,(i+1)%8,i) for i in range(8)];return mesh(n,v,f,m)
def wire(n,coords,r,m,cyclic=False):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=2;c.bevel_depth=r;c.bevel_resolution=1
 s=c.splines.new('POLY');s.points.add(len(coords)-1)
 for p,xyz in zip(s.points,coords):p.co=(*xyz,1)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
slab('Yesim cekirdek',.255,.39,.09,.044,0,jade)
slab('Koyu arka plaka',.28,.418,.105,.027,.062,dark)
frame('Tek parca som bronz cerceve',[(.3,.46,.1,.088),(.325,.485,.105,-.023),(.302,.46,.098,-.105),(.245,.386,.082,-.115),(.227,.368,.078,-.071),(.227,.368,.078,.088)],bronze)
for y in (-.058,.105):
 wire('Mühür baklava',[(0,y,.245),(.137,y,0),(0,y,-.235),(-.137,y,0)],.024,gold,True)
 wire('Kirilmis mühür izi',[(-.12,y,-.077),(-.038,y,.052),(.035,y,-.031),(.105,y,.094)],.018,dark)
for z in (.385,-.385):
 for x in (-.204,.204):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.044,location=(x,-.099,z));q=bpy.context.object;q.scale=(1,.51,1);q.data.materials.append(gold)
# flattened loop through the top metal eyelet; visible front and back.
wire('Askı halkası',[(.107*math.cos(i*2*math.pi/12),.005,.505+.13*math.sin(i*2*math.pi/12)) for i in range(12)],.035,bronze,True)
wire('Orgulu bordo aski',[(.081*math.cos(i*2*math.pi/16),.035*math.sin(i*2*math.pi/16),.635+.175*math.sin(i*2*math.pi/16)) for i in range(16)],.027,rope,True)
model=list(bpy.context.scene.objects)
for o in model:
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(out/'Kirik_Muhur_Yesim_Muhur.glb'),export_format='GLB',use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Kirik_Muhur_Yesim_Muhur.blend'))
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.display.shading.show_shadows=True
scene.render.film_transparent=True;scene.render.resolution_x=320;scene.render.resolution_y=320;scene.render.resolution_percentage=100
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.62;scene.camera=cam
for name,xyz in [('on',(0,-4,1.22)),('capraz',(2.3,-3.2,1.4)),('yan',(4,-.09,1.15)),('arka',(0,4,1.22))]:
 cam.location=xyz;cam.rotation_euler=(Vector((0,0,.15))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
