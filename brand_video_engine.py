#!/usr/bin/env python3
"""
Modular Brand Video Engine with Google AI Studio Studio-Quality Voiceover
Supports:
  1. Google AI Studio (Gemini Flash TTS) Neural Voices (Puck, Charon, Kore, Fenrir, Aoede)
  2. Native SAPI TTS fallback
  3. Dynamic harmonic soundtrack with automated voice-ducking
  4. Multi-format broadcast MP4 videos (16:9, 1:1, 9:16) @ 30 FPS
  5. 4K Visual Storyboard contact sheet
  6. Isolated stems export (isolated_voiceover_track.wav, isolated_music_bed.wav, soundtrack.wav)

Usage:
    python brand_video_engine.py --config nova_ai_config.json --output-dir ./output_nova_ai
"""

import os
import sys
import json
import math
import wave
import base64
import argparse
import subprocess
import tempfile
import urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------
# GOOGLE AI STUDIO / GEMINI TTS GENERATOR
# ---------------------------------------------------------
def get_gemini_api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        env_file = "C:/Users/vence/Documents/all_api_keys.env"
        if os.path.exists(env_file):
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("GEMINI_API_KEY="):
                        key = line.strip().split("=", 1)[1].strip("\"'")
                        break
    return key

def generate_google_ai_studio_vo(text, output_wav, voice_name="Puck", api_key=None):
    if not api_key:
        api_key = get_gemini_api_key()
    if not api_key:
        return False

    model = "gemini-2.5-flash-preview-tts"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    payload = {
        "contents": [{
            "parts": [{"text": f"Read the following promotional voiceover sentence clearly, naturally, and authoritatively with professional studio broadcast inflection: '{text}'"}]
        }],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice_name
                    }
                }
            }
        }
    }

    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            candidates = res.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                audio_part = next((p for p in parts if "inlineData" in p), None)
                if audio_part:
                    audio_bytes = base64.b64decode(audio_part["inlineData"]["data"])
                    raw_pcm_temp = output_wav + ".raw.bin"
                    with open(raw_pcm_temp, "wb") as f:
                        f.write(audio_bytes)
                    # Convert 24kHz raw PCM to WAV
                    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", raw_pcm_temp, output_wav]
                    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if os.path.exists(raw_pcm_temp):
                        os.remove(raw_pcm_temp)
                    return True
    except Exception as e:
        print(f"  [WARN] Google AI Studio TTS request error: {e}")
    return False

def generate_sapi_vo_audio(text, output_wav, rate=0):
    try:
        import win32com.client
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        filestream = win32com.client.Dispatch("SAPI.SpFileStream")
        speaker.Rate = rate
        filestream.Open(output_wav, 3, False)
        speaker.AudioOutputStream = filestream
        speaker.Speak(text)
        filestream.Close()
        return True
    except Exception as e:
        print(f"  [WARN] SAPI TTS generation error: {e}")
        return False

def generate_scene_voice(text, output_wav, provider="google_ai_studio", voice_name="Puck", rate=0):
    if provider == "google_ai_studio":
        success = generate_google_ai_studio_vo(text, output_wav, voice_name=voice_name)
        if success:
            return True
        print("  [INFO] Falling back to Windows SAPI Speech Engine...")
    return generate_sapi_vo_audio(text, output_wav, rate=rate)

# ---------------------------------------------------------
# MASTER AUDIO ENGINE & DUCKING
# ---------------------------------------------------------
def build_master_audio(audio_cfg, scenes, output_wav, temp_dir):
    duration_sec = audio_cfg.get("duration_sec", 30.0)
    sample_rate = audio_cfg.get("sample_rate", 44100)
    bpm = audio_cfg.get("bpm", 110)
    enable_tts = audio_cfg.get("enable_tts", True)
    tts_provider = audio_cfg.get("tts_provider", "google_ai_studio")
    voice_name = audio_cfg.get("voice_name", "Puck")
    tts_rate = audio_cfg.get("tts_rate", 0)
    chords = audio_cfg.get("chords", [
        [130.81, 155.56, 196.00],
        [103.83, 130.81, 155.56],
        [155.56, 196.00, 233.08],
        [116.54, 146.83, 174.61]
    ])

    total_samples = int(duration_sec * sample_rate)
    music_audio = np.zeros(total_samples, dtype=np.float32)
    vo_audio = np.zeros(total_samples, dtype=np.float32)
    ducking_mask = np.ones(total_samples, dtype=np.float32)
    t = np.linspace(0, duration_sec, total_samples, endpoint=False)

    # 1. Synthesize Scene Voiceovers
    if enable_tts:
        print(f"  Synthesizing scene voiceovers via {tts_provider.upper()} (Voice: '{voice_name}')...")
        for i, sc in enumerate(scenes):
            vo_text = sc.get("vo", "")
            if not vo_text:
                continue
            
            raw_vo_file = os.path.join(temp_dir, f"raw_vo_{i}.wav")
            resampled_vo_file = os.path.join(temp_dir, f"vo_44k_{i}.wav")
            
            if generate_scene_voice(vo_text, raw_vo_file, provider=tts_provider, voice_name=voice_name, rate=tts_rate):
                # Resample raw output to 44.1 kHz Mono via ffmpeg
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw_vo_file, "-ar", str(sample_rate), "-ac", "1", resampled_vo_file]
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                if os.path.exists(resampled_vo_file):
                    with wave.open(resampled_vo_file, 'r') as wf:
                        n_frames = wf.getnframes()
                        vo_bytes = wf.readframes(n_frames)
                        vo_samples = np.frombuffer(vo_bytes, dtype=np.int16).astype(np.float32) / 32768.0

                    # Align VO start time ~0.35s after scene transition
                    start_sec = sc["start"] + 0.35
                    start_idx = int(start_sec * sample_rate)
                    end_idx = min(total_samples, start_idx + len(vo_samples))
                    actual_len = end_idx - start_idx

                    if actual_len > 0:
                        vo_audio[start_idx:end_idx] += vo_samples[:actual_len] * 0.95
                        # Apply ducking (lower music volume to 28% during speech)
                        duck_start = max(0, start_idx - int(0.2 * sample_rate))
                        duck_end = min(total_samples, end_idx + int(0.3 * sample_rate))
                        ducking_mask[duck_start:duck_end] = 0.28

    # 2. Harmonic chord progression
    chord_len = duration_sec / max(1, len(chords))
    for i, chord in enumerate(chords):
        c_start = int(i * chord_len * sample_rate)
        c_end = int(min(duration_sec, (i + 1) * chord_len) * sample_rate)
        t_sub = t[c_start:c_end] - (i * chord_len)
        env = np.sin(np.pi * (t_sub / (c_end - c_start) * sample_rate)) ** 0.5
        for freq in chord:
            music_audio[c_start:c_end] += 0.12 * env * np.sin(2 * np.pi * freq * t_sub)
            music_audio[c_start:c_end] += 0.05 * env * np.sin(2 * np.pi * (freq * 2) * t_sub)

    # 3. Rhythmic bass punches & off-beat hats
    beat_dur = 60.0 / bpm
    for i in range(int(duration_sec / beat_dur)):
        hit_idx = int(i * beat_dur * sample_rate)
        punch_len = int(0.25 * sample_rate)
        if hit_idx + punch_len < total_samples:
            p_t = np.linspace(0, 0.25, punch_len, endpoint=False)
            freq_env = 120 * np.exp(-p_t * 24) + 48
            music_audio[hit_idx:hit_idx + punch_len] += 0.40 * np.sin(2 * np.pi * freq_env * p_t) * np.exp(-p_t * 12)
        if i % 2 == 1:
            hat_len = int(0.06 * sample_rate)
            if hit_idx + hat_len < total_samples:
                hat_t = np.linspace(0, 0.06, hat_len, endpoint=False)
                music_audio[hit_idx:hit_idx + hat_len] += np.random.uniform(-0.15, 0.15, hat_len) * np.exp(-hat_t * 50)

    # 4. Composite Mix & Normalization
    final_mix = (music_audio * ducking_mask) + vo_audio

    max_val = np.max(np.abs(final_mix))
    if max_val > 0:
        final_mix = (final_mix / max_val) * 0.94

    # Save isolated stems
    stems_dir = os.path.dirname(output_wav)
    vo_stem_path = os.path.join(stems_dir, "isolated_voiceover_track.wav")
    music_stem_path = os.path.join(stems_dir, "isolated_music_bed.wav")
    
    with wave.open(vo_stem_path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes((vo_audio * 32767).astype(np.int16).tobytes())

    with wave.open(music_stem_path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes((music_audio * 32767).astype(np.int16).tobytes())

    int_audio = (final_mix * 32767).astype(np.int16)
    with wave.open(output_wav, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(int_audio.tobytes())

    return output_wav

# ---------------------------------------------------------
# GRAPHICS & FRAME DRAWING
# ---------------------------------------------------------
def get_scene(t, scenes):
    for s in scenes:
        if s["start"] <= t < s["end"]:
            return s
    return scenes[-1]

def draw_frame(t, width, height, brand_cfg, scenes, total_dur):
    img = Image.new("RGB", (width, height), (10, 15, 29))
    draw = ImageDraw.Draw(img)

    scene = get_scene(t, scenes)
    local_t = t - scene["start"]
    scene_dur = scene["end"] - scene["start"]

    alpha = 1.0
    fade_time = 0.45
    if local_t < fade_time:
        alpha = local_t / fade_time
    elif (scene_dur - local_t) < fade_time:
        alpha = (scene_dur - local_t) / fade_time
    alpha = max(0.0, min(1.0, alpha))

    # Background matrix grid
    cx, cy = width // 2, height // 2
    grid_spacing = 80 if width > 1200 else 60
    grid_offset = int((t * 20) % grid_spacing)
    for gx in range(-grid_spacing, width + grid_spacing, grid_spacing):
        draw.line([(gx + grid_offset, 0), (gx + grid_offset, height)], fill=(18, 25, 45), width=1)
    for gy in range(-grid_spacing, height + grid_spacing, grid_spacing):
        draw.line([(0, gy + grid_offset), (width, gy + grid_offset)], fill=(18, 25, 45), width=1)

    # Ambient glow
    orb_color = tuple(scene.get("accent", [255, 180, 50]))
    orb_radius = int(min(width, height) * 0.35 + 20 * math.sin(t * 2.5))
    for r in range(orb_radius, 0, -25):
        factor = (r / orb_radius)
        c = (
            int(10 + (orb_color[0] * 0.15) * (1 - factor)),
            int(15 + (orb_color[1] * 0.15) * (1 - factor)),
            int(29 + (orb_color[2] * 0.15) * (1 - factor))
        )
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)

    # Rotating geometric ring
    rot_angle = t * 0.6
    ring_r = int(min(width, height) * 0.28)
    num_points = 6
    points = []
    for i in range(num_points):
        ang = rot_angle + (i * 2 * math.pi / num_points)
        points.append((cx + ring_r * math.cos(ang), cy + ring_r * math.sin(ang)))
    for i in range(num_points):
        p1 = points[i]
        p2 = points[(i + 1) % num_points]
        draw.line([p1, p2], fill=(int(orb_color[0] * 0.4), int(orb_color[1] * 0.4), int(orb_color[2] * 0.4)), width=2)
        draw.ellipse([p1[0]-4, p1[1]-4, p1[0]+4, p1[1]+4], fill=orb_color)

    # Typography
    try:
        font_badge = ImageFont.truetype(brand_cfg.get("body_font", "arial.ttf"), int(width * 0.016))
        font_head = ImageFont.truetype(brand_cfg.get("primary_font", "arialbd.ttf"), int(width * 0.046))
        font_sub = ImageFont.truetype(brand_cfg.get("body_font", "arial.ttf"), int(width * 0.022))
        font_brand = ImageFont.truetype(brand_cfg.get("primary_font", "arialbd.ttf"), int(width * 0.020))
    except Exception:
        font_badge = font_head = font_sub = font_brand = ImageFont.load_default()

    brand_name = brand_cfg.get("name", "BRAND")
    tag = brand_cfg.get("header_tag", "OFFICIAL PROMO")
    draw.text((int(width * 0.06), int(height * 0.07)), f"{brand_name} // {tag}", fill=(200, 210, 230), font=font_brand)
    draw.text((int(width * 0.82), int(height * 0.07)), f"00:{int(t):02d} / 00:{int(total_dur):02d}", fill=(120, 140, 170), font=font_brand)

    slide_y = int(25 * (1.0 - alpha))
    center_y = cy - int(height * 0.05) + slide_y

    # Badge Pill
    badge_text = scene.get("badge", "")
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bx = cx - (bw // 2)
    by = center_y - int(height * 0.12)
    draw.rounded_rectangle([bx - 18, by - 8, bx + bw + 18, by + bh + 8], radius=14, fill=(25, 35, 60), outline=orb_color, width=1)
    draw.text((bx, by), badge_text, fill=orb_color, font=font_badge)

    # Headline
    head_text = scene.get("headline", "")
    h_bbox = draw.textbbox((0, 0), head_text, font=font_head)
    draw.text((cx - ((h_bbox[2] - h_bbox[0]) // 2), center_y - int(height * 0.02)), head_text, fill=(255, 255, 255), font=font_head)

    # Subtitle
    sub_text = scene.get("subline", "")
    s_bbox = draw.textbbox((0, 0), sub_text, font=font_sub)
    draw.text((cx - ((s_bbox[2] - s_bbox[0]) // 2), center_y + int(height * 0.08)), sub_text, fill=(180, 195, 215), font=font_sub)

    # Progress bar
    bar_w, bar_x, bar_y = int(width * 0.88), int(width * 0.06), int(height * 0.92)
    draw.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + 3], fill=(30, 40, 65))
    draw.rectangle([bar_x, bar_y, bar_x + int(bar_w * (t / total_dur)), bar_y + 3], fill=orb_color)

    return img

def render_video(output_filename, width, height, fps, duration_sec, audio_path, brand_cfg, scenes):
    total_frames = int(duration_sec * fps)
    print(f"  Rendering {os.path.basename(output_filename)} ({width}x{height} @ {fps}fps, {total_frames} frames)...")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "rgb24",
        "-r", str(fps), "-i", "-", "-i", audio_path,
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", output_filename
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in range(total_frames):
        t = f / fps
        frame_img = draw_frame(t, width, height, brand_cfg, scenes, duration_sec)
        proc.stdin.write(frame_img.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"    [SUCCESS] Generated {os.path.basename(output_filename)} ({os.path.getsize(output_filename)} bytes)")

def generate_contact_sheet(output_png, brand_cfg, scenes, total_dur):
    sheet_w, sheet_h = 1920, 1080
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 12, 22))
    s_draw = ImageDraw.Draw(sheet)
    
    sample_times = [s["start"] + 1.5 for s in scenes][:5]
    thumb_w, thumb_h = 560, 315
    grid_coords = [
        (80, 120), (680, 120), (1280, 120),
        (380, 560), (980, 560)
    ]
    
    for i, (st, (gx, gy)) in enumerate(zip(sample_times, grid_coords)):
        frame = draw_frame(st, 1920, 1080, brand_cfg, scenes, total_dur)
        thumb = frame.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (gx, gy))
        accent = tuple(scenes[i].get("accent", [56, 189, 248]))
        s_draw.rectangle([gx-2, gy-2, gx+thumb_w+2, gy+thumb_h+2], outline=accent, width=2)
        
    sheet.save(output_png)
    print(f"  [SUCCESS] Generated Contact Sheet: {os.path.basename(output_png)}")

# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Modular Brand Video Engine with Google AI Studio Voice")
    parser.add_argument("--config", default="brand_config.json", help="Path to brand JSON configuration")
    parser.add_argument("--output-dir", default="output", help="Directory to save rendered deliverables")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        config = json.load(f)

    os.makedirs(args.output_dir, exist_ok=True)
    temp_dir = tempfile.mkdtemp(prefix="brand_video_")
    
    brand_cfg = config.get("brand", {})
    scenes = config.get("scenes", [])
    audio_cfg = config.get("audio", {})
    duration_sec = audio_cfg.get("duration_sec", 30.0)

    print(f"\n=======================================================")
    print(f"  PRODUCING PROMOTIONAL VIDEO SUITE: {brand_cfg.get('name', 'BRAND')}")
    print(f"=======================================================")

    # 1. Generate Google AI Studio Voiceover + Soundtrack Mix
    audio_file = os.path.join(args.output_dir, "soundtrack.wav")
    print(f"\n[Step 1/3] Building Studio Voiceover & Soundtrack Mix...")
    build_master_audio(audio_cfg, scenes, audio_file, temp_dir)
    print(f"  [SUCCESS] Master audio mixed: {audio_file} ({os.path.getsize(audio_file)} bytes)")

    # 2. Render Multi-Format Video Masters
    print(f"\n[Step 2/3] Rendering Video Formats...")
    brand_slug = brand_cfg.get('name', 'brand').lower().replace(' ', '_')
    for fmt in config.get("formats", []):
        out_name = f"{brand_slug}_promo_1080p_{fmt['name']}.mp4"
        out_path = os.path.join(args.output_dir, out_name)
        render_video(
            out_path,
            width=fmt["width"],
            height=fmt["height"],
            fps=fmt.get("fps", 30),
            duration_sec=duration_sec,
            audio_path=audio_file,
            brand_cfg=brand_cfg,
            scenes=scenes
        )

    # 3. Generate Visual Storyboard Contact Sheet
    print(f"\n[Step 3/3] Generating Visual Contact Sheet...")
    sheet_file = os.path.join(args.output_dir, "storyboard_contact_sheet.png")
    generate_contact_sheet(sheet_file, brand_cfg, scenes, duration_sec)

    print(f"\n=======================================================")
    print(f"  ALL DELIVERABLES COMPLETE IN: {args.output_dir}")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
