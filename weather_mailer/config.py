"""配置管理模块 - 读取和写入 YAML 配置文件"""

import os
import yaml
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "weather_mailer"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

DEFAULT_CONFIG = {
    "weather": {
        "api_key": "",
        "api_host": "",  # API Host，在控制台-设置中查看（如 abcxyz.qweatherapi.com）
        "city_names": [],  # 城市中文名列表，如 ["北京", "上海"]
    },
    "email": {
        "smtp_host": "smtp.qq.com",
        "smtp_port": 587,
        "sender_email": "",
        "sender_password": "",
        "recipients": [],
    },
    "ai": {
        "api_key": "",
        "api_base": "https://api.openai.com/v1",
        "model": "gpt-3.5-turbo",
    },
    "schedule": {
        "cron_time": "0 7 * * *",
    },
}


def ensure_config_dir():
    """确保配置目录存在"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config():
    """加载配置文件，如果不存在则返回默认配置"""
    ensure_config_dir()
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG.copy()
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if config is None:
        return DEFAULT_CONFIG.copy()
    return config


def save_config(config):
    """保存配置到文件"""
    ensure_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    print(f"✅ 配置文件已保存: {CONFIG_FILE}")


def show_config():
    """显示当前配置（隐藏敏感信息）"""
    config = load_config()
    print("=" * 50)
    print("📋 当前配置")
    print("=" * 50)

    print("\n🌤️  天气配置:")
    print(f"  城市: {', '.join(config['weather'].get('city_names', []))}")
    print(f"  API Host: {config['weather'].get('api_host', '(未设置，使用旧版)')}")
    print(f"  API Key: {_mask_key(config['weather'].get('api_key', ''))}")

    print("\n📧 邮件配置:")
    print(f"  SMTP: {config['email'].get('smtp_host', '')}:{config['email'].get('smtp_port', '')}")
    print(f"  发件人: {_mask_email(config['email'].get('sender_email', ''))}")
    print(f"  收件人: {', '.join(config['email'].get('recipients', []))}")

    print(f"\n🤖 AI 配置:")
    print(f"  API Base: {config['ai'].get('api_base', '')}")
    print(f"  Model: {config['ai'].get('model', '')}")
    print(f"  API Key: {_mask_key(config['ai'].get('api_key', ''))}")

    print(f"\n⏰ 定时配置:")
    print(f"  Cron 表达式: {config['schedule'].get('cron_time', '')}")

    print("=" * 50)


def _mask_key(key: str) -> str:
    """掩码显示 API Key"""
    if not key:
        return "(未设置)"
    if len(key) <= 8:
        return key[:4] + "****"
    return key[:6] + "****" + key[-4:]


def _mask_email(email: str) -> str:
    """掩码显示邮箱"""
    if not email:
        return "(未设置)"
    parts = email.split("@")
    if len(parts) == 2 and len(parts[0]) > 2:
        return parts[0][:2] + "***@" + parts[1]
    return email