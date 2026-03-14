import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "data", "config.json")

def load_config():
    if not os.path.exists(CONFIG_PATH):
        return {"provider": "gemini", "api_key": ""}
    with open(CONFIG_PATH, "r") as f:
        cfg = json.load(f)

    # strip environment-variable style prefix if present
    key = cfg.get("api_key", "")
    if isinstance(key, str) and key.upper().startswith("GEMINI_API_KEY="):
        _, _, key = key.partition("=")
        cfg["api_key"] = key.strip()
    return cfg

def save_config(config):
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=4)