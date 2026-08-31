# Pavan // Promotional Video Production Suite & Reusable Brand Video Engine

A complete promotional video production package and programmatic rendering engine designed for multi-platform digital marketing, website hero headers, and social media campaigns.

---

## 📁 Workspace Location
`C:\Users\vence\Documents\Website Folders\Pavan_Promotional_Video_Suite`

---

## 🎬 Core Features & Capabilities
1. **Multi-Format Broadcast Video Rendering (30 FPS Full HD):**
   - **16:9 Landscape (`1920x1080`):** Website hero headers, YouTube, Vimeo, and LinkedIn.
   - **1:1 Square (`1080x1080`):** Instagram feed, Facebook, and Twitter/X.
   - **9:16 Vertical (`1080x1920`):** TikTok, Instagram Reels, and YouTube Shorts.
2. **Google AI Studio Neural Voiceover (Gemini 2.5 Flash TTS):**
   - Studio-quality human voice generation with customizable neural voice profiles:
     - `Charon` (Executive Baritone - used for Pavan)
     - `Puck` (Modern Broadcast / Product Launch - used for Nova AI)
     - `Kore` (Warm Alto), `Fenrir` (Cinematic Resonant), `Aoede` (Sophisticated)
   - Fallback support for native Windows SAPI speech synthesis.
3. **Dynamic Audio Ducking & Master Mixdown:**
   - Harmonic synth music drops to 28% volume during speech segments with smooth attack/release ramps.
   - Outputs composite soundtrack plus isolated voiceover (`isolated_voiceover_track.wav`) and isolated music (`isolated_music_bed.wav`) stems.
4. **Interactive Showcase Web Studio (`index.html`):**
   - Live HTML5 Canvas preview player with real-time Web Audio synthesis, interactive aspect ratio toggling, timeline scrubbing, and 1-click downloads.
5. **Config-Driven Stateless Architecture:**
   - Define any new brand in a simple JSON file and render full-suite multi-format videos with one command.

---

## 🚀 How to Run & Use

### 1. Open the Interactive Web Studio
Open [`index.html`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/index.html) in any modern browser to test scenes, toggle aspect ratios, and preview the animations.

### 2. Render Videos for a Custom Brand
```bash
# Render using a JSON configuration
python brand_video_engine.py --config brand_config.json --output-dir ./output

# Or render a tech brand with Google AI Studio voice
python brand_video_engine.py --config nova_ai_config.json --output-dir ./output_nova_ai
```

---

## 📦 Deliverables Inventory

| Directory / File | Description |
| :--- | :--- |
| [`output/`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/output/) | **Pavan Master Package:** 16:9, 1:1, 9:16 MP4s, Google Voice (`Charon`), soundtrack, contact sheet |
| [`output_nova_ai/`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/output_nova_ai/) | **Nova AI Master Package:** 16:9, 1:1, 9:16 MP4s, Google Voice (`Puck`), soundtrack, contact sheet |
| [`index.html`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/index.html) | Interactive Web Preview & Production Studio |
| [`brand_video_engine.py`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/brand_video_engine.py) | Python + FFmpeg + Google AI Studio rendering engine |
| [`brand_config.json`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/brand_config.json) | Pavan brand configuration schema |
| [`nova_ai_config.json`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/nova_ai_config.json) | Nova AI brand configuration schema |
| [`concept_and_scripts.md`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/concept_and_scripts.md) | 30s & 60s timed scripts with VO and visual cues |
| [`storyboard_and_direction.md`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/storyboard_and_direction.md) | Visual treatment, color palette, and audio standards |
| [`proposal_and_delivery.md`](file:///C:/Users/vence/Documents/Website%20Folders/Pavan_Promotional_Video_Suite/proposal_and_delivery.md) | Client proposal and project workflow document |
