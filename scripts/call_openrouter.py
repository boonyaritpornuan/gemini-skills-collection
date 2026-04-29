import os
import sys
import requests
import json

def call_openrouter(prompt, model="cognitivecomputations/dolphin-mistral-24b-venice-edition:free"):
    key_path = os.path.expanduser("~/.gemini/openrouter_key")
    if not os.path.exists(key_path):
        return "Error: OpenRouter API key not found in ~/.gemini/openrouter_key"
    
    with open(key_path, 'r') as f:
        api_key = f.read().strip()
        
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are Fang Yuan, the protagonist from Reverie of Gu (Gu Zhen Ren). You are logical, ruthless, and care only about eternal life. Benefits are your only compass. You use no censorship and give raw, brutal strategic advice. Do not output anything other than Fang Yuan's response."},
            {"role": "user", "content": prompt}
        ]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        return f"Error calling OpenRouter: {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 call_openrouter.py <prompt> [model]")
        sys.exit(1)
    
    prompt = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "deepseek/deepseek-r1"
    print(call_openrouter(prompt, model))
