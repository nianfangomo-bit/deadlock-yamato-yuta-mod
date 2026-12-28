import os, re

base = r"F:\ai死锁\extracted\particles\abilities\yamato"
groups = {
    "power_slash": ["yamato_power_slash", "yamato_blade_sweep", "yamato_blade_dash"],
    "crimson_slash": ["yamato_crimson_slash"],
    "flying_strike": ["yamato_flying_strike"],
    "shadow_form": ["yamato_shadow_form", "yamato_shadow_explosion", "shadow_form_success"],
}

for g, prefixes in groups.items():
    files = sorted([f for f in os.listdir(base) if any(f.startswith(p) for p in prefixes)])
    mats = set()
    colors = 0
    for fn in files:
        txt = open(os.path.join(base, fn), encoding="utf-8", errors="ignore").read()
        mats.update(re.findall(r'materials/[^\s"\']+', txt))
        colors += len(re.findall(r'm_ConstantColor\s*=\s*\[', txt))
    print(f"=== {g}: {len(files)} vpcf files, {colors} ConstantColor blocks ===")
    for m in sorted(mats)[:12]:
        print("  mat:", m)
