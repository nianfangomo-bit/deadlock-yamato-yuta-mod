import os
import subprocess
import numpy as np
import wave

FFMPEG = r"F:\hlae_latest\ffmpeg\bin\ffmpeg.exe"
RAW_AUDIO = r"F:\ai死锁\raw_assets\audio"
OUT_SOUNDS = r"F:\ai死锁\addon_src\sounds\abilities\yamato"
SR = 44100

os.makedirs(os.path.join(OUT_SOUNDS, "a1_power_slash", "new"), exist_ok=True)
os.makedirs(os.path.join(OUT_SOUNDS, "a2_flying_strike"), exist_ok=True)
os.makedirs(os.path.join(OUT_SOUNDS, "a4_shadow_form"), exist_ok=True)
os.makedirs(os.path.join(OUT_SOUNDS, "yuta_custom"), exist_ok=True)


def write_wav(path, samples, sr=SR):
    samples = np.clip(samples, -1.0, 1.0)
    if samples.ndim == 1:
        samples = np.stack([samples, samples], axis=-1)
    pcm = (samples * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synth_cursed_swell(duration=3.2):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    env = (t / duration) ** 1.6 * np.exp(-np.maximum(0, t - duration * 0.85) * 12)
    freq = 48.0 + 95.0 * (t / duration) ** 2.2
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * 0.6 + np.sin(phase * 2.01) * 0.25 + np.sin(phase * 3.03) * 0.12
    # eerie metallic shimmer
    shimmer = np.sin(2 * np.pi * 620 * t + 3.0 * np.sin(2 * np.pi * 6.5 * t)) * 0.08 * (t / duration)
    noise = np.random.randn(len(t)) * 0.05 * (t / duration) ** 2
    sig = (sub + shimmer + noise) * env * 0.75
    return np.stack([sig, sig], axis=-1)


def synth_rika_boom(duration=3.8):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    # Massive sub-bass impact at t=0.05
    t0 = np.maximum(0, t - 0.04)
    boom_freq = 110.0 * np.exp(-t0 * 5.5) + 34.0
    boom_phase = 2 * np.pi * np.cumsum(boom_freq) / SR
    boom = np.sin(boom_phase) * np.exp(-t0 * 1.6) * (t >= 0.04)
    # Dark cursed aura roar texture
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(len(t))
    # simple moving average low-pass
    kernel = np.ones(18) / 18.0
    dark_noise = np.convolve(noise, kernel, mode="same") * np.exp(-t0 * 1.1) * 0.45
    sig = np.tanh((boom * 0.9 + dark_noise) * 1.4) * 0.8
    return np.stack([sig, sig], axis=-1)


def synth_rika_loop(duration=6.0):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    # Seamless loop using integer cycles over duration
    f1 = 42.0  # 252 cycles in 6s
    f2 = 63.0  # 378 cycles
    lfo = 0.7 + 0.3 * np.sin(2 * np.pi * (2.0 / duration) * t)
    drone = (np.sin(2 * np.pi * f1 * t) * 0.55 + np.sin(2 * np.pi * f2 * t) * 0.25) * lfo
    eerie = np.sin(2 * np.pi * 312.0 * t + 2.0 * np.sin(2 * np.pi * (3.0 / duration) * t)) * 0.06
    sig = (drone + eerie) * 0.42
    return np.stack([sig, sig], axis=-1)


def synth_cleave_slashes(duration=1.8):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    rng = np.random.default_rng(7)
    sig = np.zeros_like(t)
    # 5 rapid razor-sharp Sukuna Cleave grid cuts
    cuts = [0.02, 0.14, 0.23, 0.31, 0.42]
    for i, c in enumerate(cuts):
        dt = t - c
        mask = (dt >= 0) & (dt < 0.22)
        env = np.zeros_like(t)
        env[mask] = np.exp(-dt[mask] * 26.0) * np.minimum(1.0, dt[mask] * 250.0)
        # high metallic sweep + crisp white noise slice
        sweep = np.sin(2 * np.pi * (2800 - 1600 * np.clip(dt * 4, 0, 1) + i * 240) * np.maximum(0, dt))
        slice_n = rng.standard_normal(len(t))
        sig += (sweep * 0.38 + slice_n * 0.45) * env
    # deep sub punch on final cut
    dtf = np.maximum(0, t - 0.14)
    sub = np.sin(2 * np.pi * (85 * np.exp(-dtf * 8) + 38) * dtf) * np.exp(-dtf * 4.5) * (t >= 0.14) * 0.65
    sig = np.tanh((sig + sub) * 1.3) * 0.85
    return np.stack([sig, sig], axis=-1)


def synth_black_flash(duration=1.9):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    rng = np.random.default_rng(99)
    # Spatial distortion pre-crack + massive Black Flash thunder impact
    dt = np.maximum(0, t - 0.05)
    # violent bass drop
    freq = 140 * np.exp(-dt * 12) + 30
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-dt * 2.8) * (t >= 0.05)
    # electric crackle bursts
    crackle = np.zeros_like(t)
    for k in range(12):
        ts = 0.04 + k * 0.045
        m = (t >= ts) & (t < ts + 0.03)
        crackle[m] += rng.standard_normal(np.sum(m)) * np.exp(-(t[m] - ts) * 90) * (1.0 - k / 14.0)
    # high ringing resonance
    ring = np.sin(2 * np.pi * 1450 * dt) * np.exp(-dt * 9.0) * 0.15 * (t >= 0.05)
    sig = np.tanh((sub * 1.1 + crackle * 0.9 + ring) * 1.5) * 0.88
    return np.stack([sig, sig], axis=-1)


def synth_chain_dash(duration=1.2):
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    rng = np.random.default_rng(13)
    # cursed chain rattle + high-speed whoosh
    env = np.exp(-t * 3.8) * np.minimum(1.0, t * 40)
    whoosh = rng.standard_normal(len(t)) * env * 0.45
    chain = np.sin(2 * np.pi * (950 + 400 * np.sin(2 * np.pi * 28 * t)) * t) * env * 0.25
    sig = np.tanh((whoosh + chain) * 1.2) * 0.78
    return np.stack([sig, sig], axis=-1)


def run_ff(args):
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + args
    subprocess.run(cmd, check=True)


def mix_voice_and_sfx(voice_wav, sfx_wav, out_wav, voice_filter="anull", voice_vol=1.35, sfx_vol=0.75):
    if voice_wav and os.path.exists(voice_wav):
        fc = (
            f"[0:a]aresample={SR},aformat=channel_layouts=stereo,{voice_filter},volume={voice_vol}[v];"
            f"[1:a]aresample={SR},aformat=channel_layouts=stereo,volume={sfx_vol}[s];"
            f"[v][s]amix=inputs=2:duration=longest:dropout_transition=0.2,alimiter=limit=0.95[out]"
        )
        run_ff(["-i", voice_wav, "-i", sfx_wav, "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "-ac", "2", out_wav])
    else:
        run_ff(["-i", sfx_wav, "-ar", str(SR), "-ac", "2", out_wav])


def main():
    tmp = r"F:\ai死锁\raw_assets\audio\_sfx_tmp"
    os.makedirs(tmp, exist_ok=True)

    # 1. Generate synthesized SFX beds
    swell_wav = os.path.join(tmp, "cursed_swell.wav")
    boom_wav = os.path.join(tmp, "rika_boom.wav")
    loop_wav = os.path.join(tmp, "rika_loop.wav")
    cleave_wav = os.path.join(tmp, "cleave_sfx.wav")
    bf_wav = os.path.join(tmp, "black_flash_sfx.wav")
    chain_wav = os.path.join(tmp, "chain_dash_sfx.wav")

    write_wav(swell_wav, synth_cursed_swell(3.0))
    write_wav(boom_wav, synth_rika_boom(3.8))
    write_wav(loop_wav, synth_rika_loop(6.0))
    write_wav(cleave_wav, synth_cleave_slashes(1.8))
    write_wav(bf_wav, synth_black_flash(1.9))
    write_wav(chain_wav, synth_chain_dash(1.2))

    # 2. Build Ultimate (Shadow Form -> Rika Manifestation)
    # Delay: Yuta shouts "来い、里香！" + cursed swell
    mix_voice_and_sfx(
        os.path.join(RAW_AUDIO, "yuta_summon_rika.wav"),
        swell_wav,
        os.path.join(OUT_SOUNDS, "a4_shadow_form", "yamato_shadow_form_delay.wav"),
        voice_filter="aecho=0.8:0.85:45:0.35,highpass=f=120",
        voice_vol=1.8,
        sfx_vol=0.65,
    )

    # Cast: Rika eerie demonic double-layered roar + shockwave boom!
    rika_raw = os.path.join(RAW_AUDIO, "rika_roar.wav")
    rika_demon = os.path.join(tmp, "rika_demon.wav")
    if os.path.exists(rika_raw):
        # Layer original screech + pitch-dropped demonic growl + dark echo
        fc = (
            f"[0:a]aresample={SR},aformat=channel_layouts=stereo,asplit=2[hi][lo];"
            f"[hi]aecho=0.8:0.9:60|120:0.45|0.25,volume=1.1[h2];"
            f"[lo]asetrate={int(SR*0.76)},aresample={SR},atempo=1.28,lowpass=f=1800,aecho=0.8:0.9:80:0.5,volume=1.35[l2];"
            f"[h2][l2]amix=inputs=2:duration=longest,alimiter=limit=0.95[out]"
        )
        run_ff(["-i", rika_raw, "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "-ac", "2", rika_demon])
    mix_voice_and_sfx(
        rika_demon if os.path.exists(rika_demon) else None,
        boom_wav,
        os.path.join(OUT_SOUNDS, "a4_shadow_form", "yamato_shadow_form_cast.wav"),
        voice_filter="anull",
        voice_vol=1.7,
        sfx_vol=0.72,
    )

    # Loop: Rika aura loop
    run_ff(["-i", loop_wav, "-ar", str(SR), "-ac", "2", os.path.join(OUT_SOUNDS, "a4_shadow_form", "yamato_shadow_transformation_lp.wav")])

    # Expire: Rika whisper fading away
    mix_voice_and_sfx(
        os.path.join(RAW_AUDIO, "rika_expire.wav"),
        loop_wav,
        os.path.join(OUT_SOUNDS, "a4_shadow_form", "yamato_shadow_form_expire.wav"),
        voice_filter="aecho=0.8:0.88:90|180:0.45|0.25",
        voice_vol=1.6,
        sfx_vol=0.25,
    )

    # 3. Build 1st Ability (Power Slash -> Sukuna Cleave 「捌」)
    mix_voice_and_sfx(
        os.path.join(RAW_AUDIO, "yuta_cleave.wav"),
        cleave_wav,
        os.path.join(OUT_SOUNDS, "a1_power_slash", "new", "yamato_power_slash_cast_max.wav"),
        voice_filter="aecho=0.8:0.8:35:0.25",
        voice_vol=1.75,
        sfx_vol=0.85,
    )
    run_ff(["-i", cleave_wav, "-ar", str(SR), "-ac", "2", os.path.join(OUT_SOUNDS, "a1_power_slash", "new", "yamato_power_slash_cast.wav")])

    # 4. Build 3rd Ability (Crimson Slash -> Black Flash 「黒閃」) & Heavy Melee
    mix_voice_and_sfx(
        os.path.join(RAW_AUDIO, "yuta_black_flash.wav"),
        bf_wav,
        os.path.join(OUT_SOUNDS, "yamato_crimson_slash_cast.wav"),
        voice_filter="aecho=0.8:0.82:45:0.3",
        voice_vol=1.65,
        sfx_vol=0.85,
    )
    run_ff(["-i", bf_wav, "-ar", str(SR), "-ac", "2", os.path.join(OUT_SOUNDS, "yuta_custom", "black_flash_melee.wav")])

    # 5. Build 2nd Ability (Flying Strike -> Cursed Chain Dash)
    run_ff(["-i", chain_wav, "-ar", str(SR), "-ac", "2", os.path.join(OUT_SOUNDS, "a2_flying_strike", "yamato_flying_strike_cast.wav")])

    print("ALL CUSTOM YUTA & RIKA AUDIO MASTERED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
