"""Check floor continuity and player clearance along the main route."""
import unreal as u

assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level("/Game/HellHole/Maps/L_Summit")
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert len(u.GameplayStatics.get_all_actors_of_class(world, u.PlayerStart)) == 1
args = (u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], u.DrawDebugTrace.NONE, True)
for x in range(-1650, 5301, 50):
    z = -max(0, min(1200, x / 2))
    p = u.Vector(x, 0, z)
    hit = u.SystemLibrary.line_trace_single(world, p+u.Vector(0,0,30), p-u.Vector(0,0,30), *args)
    assert hit and abs(hit.to_tuple()[4].z-z) < 2, (x, hit)
    center = p + u.Vector(0, 0, 110)
    block = u.SystemLibrary.capsule_trace_single(world, center, center+u.Vector(0,0,1), 44, 96, *args)
    assert not block, (x, block)
u.log("CRUST_ROUTE_OK")
