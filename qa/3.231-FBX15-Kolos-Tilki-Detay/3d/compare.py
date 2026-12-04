import bpy,sys,math
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index('--')+1])
out=root/'renders';out.mkdir(exist_ok=True)
for ck,prefix in [('once',root/'old/3d'),('sonra',root/'3d')]:
 for name in ['muhur-kolosu','ruh-tilkisi']:
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
  bpy.ops.import_scene.gltf(filepath=str(prefix/(name+'.glb')))
  s=bpy.context.scene;s.frame_set(1)
  s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True
  s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=420;s.render.resolution_percentage=100
  bpy.ops.object.camera_add();c=bpy.context.object;s.camera=c;c.data.type='ORTHO'
  c.data.ortho_scale=3.88 if name=='muhur-kolosu' else 3.12
  for d,label in enumerate(['on','capraz','yan','arka']):
   ang=[0,math.pi/4,math.pi/2,math.pi][d]
   t=Vector((0,0,1.23 if name=='muhur-kolosu' else .67));c.location=(-6*math.sin(ang),-6*math.cos(ang),3.45);c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
   s.render.filepath=str(out/f'{name}-{ck}-{label}.png');bpy.ops.render.render(write_still=True)
