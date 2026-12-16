"""Generate the first HellHole traversal map via Unreal's PythonScript commandlet."""
import math
import unreal as u

path = "/Game/HellHole/Maps/L_Crust01"
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
V = u.Vector
if u.EditorAssetLibrary.does_asset_exist(path):
    raise RuntimeError("Map already exists; choose a new path to preserve edits.")
if not levels.new_level(path):
    raise RuntimeError("Cannot create level")

meshes = {s: u.load_asset("/Engine/BasicShapes/" + s) for s in ("Cube", "Cylinder", "Cone")}


def spawn(cls, name, pos, folder, pitch=0, yaw=0):
    obj = actors.spawn_actor_from_class(cls, V(*pos), u.Rotator(pitch=pitch, yaw=yaw))
    obj.set_actor_label(name)
    obj.set_folder_path(folder)
    return obj


def solid(name, pos, size, shape="Cube", **rotation):
    obj = spawn(u.StaticMeshActor, name, pos, zone, **rotation)
    mesh = obj.static_mesh_component
    mesh.set_static_mesh(meshes[shape])
    mesh.set_collision_profile_name("BlockAll")
    obj.set_actor_scale3d(V(*(d / 100 for d in size)))
    return obj


def lamp(pos, color, radius, power):
    obj = spawn(u.PointLight, "Work light", pos, zone)
    light = obj.get_component_by_class(u.PointLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_light_color(u.LinearColor(*color, 1))
    light.set_attenuation_radius(radius)
    light.set_intensity(power)


ice = (0.28, 0.65, 1)
fire = (1, 0.18, 0.035)
zone = "01 Summit"
spawn(u.PlayerStart, "Arrival", (-1650, 0, 105), zone)
solid("Camp deck", (-1000, 0, -60), (2000, 2400, 120))
solid("Rear wall", (-2050, 0, 250), (100, 2500, 500))
for side in (-1, 1):
    solid("Barrier", (-1000, side * 1200, 75), (2000, 50, 150))
    solid("Shaft guard", (-25, side * 800, 75), (50, 800, 150))
    solid("Rig support", (-450, side * 330, 510), (90, 90, 1020))
    solid("Rig foot", (-450, side * 330, 65), (200, 200, 130))
    solid("Station canopy", (-1100, side * 875, 350), (800, 550, 40))
    solid("Station back", (-1100, side * 1100, 170), (800, 60, 340))
    solid("Station bench", (-1100, side * 820, 55), (450, 140, 110))
    lamp((-1100, side * 770, 250), ice, 950, 2800)
solid("Hoist", (-450, 0, 1030), (200, 800, 100))
solid("Drill motor", (-450, 0, 810), (350, 350, 340), "Cylinder")
solid("Suspended bit", (-450, 0, 490), (320, 320, 300), "Cone", pitch=180)
for z in (650, 770, 890):
    solid("Motor collar", (-450, 0, z), (390, 390, 35), "Cylinder")
lamp((-800, 0, 460), fire, 1150, 6500)
spawn(u.SkyAtmosphere, "Atmosphere", (0, 0, 0), zone)
sun = spawn(u.DirectionalLight, "Sun", (0, 0, 1500), zone, pitch=-45, yaw=30)
sun.light_component.set_mobility(u.ComponentMobility.MOVABLE)

zone = "02 Bore"
# The ramp's top plane meets both floors exactly. Keep the pitch walkable uphill.
angle = math.atan(0.5)
solid("Access incline", (1200-50*math.sin(angle), 0, -600-50*math.cos(angle)),
      (math.hypot(2400, 1200), 800, 100), pitch=-math.degrees(angle))
for side in (-1, 1):
    solid("Lining", (1200, side * 450, 0), (2400, 100, 2800))
solid("Cap", (1200, 0, 1000), (2400, 800, 100))
for x in range(100, 2400, 460):
    z = -x/2
    for side in (-1, 1):
        solid("Rib", (x, side*375, z+210), (60, 50, 530))
    solid("Lintel", (x, 0, z+460), (60, 800, 60))
    lamp((x, 0, z+340), fire if x > 1100 else ice, 850, 3800)

zone = "03 Crust"
solid("Cavern floor", (4000, 0, -1260), (3200, 3200, 120))
solid("Ceiling", (4000, 0, 150), (3200, 3200, 300))
solid("Next breach", (5650, 0, -600), (100, 3200, 1200))
solid("Over entrance", (2450, 0, -250), (100, 800, 500))
for side in (-1, 1):
    solid("Entrance flank", (2450, side*1000, -600), (100, 1200, 1200))
    solid("Rock wall", (4000, side*1650, -600), (3200, 100, 1200))
    for i in range(7):
        solid("Basalt", (2700+i*435, side*1540, -600), (600, 420+i%3*180, 1400),
              "Cylinder", pitch=8*(-1)**i)
    for x, y, h in [(3300, 670, 1200), (4000, 950, 160), (4680, 540, 320)]:
        solid("Outcrop", (x, side*y, -1200+h/2), (360, 360, h), "Cylinder")
    lamp((4000, side*970, -700), fire, 1500, 9000)
lamp((2930, 0, -850), ice, 1250, 5600)
lamp((5280, 0, -910), fire, 1400, 9500)
if not levels.save_current_level():
    raise RuntimeError("Failed to save map")
u.log("HELLHOLE_MAP_SAVED")
