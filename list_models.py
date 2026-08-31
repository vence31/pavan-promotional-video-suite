import os
import json
import urllib.request

env_file = 'C:/Users/vence/Documents/all_api_keys.env'
gemini_key = None
with open(env_file, 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith('GEMINI_API_KEY='):
            gemini_key = line.strip().split('=', 1)[1].strip('"\'')
            break

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode('utf-8'))
    print("Available Gemini Models:")
    for m in data.get('models', []):
        print(f" - {m['name']} (supportedMethods: {m.get('supportedGenerationMethods')})")
