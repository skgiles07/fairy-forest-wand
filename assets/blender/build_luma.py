"""Original stylized fairy, isolated Blender scene, portable facial morphs."""
import bpy, math, random
from mathutils import Vector
random.seed(17)
ROOT='/Users/scottgiles/Projects/fairy-forest-wand/'
scene=bpy.data.scenes.new('Luma • Heartlight fairy')
bpy.context.window.scene=scene
scene.world=bpy.data.worlds.new('Luma studio');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.055,.08,.16,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
scene.render.engine='CYCLES';scene.cycles.samples=32
scene.render.resolution_x=720;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'

def mat(name,c,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.38;b.inputs['Metallic'].default_value=metal
 if emit:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
 return m
skin=mat('Luma warm peach',(.93,.57,.40));blush=mat('Rose cheeks',(.88,.29,.32));hair=mat('Lavender silk',(.43,.30,.67));hairlight=mat('Silver lilac highlights',(.69,.58,.86));dress=mat('Iris purple',(.31,.15,.58));petal=mat('Lilac petals',(.53,.31,.78));petaltip=mat('Periwinkle petals',(.34,.47,.78));gold=mat('Old gold filigree',(.91,.64,.21),.65);white=mat('Eye ivory',(.96,.94,.91));iris=mat('Violet iris',(.28,.18,.66));pupil=mat('Deep plum pupils',(.025,.018,.065));glint=mat('Moonlight',(.83,.96,1),emit=.8);mouthmat=mat('Mouth interior',(.16,.025,.065));lip=mat('Warm lip',(.64,.16,.22));wingmat=mat('Turquoise fairy wings',(.19,.59,.72),.2,.2);wingedge=mat('Wing silver veins',(.58,.87,.99),.3,.4)
objects=[]
def empty(name,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);scene.collection.objects.link(o);o.location=loc;o.parent=parent;objects.append(o);return o
body=empty('Body');head=empty('Head',(0,0,2.48),body)
def sphere(name,loc,scale,material,parent=None,segments=24,rings=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=(0,0,0));o=bpy.context.object;o.name=name;o.parent=parent;o.location=loc;o.scale=scale
 # Bake scale into vertices so shape keys and export preserve local axes.
 for v in o.data.vertices:v.co.x*=scale[0];v.co.y*=scale[1];v.co.z*=scale[2]
 o.scale=(1,1,1);o.data.materials.append(material)
 for p in o.data.polygons:p.use_smooth=True
 objects.append(o);return o

def curve(name,coords,thick,material,parent=None):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=2
 s=c.splines.new('BEZIER');s.bezier_points.add(len(coords)-1)
 for p,v in zip(s.bezier_points,coords):p.co=v;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);scene.collection.objects.link(o);o.parent=parent;o.data.materials.append(material);objects.append(o);return o

def limb(name,a,b,r,material,parent):
 mid=(Vector(a)+Vector(b))/2;o=sphere(name,mid,(r,r,(Vector(b)-Vector(a)).length/2+r*.35),material,parent,20,12);o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler();return o

# Warm child-friendly storybook proportions, face toward Blender -Y.
sphere('Face',(0,0,0),(.49,.38,.59),skin,head,40,28)
sphere('Neck',(0,0,1.91),(.13,.13,.23),skin,body)
sphere('Bodice',(0,.02,1.70),(.29,.21,.40),dress,body)
# Leaf-shaped dress panels form a scalloped bell silhouette.
for row in range(2):
 for i in range(10):
  a=2*math.pi*i/10+(row*.25);rad=.27+row*.12
  o=sphere('DressPetal_%s_%s'%(row,i),(math.cos(a)*rad,math.sin(a)*rad,1.21-row*.16),(.19,.085,.43),petal if (i+row)%2 else petaltip,body)
  o.rotation_euler=(.24*math.sin(a),-.24*math.cos(a),a+math.pi/2)
  curve('Petal seam',[(math.cos(a)*rad,math.sin(a)*rad,1.55-row*.16),(math.cos(a)*(rad+.09),math.sin(a)*(rad+.09),1.10-row*.16)],.008,gold,body)
for side in [-1,1]:
 x=side*.15;limb('Leg',(x,0,.96),(x,-.015,.37),.085,skin,body)
 shoe=sphere('Slipper',(x,-.08,.28),(.11,.20,.09),petal,body)
 sphere('Slipper jewel',(x,-.235,.30),(.04,.025,.03),glint,body)
 # Pointed ears and inner ear.
 ear=sphere('Pointed ear',(side*.48,.01,.02),(.23,.095,.12),skin,head);ear.rotation_euler[1]=side*-.38
 inn=sphere('Ear rose',(side*.53,-.068,.025),(.12,.025,.05),blush,head);inn.rotation_euler[1]=side*-.38
 sphere('Cheek',(side*.285,-.315,-.16),(.11,.028,.055),blush,head)
 # Expressive eyes, iris/pupil and dual highlights.
 ex=side*.205;ez=.065
 sphere('EyeWhite',(ex,-.324,ez),(.165,.085,.19),white,head,32,20)
 sphere('Iris',(ex,-.399,ez),(.104,.032,.133),iris,head,28,18)
 sphere('Pupil',(ex,-.427,ez),(.057,.015,.092),pupil,head)
 sphere('Eye shine',(ex-.028,-.443,ez+.047),(.033,.009,.040),glint,head,16,10)
 sphere('Eye shine small',(ex+.037,-.441,ez-.045),(.014,.008,.017),glint,head,12,8)
 curve('Upper eyelash',[(ex-.155,-.365,ez+.035),(ex,-.411,ez+.19),(ex+.155,-.364,ez+.05)],.017,hair,head)
 curve('Brow',[(ex-.13,-.335,.32),(ex,-.366,.36),(ex+.11,-.338,.32)],.021,hair,head)
 # Upper-lid patch hidden inside head at rest; Blink morph slides over eye.
 lid=sphere('EyeLidL' if side<0 else 'EyeLidR',(ex,-.333,ez+.21),(.169,.073,.012),skin,head,28,16)
 lid.shape_key_add(name='Basis');key=lid.shape_key_add(name='Blink')
 for v,src in zip(key.data,lid.data.vertices):v.co.z=src.co.z*15-.19;v.co.y=src.co.y-.075
# Button nose and small nostril shadows.
sphere('Nose',(0,-.385,-.075),(.075,.075,.070),skin,head)
# Mouth morph stretches oval in vertical direction; no audio dependency in asset.
mouth=sphere('Mouth',(0,-.354,-.265),(.125,.027,.012),mouthmat,head,32,16)
mouth.shape_key_add(name='Basis');key=mouth.shape_key_add(name='MouthOpen')
for v,src in zip(key.data,mouth.data.vertices):v.co.z=src.co.z*7-.035
# Upper lip smile and two tiny teeth remain naturally above opening.
curve('Smile', [(-.135,-.354,-.253),(0,-.385,-.265),(.135,-.354,-.253)],.012,lip,head)
sphere('Tiny teeth',(0,-.384,-.270),(.059,.009,.012),white,head)
# Hair cap and sculpted lavender locks, keeping eyes and brows visible.
sphere('Hair cap',(0,.095,.20),(.51,.38,.48),hair,head,36,24)
for i in range(11):
 a=2*math.pi*i/11;x=math.cos(a)*.43;y=abs(math.sin(a))*.30+.12
 o=sphere('Back curl',(x,y,-.10),(.13,.13,.36),hair if i%2 else hairlight,head);o.rotation_euler[1]=-.25*math.cos(a)
for i in range(6):
 x=-.40+i*.15
 o=sphere('Swept fringe',(x,-.20,.43-abs(x)*.20),(.13,.17,.25),hairlight if i%2 else hair,head);o.rotation_euler[1]=-.60
 curve('Silk strand',[(x-.04,-.345,.57),(x+.05,-.365,.44),(x+.10,-.318,.30)],.011,hairlight,head)
# Crown flowers and golden leaves.
for i in range(5):
 a=-.9+i*.45;x=math.sin(a)*.43;z=.61+math.cos(a)*.035
 for j in range(5):
  t=j*math.tau/5;sphere('Crown flower',(x+math.cos(t)*.055,-.13,z+math.sin(t)*.055),(.042,.022,.042),petal if i%2 else hairlight,head,14,10)
 sphere('Flower heart',(x,-.158,z),(.025,.018,.025),gold,head,12,8)
# Arms have shoulder pivots for subtle waving, with separate fingers.
for side in [-1,1]:
 arm=empty('ArmL' if side<0 else 'ArmR',(side*.25,0,1.91),body)
 elbow=(side*.18,-.02,-.26);hand=(side*.33,-.09,-.40)
 limb('Upper arm',(0,0,0),elbow,.075,skin,arm);limb('Forearm',elbow,hand,.061,skin,arm)
 sphere('Petal sleeve',(side*.03,0,-.05),(.115,.12,.14),petal,arm)
 sphere('Hand',hand,(.078,.055,.085),skin,arm)
 for j in range(4):
  start=(hand[0]+side*(j-1.5)*.025,hand[1]-.025,hand[2]-.04)
  end=(start[0]+side*.015,start[1]-.007,start[2]-.065+(abs(j-1.5)*.01));limb('Finger',start,end,.014,skin,arm)
# Wings are actual thin 3D petal meshes, vein curves and jeweled speckles.
for side in [-1,1]:
 wing=empty('WingL' if side<0 else 'WingR',(side*.16,.17,1.88),body)
 for lower in [False,True]:
  cx=side*(.54 if not lower else .43);cz=.37 if not lower else -.24
  o=sphere('Wing petal',(cx,.08,cz),(.43,.055,.70 if not lower else .38),wingmat,wing,28,16);o.rotation_euler[1]=side*(.62 if not lower else 1.0)
  coords=[]
  for j in range(25):
   a=j*math.tau/24;xx=.43*math.cos(a);zz=(.70 if not lower else .38)*math.sin(a);angle=side*(.62 if not lower else 1.0)
   coords.append((cx+xx*math.cos(angle)+zz*math.sin(angle),.015,cz-xx*math.sin(angle)+zz*math.cos(angle)))
  curve('Wing silver edge',coords,.009,wingedge,wing)
  for j in range(3):curve('Wing vein',[(0,0,0),(side*(.28+j*.07),.005,cz*.5),(cx+side*.14,.015,cz+.14*(j-1))],.006,wingedge,wing)
  for j in range(7):
   a=j*2.4;sphere('Wing starlight',(cx+math.cos(a)*.22,.012,cz+math.sin(a)*(.38 if not lower else .20)),(.018,.02,.018),glint,wing,10,8)
# Neckline and central enchanted jewel.
curve('Gold neckline',[(-.22,-.13,1.96),(0,-.22,1.81),(.22,-.13,1.96)],.015,gold,body)
sphere('Heartlight jewel',(0,-.225,1.79),(.065,.035,.09),glint,body)
# Export meshes, curves converted for portable glTF, facial shape keys retained.
bpy.ops.object.select_all(action='DESELECT')
for o in objects:
 if o.type=='CURVE':
  o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
for o in scene.objects:o.select_set(True)
for o in scene.objects:
 if o.type=='MESH' and o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks:k.value=0.0
bpy.ops.export_scene.gltf(filepath=ROOT+'hub/static/assets/models/luma.glb',export_format='GLB',use_selection=True,use_active_scene=True,export_morph=True,export_animations=False,export_cameras=False,export_lights=False)
# Preview studio is excluded from GLB.
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(.30,-7.2,3.0));cam=bpy.context.object;aim(cam,(0,0,1.75));cam.data.type='ORTHO';cam.data.ortho_scale=3.9;scene.camera=cam
for name,loc,power,size in [('Key',(-3,-4,6),550,4),('Fill',(3,-2,3),350,3),('Rim',(0,3,4),650,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1.8))
scene.render.film_transparent=True
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'assets/blender/luma.blend')
scene.render.filepath=ROOT+'assets/blender/luma-preview.png'
bpy.ops.render.render(write_still=True)
print('Luma GLB, editable Blender scene and preview exported')
