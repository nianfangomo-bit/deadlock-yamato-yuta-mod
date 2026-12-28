from PIL import Image
import os, glob

root = r"F:\ai死锁\extracted"
pats = [
    r"models\heroes_staging\yamato_v2\**\*.png",
    r"materials\particle\abilities\yamato\*.png",
    r"materials\models\particle\*.png",
    r"panorama\**\*.png",
]
for pat in pats:
    for p in sorted(glob.glob(os.path.join(root, pat), recursive=True)):
        im = Image.open(p)
        print(f"{im.size[0]:4d}x{im.size[1]:<4d} {im.mode:4s} {os.path.relpath(p, root)}")
