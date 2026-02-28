import json
import os

CONFIG_FILE = "tapo_studio_config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                data = json.load(f)
                # Ensure background key exists, default to True Black if missing in file
                if "background" not in data:
                    data["background"] = "True Black"
                return data
        except Exception as e:
            print(f"Error loading config: {e}")
            pass
    return {"email": "", "password": "", "ip": "", "background": "True Black"}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)
