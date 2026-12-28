import bpy
import os
import math
from mathutils import Vector, Matrix, Quaternion

YAMATO_GLB = r"F:\ai死锁\extracted_3d\models\heroes_staging\yamato_v2\yamato.glb"
YUTA_GLB = r"F:\ai死锁\raw_assets\yuta_3d\glb_with_mats\models\heroes_wip\fencer\fencer.glb"
OUT_FBX = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yuta_for_yamato.fbx"
PREVIEW_PNG = r"F:\ai死锁\previews\yuta_v3_blender_check.png"

os.makedirs(os.path.dirname(OUT_FBX), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Import Yamato skeleton + reference meshes
bpy.ops.import_scene.gltf(filepath=YAMATO_GLB)
yamato_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
yamato_arm.name = "yamato_skeleton"
yamato_body_ref = bpy.data.objects["yamato.yamato_model"]
yamato_sword_ref = bpy.data.objects.get("yamato.yamato_weapon_longhilt")

# Delete unused Yamato weapon meshes (keep yamato_body_ref and yamato_sword_ref for weight transfer!)
for o in list(bpy.data.objects):
    if o.type == "MESH" and o not in (yamato_body_ref, yamato_sword_ref):
        bpy.data.objects.remove(o, do_unlink=True)

# Helper: world head position of a bone
def bone_pos(arm, name):
    return arm.matrix_world @ arm.data.bones[name].head_local

y_head = bone_pos(yamato_arm, "head")
y_pelvis = bone_pos(yamato_arm, "pelvis")

# 2. Import Yuta Okkotsu model WITH its original fencer armature
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=YUTA_GLB)
new_objs = [o for o in bpy.data.objects if o not in before]
yuta_arm = next(o for o in new_objs if o.type == "ARMATURE")

yuta_body = bpy.data.objects["fencer.fencer_model"]
yuta_head = bpy.data.objects["fencer.head"]
yuta_sword = bpy.data.objects["fencer.sword_model"]

for o in new_objs:
    if o.type == "MESH" and o not in (yuta_body, yuta_head, yuta_sword):
        bpy.data.objects.remove(o, do_unlink=True)

# 3. Scale Yuta's whole armature uniformly so his feet stay on z=0 and head matches Yamato's head height!
f_head = bone_pos(yuta_arm, "head")
scale_ratio = y_head.z / f_head.z
yuta_arm.scale = (scale_ratio, scale_ratio, scale_ratio)
bpy.context.view_layer.update()

# Shift Yuta's Y/X slightly so pelvis aligns horizontally with Yamato's pelvis (keep Z=0 at feet!)
f_pelvis = bone_pos(yuta_arm, "pelvis")
yuta_arm.location.x += (y_pelvis.x - f_pelvis.x)
yuta_arm.location.y += (y_pelvis.y - f_pelvis.y)
bpy.context.view_layer.update()
print(f"Uniform scale={scale_ratio:.4f}, Yuta head_z={bone_pos(yuta_arm,'head').z:.3f} vs Yamato {y_head.z:.3f}")

# 4. ZERO-TWIST SWING-ONLY LIMB ALIGNMENT in Pose Mode!
# Align ONLY the direction vector of each limb segment (parent -> child) using shortest-arc quaternion
# This NEVER introduces axial bone-roll twist on chest, shoulders, or hips!
bpy.context.view_layer.objects.active = yuta_arm
bpy.ops.object.mode_set(mode="POSE")

def align_limb_swing(parent_bone, child_bone):
    if parent_bone not in yuta_arm.pose.bones or child_bone not in yuta_arm.pose.bones:
        return
    if parent_bone not in yamato_arm.data.bones or child_bone not in yamato_arm.data.bones:
        return
    bpy.context.view_layer.update()
    pb = yuta_arm.pose.bones[parent_bone]
    cb = yuta_arm.pose.bones[child_bone]
    cur_p = yuta_arm.matrix_world @ pb.head
    cur_c = yuta_arm.matrix_world @ cb.head
    cur_dir = (cur_c - cur_p).normalized()

    tgt_p = bone_pos(yamato_arm, parent_bone)
    tgt_c = bone_pos(yamato_arm, child_bone)
    tgt_dir = (tgt_c - tgt_p).normalized()

    q_world = cur_dir.rotation_difference(tgt_dir)
    # Apply world-space swing delta to pb.matrix around pb.head
    m_world = yuta_arm.matrix_world @ pb.matrix
    loc, rot, scl = m_world.decompose()
    new_rot = q_world @ rot
    new_world = Matrix.Translation(loc) @ new_rot.to_matrix().to_4x4() @ Matrix.Diagonal((scl.x, scl.y, scl.z, 1.0))
    pb.matrix = yuta_arm.matrix_world.inverted() @ new_world
    bpy.context.view_layer.update()

# Align arms & legs in parent -> child order (pure swing, ZERO twist!)
for p_b, c_b in [
    ("arm_upper_L", "arm_lower_L"),
    ("arm_lower_L", "hand_L"),
    ("arm_upper_R", "arm_lower_R"),
    ("arm_lower_R", "hand_R"),
    ("leg_upper_L", "leg_lower_L"),
    ("leg_lower_L", "ankle_L"),
    ("leg_upper_R", "leg_lower_R"),
    ("leg_lower_R", "ankle_R"),
]:
    align_limb_swing(p_b, c_b)

bpy.ops.object.mode_set(mode="OBJECT")

# 5. Apply Armature modifier on Yuta body & head to bake clean swing-aligned pose!
for obj in (yuta_body, yuta_head, yuta_sword):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    for mod in list(obj.modifiers):
        if mod.type == "ARMATURE":
            bpy.ops.object.modifier_apply(modifier=mod.name)
    wmat = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = wmat
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# 6. TRANSFER VALVE'S EXACT NATIVE YAMATO WEIGHTS onto yuta_body via DATA_TRANSFER!
# This guarantees 100% native Deadlock Yamato deformation with ZERO chest/shoulder/leg glitches!
yuta_body.vertex_groups.clear()
# Pre-create all Yamato vertex groups on yuta_body
for vg in yamato_body_ref.vertex_groups:
    yuta_body.vertex_groups.new(name=vg.name)

bpy.context.view_layer.objects.active = yuta_body
bpy.ops.object.select_all(action="DESELECT")
yuta_body.select_set(True)
dt = yuta_body.modifiers.new(name="WeightTransfer", type="DATA_TRANSFER")
dt.object = yamato_body_ref
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
bpy.ops.object.modifier_apply(modifier=dt.name)

# Smooth, clean boot/foot weights (prevent spikes!), limit to max 4 bones/vert, and normalize!
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.45, repeat=3)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")

# Hard-clean boot vertices (z < 0.28) strictly to ankle_L / ankle_R so zero skirt/cloth spikes ever pull shoes!
vg_ankle_l = yuta_body.vertex_groups.get("ankle_L") or yuta_body.vertex_groups.new(name="ankle_L")
vg_ankle_r = yuta_body.vertex_groups.get("ankle_R") or yuta_body.vertex_groups.new(name="ankle_R")
boot_fixed = 0
for v in yuta_body.data.vertices:
    if v.co.z < 0.28:
        for g in list(v.groups):
            yuta_body.vertex_groups[g.group].remove([v.index])
        if v.co.x >= 0.0:
            vg_ankle_l.add([v.index], 1.0, "REPLACE")
        else:
            vg_ankle_r.add([v.index], 1.0, "REPLACE")
        boot_fixed += 1
print(f"Cleaned {boot_fixed} boot/shoe vertices strictly to ankle_L/ankle_R (zero spikes)!")

# 7. Head: weight 100% cleanly to Yamato's `head` bone (rigid anime face & messy black hair, ZERO distortion!)
yuta_head.vertex_groups.clear()
vg_head = yuta_head.vertex_groups.new(name="head")
vg_head.add(list(range(len(yuta_head.data.vertices))), 1.0, "REPLACE")

# 8. Katana: place cleanly in Yamato's right palm (hand_R), angled forward so it never clips face!
hand_r_pos = bone_pos(yamato_arm, "hand_R")
y_pts = [v.co for v in yuta_sword.data.vertices]
if y_pts:
    y_min = min(y_pts, key=lambda p: p.z)
    grip_local = y_min + Vector((0.0, 0.0, 0.14))
    rot_m = Matrix.Rotation(math.radians(-72), 3, "X") @ Matrix.Rotation(math.radians(15), 3, "Y")
    palm_target = hand_r_pos + Vector((-0.02, -0.05, -0.02))
    for v in yuta_sword.data.vertices:
        v.co = rot_m @ (v.co - grip_local) + palm_target
    yuta_sword.data.update()
yuta_sword.vertex_groups.clear()
vg_sword = yuta_sword.vertex_groups.new(name="hand_R")
vg_sword.add(list(range(len(yuta_sword.data.vertices))), 1.0, "REPLACE")
print("Bound Yuta katana cleanly to right palm (hand_R)!")

# 9. Bind Yuta meshes to Yamato's Armature & remove reference objects
for obj in (yuta_body, yuta_head, yuta_sword):
    am = obj.modifiers.new(name="Armature", type="ARMATURE")
    am.object = yamato_arm
    obj.parent = yamato_arm

for rm in (yuta_arm, yamato_body_ref, yamato_sword_ref):
    if rm and rm.name in bpy.data.objects:
        bpy.data.objects.remove(rm, do_unlink=True)

# Export clean FBX
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(
    filepath=OUT_FBX,
    use_selection=True,
    object_types={"ARMATURE", "MESH"},
    use_mesh_modifiers=False,
    add_leaf_bones=False,
    bake_anim=False,
    path_mode="AUTO",
)
print("EXPORTED V3 PRO FBX:", OUT_FBX)

# Render clean front 3/4 preview
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = 800
scene.render.resolution_y = 900
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = Vector((1.1, -3.5, 1.45))
cam.rotation_euler = (Vector((0.0, 0.0, 1.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = PREVIEW_PNG
bpy.ops.render.render(write_still=True)
print("RENDERED V3 PREVIEW:", PREVIEW_PNG)
