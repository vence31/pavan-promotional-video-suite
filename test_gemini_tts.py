import os
import json
import base64
import urllib.request
import subprocess

env_file = 'C:/Users/vence/Documents/all_api_keys.env'
gemini_key = None
with open(env_file, 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith('GEMINI_API_KEY='):
            gemini_key = line.strip().split('=', 1)[1].strip('"\'')
            break

model = "gemini-2.5-flash-preview-tts"
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"

payload = {
    "contents": [{
        "parts": [{"text": "Read the following promotional voiceover sentence clearly, naturally, and authoritatively with professional studio broadcast inflection: 'In the era of hyper-scale intelligence, speed is nothing without autonomy.'"}]
    }],
    "generationConfig": {
        "responseModalities": ["AUDIO"],
        "speechConfig": {
            "voiceConfig": {
                "prebuiltVoiceConfig": {
                    "voiceName": "Puck"
                }
            }
        }
    }
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        candidates = res.get('candidates', [])
        if candidates:
            parts = candidates[0].get('content', {}).get('parts', [])
            audio_part = next((p for p in parts if 'inlineData' in p), None)
            if audio_part:
                mime_type = audio_part['inlineData']['mimeType']
                audio_bytes = base64.b64decode(audio_part['inlineData']['data'])
                print(f"Successfully generated Google AI Studio Voice audio! ({len(audio_bytes)} bytes, mime: {mime_type})")
                with open("gemini_voice_raw.bin", "wb") as f:
                    f.write(audio_bytes)
                
                # Convert raw PCM (usually 24000Hz PCM 16-bit) to WAV using ffmpeg
                cmd = ["ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "gemini_voice_raw.bin", "gemini_voice_test.wav"]
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print("Converted to gemini_voice_test.wav successfully!")
            else:
                print(f"No inlineData audio part found: {res}")
        else:
            print(f"No candidates returned: {res}")
except Exception as e:
    print(f"Error: {e}")
