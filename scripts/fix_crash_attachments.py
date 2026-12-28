import re
import subprocess

S2V = r"F:\ai死锁\tools\s2v\Source2Viewer-CLI.exe"
VMDL_C = r"F:\csdk13_link\game\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl_c"
VMDL = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl"

out = subprocess.run([S2V, "-i", VMDL_C, "--block", "DATA"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
s_idx = out.find("m_boneName")
e_idx = out.find("m_nParent", s_idx) if s_idx != -1 else -1
bones = set(re.findall(r'"([A-Za-z0-9_]+)"', out[s_idx:e_idx])) if s_idx != -1 and e_idx != -1 else set()
print(f"Valid bones in compiled yamato.vmdl_c: {len(bones)}")

txt = open(VMDL, encoding="utf-8").read()
# Find AttachmentList block
att_m = re.search(r'(\t\t\t\{\s*_class = "AttachmentList"[\s\S]*?\t\t\t\},\s*\n)', txt)
if att_m:
    block = att_m.group(1)
    entries = re.findall(r'(\t\t\t\t\t\{\s*_class = "Attachment"[\s\S]*?\t\t\t\t\t\})', block)
    kept = []
    dropped = []
    for e in entries:
        nm = re.search(r'name = "([^"]+)"', e).group(1)
        bm = re.search(r'parent_bone = "([^"]*)"', e).group(1)
        # Drop empty parent_bone or bones missing from compiled skeleton (or shoot_test_* / IK targets)
        if not bm or bm not in bones or "IK" in nm or "shoot_test" in nm:
            dropped.append((nm, bm))
        else:
            kept.append(e)
    print(f"Kept {len(kept)} safe attachments, dropped {len(dropped)} unsafe/missing-bone attachments:")
    for d in dropped:
        print("  DROPPED:", d)
    new_block = (
        '\t\t\t{\n'
        '\t\t\t\t_class = "AttachmentList"\n'
        '\t\t\t\tchildren = \n'
        '\t\t\t\t[\n'
        + ",\n".join(kept) + "\n"
        '\t\t\t\t]\n'
        '\t\t\t},\n'
    )
    txt = txt[:att_m.start()] + new_block + txt[att_m.end():]
    open(VMDL, "w", encoding="utf-8").write(txt)
    print("Updated yamato.vmdl cleanly!")
