import os
import json

# ========== 读取配置文件 config.txt ==========
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.txt')

def load_config():
    """加载配置文件，若文件不存在则创建默认配置"""
    default_config = {
        "HOST": "0.0.0.0",
        "PORT": 5000,
        "DEBUG": True,
        "JSON_AS_ASCII": False,
        "DATABASE_URI": "sqlite:///paper.db"
    }

    if not os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=4)
        return default_config
    else:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            try:
                config = json.load(f)
                return config
            except json.JSONDecodeError:
                print("配置文件格式错误，使用默认配置")
                return default_config


config = load_config()

DEBUG = config.get('DEBUG', True)
json_entry_path = config.get('json_entry_path')
HOST = config.get('HOST')
PORT = config.get('PORT')
OCR_TOKEN = config.get('OCR_TOKEN')
OCR_USERNAME = config.get('OCR_USERNAME')
OCR_HOST = config.get('OCR_HOST')
HANVON_HOST = config.get('HANVON_HOST')


