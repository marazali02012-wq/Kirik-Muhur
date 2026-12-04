import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1])
def mat(name,col,metal=0):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.53;p.inputs['Metallic'].default_value=metal
 return m
stone=mat('Bazalt',(.235,.297,.288));edge=mat('Aşınmış taş',(.39,.443,.402));jade=mat('Oksitli yeşim',(.075,.265,.218));iron=mat('Dövme demir',(.14,.194,.19),.4)
bronze=mat('Bakır patina',(.48,.25,.087),.48);warm=mat('Bal camı',(1,.61,.23));teal=mat('Yeşim ateşi',(.20,.94,.72));shadow=mat('Koyu ahşap',(.19,.095,.046));gold=mat('Pirinç kabara',(.72,.47,.19),.48)
wood=[mat('Zemin meşe '+str(j),c) for j,c in enumerate([(.39,.22,.10),(.47,.29,.145),(.50,.32,.16),(.42,.25,.115)])]
def reset():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def cube(n,loc,dim,m,b=.018):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:be=o.modifiers.new('Kenar pahı','BEVEL');be.width=b;be.segments=1;be.limit_method='ANGLE'
 return o
def cyl(n,loc,r,d,m,v=8,r2=None):
 bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
def xywire(n,a,b,r,m):
 dx=Vector(b)-Vector(a)
 o=cyl(n,(Vector(a)+Vector(b))*.5,r,dx.length,m,7);o.rotation_euler=dx.to_track_quat('Z','Y').to_euler();return o
def bridge():
 rng=random.Random(280)
 for y in (-.40,.40):
  cube('Taşıyıcı kiriş',(0,y,.08),(3.9,.12,.16),shadow,.025)
  for x in (-1.78,1.78):
   cube('Taş oturma ayağı',(x,y,.045),(.43,.35,.14),stone,.04)
 for i in range(15):
  x=(i-7)*.255
  u=cube('Meşe döşeme %02d'%i,(x,0,.189+rng.uniform(-.012,.012)),(.244,1.08,.095),wood[i%4],.017)
  u.rotation_euler.z=rng.uniform(-.016,.016)
  for y in [-.423,.423]:cyl('Demir perçin',(x,y,.244),.016,.011,iron,6)
 for y in [-.56,.56]:
  for x in (-1.83,-.93,.93,1.83):
   cube('Kısa korkuluk babası',(x,y,.353),(.092,.092,.35),shadow,.017)
   cube('Direk başlığı',(x,y,.538),(.131,.131,.056),wood[2],.018)
  for x in (-1.37,0,1.37):
   w=.94 if x else 1.85
   cube('Korkuluk',(x,y,.446),(w,.062,.084),wood[2],.014)
def lantern():
 cyl('Taş ayak',(0,0,.07),.38,.14,stone,8);cyl('Ahşap taşıyıcı',(0,0,.63),.105,1.17,shadow,8)
 for z,r,d in ((.19,.16,.11),(1.02,.14,.063),(1.2,.265,.1)):cyl('Bilezik',(0,0,z),r,d,bronze,8)
 cube('Bal renkli cam',(0,0,1.405),(.36,.36,.344),warm,.03)
 for x in (-.19,.19):
  for y in (-.19,.19):cube('Koyu ahşap kafes',(x,y,1.405),(.04,.04,.39),iron,.01)
 cube('Çatı saçak',(0,0,1.62),(.52,.52,.075),jade,.03)
 roof=cyl('Yağmur çatısı',(0,0,1.755),.395,.23,jade,4,.122);roof.rotation_euler.z=math.pi/4
 cyl('Çatı pimi',(0,0,1.89),.051,.12,gold,7,.019)
def brazier():
 cyl('İşli bazalt taban',(0,0,.085),.41,.17,stone,8)
 cyl('Pahlı kaide',(0,0,.235),.32,.145,edge,8,.27)
 cyl('Kısa sütun',(0,0,.53),.23,.49,stone,8,.19)
 cyl('Bakır bilezik',(0,0,.83),.25,.13,bronze,8,.33)
 cyl('Dövme çanak',(0,0,.985),.269,.19,iron,8,.46)
 cyl('Çanak dudağı',(0,0,1.08),.461,.061,bronze,8)
 cyl('Çanak içi',(0,0,1.115),.407,.027,dark,8)
 for k in range(8):
  a=k*math.tau/8
  q=cube('Yeşim oyma',(.225*math.cos(a),.225*math.sin(a),.55),(.067,.085,.15),jade,.015);q.rotation_euler.z=a
 for x,y,z,d in [(0,0,1.37,.52),(-.15,.01,1.24,.3),(.17,-.048,1.26,.34),(0,.152,1.28,.33)]:
  o=cyl('Köşeli Ruh Alevi',(x,y,z),.14,d,teal,5,.015);o.rotation_euler=(.08,-.19,.2)
dark=mat('Kömür',(.052,.083,.076))
def export(name,setup):
 reset();setup();
 if name=='orman-koprusu':
  for o in bpy.context.scene.objects:o.location.y*=3.5;o.scale.y*=3.5
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';sh=scene.display.shading
 sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True
 scene.render.film_transparent=True;scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
 for label,xyz in [('game',(0,-6,8) if name=='orman-koprusu' else (3,-7,7)),('angle',(5,-6,4))]:
  target=Vector((0,0,.14 if name=='orman-koprusu' else .91 if name=='fener-diregi' else .74));cam.location=xyz;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.resolution_y=512
  cam.data.ortho_scale=4.55 if name=='orman-koprusu' else 2.55 if name=='fener-diregi' else 2.05
  scene.render.filepath=str(out/(name+'-'+label+'.png'));bpy.ops.render.render(write_still=True)
for n,f in [('orman-koprusu',bridge),('fener-diregi',lantern),('ruyani',brazier)]:export(n,f)
