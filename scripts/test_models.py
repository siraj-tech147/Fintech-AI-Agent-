import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("NVIDIA_API_KEY")
headers = {"Authorization": f"Bearer {api_key}"}

try:
    res = requests.get("https://integrate.api.nvidia.com/v1/models", headers=headers)
    if res.status_code == 200:
        models = [m['id'] for m in res.json().get('data', [])]
        deepseek_models = [m for m in models if 'deepseek' in m.lower()]
        print("Available DeepSeek Models:", deepseek_models)
    else:
        print("Error fetching models. Status:", res.status_code)
        print("Response:", res.text)
except Exception as e:
    print("Failed to connect:", e)
