import bpy
from mathutils import Vector

def dump_pose(path, label):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    print(f"=== {label} ({arm.name}) scale={tuple(round(x,3) for x in arm.scale)} ===")
    keys = ["pelvis","spine_0","spine_2","neck_0","head","clavicle_L","arm_upper_L","arm_lower_L","hand_L","clavicle_R","arm_upper_R","arm_lower_R","hand_R","leg_upper_L","leg_lower_L","ankle_L","leg_upper_R","leg_lower_R","ankle_R","weapon_hand_R"]
    for k in keys:
        if k in arm.data.bones:
            b = arm.data.bones[k]
            h = arm.matrix_world @ b.head_local
            print(f"  {k:15s}: ({h.x:+.3f}, {h.y:+.3f}, {h.z:+.3f})")

dump_pose(r"F:\ai死锁\extracted_3d\models\heroes_staging\yamato_v2\yamato.glb", "YAMATO")
dump_pose(r"F:\ai死锁\raw_assets\yuta_3d\glb_with_mats\models\heroes_wip\fencer\fencer.glb", "YUTA")
