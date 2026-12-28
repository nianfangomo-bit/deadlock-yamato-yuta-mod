import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"F:\ai死锁\raw_assets\yuta_3d\extracted\models\heroes_wip\fencer\fencer.glb")
print("=== YUTA OBJECTS ===")
for o in bpy.data.objects:
    if o.type == 'MESH':
        mats = [m.name if m else 'None' for m in o.data.materials]
        vgs = [g.name for g in o.vertex_groups]
        bb = [o.matrix_world @ v.co for v in o.data.vertices]
        zs = [p.z for p in bb] if bb else [0]
        print(f"MESH {o.name}: verts={len(o.data.vertices)} z=[{min(zs):.2f},{max(zs):.2f}] mats={mats} vgroups={len(vgs)}")
    elif o.type == 'ARMATURE':
        print(f"ARM {o.name}: bones={len(o.data.bones)}")
