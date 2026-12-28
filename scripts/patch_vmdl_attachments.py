import re
import math
import subprocess

S2V = r"F:\ai死锁\tools\s2v\Source2Viewer-CLI.exe"
ORIG_VMDL_C = r"F:\ai死锁\extracted_3d_raw\models\heroes_staging\yamato_v2\yamato.vmdl_c"
OUT_VMDL = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl"

# Dump MDAT block from original yamato.vmdl_c
res = subprocess.run([S2V, "-i", ORIG_VMDL_C, "--block", "MDAT"], capture_output=True, text=True, encoding="utf-8", errors="ignore")
txt = res.stdout

# Locate m_attachments = [ ... ]
idx = txt.find("m_attachments =")
if idx == -1:
    raise RuntimeError("Could not find m_attachments in MDAT!")

# Extract each attachment block: m_name, m_influenceNames[0], m_vInfluenceOffsets[0], m_vInfluenceRotations[0]
sub = txt[idx:idx + 120000]
# Find end of m_attachments array by bracket depth
start_arr = sub.find("[")
depth = 0
end_arr = start_arr
for i in range(start_arr, len(sub)):
    if sub[i] == "[":
        depth += 1
    elif sub[i] == "]":
        depth -= 1
        if depth == 0:
            end_arr = i + 1
            break
att_text = sub[start_arr:end_arr]

# Parse each attachment entry
name_matches = list(re.finditer(r'm_name\s*=\s*"([^"]+)"', att_text))
attachments = []

def quat_to_euler_deg(qx, qy, qz, qw):
    # Source 2 Pitch (Y), Yaw (Z), Roll (X)
    sinr_cosp = 2.0 * (qw * qx + qy * qz)
    cosr_cosp = 1.0 - 2.0 * (qx * qx + qy * qy)
    roll = math.degrees(math.atan2(sinr_cosp, cosr_cosp))

    sinp = 2.0 * (qw * qy - qz * qx)
    if abs(sinp) >= 1.0:
        pitch = math.degrees(math.copysign(math.pi / 2.0, sinp))
    else:
        pitch = math.degrees(math.asin(sinp))

    siny_cosp = 2.0 * (qw * qz + qx * qy)
    cosy_cosp = 1.0 - 2.0 * (qy * qy + qz * qz)
    yaw = math.degrees(math.atan2(siny_cosp, cosy_cosp))
    return pitch, yaw, roll

for i, nm in enumerate(name_matches):
    name = nm.group(1)
    chunk_start = nm.start()
    chunk_end = name_matches[i + 1].start() if i + 1 < len(name_matches) else len(att_text)
    chunk = att_text[chunk_start:chunk_end]

    bone_m = re.search(r'm_influenceNames\s*=\s*\[\s*"([^"]*)"', chunk)
    bone = bone_m.group(1) if bone_m else ""

    off_m = re.search(r'm_vInfluenceOffsets\s*=\s*\[\s*\[\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*\]', chunk)
    ox, oy, oz = (float(off_m.group(1)), float(off_m.group(2)), float(off_m.group(3))) if off_m else (0.0, 0.0, 0.0)

    rot_m = re.search(r'm_vInfluenceRotations\s*=\s*\[\s*\[\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*,\s*([-\d.eE]+)\s*\]', chunk)
    if rot_m:
        pitch, yaw, roll = quat_to_euler_deg(float(rot_m.group(1)), float(rot_m.group(2)), float(rot_m.group(3)), float(rot_m.group(4)))
    else:
        pitch, yaw, roll = 0.0, 0.0, 0.0

    attachments.append((name, bone, (ox, oy, oz), (pitch, yaw, roll)))

print(f"Extracted {len(attachments)} exact Yamato attachments (including camera pivots & skill sockets)!")

# Build AttachmentList KV3 snippet
att_nodes = []
for name, bone, (ox, oy, oz), (p, y, r) in attachments:
    att_nodes.append(
        f'''\t\t\t\t\t{{
\t\t\t\t\t\t_class = "Attachment"
\t\t\t\t\t\tname = "{name}"
\t\t\t\t\t\tparent_bone = "{bone}"
\t\t\t\t\t\trelative_origin = [ {ox:.4f}, {oy:.4f}, {oz:.4f} ]
\t\t\t\t\t\trelative_angles = [ {p:.4f}, {y:.4f}, {r:.4f} ]
\t\t\t\t\t\tweight = 1.0
\t\t\t\t\t\tignore_rotation = false
\t\t\t\t\t}}'''
    )

att_block = (
    '\t\t\t{\n'
    '\t\t\t\t_class = "AttachmentList"\n'
    '\t\t\t\tchildren = \n'
    '\t\t\t\t[\n'
    + ",\n".join(att_nodes) + "\n"
    '\t\t\t\t]\n'
    '\t\t\t},\n'
)

vmdl_txt = open(OUT_VMDL, encoding="utf-8").read()
# Remove any existing AttachmentList first
vmdl_txt = re.sub(r'\t\t\t\{\s*_class = "AttachmentList"[\s\S]*?\t\t\t\},\s*\n', '', vmdl_txt)
# Insert right before ModelModifierList
vmdl_txt = vmdl_txt.replace('\t\t\t{\n\t\t\t\t_class = "ModelModifierList"', att_block + '\t\t\t{\n\t\t\t\t_class = "ModelModifierList"')
open(OUT_VMDL, "w", encoding="utf-8").write(vmdl_txt)
print("Injected all attachments into:", OUT_VMDL)
