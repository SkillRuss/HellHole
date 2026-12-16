"""Create the summit as a new map derived from the traversal blockout."""
import math
import random
import unreal as u

random.seed(6140)
V = u.Vector
assets = u.EditorAssetLibrary
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
base = "/Game/HellHole/Summit/"
target = "/Game/HellHole/Maps/L_Summit"
assert not assets.does_asset_exist(target)
assert levels.new_level_from_template(target, "/Game/HellHole/Maps/L_Crust01")
tools = u.AssetToolsHelpers.get_asset_tools()
colors = dict(Ice=(.67,.78,.86), Slate=(.085,.124,.167), Rock=(.18,.22,.27),
              Charcoal=(.024,.032,.043), Brass=(.95,.36,.04), Canvas=(.84,.105,.018),
              Pine=(.085,.19,.19), Timber=(.24,.105,.047), Flame=(1,.53,.025))
materials = {}
for name, rgb in colors.items():
    path = base+"MI_"+name
    mat = u.load_asset(path) if assets.does_asset_exist(path) else None
    if not mat:
        mat = tools.create_asset("MI_"+name, base.rstrip("/"), u.MaterialInstanceConstant,
                                 u.MaterialInstanceConstantFactoryNew())
        u.MaterialEditingLibrary.set_material_instance_parent(mat, u.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
        assert u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mat, "Color", u.LinearColor(*rgb,1))
        assert assets.save_loaded_asset(mat, False)
    materials[name] = mat


def paint(a, color):
    a.static_mesh_component.set_material(0, materials[color])


def place(cls, label, pos, rot=(0,0,0)):
    a = actors.spawn_actor_from_class(cls, V(*pos), u.Rotator(roll=rot[0],pitch=rot[1],yaw=rot[2]))
    a.set_actor_label(label)
    a.set_folder_path(zone)
    return a


def part(label, pos, size, color, shape="Cube", rot=(0,0,0), block=True):
    a = place(u.StaticMeshActor, label, pos, rot)
    m = a.static_mesh_component
    m.set_static_mesh(u.load_asset("/Engine/BasicShapes/"+shape) if isinstance(shape,str) else shape)
    m.set_collision_profile_name("BlockAll" if block else "NoCollision")
    a.set_actor_scale3d(V(*(v/100 for v in size)))
    paint(a,color)
    return a


def light(pos, power, radius):
    l = place(u.PointLight,"Lantern",pos).get_component_by_class(u.PointLightComponent)
    l.set_mobility(u.ComponentMobility.MOVABLE)
    l.set_light_color(u.LinearColor(1,.24,.04,1))
    l.set_attenuation_radius(radius)
    l.set_intensity(power/170)


for a in actors.get_all_level_actors():
    label = a.get_actor_label()
    if label.startswith(("Rear wall","Station","Barrier","Cap","Lining")):
        actors.destroy_actor(a)
    elif isinstance(a,u.PointLight):
        component = a.get_component_by_class(u.PointLightComponent)
        component.set_intensity(component.get_editor_property("intensity")/220)
    elif isinstance(a,u.DirectionalLight):
        a.set_actor_rotation(u.Rotator(pitch=-16,yaw=-47),False)
        a.light_component.set_light_color(u.LinearColor(1,.72,.49,1))
        a.light_component.set_intensity(6)
    elif isinstance(a,u.StaticMeshActor):
        paint(a, "Brass" if label.startswith(("Motor collar","Rig foot","Rib")) else
              "Charcoal" if label.startswith(("Rig support","Hoist","Shaft guard","Drill motor")) else
              "Rock" if label.startswith(("Basalt","Outcrop","Rock wall")) else "Slate")

zone = "00 Arrival"
cam = place(u.CameraActor, "Summit overlook", (-5240,-1510,1720), (0,-15,8))
cam.camera_component.set_field_of_view(72)
cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
cam.set_editor_property("auto_activate_for_player",u.AutoReceiveInput.PLAYER0)
sky = place(u.SkyLight, "Alpine sky", (0,0,2200)).light_component
sky.set_mobility(u.ComponentMobility.MOVABLE)
sky.set_intensity(1.45)
fog = place(u.ExponentialHeightFog,"Valley haze",(0,0,-3000)).get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_editor_property("fog_density",.022)
fog.set_editor_property("fog_height_falloff",.17)
fog.set_editor_property("start_distance",4900)

zone = "04 Alpine range"
# A ragged skirt below the deck and two interleaved rings of snowy ridgelines.
verts, faces = [[],[]], [[],[]]


def peak(cx,cy,top,radius,height,mesa=False):
    count = 36 if mesa else 17
    previous = []
    ridges = [random.uniform(.69,1.22) for _ in range(count)]
    for j in range(9):
        t = j/8
        row = []
        for i in range(count):
            angle = 2*math.pi*i/count
            r = radius*(.24+.76*t if mesa else t**1.24)*ridges[i]*random.uniform(.91,1.09)
            z = top-height*t + (random.uniform(-.047,.047)*height if j else 0)
            if mesa:
                dx,dy = math.cos(angle), math.sin(angle)
                edge = min(4260/max(.001,abs(dx)),1750/max(.001,abs(dy)))
                row.append(V(cx+(edge+r*t)*dx,cy+(edge+r*t)*dy,z))
            else:
                row.append(V(cx+r*math.cos(angle)+t*radius*.13,cy+r*math.sin(angle),z))
        if previous:
            for i in range(count):
                for tri in ((previous[i-1],previous[i],row[i]), (previous[i-1],row[i],row[i-1])):
                    if j==1 and not mesa and tri[1]==previous[i]:
                        continue
                    k = int(j < (2 if mesa else 3) or (j < 5 and random.random()<.32))
                    n = len(verts[k])
                    verts[k].extend(tri)
                    faces[k].append(u.IntVector(n,n+1,n+2))
        previous = row


peak(1270,0,-170,10400,16500,True)
for i in range(38):
    angle = i*2.4
    distance = random.uniform(18500,31000) if i<17 else random.uniform(36000,52000)
    peak(distance*math.cos(angle),distance*math.sin(angle),random.uniform(1100,6700),
         distance*.52,random.uniform(15500,23500))
for k, name in enumerate(("Granite","Snowfields")):
    path = base+"SM_"+name
    if assets.does_asset_exist(path):
        mesh = u.load_asset(path)
    else:
        dyn = u.DynamicMesh()
        buf = u.GeometryScriptSimpleMeshBuffers()
        buf.vertices, buf.triangles = verts[k],faces[k]
        buf.uv0 = [u.Vector2D(v.x/1000,v.y/1000) for v in verts[k]]
        dyn.append_buffers_to_mesh(buf)
        dyn.set_per_face_normals()
        opts = u.GeometryScriptCreateNewStaticMeshAssetOptions()
        opts.enable_collision = False
        mesh, result = u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,path,opts)
        assert mesh and assets.save_loaded_asset(mesh,False)
    part(name,(0,0,0),(100,100,100),"Ice" if k else "Rock",mesh,block=False)

zone = "01 Summit"
part("Snow shelf",(-1560,0,-104),(3110,3900,200),"Ice")
part("Cave snowfield",(4010,0,154),(3200,3500,20),"Ice")
for i in range(17):
    part("Back ridge",(random.randint(2740,5440),random.randint(-1450,1450),360),
         (1100,1000,random.randint(490,1380)),"Ice" if i%3 else "Rock",
         "Cube",(random.randint(-38,38),random.randint(-30,30),i*29),False)
part("Rear rail",(-3000,0,80),(25,3810,160),"Slate")
for s in (-1,1):
    part("Spur",(1200,s*1120,-720),(2400,1440,1440),"Rock")
    part("Drift",(1200,s*1120,-4),(2400,1440,18),"Ice")
    part("Side rail",(-1500,s*1870,68),(3050,20,140),"Slate")
    part("Forward rail",(-45,s*1150,70),(28,1480,140),"Slate")
    for i in range(13):
        part("Crag",(-3040+i*455,s*random.randint(1900,2250),-235),
             (690,770,random.randint(380,860)),"Ice" if i%3 else "Rock","Sphere",
             (random.randint(-25,25),12,28),False)
    for i in range(7):
        part("Edge post",(-2950+i*480,s*1840,86),(34,34,178),"Brass")
    for i in range(4):
        part("Safety stripe",(-530+i*65,s*330,180),(36,96,18),"Brass",rot=(0,0,0),block=False)
    # A-frame tents facing the central aisle.
    for side in (-1,1):
        part("Flysheet",(-1350+side*126,s*1040,152),(405,640,13),
             "Canvas" if s>0 else "Pine",rot=(0,-side*50,0))
        part("Guy rail",(-1350+side*253,s*1040,12),(22,670,24),"Charcoal")
    part("Ridge pole",(-1350,s*1040,307),(22,682,22),"Brass")
    part("Bedroll",(-1350,s*1060,21),(220,440,38),"Timber")
    light((-1350,s*875,128),1450,580)
    for i in range(3):
        px,py = -840+i%2*132,s*(925+i//2*146)
        part("Supply chest",(px,py,54),(122,130,108),"Pine")
        for offset in (-40,40):
            part("Tie down",(px+offset,py,55),(12,134,112),"Brass")
    for i in range(3):
        part("Hoist band",(-450,s*330,340+i*225),(104,104,35),"Canvas")
for i in range(11):
    part("Track mark",(-1730+i*145,-202,1),(86,12,2),"Brass",block=False)
for i in range(10):
    t=i*math.pi/5
    part("Hearth",(-2260+105*math.cos(t),810+105*math.sin(t),18),(68,54,56),"Rock","Sphere")
for i in range(5):
    part("Fire",(-2260+42*math.cos(i*2),810+42*math.sin(i*2),52),(60,52,95+i*14),
         "Flame" if i%2 else "Canvas","Cone",(i*4,10,0),False)
light((-2260,810,137),4200,840)
part("Radio mast",(-2420,-1210,445),(21,21,890),"Charcoal","Cylinder")
for z in (560,705,850):
    part("Signal band",(-2420,-1210,z),(32,32,60),"Canvas","Cylinder")
part("Windsock",(-2420,-1330,862),(22,240,78),"Canvas",rot=(9,0,0))
for dy in (0,85):
    part("Windsock stripe",(-2420,-1300-dy,868-dy*.16),(24,34,80),"Ice",rot=(9,0,0))
for i in range(4):
    part("Equipment",(-2450+i*162,-990,75),(148,165,150),"Pine")
    part("Case lid",(-2450+i*162,-990,153),(156,173,19),"Brass")
part("Bore roof",(1500,0,-175),(1800,800,105),"Rock",rot=(0,-26.565,0))
part("Shaft cover",(1500,0,210),(1800,805,490),"Slate")
part("Snow cap",(1500,0,459),(1800,805,23),"Ice")
assert levels.save_current_level()
u.log("SUMMIT_MAP_OK")
