import subprocess
import re

S2V = r"F:\ai死锁\tools\s2v\Source2Viewer-CLI.exe"

def dump_keys(path, label):
    out = subprocess.run([S2V, "-i", path, "--block", "DATA"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
    print(f"=== {label} ===")
    for kw in ["m_nFlags", "m_vMinBounds", "m_vMaxBounds", "m_sIdentifier", "m_hGraph"]:
        for m in re.finditer(rf"{kw}\s*=[^\n]+", out):
            print(" ", m.group(0).strip())
            break
    mdat = subprocess.run([S2V, "-i", path, "--block", "MDAT"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
    idx = mdat.find("m_attachments")
    atts = re.findall(r'm_name\s*=\s*"([^"]+)"', mdat[idx:]) if idx != -1 else []
    print(f"  MDAT attachments ({len(atts)}):", atts[:15])
    # Check exact camera attachment offsets in ORIG
    if label == "ORIG YAMATO" and idx != -1:
        for target in ["standing_pivot", "crouching_pivot", "aim", "near_00", "far_00"]:
            p = mdat.find(f'm_name = "{target}"', idx)
            if p != -1:
                print(f"  [{target}]:", " ".join(mdat[p:p+320].split()))

dump_keys(r"F:\ai死锁\raw_assets\yuta_3d\raw_vmdl\models\heroes_wip\fencer\fencer.vmdl_c", "WORKING FENCER")
dump_keys(r"F:\ai死锁\extracted_3d_raw\models\heroes_staging\yamato_v2\yamato.vmdl_c", "ORIG YAMATO")
dump_keys(r"F:\csdk13_link\game\citadel_addons\yamato_yuta_okkotsu\models\heroes_staging\yamato_v2\yamato.vmdl_c", "OUR YAMATO")
