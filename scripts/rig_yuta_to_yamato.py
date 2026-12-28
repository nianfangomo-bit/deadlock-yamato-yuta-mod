import bpy
import os
import math
from mathutils import Vector, Matrix, Euler

YAMATO_GLB = r"F:\ai死锁\extracted_3d\models\heroes_staging\yamato_v2\yamato.glb"
YUTA_GLB = r"F:\ai死锁\raw_assets\yuta_3d\glb_with_mats\models\heroes_wip\fencer\fencer.glb"
OUT_FBX = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yuta_for_yamato.fbx"
PREVIEW_PNG = r"F:\ai死锁\previews\yuta_reposed_blender.png"

os.makedirs(os.path.dirname(OUT_FBX), exist_ok=True)
os.makedirs(os.path.dirname(PREVIEW_PNG), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Import Yamato skeleton (target bind pose)
bpy.ops.import_scene.gltf(filepath=YAMATO_GLB)
yamato_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
yamato_arm.name = "yamato_skeleton"
yamato_bones = set(yamato_arm.data.bones.keys())

# Measure Yamato's sword reference bounding box (longhilt) if present
yamato_sword_ref = bpy.data.objects.get("yamato.yamato_weapon_longhilt")
sword_ref_center = Vector((0, 0, 0))
if yamato_sword_ref and yamato_sword_ref.type == "MESH" and len(yamato_sword_ref.data.vertices) > 0:
    pts = [yamato_sword_ref.matrix_world @ v.co for v in yamato_sword_ref.data.vertices]
    sword_ref_center = sum(pts, Vector()) / len(pts)
    print(f"Yamato sword ref center: {sword_ref_center}")

# Remove Yamato's original meshes (keep only Yamato's skeleton)
for o in list(bpy.data.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)

# 2. Import Yuta Okkotsu model WITH its original fencer armature
before_objs = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=YUTA_GLB)
new_objs = [o for o in bpy.data.objects if o not in before_objs]

yuta_arm = next(o for o in new_objs if o.type == "ARMATURE")
keep_names = {"fencer.fencer_model", "fencer.head", "fencer.sword_model"}
yuta_meshes = []
for o in new_objs:
    if o.type == "MESH":
        if o.name in keep_names:
            yuta_meshes.append(o)
        else:
            bpy.data.objects.remove(o, do_unlink=True)

# 3. POSE yuta_arm INTO YAMATO'S EXACT BIND POSE (parent-to-child topological order!)
# Compute depth of each bone in yuta_arm so parents are ALWAYS posed before children
def bone_depth(b):
    d = 0
    while b.parent:
        d += 1
        b = b.parent
    return d

shared_bones = [b for b in yuta_arm.data.bones if b.name in yamato_bones]
shared_bones.sort(key=bone_depth)

bpy.context.view_layer.objects.active = yuta_arm
bpy.ops.object.mode_set(mode="POSE")

# First compute uniform scale factor from pelvis->head so Yuta doesn't get squished/stretched
y_pelvis = yamato_arm.matrix_world @ yamato_arm.data.bones["pelvis"].head_local
y_head = yamato_arm.matrix_world @ yamato_arm.data.bones["head"].head_local
f_pelvis = yuta_arm.matrix_world @ yuta_arm.data.bones["pelvis"].head_local
f_head = yuta_arm.matrix_world @ yuta_arm.data.bones["head"].head_local
print(f"Yamato pelvis->head: {(y_head - y_pelvis).length:.4f} | Yuta pelvis->head: {(f_head - f_pelvis).length:.4f}")

# Match every shared bone's world transform (position + rotation) to Yamato's rest bone!
# Keep bone scale = (1,1,1) so limb thickness never distorts!
snapped = 0
for b in shared_bones:
    pb = yuta_arm.pose.bones[b.name]
    target_mat = yamato_arm.matrix_world @ yamato_arm.data.bones[b.name].matrix_local
    loc, rot, _ = target_mat.decompose()
    clean_mat = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
    pb.matrix = yuta_arm.matrix_world.inverted() @ clean_mat
    bpy.context.view_layer.update()
    snapped += 1

print(f"Snapped {snapped} shared humanoid bones to Yamato's EXACT bind pose!")
bpy.ops.object.mode_set(mode="OBJECT")

# 4. BAKE the posed Yuta meshes by applying yuta_arm's Armature modifier!
for mesh_obj in yuta_meshes:
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    # Apply the existing Armature modifier (bakes Yuta into Yamato's exact rest pose!)
    for mod in list(mesh_obj.modifiers):
        if mod.type == "ARMATURE":
            bpy.ops.object.modifier_apply(modifier=mod.name)
    # Detach from yuta_arm keeping baked world transform
    wmat = mesh_obj.matrix_world.copy()
    mesh_obj.parent = None
    mesh_obj.matrix_world = wmat
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# 5. Remap any remaining non-Yamato vertex groups (like _cloth_*) to nearest valid Yamato bone
def remap_group_name(name, is_sword=False):
    if name in yamato_bones:
        return name
    low = name.lower()
    if is_sword or "weapon" in low or "sword" in low or "rapier" in low or "blade" in low:
        return "hand_R"
    if "_cloth_" in low:
        return "pelvis"
    if any(k in low for k in ("hair", "eye", "brow", "jaw", "lip", "face", "head")):
        return "head"
    if "neck" in low:
        return "neck_0"
    if "spine" in low or "chest" in low:
        return "spine_2"
    return "pelvis"

for mesh_obj in yuta_meshes:
    is_sword = (mesh_obj.name == "fencer.sword_model")
    if is_sword:
        # Place Yuta's katana cleanly in Yamato's right palm (hand_R), angled forward
        hand_r_pos = yamato_arm.matrix_world @ yamato_arm.data.bones["hand_R"].head_local
        verts = [v.co for v in mesh_obj.data.vertices]
        if verts:
            cur_min = min(verts, key=lambda p: p.z)
            # Pivot around hilt grip (about 0.12m above pommel), tilt forward -65 deg around X
            grip_local = cur_min + Vector((0.0, 0.0, 0.12))
            rot_m = Euler((math.radians(-68), math.radians(12), 0.0), "XYZ").to_matrix()
            palm_target = hand_r_pos + Vector((-0.03, -0.05, -0.02))
            for v in mesh_obj.data.vertices:
                v.co = rot_m @ (v.co - grip_local) + palm_target
            mesh_obj.data.update()

    old_groups = list(mesh_obj.vertex_groups)
    v_weights = {}
    for v in mesh_obj.data.vertices:
        wmap = {}
        if is_sword:
            wmap["hand_R"] = 1.0
        else:
            for g in v.groups:
                orig_name = old_groups[g.group].name
                target = remap_group_name(orig_name, is_sword=False)
                wmap[target] = wmap.get(target, 0.0) + g.weight
            if not wmap:
                wmap["pelvis"] = 1.0
            tot = sum(wmap.values())
            if tot > 0:
                for k in wmap:
                    wmap[k] /= tot
        v_weights[v.index] = wmap

    mesh_obj.vertex_groups.clear()
    created = {}
    for v_idx, wmap in v_weights.items():
        for bname, w in wmap.items():
            if w < 0.001:
                continue
            vg = created.get(bname)
            if vg is None:
                vg = mesh_obj.vertex_groups.new(name=bname)
                created[bname] = vg
            vg.add([v_idx], w, "REPLACE")

    arm_mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    arm_mod.object = yamato_arm
    mesh_obj.parent = yamato_arm
    print(f"Baked & Bound {mesh_obj.name}: {len(mesh_obj.data.vertices)} verts, {len(created)} Yamato bones")

# Delete Yuta's old armature & any stray objects
bpy.data.objects.remove(yuta_arm, do_unlink=True)
for o in list(bpy.data.objects):
    if o not in yuta_meshes and o != yamato_arm:
        bpy.data.objects.remove(o, do_unlink=True)

# 6. Export clean FBX for Source 2 ModelDoc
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
print("EXPORTED REPOSED FBX:", OUT_FBX)

# 7. Render quick Workbench preview image to verify clean silhouette & zero limb twist!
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
# Front-3/4 view looking at Yuta (center around z=1.35)
cam.location = Vector((1.2, -3.4, 1.55))
direction = Vector((0.0, 0.0, 1.35)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = PREVIEW_PNG
bpy.ops.render.render(write_still=True)
print("RENDERED BLENDER PREVIEW:", PREVIEW_PNG)
