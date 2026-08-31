"""
Video Render Pipeline for Pavan Promotional Video
Renders both 16:9 (1920x1080) and 1:1 (1080x1080) broadcast-quality MP4 videos.
Features:
- Kinetic typography with smooth easing and tracking
- Dynamic geometric motion graphics and background grid depth
- Audio synthesizer generating rhythmic beat + ambient harmonic pads + hit risers
- Multi-format delivery (16:9 Landscape & 1:1 Square)
"""

import os
import sys
import math
import wave
import struct
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# AUDIO GENERATION
# ---------------------------------------------------------
def generate_soundtrack(duration_sec=30, sample_rate=44100, output_wav="soundtrack.wav"):
    total_samples = int(duration_sec * sample_rate)
    audio = np.zeros(total_samples, dtype=np.float32)
    t = np.linspace(0, duration_sec, total_samples, endpoint=False)
    
    bpm = 110
    beat_dur = 60.0 / bpm
    
    # 1. Warm ambient chord progression (C min -> Ab maj -> Eb maj -> Bb maj)
    chords = [
        [130.81, 155.56, 196.00], # C minor
        [103.83, 130.81, 155.56], # Ab major
        [155.56, 196.00, 233.08], # Eb major
        [116.54, 146.83, 174.61]  # Bb major
    ]
    chord_len = duration_sec / 4.0
    
    for i, chord in enumerate(chords):
        c_start = int(i * chord_len * sample_rate)
        c_end = int((i + 1) * chord_len * sample_rate)
        t_sub = t[c_start:c_end] - (i * chord_len)
        env = np.sin(np.pi * (t_sub / chord_len)) ** 0.5
        for freq in chord:
            audio[c_start:c_end] += 0.12 * env * np.sin(2 * np.pi * freq * t_sub)
            audio[c_start:c_end] += 0.05 * env * np.sin(2 * np.pi * (freq * 2) * t_sub)
    
    # 2. Modern rhythmic bass pulses & percussion hits
    for i in range(int(duration_sec / beat_dur)):
        hit_time = i * beat_dur
        hit_idx = int(hit_time * sample_rate)
        
        # Kick bass punch on every beat
        punch_len = int(0.25 * sample_rate)
        if hit_idx + punch_len < total_samples:
            p_t = np.linspace(0, 0.25, punch_len, endpoint=False)
            freq_env = 120 * np.exp(-p_t * 24) + 48
            kick = 0.45 * np.sin(2 * np.pi * freq_env * p_t) * np.exp(-p_t * 12)
            audio[hit_idx:hit_idx + punch_len] += kick
            
        # Hi-hat tick on off-beats
        if i % 2 == 1:
            hat_len = int(0.06 * sample_rate)
            if hit_idx + hat_len < total_samples:
                hat_t = np.linspace(0, 0.06, hat_len, endpoint=False)
                noise = np.random.uniform(-0.15, 0.15, hat_len) * np.exp(-hat_t * 50)
                audio[hit_idx:hit_idx + hat_len] += noise
                
    # 3. Scene transition whooshes / risers at 0s, 6s, 13s, 21s, 26s
    riser_times = [0.0, 6.0, 13.0, 21.0, 26.0]
    for r_time in riser_times:
        r_idx = int(r_time * sample_rate)
        r_dur = 1.2
        r_samples = int(r_dur * sample_rate)
        if r_idx + r_samples < total_samples:
            r_t = np.linspace(0, r_dur, r_samples, endpoint=False)
            sweep = np.sin(2 * np.pi * (200 + 600 * (r_t / r_dur)**2) * r_t)
            sw_env = (r_t / r_dur) * (1.0 - (r_t / r_dur)**4) * 0.2
            audio[r_idx:r_idx + r_samples] += sweep * sw_env

    # Normalize audio
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = (audio / max_val) * 0.92
        
    int_audio = (audio * 32767).astype(np.int16)
    
    with wave.open(output_wav, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(int_audio.tobytes())
        
    return output_wav

# ---------------------------------------------------------
# SCENE DATA & SCRIPTS
# ---------------------------------------------------------
SCENES = [
    {
        "start": 0.0,
        "end": 6.0,
        "badge": "VISION & LEADERSHIP",
        "headline": "MEET PAVAN",
        "subline": "Turning bold ambition into structured momentum.",
        "accent": (255, 180, 50),
        "theme": "intro"
    },
    {
        "start": 6.0,
        "end": 13.0,
        "badge": "THE APPROACH",
        "headline": "PRECISION IN MOTION",
        "subline": "Cutting through the noise with clarity, strategy, and execution.",
        "accent": (56, 189, 248),
        "theme": "strategy"
    },
    {
        "start": 13.0,
        "end": 21.0,
        "badge": "CORE PILLARS",
        "headline": "INNOVATE. EXECUTE. SCALE.",
        "subline": "Delivering measurable results across modern digital landscapes.",
        "accent": (52, 211, 153),
        "theme": "pillars"
    },
    {
        "start": 21.0,
        "end": 26.5,
        "badge": "GLOBAL IMPACT",
        "headline": "TRUSTED BY VISIONARIES",
        "subline": "Empowering businesses and communities to reach the next horizon.",
        "accent": (168, 85, 247),
        "theme": "impact"
    },
    {
        "start": 26.5,
        "end": 30.0,
        "badge": "CONNECT TODAY",
        "headline": "START YOUR JOURNEY",
        "subline": "Discover what's possible with Pavan.",
        "accent": (255, 180, 50),
        "theme": "cta"
    }
]

# ---------------------------------------------------------
# RENDER GRAPHICS FRAME
# ---------------------------------------------------------
def get_scene(t):
    for s in SCENES:
        if s["start"] <= t < s["end"]:
            return s
    return SCENES[-1]

def draw_frame(t, width, height):
    # Base background gradient
    img = Image.new("RGB", (width, height), (10, 15, 29))
    draw = ImageDraw.Draw(img)
    
    scene = get_scene(t)
    local_t = t - scene["start"]
    scene_dur = scene["end"] - scene["start"]
    progress = local_t / scene_dur
    
    # Smooth fade in / out curve
    alpha = 1.0
    fade_time = 0.5
    if local_t < fade_time:
        alpha = local_t / fade_time
    elif (scene_dur - local_t) < fade_time:
        alpha = (scene_dur - local_t) / fade_time
    alpha = max(0.0, min(1.0, alpha))
    
    # 1. Animated background grid & particle rays
    cx, cy = width // 2, height // 2
    grid_spacing = 80 if width > 1200 else 60
    grid_offset = int((t * 20) % grid_spacing)
    
    for gx in range(-grid_spacing, width + grid_spacing, grid_spacing):
        draw.line([(gx + grid_offset, 0), (gx + grid_offset, height)], fill=(18, 25, 45), width=1)
    for gy in range(-grid_spacing, height + grid_spacing, grid_spacing):
        draw.line([(0, gy + grid_offset), (width, gy + grid_offset)], fill=(18, 25, 45), width=1)
        
    # Ambient glowing orb in background
    orb_radius = int(min(width, height) * 0.35 + 20 * math.sin(t * 2.5))
    orb_color = scene["accent"]
    for r in range(orb_radius, 0, -25):
        factor = (r / orb_radius)
        c = (
            int(10 + (orb_color[0] * 0.15) * (1 - factor)),
            int(15 + (orb_color[1] * 0.15) * (1 - factor)),
            int(29 + (orb_color[2] * 0.15) * (1 - factor))
        )
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        
    # 2. Geometric rotating motion rings
    rot_angle = t * 0.6
    ring_r = int(min(width, height) * 0.28)
    num_points = 6
    points = []
    for i in range(num_points):
        ang = rot_angle + (i * 2 * math.pi / num_points)
        px = cx + ring_r * math.cos(ang)
        py = cy + ring_r * math.sin(ang)
        points.append((px, py))
    for i in range(num_points):
        p1 = points[i]
        p2 = points[(i + 1) % num_points]
        draw.line([p1, p2], fill=(int(orb_color[0] * 0.4), int(orb_color[1] * 0.4), int(orb_color[2] * 0.4)), width=2)
        draw.ellipse([p1[0]-4, p1[1]-4, p1[0]+4, p1[1]+4], fill=orb_color)

    # 3. Typography & Badges
    try:
        font_badge = ImageFont.truetype("arial.ttf", int(width * 0.016))
        font_head = ImageFont.truetype("arialbd.ttf", int(width * 0.046))
        font_sub = ImageFont.truetype("arial.ttf", int(width * 0.022))
        font_brand = ImageFont.truetype("arialbd.ttf", int(width * 0.020))
    except Exception:
        font_badge = font_head = font_sub = font_brand = ImageFont.load_default()
        
    # Top Left Brand Tag
    draw.text((int(width * 0.06), int(height * 0.07)), "PAVAN // OFFICIAL PROMO", fill=(200, 210, 230), font=font_brand)
    
    # Top Right Format / Time indicator
    time_str = f"00:{int(t):02d} / 00:30"
    draw.text((int(width * 0.82), int(height * 0.07)), time_str, fill=(120, 140, 170), font=font_brand)

    # Center Content with Smooth Enter Slide
    slide_y = int(25 * (1.0 - alpha))
    center_y = cy - int(height * 0.05) + slide_y
    
    # Badge Pill
    badge_text = scene["badge"]
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    bx = cx - (bw // 2)
    by = center_y - int(height * 0.12)
    
    pill_pad_x, pill_pad_y = 18, 8
    draw.rounded_rectangle([bx - pill_pad_x, by - pill_pad_y, bx + bw + pill_pad_x, by + bh + pill_pad_y], radius=14, fill=(25, 35, 60), outline=scene["accent"], width=1)
    draw.text((bx, by), badge_text, fill=scene["accent"], font=font_badge)
    
    # Main Headline
    head_text = scene["headline"]
    h_bbox = draw.textbbox((0, 0), head_text, font=font_head)
    hw = h_bbox[2] - h_bbox[0]
    hx = cx - (hw // 2)
    hy = center_y - int(height * 0.02)
    draw.text((hx, hy), head_text, fill=(255, 255, 255), font=font_head)
    
    # Subtitle
    sub_text = scene["subline"]
    s_bbox = draw.textbbox((0, 0), sub_text, font=font_sub)
    sw = s_bbox[2] - s_bbox[0]
    sx = cx - (sw // 2)
    sy = hy + int(height * 0.10)
    draw.text((sx, sy), sub_text, fill=(180, 195, 215), font=font_sub)
    
    # 4. Lower Progress Bar
    bar_w = int(width * 0.88)
    bar_x = int(width * 0.06)
    bar_y = int(height * 0.92)
    draw.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + 3], fill=(30, 40, 65))
    progress_total = min(1.0, t / 30.0)
    draw.rectangle([bar_x, bar_y, bar_x + int(bar_w * progress_total), bar_y + 3], fill=scene["accent"])
    
    return img

# ---------------------------------------------------------
# VIDEO RENDERER VIA FFMPEG PIPE
# ---------------------------------------------------------
def render_video(output_filename, width, height, fps=30, duration_sec=30, audio_path="soundtrack.wav"):
    total_frames = int(duration_sec * fps)
    print(f"Rendering {output_filename} ({width}x{height} @ {fps}fps, {total_frames} frames)...")
    
    cmd = [
        "ffmpeg", "-y",
        "-loglevel", "error",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "-",
        "-i", audio_path,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_filename
    ]
    
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    for f in range(total_frames):
        t = f / fps
        frame_img = draw_frame(t, width, height)
        proc.stdin.write(frame_img.tobytes())
        if f % (fps * 5) == 0 or f == total_frames - 1:
            print(f"  Frame {f}/{total_frames} ({int(f/total_frames*100)}%)")
            
    proc.stdin.close()
    proc.wait()
    print(f"Successfully generated: {output_filename}")

# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
if __name__ == "__main__":
    audio_file = os.path.join(OUTPUT_DIR, "soundtrack.wav")
    print("Generating audio track...")
    generate_soundtrack(duration_sec=30, output_wav=audio_file)
    
    # 1. Full HD 16:9 Landscape (1920x1080)
    out_16x9 = os.path.join(OUTPUT_DIR, "pavan_promo_1080p_16x9.mp4")
    if not os.path.exists(out_16x9) or os.path.getsize(out_16x9) == 0:
        render_video(out_16x9, width=1920, height=1080, fps=30, duration_sec=30, audio_path=audio_file)
    
    # 2. Full HD 1:1 Square (1080x1080)
    out_1x1 = os.path.join(OUTPUT_DIR, "pavan_promo_1080p_1x1.mp4")
    if not os.path.exists(out_1x1) or os.path.getsize(out_1x1) == 0:
        render_video(out_1x1, width=1080, height=1080, fps=30, duration_sec=30, audio_path=audio_file)

    # 3. Full HD 9:16 Vertical (1080x1920) for Reels/TikTok/Shorts
    out_9x16 = os.path.join(OUTPUT_DIR, "pavan_promo_1080p_9x16.mp4")
    render_video(out_9x16, width=1080, height=1920, fps=30, duration_sec=30, audio_path=audio_file)
    
    # 4. Generate Storyboard Contact Sheet
    print("Generating Storyboard Contact Sheet...")
    sheet_w, sheet_h = 1920, 1080
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 12, 22))
    s_draw = ImageDraw.Draw(sheet)
    
    sample_times = [3.0, 9.5, 17.0, 23.5, 28.5]
    thumb_w, thumb_h = 560, 315
    grid_coords = [
        (80, 120), (680, 120), (1280, 120),
        (380, 560), (980, 560)
    ]
    
    for i, (st, (gx, gy)) in enumerate(zip(sample_times, grid_coords)):
        frame = draw_frame(st, 1920, 1080)
        thumb = frame.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (gx, gy))
        s_draw.rectangle([gx-2, gy-2, gx+thumb_w+2, gy+thumb_h+2], outline=(56, 189, 248), width=2)
        
    sheet_path = os.path.join(OUTPUT_DIR, "storyboard_contact_sheet.png")
    sheet.save(sheet_path)
    print(f"Saved storyboard contact sheet: {sheet_path}")
    
    print("\nAll deliverables rendered successfully in:", OUTPUT_DIR)
