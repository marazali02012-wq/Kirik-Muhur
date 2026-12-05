"""Mühür Devi — KayKit Adventurers 1.0 Knight (CC0, Kay Lousberg) tabanlı dev.
Kullanım: python kaykit_devi.py -- <Knight.glb> <çıktı klasörü>
Model, doku ve animasyonlar KayKit'in kendisi; yalnız renk (mor/altın), ölçek, pelerinsiz görünüm ve
kamera/atlas düzeni oyuna göre ayarlanır."""
import bpy,sys,json,math,colorsys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
src,out=Path(sys.argv[-2]),Path(sys.argv[-1]);out.mkdir(parents=True,exist_ok=True);name='muhur-devi';loc=out/name;loc.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
KEEP={'Knight_Body','Knight_ArmLeft','Knight_ArmRight','Knight_LegLeft','Knight_LegRight','Knight_Head','Knight_Helmet','1H_Sword','Spike_Shield'}
for o in list(bpy.data.objects):
 if o.type=='MESH' and o.name not in KEEP:bpy.data.objects.remove(o,do_unlink=True)
# --- Renk: mavi kumaş ve gri zırh -> mühür moru; altın ve ten korunur
img=bpy.data.images['knight_texture'];w,h=img.size;px=list(img.pixels);changed=0
for i in range(0,len(px),4):
 r,g,b=px[i:i+3];hh,s,v=colorsys.rgb_to_hsv(r,g,b);deg=hh*360
 if s<.16 and v>.08:            # gri/çelik zırh -> eflatun mühür çeliği
  nr,ng,nb=colorsys.hsv_to_rgb(276/360,.40,min(1,v*1.12+.04))
 elif 170<=deg<=265 and s>=.16: # mavi kumaş/kenar -> mor
  nr,ng,nb=colorsys.hsv_to_rgb(280/360,min(1,s*1.1),min(1,v*1.05))
 elif 8<=deg<=32 and s>.42 and v<.72:  # koyu deri kayış/kenar -> mühür altını (açık ten korunur)
  nr,ng,nb=colorsys.hsv_to_rgb(43/360,.66,min(1,v*1.45+.08))
 else:continue
 px[i:i+3]=[nr,ng,nb];changed+=1
img.pixels[:]=px;img.update();img.filepath_raw=str(out/'muhur-devi-doku.png');img.file_format='PNG';img.save()
# --- Ölçek: eski devle aynı boy (~2.95 birim)
def bbox():
 bpy.context.view_layer.update();lo=Vector((1e9,)*3);hi=Vector((-1e9,)*3)
 dg=bpy.context.evaluated_depsgraph_get()
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.to_mesh()
  for v in m.vertices:
   p=e.matrix_world@v.co;lo=Vector(map(min,lo,p));hi=Vector(map(max,hi,p))
  e.to_mesh_clear()
 return lo,hi
acts={a.name:a for a in bpy.data.actions}
def use(act):
 ad=rig.animation_data or rig.animation_data_create();ad.action=acts[act]
 if hasattr(ad,'action_slot') and acts[act].slots:ad.action_slot=acts[act].slots[0]
 return acts[act].frame_range
use('Idle');bpy.context.scene.frame_set(int(acts['Idle'].frame_range[0]))
lo,hi=bbox();k=2.95/(hi.z-lo.z);rig.scale=(k,k,k);bpy.context.view_layer.update();lo,hi=bbox()
meta={'source':'KayKit Adventurers 1.0 Knight.glb (CC0)','scale':k,'height':hi.z-lo.z,'recoloredPixels':changed}
# --- Workbench, doku renkleri, mevcut kadro ile aynı kamera
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True
sc.view_settings.exposure=.3;sc.render.film_transparent=True;dim=256;sc.render.resolution_x=sc.render.resolution_y=dim;sc.render.resolution_percentage=100
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';sc.camera=cam;orth=5.2  # kılıç savuruşu kadraj dışına taşmasın; oyunda çizim boyu aynı oranda büyür
CLIPS={'idle':('Idle',4),'walk':('Walking_A',4),'attack':('1H_Melee_Attack_Chop',4),'cast':('Spellcast_Raise',4),'hit':('Hit_A',2),'death':('Death_A',4)}
meta.update({'role':'boss','size':dim,'dirs':8,'actions':{a:n for a,(c,n) in CLIPS.items()},'clips':{a:c for a,(c,n) in CLIPS.items()},'anchor':[],'deathAnchor':[],'deathZoom':1.38})
for d in range(8):
 ang=-d*math.tau/8;tgt=Vector((0,0,1.22))
 cam.location=(math.sin(ang)*6,-math.cos(ang)*6,4.12);cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
 cam.data.ortho_scale=orth;z=world_to_camera_view(sc,cam,Vector((0,0,0)));meta['anchor'].append([z.x,1-z.y])
 for act,(clip,cnt) in CLIPS.items():
  a,b=use(clip);cam.data.ortho_scale=orth*(meta['deathZoom'] if act=='death' else 1)
  if act=='death':v=world_to_camera_view(sc,cam,Vector((0,0,0)));meta['deathAnchor'].append([v.x,1-v.y])
  for j in range(cnt):
   f=a+((j/(cnt-1)) if act in ('death','hit','attack','cast') else j/cnt)*(b-a)
   sc.frame_set(int(f),subframe=f-int(f));sc.render.filepath=str(loc/f'{act}-{d}-{j}.png');bpy.ops.render.render(write_still=True)
(loc/'meta.json').write_text(json.dumps(meta));print('META',json.dumps({k:meta[k] for k in ('scale','height','recoloredPixels')}))
