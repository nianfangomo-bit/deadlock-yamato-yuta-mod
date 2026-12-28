import os
import re
import glob
import math
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps

EXTRACTED = r"F:\ai死锁\extracted"
ADDON_SRC = r"F:\ai死锁\addon_src"
RIKA_ART = r"C:\Users\34755\.gemini\antigravity\brain\6a87d3ae-ac4d-49d7-84f8-7800a397bfaf\rika_manifest_emblem_1798465194817.jpg"
PREVIEW_DIR = r"F:\ai死锁\previews"

os.makedirs(ADDON_SRC, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)


def ensure_parent(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)


def copy_if_exists(rel_path):
    src = os.path.join(EXTRACTED, rel_path)
    dst = os.path.join(ADDON_SRC, rel_path)
    if os.path.exists(src):
        ensure_parent(dst)
        shutil.copy2(src, dst)
        return dst
    return None


def build_character_materials():
    """Recolor Yamato v2 body, shadow form, and katana textures into Yuta Okkotsu theme."""
    # Copy all vmat + supporting maps first
    for sub in [
        r"models\heroes_staging\yamato_v2\materials",
        r"models\heroes_staging\yamato_v2\yamato_weapon\materials",
        r"materials\default",
    ]:
        src_dir = os.path.join(EXTRACTED, sub)
        if not os.path.isdir(src_dir):
            continue
        for f in os.listdir(src_dir):
            s = os.path.join(src_dir, f)
            if os.path.isfile(s):
                d = os.path.join(ADDON_SRC, sub, f)
                ensure_parent(d)
                shutil.copy2(s, d)

    # 1. Main Body: Jujutsu High White Jacket + Jet Black Pants + Cool Silver Accents
    body_rel = r"models\heroes_staging\yamato_v2\materials\yamoto_shape_color_png_f53cd055_Color1.png"
    body_src = os.path.join(EXTRACTED, body_rel)
    if os.path.exists(body_src):
        im = Image.open(body_src).convert("RGB")
        arr = np.asarray(im, dtype=np.float32) / 255.0
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        lum = 0.299 * r + 0.587 * g + 0.114 * b

        # Detect blue/purple cloth (Yamato's navy/violet outfit) -> crisp Jujutsu High white jacket
        is_purple_cloth = (b > r * 1.12) & (b > g * 1.12) & (b > 0.18)
        # Detect gold/tan armor plates -> sleek dark obsidian-black Jujutsu uniform trim
        is_gold = (r > b * 1.25) & (r > 0.28) & (g > b * 1.08)
        # Detect red accents -> deep cursed crimson/black
        is_red = (r > g * 1.45) & (r > b * 1.45) & (r > 0.25)

        out = arr.copy()
        # Neutralize base to cool clean desaturated tone
        out[..., 0] = lum * 0.92
        out[..., 1] = lum * 0.94
        out[..., 2] = lum * 0.98

        # Purple cloth -> crisp Jujutsu High white jacket with subtle cool shading
        white_val = np.clip(0.68 + lum * 0.45, 0.0, 0.97)
        out[is_purple_cloth, 0] = white_val[is_purple_cloth] * 0.96
        out[is_purple_cloth, 1] = white_val[is_purple_cloth] * 0.98
        out[is_purple_cloth, 2] = white_val[is_purple_cloth] * 1.00

        # Gold armor -> sleek matte dark charcoal/obsidian Jujutsu pants & straps
        dark_val = np.clip(lum * 0.30, 0.05, 0.28)
        out[is_gold, 0] = dark_val[is_gold] * 0.92
        out[is_gold, 1] = dark_val[is_gold] * 0.95
        out[is_gold, 2] = dark_val[is_gold] * 1.10

        # Red accents -> dark crimson-violet Jujutsu emblem trim
        out[is_red, 0] = np.clip(lum[is_red] * 1.1, 0.2, 0.85)
        out[is_red, 1] = np.clip(lum[is_red] * 0.15, 0.03, 0.2)
        out[is_red, 2] = np.clip(lum[is_red] * 0.35, 0.08, 0.4)

        res = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB")
        dst = os.path.join(ADDON_SRC, body_rel)
        res.save(dst)
        res.resize((512, 512), Image.LANCZOS).save(os.path.join(PREVIEW_DIR, "tex_yuta_body.png"))

    # 2. Shadow Form Body (Ultimate): Rika Manifestation Cursed Violet-Black + Spectral Cyan Glow
    shadow_rel = r"models\heroes_staging\yamato_v2\materials\yamoto_shadow_shape_color_psd_fe3c64a6_Color1.png"
    shadow_src = os.path.join(EXTRACTED, shadow_rel)
    if os.path.exists(shadow_src):
        im = Image.open(shadow_src).convert("RGB")
        arr = np.asarray(im, dtype=np.float32) / 255.0
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        out = np.zeros_like(arr)
        # Deep abyssal violet shadows -> bright spectral lavender-cyan highlights
        out[..., 0] = np.clip(0.08 + (lum ** 1.3) * 0.65, 0, 1)
        out[..., 1] = np.clip(0.04 + (lum ** 1.6) * 0.72, 0, 1)
        out[..., 2] = np.clip(0.16 + (lum ** 0.9) * 0.84, 0, 1)
        res = Image.fromarray((out * 255).astype(np.uint8), "RGB")
        res.save(os.path.join(ADDON_SRC, shadow_rel))
        res.resize((512, 512), Image.LANCZOS).save(os.path.join(PREVIEW_DIR, "tex_rika_shadow_body.png"))

    # Also tweak yamato_shadow_shape.vmat to add subtle self-illum violet glow!
    shadow_vmat = os.path.join(ADDON_SRC, r"models\heroes_staging\yamato_v2\materials\yamato_shadow_shape.vmat")
    if os.path.exists(shadow_vmat):
        txt = open(shadow_vmat, encoding="utf-8").read()
        txt = txt.replace('"g_flSelfIllumScale1"\t"0.0"', '"g_flSelfIllumScale1"\t"1.8"')
        txt = txt.replace('"g_vSelfIllumTint1"\t"[1.0 1.0 1.0 0.0]"', '"g_vSelfIllumTint1"\t"[0.62 0.30 1.0 0.0]"')
        txt = txt.replace('"g_vColorTint1"\t"[1.0 1.0 1.0 0.0]"', '"g_vColorTint1"\t"[0.75 0.65 1.0 0.0]"')
        open(shadow_vmat, "w", encoding="utf-8").write(txt)

    # 3. Longsword & Shortsword: Yuta's Cursed Katana (obsidian hilt + pale cyan-silver steel blade)
    for sword_rel in [
        r"models\heroes_staging\yamato_v2\yamato_weapon\materials\longsword_color_png_d2c9763a_Color1.png",
        r"models\heroes_staging\yamato_v2\yamato_weapon\materials\shortsword_color_png_c97f50fb_Color1.png",
    ]:
        s = os.path.join(EXTRACTED, sword_rel)
        if os.path.exists(s):
            im = Image.open(s).convert("RGB")
            arr = np.asarray(im, dtype=np.float32) / 255.0
            lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            out = np.zeros_like(arr)
            # Darken hilt, brighten blade with cool cyan-silver sheen
            hi = lum > 0.42
            out[..., 0] = np.where(hi, np.clip(lum * 0.85, 0, 1), lum * 0.25)
            out[..., 1] = np.where(hi, np.clip(lum * 0.96, 0, 1), lum * 0.26)
            out[..., 2] = np.where(hi, np.clip(lum * 1.12, 0, 1), lum * 0.34)
            res = Image.fromarray((out * 255).astype(np.uint8), "RGB")
            res.save(os.path.join(ADDON_SRC, sword_rel))
    print("Character & weapon textures built.")


def draw_sukuna_cleave_grid(size=512):
    """Manga-style Sukuna Cleave (捌) cross-hatch razor grid texture."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    # Radial crimson aura wash
    for r in range(size // 2, 10, -8):
        alpha = int(35 * (1.0 - r / (size / 2)) ** 1.5)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(180, 10, 30, alpha))

    # Crisp diagonal & orthogonal manga Cleave grid lines
    rng = np.random.default_rng(2026)
    for angle_deg in [22, -24, 68, -66]:
        rad = math.radians(angle_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        nx, ny = -dy, dx
        for offset in range(-size // 2, size // 2, 46):
            jitter = int(rng.integers(-6, 7))
            ox = cx + nx * (offset + jitter)
            oy = cy + ny * (offset + jitter)
            x1, y1 = ox - dx * size, oy - dy * size
            x2, y2 = ox + dx * size, oy + dy * size
            # Black manga ink border + glowing crimson edge + white razor core
            draw.line([(x1, y1), (x2, y2)], fill=(15, 0, 5, 220), width=9)
            draw.line([(x1, y1), (x2, y2)], fill=(235, 20, 55, 240), width=5)
            draw.line([(x1, y1), (x2, y2)], fill=(255, 235, 240, 255), width=2)

    # Mask edges softly so it tiles/projects cleanly
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse([24, 24, size - 24, size - 24], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(28))
    r, g, b, a = im.split()
    a = Image.fromarray((np.asarray(a, dtype=np.float32) * (np.asarray(mask, dtype=np.float32) / 255.0)).astype(np.uint8))
    return Image.merge("RGBA", (r, g, b, a))


def draw_black_flash_decal(size=512):
    """Jujutsu Kaisen Black Flash (黒閃) jagged black-crimson lightning decal."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    rng = np.random.default_rng(77)

    # Dark spatial distortion core
    for r in range(size // 3, 4, -6):
        t = 1.0 - r / (size / 3)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 0, 8, int(200 * t)))

    # 16 jagged Black Flash lightning bolts radiating outward
    for i in range(16):
        ang = (2 * math.pi * i / 16.0) + rng.uniform(-0.15, 0.15)
        pts = [(cx, cy)]
        dist = 0
        while dist < size * 0.46:
            dist += rng.uniform(22, 42)
            jitter = rng.uniform(-0.22, 0.22)
            px = cx + math.cos(ang + jitter) * dist
            py = cy + math.sin(ang + jitter) * dist
            pts.append((px, py))
        draw.line(pts, fill=(255, 15, 50, 235), width=11)
        draw.line(pts, fill=(10, 0, 5, 255), width=6)
        draw.line(pts, fill=(255, 210, 220, 255), width=2)

    return im


def build_rika_emblem_rgba(size=512):
    """Convert generated Rika black-background artwork into clean transparent RGBA overlay."""
    im = Image.open(RIKA_ART).convert("RGB").resize((size, size), Image.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    # Use luminance + color saturation as alpha so pure black becomes transparent
    lum = np.max(arr, axis=-1)
    alpha = np.clip((lum - 14.0) * 1.55, 0, 255)
    # Soft circular edge feather
    yy, xx = np.mgrid[0:size, 0:size]
    dist = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    radial = np.clip((1.0 - dist) * 4.5, 0, 1)
    alpha = (alpha * radial).astype(np.uint8)
    rgba = np.dstack([arr.astype(np.uint8), alpha])
    return Image.fromarray(rgba, "RGBA")


def build_vfx_textures():
    """Replace Yamato's ability VFX textures with Sukuna Cleave, Black Flash & Rika Manifestation art."""
    # Copy base vmat/png files for particle materials
    for sub in [r"materials\particle\abilities\yamato", r"materials\models\particle"]:
        src_dir = os.path.join(EXTRACTED, sub)
        if os.path.isdir(src_dir):
            for f in os.listdir(src_dir):
                s = os.path.join(src_dir, f)
                if os.path.isfile(s):
                    d = os.path.join(ADDON_SRC, sub, f)
                    ensure_parent(d)
                    shutil.copy2(s, d)

    # 1. Sukuna Cleave grid for Power Slash
    cleave_tex = draw_sukuna_cleave_grid(512)
    for rel in [
        r"materials\particle\abilities\yamato\yamato_power_slash_charge_base_trans_psd_18a2e6b9.png",
        r"materials\particle\abilities\yamato\yamato_blade_dash_spiral_psd_df26ccd1.png",
    ]:
        dst = os.path.join(ADDON_SRC, rel)
        ensure_parent(dst)
        cleave_tex.save(dst)
    cleave_tex.save(os.path.join(PREVIEW_DIR, "vfx_sukuna_cleave_grid.png"))

    # 2. Black Flash decal for Crimson Slash ground projections
    bf_512 = draw_black_flash_decal(512)
    bf_256 = bf_512.resize((256, 256), Image.LANCZOS)
    for rel, img in [
        (r"materials\particle\abilities\yamato\yamato_crimson_slash_ground_projected_bright_trans_psd_6f67536b.png", bf_512),
        (r"materials\particle\abilities\yamato\yamato_crimson_slash_ground_preview_projected_trans_psd_aa4690f.png", bf_512),
        (r"materials\particle\abilities\yamato\yamato_crimson_slash_ground_projected_trans_psd_c5ce88f3.png", bf_256),
    ]:
        dst = os.path.join(ADDON_SRC, rel)
        ensure_parent(dst)
        img.save(dst)
        # Also update the _Translucency grayscale channel companion
        trans_dst = dst.replace(".png", "_Translucency.png")
        img.split()[3].save(trans_dst)
    bf_512.save(os.path.join(PREVIEW_DIR, "vfx_black_flash_decal.png"))

    # 3. Rika Manifestation emblem for Shadow Form / Ultimate status & ground projection
    rika_512 = build_rika_emblem_rgba(512)
    rika_256 = rika_512.resize((256, 256), Image.LANCZOS)
    rika_1024 = build_rika_emblem_rgba(1024)
    for rel, img in [
        (r"materials\particle\abilities\yamato\yamato_shadow_redemption_complete_status.png", rika_512),
        (r"materials\particle\abilities\yamato\yamato_shadow_redemption_nokill_status.png", rika_512),
        (r"materials\particle\abilities\yamato\yamato_infinity_slash_buff_symbol.png", rika_256),
        (r"materials\particle\abilities\yamato\yamato_infinity_slash_ground_projected_psd_9188f8b6.png", rika_1024),
    ]:
        dst = os.path.join(ADDON_SRC, rel)
        ensure_parent(dst)
        img.save(dst)
    rika_512.save(os.path.join(PREVIEW_DIR, "vfx_rika_manifest.png"))
    print("VFX decals built.")


def recolor_vpcf_particles():
    """Recolor Yamato's ability .vpcf particles into JJK Yuta/Sukuna/BlackFlash/Rika palettes."""
    src_dir = os.path.join(EXTRACTED, r"particles\abilities\yamato")
    dst_dir = os.path.join(ADDON_SRC, r"particles\abilities\yamato")
    os.makedirs(dst_dir, exist_ok=True)

    # Palettes: (primary_bright, secondary_mid, dark_core)
    palettes = {
        "power_slash": {
            "prefixes": ("yamato_power_slash", "yamato_blade_sweep", "yamato_blade_dash", "yamato_blade_hit"),
            "bright": (255, 45, 75),
            "mid": (210, 15, 40),
            "dark": (40, 4, 14),
        },
        "crimson_slash": {
            "prefixes": ("yamato_crimson_slash",),
            "bright": (255, 25, 65),
            "mid": (190, 10, 45),
            "dark": (18, 2, 10),
        },
        "flying_strike": {
            "prefixes": ("yamato_flying_strike", "blink_travel", "yamato_blink_travel"),
            "bright": (100, 235, 255),
            "mid": (70, 165, 255),
            "dark": (85, 35, 195),
        },
        "shadow_form": {
            "prefixes": ("yamato_shadow_", "shadow_form_", "yamato_infinity_slash"),
            "bright": (205, 155, 255),
            "mid": (145, 50, 255),
            "dark": (38, 12, 78),
        },
    }

    color_re = re.compile(
        r'((?:m_ConstantColor|m_ColorMin|m_ColorMax|m_Color1|m_Color2|m_Color)\s*=\s*\[\s*)(\d+)\s*,\s*(\d+)\s*,\s*(\d+)((?:\s*,\s*\d+)?\s*\])'
    )

    modified = 0
    for fn in sorted(os.listdir(src_dir)):
        if not fn.endswith(".vpcf"):
            continue
        pal = None
        for info in palettes.values():
            if fn.startswith(info["prefixes"]):
                pal = info
                break
        if not pal:
            continue

        txt = open(os.path.join(src_dir, fn), encoding="utf-8", errors="ignore").read()

        def repl(m):
            prefix, r_s, g_s, b_s, suffix = m.groups()
            r, g, b = int(r_s), int(g_s), int(b_s)
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            if lum > 0.72:
                nr, ng, nb = pal["bright"]
            elif lum > 0.30:
                nr, ng, nb = pal["mid"]
            else:
                nr, ng, nb = pal["dark"]
            return f"{prefix}{nr}, {ng}, {nb}{suffix}"

        new_txt, count = color_re.subn(repl, txt)
        if count > 0:
            open(os.path.join(dst_dir, fn), "w", encoding="utf-8").write(new_txt)
            modified += 1

    print(f"Recolored {modified} Yamato .vpcf particle files.")


def draw_hud_icons():
    """Draw clean 137x137 Deadlock-style white monochrome HUD ability icons + Yuta/Rika portraits."""
    hud_dir = os.path.join(ADDON_SRC, r"panorama\images\hud\abilities\yamato")
    hero_dir = os.path.join(ADDON_SRC, r"panorama\images\heroes")
    os.makedirs(hud_dir, exist_ok=True)
    os.makedirs(hero_dir, exist_ok=True)

    S = 137

    # 1. Power Slash -> Sukuna Cleave 「捌」 grid + diagonal katana
    im1 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(im1)
    # Cleave grid slashes
    for x in [28, 56, 84, 110]:
        d1.line([(x - 16, 18), (x + 12, 118)], fill=(255, 255, 255, 210), width=4)
    for y in [34, 68, 102]:
        d1.line([(16, y + 12), (120, y - 14)], fill=(255, 255, 255, 210), width=4)
    # Bold katana cutting through
    d1.polygon([(20, 116), (30, 124), (122, 22), (112, 14)], fill=(255, 255, 255, 255))
    d1.line([(20, 100), (40, 120)], fill=(255, 255, 255, 255), width=7)
    im1.save(os.path.join(hud_dir, "yamato_power_slash_psd.png"))

    # 2. Flying Strike -> Cursed Chain + Dash Arrow
    im2 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(im2)
    for i in range(4):
        cx, cy = 26 + i * 24, 110 - i * 24
        d2.ellipse([cx - 14, cy - 8, cx + 14, cy + 8], outline=(255, 255, 255, 240), width=5)
    d2.polygon([(82, 18), (122, 18), (118, 58), (104, 42), (76, 68), (64, 56), (92, 30)], fill=(255, 255, 255, 255))
    im2.save(os.path.join(hud_dir, "yamato_flying_strike_psd.png"))

    # 3. Crimson Slash -> Black Flash jagged lightning slash
    im3 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(im3)
    d3.line([(18, 112), (48, 72), (38, 64), (82, 28), (74, 52), (118, 20)], fill=(255, 255, 255, 255), width=8)
    d3.line([(24, 34), (56, 56), (48, 66), (112, 106)], fill=(255, 255, 255, 220), width=5)
    d3.ellipse([54, 54, 84, 84], fill=(255, 255, 255, 255))
    im3.save(os.path.join(hud_dir, "yamato_crimson_slash_psd.png"))

    # 4. Ultimate (Shadow Form) -> Rika Ring & Eye Crest
    im4 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d4 = ImageDraw.Draw(im4)
    # Wedding ring band
    d4.ellipse([20, 20, 117, 117], outline=(255, 255, 255, 250), width=9)
    # Rika's single piercing eye in center
    d4.polygon([(34, 68), (68, 46), (103, 68), (68, 90)], fill=(255, 255, 255, 245))
    d4.ellipse([58, 58, 79, 79], fill=(0, 0, 0, 255))
    d4.ellipse([64, 64, 73, 73], fill=(255, 255, 255, 255))
    im4.save(os.path.join(hud_dir, "yamato_blinding_steel_psd.png"))

    # Hero Portraits: Styled Rika Cursed Spirit Guardian card (high contrast, clean cutout)
    rika_card = build_rika_emblem_rgba(512)
    for name, (w, h) in [
        ("yamato_card_psd.png", (280, 380)),
        ("yamato_sm_psd.png", (128, 128)),
        ("yamato_mm_psd.png", (50, 50)),
        ("yamato_vertical_psd.png", (120, 200)),
    ]:
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fit = ImageOps.fit(rika_card, (w, h), method=Image.LANCZOS, centering=(0.5, 0.35))
        canvas.paste(fit, (0, 0), fit)
        canvas.save(os.path.join(hero_dir, name))

    # Build a 2x2 preview sheet of the 4 HUD icons + Rika card
    sheet = Image.new("RGBA", (820, 420), (18, 16, 26, 255))
    sheet.paste(rika_card.resize((360, 360), Image.LANCZOS), (20, 30), rika_card.resize((360, 360), Image.LANCZOS))
    for idx, ic in enumerate([im1, im2, im3, im4]):
        bx = 420 + (idx % 2) * 190
        by = 35 + (idx // 2) * 190
        d_s = ImageDraw.Draw(sheet)
        d_s.rounded_rectangle([bx, by, bx + 165, by + 165], radius=16, fill=(32, 28, 46, 255), outline=(145, 75, 255, 255), width=3)
        sheet.paste(ic, (bx + 14, by + 14), ic)
    sheet.save(os.path.join(PREVIEW_DIR, "hud_icons_and_rika_preview.png"))
    print("HUD icons & portraits built.")


def build_soundevents():
    """Patch yamato.vsndevts to boost Rika ultimate voice & hook Black Flash to Charged Heavy Melee."""
    src = os.path.join(EXTRACTED, r"soundevents\hero\yamato.vsndevts")
    dst = os.path.join(ADDON_SRC, r"soundevents\hero\yamato.vsndevts")
    ensure_parent(dst)
    txt = open(src, encoding="utf-8").read()

    # Boost ultimate delay/cast voice clarity
    txt = txt.replace(
        'Yamato.A4.ShadowForm.Delay = \n\t{\n\t\tbase = "Base.Ability.Ult.Cast"\n\t\tvolume = 2.0',
        'Yamato.A4.ShadowForm.Delay = \n\t{\n\t\tbase = "Base.Ability.Ult.Cast"\n\t\tvolume = 5.0',
    )
    txt = txt.replace(
        'Yamato.A4.ShadowForm.Cast = \n\t{\n\t\tbase = "Base.Ability.Ult.Cast"\n\t\tvolume = 1.0',
        'Yamato.A4.ShadowForm.Cast = \n\t{\n\t\tbase = "Base.Ability.Ult.Cast"\n\t\tvolume = 5.0',
    )
    # Hook Charged Heavy Melee to Black Flash SFX!
    old_charged = '''\tYamato.Melee.Swing.Charged = 
\t{
\t\tbase = "Hero.Default.Melee.Charged"'''
    new_charged = '''\tYamato.Melee.Swing.Charged = 
\t{
\t\tbase = "Hero.Default.Melee.Charged"
\t\tvolume = 4.0
\t\tvsnd_files = "sounds/abilities/yamato/yuta_custom/black_flash_melee.vsnd"'''
    txt = txt.replace(old_charged, new_charged)

    open(dst, "w", encoding="utf-8").write(txt)
    print("Patched yamato.vsndevts.")


def main():
    build_character_materials()
    build_vfx_textures()
    recolor_vpcf_particles()
    draw_hud_icons()
    build_soundevents()
    print("ALL VISUAL & SOUNDEVENT SOURCES READY IN:", ADDON_SRC)


if __name__ == "__main__":
    main()
