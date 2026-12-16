import unreal as u
b = u.BlueprintEditorLibrary
assets = u.EditorAssetLibrary
base = "/Game/HellHole/Summit/"
mode = b.create_blueprint_asset_with_parent(base+"BP_FoundryMode",
    assets.load_blueprint_class("/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode"))
assert b.compile_blueprint(mode)
defaults = u.get_default_object(mode.generated_class())
defaults.set_editor_property("hud_class", assets.load_blueprint_class(base+"BP_FoundryHUD"))
for key in ("default_pawn_class", "hud_class", "player_controller_class"):
    u.log("SUMMIT_CLASS "+str(defaults.get_editor_property(key)))
assert assets.save_loaded_asset(mode, False)
