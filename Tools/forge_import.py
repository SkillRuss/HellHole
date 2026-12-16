"""Import the generated plates as non-streaming UI textures."""
from pathlib import Path
import unreal as u

folder = "/Game/HellHole/Summit/Foundry"
for name in ("T_Foundry","T_Control","T_Type"):
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(Path(__file__).with_name(name+".png")),
                                    destination_path=folder,replace_existing=True,
                                    automated=True,save=False))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = u.load_asset(folder+"/"+name)
    assert tex
    tex.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
        lod_group=u.TextureGroup.TEXTUREGROUP_UI,never_stream=True,
        mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        filter=u.TextureFilter.TF_BILINEAR, srgb=True))
    assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
    u.log("SUMMIT_TEXTURE "+name)
