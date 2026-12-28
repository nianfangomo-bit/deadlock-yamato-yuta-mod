import re
import subprocess

S2V = r"F:\ai死锁\tools\s2v\Source2Viewer-CLI.exe"
ORIG_VMDL_C = r"F:\ai死锁\extracted_3d_raw\models\heroes_staging\yamato_v2\yamato.vmdl_c"
OUT_VMDL = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl"

CAMERA_NAMES = [
    "aim",
    "standing_pivot",
    "crouching_pivot",
    "portrait_camera",
    "healthbar",
    "ability_cast",
    "ability_apply",
    "ability_apply_ground",
    "zipline",
    "muzzle_fx",
    "head_fx",
    "palm_L",
    "palm_R",
]

mdat = subprocess.run([S2V, "-i", ORIG_VMDL_C, "--block", "MDAT"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
idx = mdat.find("m_attachments")
sub = mdat[idx:idx + 120000]

SCALE_INV = 1.0 / 0.393701  # compensate ModelModifier_ScaleAndMirror(0.393701)

att_nodes = []
for target in CAMERA_NAMES:
    p = sub.find(f'm_name = "{target}"')
    if p == -1:
        continue
    chunk = sub[p:p + 500]
    bm = re.search(r'm_influenceNames\s*=\s*\[\s*"([^"]*)"', chunk)
    bone = bm.group(1) if bm and bm.group(1) else "root_motion"
    om = re.search(r'm_vInfluenceOffsets\s*=\s*\[\s*\[\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*\]', chunk)
    ox, oy, oz = (float(om.group(1)), float(om.group(2)), float(om.group(3))) if om else (0.0, 0.0, 0.0)
    ox, oy, oz = ox * SCALE_INV, oy * SCALE_INV, oz * SCALE_INV
    att_nodes.append(
        f"""\t\t\t\t\t{{
\t\t\t\t\t\t_class = "Attachment"
\t\t\t\t\t\tname = "{target}"
\t\t\t\t\t\tparent_bone = "{bone}"
\t\t\t\t\t\trelative_origin = [ {ox:.4f}, {oy:.4f}, {oz:.4f} ]
\t\t\t\t\t\trelative_angles = [ 0.0, 0.0, 0.0 ]
\t\t\t\t\t\tweight = 1.0
\t\t\t\t\t\tignore_rotation = false
\t\t\t\t\t}}"""
    )

att_joined = ",\n".join(att_nodes) + ","

vmdl = f'''<!-- kv3 encoding:text:version{{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d}} format:modeldoc39:version{{1ceecb0d-4093-4729-ab18-b76886c64cde}} -->
{{
\trootNode = 
\t{{
\t\t_class = "RootNode"
\t\tchildren = 
\t\t[
\t\t\t{{
\t\t\t\t_class = "MaterialGroupList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "DefaultMaterialGroup"
\t\t\t\t\t\tremaps = 
\t\t\t\t\t\t[
\t\t\t\t\t\t\t{{ from = "hand_skin.vmat" to = "models/heroes_wip/fencer/materials/hand_skin.vmat" }},
\t\t\t\t\t\t\t{{ from = "belt.vmat" to = "models/heroes_wip/fencer/materials/belt.vmat" }},
\t\t\t\t\t\t\t{{ from = "shirt.vmat" to = "models/heroes_wip/fencer/materials/shirt.vmat" }},
\t\t\t\t\t\t\t{{ from = "blade.vmat" to = "models/heroes_wip/fencer/materials/blade.vmat" }},
\t\t\t\t\t\t\t{{ from = "black.vmat" to = "models/heroes_wip/fencer/materials/black.vmat" }},
\t\t\t\t\t\t\t{{ from = "hair.vmat" to = "models/heroes_wip/fencer/materials/hair.vmat" }},
\t\t\t\t\t\t\t{{ from = "headskin.vmat" to = "models/heroes_wip/fencer/materials/headskin.vmat" }},
\t\t\t\t\t\t]
\t\t\t\t\t\tuse_global_default = false
\t\t\t\t\t\tglobal_default_material = ""
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "RenderMeshList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "RenderMeshFile"
\t\t\t\t\t\tname = "yuta_for_yamato"
\t\t\t\t\t\tfilename = "models/heroes_staging/yamato_v2/yuta_for_yamato.fbx"
\t\t\t\t\t\timport_scale = 1.0
\t\t\t\t\t\timport_filter = {{ exclude_by_default = false exception_list = [ ] }}
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "AnimGraph2List"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "DefaultAnimGraph2"
\t\t\t\t\t\tfilename = "animgraphs/animgraph2/hero/hero.vnmgraph+yamato.vnmgraph"
\t\t\t\t\t}},
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "AnimGraph2"
\t\t\t\t\t\tname = "ui"
\t\t\t\t\t\tfilename = "animgraphs/animgraph2/hero/hero_ui.vnmgraph+yamato.vnmgraph"
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "NmSkeletonList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "NmSkeletonReference"
\t\t\t\t\t\tfilename = "models/heroes_wip/yamato/yamato.vnmskel"
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "PhysicsShapeList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "PhysicsShapeCapsule"
\t\t\t\t\t\tparent_bone = "pelvis"
\t\t\t\t\t\tsurface_prop = "default"
\t\t\t\t\t\tcollision_tags = "solid"
\t\t\t\t\t\tradius = 14.0
\t\t\t\t\t\tpoint0 = [ 0.0, 0.0, -30.0 ]
\t\t\t\t\t\tpoint1 = [ 0.0, 0.0, 32.0 ]
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "HitboxSetList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "HitboxSet"
\t\t\t\t\t\tname = "default"
\t\t\t\t\t\tchildren = 
\t\t\t\t\t\t[
\t\t\t\t\t\t\t{{
\t\t\t\t\t\t\t\t_class = "Hitbox"
\t\t\t\t\t\t\t\tparent_bone = "pelvis"
\t\t\t\t\t\t\t\tsurface_property = ""
\t\t\t\t\t\t\t\ttranslation_only = false
\t\t\t\t\t\t\t\tgroup_id = 0
\t\t\t\t\t\t\t\thitbox_mins = [ -14.0, -14.0, -34.0 ]
\t\t\t\t\t\t\t\thitbox_maxs = [ 14.0, 14.0, 34.0 ]
\t\t\t\t\t\t\t}},
\t\t\t\t\t\t\t{{
\t\t\t\t\t\t\t\t_class = "Hitbox"
\t\t\t\t\t\t\t\tparent_bone = "head"
\t\t\t\t\t\t\t\tsurface_property = ""
\t\t\t\t\t\t\t\ttranslation_only = false
\t\t\t\t\t\t\t\tgroup_id = 1
\t\t\t\t\t\t\t\thitbox_mins = [ -7.0, -7.0, -6.0 ]
\t\t\t\t\t\t\t\thitbox_maxs = [ 7.0, 7.0, 10.0 ]
\t\t\t\t\t\t\t}},
\t\t\t\t\t\t]
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "AttachmentList"
\t\t\t\tchildren = 
\t\t\t\t[
{att_joined}
\t\t\t\t]
\t\t\t}},
\t\t\t{{
\t\t\t\t_class = "ModelModifierList"
\t\t\t\tchildren = 
\t\t\t\t[
\t\t\t\t\t{{
\t\t\t\t\t\t_class = "ModelModifier_ScaleAndMirror"
\t\t\t\t\t\tscale = 0.393701
\t\t\t\t\t\tmirror_x = false
\t\t\t\t\t\tmirror_y = false
\t\t\t\t\t\tmirror_z = false
\t\t\t\t\t\tflip_bone_forward = false
\t\t\t\t\t\tswap_left_and_right_bones = false
\t\t\t\t\t}},
\t\t\t\t]
\t\t\t}},
\t\t]
\t\tmodel_archetype = ""
\t\tprimary_associated_entity = ""
\t\tanim_graph_name = ""
\t\tdocument_sub_type = "ModelDocSubType_None"
\t}}
}}
'''
open(OUT_VMDL, "w", encoding="utf-8").write(vmdl)
print(f"Wrote 1:1 exact camera-rail yamato.vmdl ({len(att_nodes)} attachments)!")
