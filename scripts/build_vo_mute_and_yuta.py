import os
import re
import glob
import wave
import shutil
import numpy as np

CSDK_ADDON = r"F:\csdk13_link\content\citadel_addons\yamato_yuta_okkotsu"
EXTRACTED_VO = r"F:\ai死锁\extracted\soundevents\vo\generated_vo_hero_yamato.vsndevts"
YUTA_RAW_VO = r"F:\ai死锁\raw_assets\yuta_3d\extracted\sounds\vo\fencer"

out_yuta_vo_dir = os.path.join(CSDK_ADDON, r"sounds\abilities\yamato\yuta_vo")
out_custom_dir = os.path.join(CSDK_ADDON, r"sounds\abilities\yamato\yuta_custom")
os.makedirs(out_yuta_vo_dir, exist_ok=True)
os.makedirs(out_custom_dir, exist_ok=True)

# 1. Generate 0.05s silent WAV for muting original Yamato female voice lines
silent_wav = os.path.join(out_custom_dir, "silent.wav")
with wave.open(silent_wav, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(44100)
    wf.writeframes(np.zeros(2205, dtype=np.int16).tobytes())

# 2. Copy the real anime Yuta VO wavs from pak19_dir.vpk!
yuta_wavs = sorted(glob.glob(os.path.join(YUTA_RAW_VO, "*.wav")))
yuta_vsnd_paths = []
for idx, src in enumerate(yuta_wavs, 1):
    dst_name = f"yuta_vo_{idx:02d}.wav"
    shutil.copy2(src, os.path.join(out_yuta_vo_dir, dst_name))
    yuta_vsnd_paths.append(f"sounds/abilities/yamato/yuta_vo/yuta_vo_{idx:02d}.vsnd")
print(f"Copied {len(yuta_vsnd_paths)} real anime Yuta VO clips!")

# 3. Parse & rewrite generated_vo_hero_yamato.vsndevts
# Mute ALL original Yamato female VO; hook select / kill / power4 VO to real anime Yuta VO!
txt = open(EXTRACTED_VO, encoding="utf-8", errors="ignore").read()

# Find each top-level event block: \tevent_name = \n\t{ ... \n\t}
event_re = re.compile(r'(\t([A-Za-z0-9_]+)\s*=\s*\r?\n\t\{[\s\S]*?\r?\n\t\})')
muted = 0
replaced_yuta = 0
vo_idx = 0

def rewrite_event(m):
    global muted, replaced_yuta, vo_idx
    full_block, name = m.group(1), m.group(2)
    low = name.lower()
    # Keep Yuta real anime VO on Hero Select, Kill streaks, Ultimate start!
    if yuta_vsnd_paths and any(k in low for k in ("_select_", "_use_power4_", "_kill_anyhero_", "_killstreak_")):
        chosen = yuta_vsnd_paths[vo_idx % len(yuta_vsnd_paths)]
        vo_idx += 1
        replaced_yuta += 1
        return (
            f'\t{name} = \n'
            f'\t{{\n'
            f'\t\tcontext_name = "hero_yamato"\n'
            f'\t\tbase = "Base.Hero.VO"\n'
            f'\t\tvolume = 2.0\n'
            f'\t\tvsnd_files = "{chosen}"\n'
            f'\t}}'
        )
    # Mute every other original Yamato female voice line cleanly!
    muted += 1
    return (
        f'\t{name} = \n'
        f'\t{{\n'
        f'\t\tcontext_name = "hero_yamato"\n'
        f'\t\tbase = "Base.Hero.VO"\n'
        f'\t\tvolume = -100.0\n'
        f'\t\tvsnd_files = "sounds/abilities/yamato/yuta_custom/silent.vsnd"\n'
        f'\t}}'
    )

new_txt = event_re.sub(rewrite_event, txt)
out_vo_evts = os.path.join(CSDK_ADDON, r"soundevents\vo\generated_vo_hero_yamato.vsndevts")
os.makedirs(os.path.dirname(out_vo_evts), exist_ok=True)
open(out_vo_evts, "w", encoding="utf-8").write(new_txt)
print(f"Rewrote generated_vo_hero_yamato.vsndevts: {muted} original Yamato lines MUTED, {replaced_yuta} key events mapped to REAL Yuta VO!")

# Also patch Win/Lose VO in hero/yamato.vsndevts to use Yuta VO instead of Yamato female VO
hero_evts = os.path.join(CSDK_ADDON, r"soundevents\hero\yamato.vsndevts")
if os.path.exists(hero_evts) and yuta_vsnd_paths:
    ht = open(hero_evts, encoding="utf-8").read()
    ht = re.sub(r'"sounds/vo/yamato/[^"]+\.vsnd"', f'"{yuta_vsnd_paths[0]}"', ht)
    open(hero_evts, "w", encoding="utf-8").write(ht)
    print("Replaced Win/Lose VO in hero/yamato.vsndevts with Yuta VO!")
