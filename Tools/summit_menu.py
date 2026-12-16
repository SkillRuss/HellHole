"""Build native HUD and game mode Blueprints. No Python needed at runtime."""
import unreal as u
from pathlib import Path

labels = Path(__file__).with_name("labels.txt").read_text().splitlines()

b = u.BlueprintEditorLibrary
assets = u.EditorAssetLibrary
base = "/Game/HellHole/Summit/"
profile = assets.load_blueprint_class(base+"BP_CampSave")
save_class = profile.get_path_name()
owner = base+"BP_CampSave"
mix = base+"SM_CampMix.SM_CampMix"
prefs = "HellHolePreferences"
slot = "HellHoleCheckpoint"
bp = b.create_blueprint_asset_with_parent(base+"BP_FoundryHUD", u.HUD)
assert bp
for name in ("Started","HasSave","Busy"):
    assert b.add_member_variable(bp, name, b.get_basic_type_by_name("bool"))
for name, kind in (("Page","int"),("Notice","string")):
    assert b.add_member_variable(bp,name,b.get_basic_type_by_name(kind))
assert b.add_member_variable(bp,"Prefs",b.get_object_reference_type(profile))
assert b.add_member_variable(bp,"Overlook",b.get_object_reference_type(u.CameraActor))
assert b.add_member_variable(bp,"FlightOrigin",b.get_struct_type(u.Vector.static_struct()))
assert b.add_member_variable(bp,"FlightRotation",b.get_struct_type(u.Rotator.static_struct()))
assert b.add_member_variable(bp,"FlightTime",b.get_basic_type_by_name("double"))
b.compile_blueprint(bp)
graph = b.find_event_graph(bp)


def out(n, name="ReturnValue"):
    pin = b.find_output_pin(n, name)
    assert pin.is_valid(), (b.get_node_reference(n), name, [str(p.get_pin_name()) for p in b.list_output_pins(n)])
    return pin


def node(ref, x, y, **inputs):
    create = b.create_entry_point if ref.startswith("entry ") else b.create_node_from_reference
    n = create(graph, ref, u.Vector2D(x, y))
    assert n, ref
    for key, value in inputs.items():
        pin = b.find_input_pin(n, key)
        assert pin.is_valid(), (ref, key, [str(p.get_pin_name()) for p in b.list_input_pins(n)])
        if isinstance(value, u.BlueprintGraphPin):
            assert pin.try_create_connection(value), (ref, key, value.get_pin_name())
        else:
            assert pin.set_pin_value(str(value)), (ref, key, value)
    return n


def start(event, row, output="then"):
    global x, y, flow
    x, y = 360, row
    e = node("entry "+event, 0, row)
    flow = out(e, output)
    return e


def step(ref, **inputs):
    global x, flow
    n = node(ref, x, y, execute=flow, **inputs)
    x += 440
    flow = out(n, "then")
    return n


def controller():
    return out(node("GameplayStatics.GetPlayerController", x, y+420))


def player():
    return out(node("GameplayStatics.GetPlayerPawn", x, y+600))


def get(key, source=None):
    if source is None:
        return out(node("self."+key,x,y+310),key)
    return out(node(owner+"."+key,x,y+500,self=source),key)


def put(key, val, source=None):
    if source is None:
        return step("set self."+key, **{key:val})
    return step("set "+owner+"."+key,self=source,**{key:val})


def pref(key):
    return get(key,get("Prefs"))


def calc(fn, **values):
    return out(node("KismetMathLibrary."+fn,x,y+780,**values))


def choose(condition, yes, no, kind="String"):
    return calc("Select"+kind, bPickA=condition,A=yes,B=no)


def page(n):
    return calc("EqualEqual_IntInt",A=get("Page"),B=n)


def branch(test, yes=True):
    global flow
    condition = step("|IfThenElse", Condition=test)
    flow = out(condition, "then" if yes else "else")
    return out(condition, "else" if yes else "then")


def resume(pin, row, col=480):
    global flow, x, y
    flow, x, y = pin, col, row


def cast_save(obj):
    n = step("cast "+save_class,Object=out(obj))
    return out(n,"AsBP Camp Save"),out(n,"CastFailed")


def apply():
    for key,yes,no in (("NoBlur","r.MotionBlurQuality 0","r.MotionBlurQuality 4"),
                       ("Performance","r.ScreenPercentage 75","r.ScreenPercentage 100"),
                       ("SyncFrames","r.VSync 1","r.VSync 0"),
                       ("LimitFPS","t.MaxFPS 60","t.MaxFPS 0")):
        step("KismetSystemLibrary.ExecuteConsoleCommand",Command=choose(pref(key),yes,no))
    volume = choose(pref("HalfVolume"),0.5,1.0,"Float")
    step("GameplayStatics.SetSoundMixClassOverride",InSoundMixModifier=mix,
         InSoundClass="/Engine/EngineSounds/Master.Master", Volume=choose(pref("Muted"),0,volume,"Float"),
         FadeInTime=0.05,bApplyToChildren=True)


def cursor(show):
    step("set PlayerController.bShowMouseCursor", self=controller(), bShowMouseCursor=show)
    step("set PlayerController.bEnableClickEvents", self=controller(), bEnableClickEvents=show)
    if show:
        step("WidgetBlueprintLibrary.SetInputMode_GameAndUIEx", PlayerController=controller(),
             bHideCursorDuringCapture=False)
    else:
        step("WidgetBlueprintLibrary.SetInputMode_GameOnly",PlayerController=controller(),bFlushInput=True)


def lens(actor):
    return out(node("Actor.GetComponentByClass",x,y+1200,self=actor,ComponentClass="/Script/Engine.CameraComponent"))


start("Custom|ApplyOptions", -6000)
apply()
start("Custom|ResumeCamp", -4500)
put("Page",5)
put("Busy",False)
cursor(False)
step("Controller.ResetIgnoreLookInput",self=controller())
step("Actor.EnableInput",self=player(),PlayerController=controller())
start("Custom|EnterCamp", -3000)
branch(page(0))
put("Started", True)
put("Busy",True)
put("Page",5)
cursor(False)
step("Controller.SetIgnoreLookInput", self=controller(), bNewLookInput=True)
put("FlightOrigin",out(node("Actor.K2_GetActorLocation",x,y+700,self=get("Overlook"))))
put("FlightRotation",out(node("Actor.K2_GetActorRotation",x,y+700,self=get("Overlook"))))
assert b.compile_blueprint(bp)

# Move only the world camera. Blending directly into the pawn interpolates the
# first-person mesh projection while it is still visible from outside.
tick = start("self.ReceiveTick",-10500)
branch(get("Busy"))
elapsed = calc("Add_DoubleDouble",A=get("FlightTime"),B=out(tick,"DeltaSeconds"))
put("FlightTime",elapsed)
t = calc("FClamp",Value=calc("Multiply_DoubleDouble",A=get("FlightTime"),B=1/3.2),Min=0,Max=1)
alpha = calc("FInterpEaseInOut",A=0,B=1,Alpha=t,Exponent=2.4)
eyes = lens(player())
dest = out(node("SceneComponent.K2_GetComponentLocation",x,y+1500,self=eyes))
direction = out(node("SceneComponent.K2_GetComponentRotation",x,y+1850,self=eyes))
pos = calc("VLerp", A=get("FlightOrigin"), B=dest, Alpha=alpha)
# Arc above the shoulder so the mannequin leaves the frame before the handoff.
arc = calc("Multiply_DoubleDouble",A=alpha,B=calc("Subtract_DoubleDouble",B=alpha,A=1.0))
lift = calc("MakeVector",Z=calc("Multiply_DoubleDouble",A=arc,B=1560))
pos = calc("Add_VectorVector",A=pos,B=lift)
rot = calc("RLerp", A=get("FlightRotation"), B=direction, Alpha=alpha, bShortestPath=True)
step("Actor.K2_SetActorLocationAndRotation",self=get("Overlook"),NewLocation=pos,NewRotation=rot,bTeleport=True)
end_fov = out(node("CameraComponent.FieldOfView",x,y+1510,self=eyes),"FieldOfView")
step("CameraComponent.SetFieldOfView", self=lens(get("Overlook")),
     InFieldOfView=calc("Lerp",A=72,B=end_fov,Alpha=alpha))
branch(calc("GreaterEqual_DoubleDouble",A=get("FlightTime"),B=2.38))
step("Actor.SetActorHiddenInGame",self=player(),bNewHidden=True)
branch(calc("GreaterEqual_DoubleDouble",A=get("FlightTime"),B=3.2))
step("PlayerController.SetViewTargetWithBlend",self=controller(),NewViewTarget=player())
step("Actor.SetActorHiddenInGame",self=player(),bNewHidden=False)
step("self.ResumeCamp")

start("Custom|OptionsToggle",-1500)
branch(get("Busy"),False)
close = branch(page(5))
put("Page",1)
put("Notice","")
step("Actor.DisableInput",self=player(),PlayerController=controller())
step("Controller.SetIgnoreLookInput",self=controller(),bNewLookInput=True)
cursor(True)
resume(close,-1500,5200)
main = branch(get("Started"))
step("self.ResumeCamp")
resume(main,-1500,6900)
put("Page",0)
assert b.compile_blueprint(bp)


start("self.ReceiveBeginPlay", 0)
camera = step("GameplayStatics.GetActorOfClass", ActorClass="/Script/Engine.CameraActor")
put("Overlook",out(camera))
step("PlayerController.SetViewTargetWithBlend", self=controller(), NewViewTarget=out(camera))
step("Actor.DisableInput", self=player(), PlayerController=controller())
step("Actor.EnableInput", PlayerController=controller())
cursor(True)
step("GameplayStatics.PushSoundMixModifier",InSoundMixModifier=mix)
put("HasSave",out(step("GameplayStatics.DoesSaveGameExist",SlotName=slot)))
fresh,_ = cast_save(step("GameplayStatics.CreateSaveGameObject",SaveGameClass=save_class))
put("Prefs",fresh)
no_file = branch(out(step("GameplayStatics.DoesSaveGameExist",SlotName=prefs)))
stored,bad_file = cast_save(step("GameplayStatics.LoadGameFromSlot",SlotName=prefs))
put("Prefs",stored)
step("self.ApplyOptions")
for idx,pin in enumerate([no_file,bad_file]):
    resume(pin,1300,5800+idx*700)
    step("self.ApplyOptions")

start("Key|Enter", 1300, "Pressed")
step("self.EnterCamp")
for i,key in enumerate(("Escape","P")):
    start("Key|"+key,1800+i*500,"Pressed")
    step("self.OptionsToggle")

click = start("self.ReceiveHitBoxClick",3500)
box = out(click,"BoxName")
next_action = flow
row = 3500


def action(name):
    global next_action,row
    resume(next_action,row)
    next_action = branch(calc("EqualEqual_NameName",A=box,B=name))
    row += 1250


action("Play")
step("self.EnterCamp")
action("Back")
step("self.OptionsToggle")
action("Main")
step("GameplayStatics.OpenLevel",LevelName="/Game/HellHole/Maps/L_Summit")
tabs = ("Video","Sound","Interface","Save")
for i,label in enumerate(tabs):
    action(label)
    put("Notice","")
    put("Page",i+1)
options = [
    ("Performance","Render scale","75%","100%"),
    ("NoBlur","Motion blur","OFF","ON"),
    ("SyncFrames","Vertical sync","ON","OFF"),
    ("LimitFPS","Frame limit","60 FPS","UNLIMITED"),
    ("HalfVolume","Master volume","50%","100%"),
    ("Muted","Mute all","ON","OFF"),
    ("LightTheme","Dark mode","OFF","ON")]
start("Custom|StoreOptions",row+15000)
step("self.ApplyOptions")
saved=out(step("GameplayStatics.SaveGameToSlot",SaveGameObject=get("Prefs"),SlotName=prefs))
put("Notice",choose(saved,"Settings saved","Could not save settings"))
assert b.compile_blueprint(bp)
for key,*_ in options:
    action(key)
    put(key,calc("Not_PreBool",A=pref(key)),get("Prefs"))
    step("self.StoreOptions")
action("Preview")
step("GameplayStatics.PlaySound2D", Sound="/Engine/EngineSounds/1kSineTonePing.1kSineTonePing",VolumeMultiplier=.15)
action("Write")
branch(get("Started"))
checkpoint,_=cast_save(step("GameplayStatics.CreateSaveGameObject",SaveGameClass=save_class))
put("CampPosition",out(node("Actor.K2_GetActorLocation",x,y+250,self=player())),checkpoint)
put("CampView",out(node("Controller.GetControlRotation",x,y+250,self=controller())),checkpoint)
success=out(step("GameplayStatics.SaveGameToSlot",SaveGameObject=checkpoint,SlotName=slot))
put("Notice",choose(success,"Checkpoint saved","Could not save checkpoint"))
branch(success)
put("HasSave",True)
action("Read")
branch(get("HasSave"))
checkpoint,failed=cast_save(step("GameplayStatics.LoadGameFromSlot",SlotName=slot))
move=out(node("Pawn.GetMovementComponent",x,y+260,self=player()))
step("MovementComponent.StopMovementImmediately",self=move)
step("Actor.K2_SetActorLocation", self=player(),NewLocation=get("CampPosition",checkpoint),bTeleport=True)
step("Controller.SetControlRotation",self=controller(),NewRotation=get("CampView",checkpoint))
step("PlayerController.SetViewTargetWithBlend",self=controller(),NewViewTarget=player())
put("Started",True)
step("self.ResumeCamp")
resume(failed,row)
put("Notice","Checkpoint unavailable")

draw = start("self.ReceiveDrawHUD", 37000)
branch(page(5),False)
height = out(node("KismetMathLibrary.Conv_IntToDouble", 240, y+520, InInt=out(draw, "SizeY")))


def unit(v, row):
    mul = node("KismetMathLibrary.Multiply_DoubleDouble", x, y+400+row*180,
               A=height, B=v/1080)
    return out(mul)


def rect(left, top, width, h, color):
    step("HUD.DrawRect", RectColor=color, ScreenX=unit(left, 0), ScreenY=unit(top, 1),
         ScreenW=unit(width, 2), ScreenH=unit(h, 3))


def image(name,left,top,w,h,u0=0,v0=0,uw=1,vh=1,**kwargs):
    step("HUD.DrawTexture",Texture=base+"Foundry/"+name+"."+name,
         ScreenX=unit(left,0),ScreenY=unit(top,1),ScreenW=unit(w,2),ScreenH=unit(h,3),
         TextureU=u0,TextureV=v0,TextureUWidth=uw,TextureVHeight=vh,**kwargs)


def line(label):
    return labels.index(label)*96/4096


def alt(cond,first,second):
    return choose(cond,line(first),line(second),"Float")


def text(label, top, scale, color, left=100):
    v = line(label) if isinstance(label,str) else label
    image("T_Type",left,top,2048*scale/5,96*scale/5,v0=v,vh=96/4096,TintColor=color)


gold = "(R=1,G=0.35,B=0.045,A=1)"
white = "(R=1,G=0.96,B=0.85,A=1)"
ink = "(R=0.009,G=0.014,B=0.023,A=1)"
light = pref("LightTheme")
theme = choose(light,0.5,0,"Float")
tile = choose(light,"(R=0.68,G=0.73,B=0.77,A=1)","(R=0.035,G=0.05,B=0.07,A=1)","Color")
fg = choose(light,ink,white,"Color")
accent = choose(light,"(R=0.36,G=0.055,B=0.005,A=1)",gold,"Color")


def hit(name,left,top,w,h):
    pos = calc("MakeVector2D",X=unit(left,3),Y=unit(top,4))
    size = calc("MakeVector2D",X=unit(w,5),Y=unit(h,6))
    step("HUD.AddHitBox", Position=pos, Size=size, InName=name, bConsumesInput=True)


def button(key,label,left,top,w,primary=False):
    rect(left,top,w,70,gold if primary else tile)
    text(label,top+17,2.05,ink if primary else fg,left+22)
    hit(key,left,top,w,70)


settings = branch(page(0))
image("T_Foundry",54,166,624,748,u0=theme,uw=.5)
for i,key in enumerate(("Play","Video","Save")):
    hit(key,107,468+103*i,506,86)

resume(settings,39400)
image("T_Control",46,96,1024,896,u0=theme,uw=.5)
for i,label in enumerate(tabs):
    left=110+222*i
    selected = page(i+1)
    rect(left,315,211,67,choose(selected,gold,tile,"Color"))
    text("SAVE / LOAD" if i==3 else label.upper(),333,1.84,choose(selected,ink,fg,"Color"),left+20)
    hit(label,left,315,211,67)
notice=40*96/4096
for msg in labels[29:]:
    match=out(node("KismetStringLibrary.EqualEqual_StrStr",x,y+1400,A=get("Notice"),B=msg))
    notice=choose(match,line(msg),notice,"Float")
text(notice,766,1.7,accent,110)
button("Back",alt(get("Started"),"RESUME","BACK TO MAIN MENU"),110,830,435,True)
main_only = branch(get("Started"))
button("Main","MAIN MENU",555,830,432)
# Both footer paths feed the same tab content.
join=flow
resume(main_only,41600)
for tab,items in enumerate((options[:4],options[4:6],options[6:]),1):
    test = page(tab)
    if tab==1:
        check=step("|IfThenElse",Condition=test)
        assert b.find_input_pin(check,"execute").try_create_connection(join)
        other=out(check,"else")
    else:
        other=branch(test)
    for i,(key,label,yes,no) in enumerate(items):
        top=415+i*83
        rect(110,top,877,71,tile)
        text(label,top+16,2,fg,133)
        text(alt(pref(key),yes,no),top+18,1.9,accent,731)
        hit(key,110,top,877,71)
    if tab==2:
        button("Preview","TEST SOUND",110,600,435)
    if tab==3:
        text("In game:  P  /  ESC   opens settings",535,1.7,fg,110)
    resume(other,41600+2200*tab)
text(alt(get("HasSave"),"SLOT 01    /    SUMMIT CAMP","SLOT 01    /    EMPTY"),431,2,fg,110)
text(alt(get("Started"),"Saving replaces the current checkpoint.","Start playing to save your position."),490,1.65,fg,110)
not_playing=branch(get("Started"))
button("Write","SAVE GAME",110,587,435)
after_write=flow
resume(not_playing,50800)
check=step("|IfThenElse",Condition=get("HasSave"))
assert b.find_input_pin(check,"execute").try_create_connection(after_write)
button("Read","LOAD GAME",555,587,432,True)
assert b.compile_blueprint(bp)
assert assets.save_loaded_asset(bp, False)
u.log("SUMMIT_MENU_OK")
