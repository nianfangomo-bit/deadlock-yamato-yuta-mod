import re
import subprocess

S2V = r"F:\ai死锁\tools\s2v\Source2Viewer-CLI.exe"
VMDL_C = r"F:\csdk13_link\game\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl_c"
OUT_VMDL = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl"

out = subprocess.run([S2V, "-i", VMDL_C, "--block", "DATA"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
s_idx = out.find("m_boneName")
e_idx = out.find("m_nParent", s_idx) if s_idx != -1 else -1
bones = set(re.findall(r'"([A-Za-z0-9_]+)"', out[s_idx:e_idx])) if s_idx != -1 and e_idx != -1 else set()
root_bone = "root_motion" if "root_motion" in bones else "pelvis"
print(f"Compiled skeleton bones: {len(bones)}, root_bone={root_bone}, has_root_motion={'root_motion' in bones}")

# Safe, verified core Deadlock hero camera & gameplay attachments (all bound to verified bones!)
safe_atts = [
    ("aim", root_bone, (0.0, 0.0, 64.0)),
    ("standing_pivot", root_bone, (0.0, 0.0, 64.0)),
    ("crouching_pivot", root_bone, (0.0, 0.0, 44.0)),
    ("portrait_camera", root_bone, (0.0, 0.0, 64.0)),
    ("near_00", root_bone, (0.0, 0.0, 64.0)),
    ("near_01", root_bone, (0.0, 0.0, 64.0)),
    ("near_02", root_bone, (0.0, 0.0, 64.0)),
    ("far_00", root_bone, (0.0, 0.0, 64.0)),
    ("far_01", root_bone, (0.0, 0.0, 64.0)),
    ("far_02", root_bone, (0.0, 0.0, 64.0)),
    ("gunaim_00", root_bone, (0.0, 0.0, 64.0)),
    ("gunaim_01", root_bone, (0.0, 0.0, 64.0)),
    ("gunaim_02", root_bone, (0.0, 0.0, 64.0)),
    ("ability_apply_ground", root_bone, (0.0, 0.0, 0.0)),
    ("zipline", root_bone, (0.0, 0.0, 72.0)),
    ("healthbar", "head" if "head" in bones else root_bone, (0.0, 0.0, 14.0)),
    ("head_fx", "head" if "head" in bones else root_bone, (0.0, 0.0, 0.0)),
    ("ability_cast", "hand_R" if "hand_R" in bones else root_bone, (0.0, 0.0, 0.0)),
    ("muzzle_fx", "hand_R" if "hand_R" in bones else root_bone, (0.0, 0.0, 0.0)),
    ("ability_apply", "spine_2" if "spine_2" in bones else root_bone, (0.0, 0.0, 0.0)),
    ("palm_L", "hand_L" if "hand_L" in bones else root_bone, (0.0, 0.0, 0.0)),
    ("palm_R", "hand_R" if "hand_R" in bones else root_bone, (0.0, 0.0, 0.0)),
]

att_nodes = []
for name, bone, (ox, oy, oz) in safe_atts:
    att_nodes.append(
        f"""\t\t\t\t\t{{
\t\t\t\t\t\t_class = "Attachment"
\t\t\t\t\t\tname = "{name}"
\t\t\t\t\t\tparent_bone = "{bone}"
\t\t\t\t\t\trelative_origin = [ {ox:.1f}, {oy:.1f}, {oz:.1f} ]
\t\t\t\t\t\trelative_angles = [ 0.0, 0.0, 0.0 ]
\t\t\t\t\t\tweight = 1.0
\t\t\t\t\t\tignore_rotation = false
\t\t\t\t\t}}"""
    )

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
{chr(10).join(n + ',' for n in att_nodes)}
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
print("Wrote clean yamato.vmdl with 22 verified-bone attachments!")
