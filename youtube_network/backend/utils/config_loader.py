import yaml
import os
from dotenv import load_dotenv

def load_config(config_path='config.yaml'):
    """Load configuration from YAML file"""
    load_dotenv()
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Override with environment variables if present
    config['pexels_api_key'] = os.getenv('PEXELS_API_KEY', '')
    config['youtube_client_id'] = os.getenv('YOUTUBE_CLIENT_ID', '')
    config['youtube_client_secret'] = os.getenv('YOUTUBE_CLIENT_SECRET', '')
    
    return config
