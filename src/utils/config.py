
import json

def load_config(config_path):
    """
    Loads the configuration from a JSON file.
    """
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: Config file '{config_path}' not found. Using default settings.")
        return {}
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from '{config_path}'. Using default settings.")
        return {}
