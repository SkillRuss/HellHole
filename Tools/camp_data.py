import unreal as u

b = u.BlueprintEditorLibrary
base = "/Game/HellHole/Summit/"
assets = u.EditorAssetLibrary
data = base + "BP_CampSave"
if not assets.does_asset_exist(data):
    save = b.create_blueprint_asset_with_parent(data, u.SaveGame)
    for key in ("LightTheme", "NoBlur", "SyncFrames", "Performance", "Muted", "HalfVolume", "LimitFPS"):
        assert b.add_member_variable(save, key, b.get_basic_type_by_name("bool"))
    for key, struct in (("CampPosition", u.Vector), ("CampView", u.Rotator)):
        assert b.add_member_variable(save, key, b.get_struct_type(struct.static_struct()))
    assert b.compile_blueprint(save)
    assert assets.save_loaded_asset(save, False)
if not assets.does_asset_exist(base+"SM_CampMix"):
    mix = u.AssetToolsHelpers.get_asset_tools().create_asset("SM_CampMix",base.rstrip("/"),u.SoundMix,u.SoundMixFactory())
    assert assets.save_loaded_asset(mix, False)
