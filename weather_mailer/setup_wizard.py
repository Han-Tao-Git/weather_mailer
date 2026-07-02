"""交互式配置向导 - 使用 questionary 引导用户完成配置"""

import questionary
from weather_mailer.config import load_config, save_config


def run_setup_wizard():
    """运行交互式配置向导"""
    print("\n" + "=" * 50)
    print("🌤️  Weather Mailer 配置向导")
    print("=" * 50)
    print("(输入 Ctrl+C 可随时取消)\n")

    # 读取已有配置作为默认值
    config = load_config()

    # ============ 天气配置 ============
    print("\n【第一步：天气配置】")
    print("-" * 30)
    print("请前往 https://dev.qweather.com 注册免费账号获取 API Key\n")

    config["weather"]["api_key"] = questionary.text(
        "和风天气 API Key:",
        default=config["weather"].get("api_key", ""),
    ).unsafe_ask()

    config["weather"]["api_host"] = questionary.text(
        "API Host（在控制台-设置中查看，如 abcxyz.qweatherapi.com，可留空使用旧版）:",
        default=config["weather"].get("api_host", ""),
    ).unsafe_ask()

    city_input = questionary.text(
        "监控的城市（多个用中文逗号分隔，如：北京,上海,广州）:",
        default=", ".join(config["weather"].get("city_names", [])),
    ).unsafe_ask()

    config["weather"]["city_names"] = [
        c.strip() for c in city_input.replace("，", ",").split(",") if c.strip()
    ]

    # ============ 邮件配置 ============
    print("\n【第二步：邮件配置】")
    print("-" * 30)
    print("请使用 SMTP 授权码，非邮箱密码。")
    print("QQ邮箱: 设置 → 账户 → 生成授权码")
    print("163邮箱: 设置 → POP3/SMTP → 开启服务\n")

    config["email"]["smtp_host"] = questionary.text(
        "SMTP 服务器地址:",
        default=config["email"].get("smtp_host", "smtp.qq.com"),
    ).unsafe_ask()

    config["email"]["smtp_port"] = int(questionary.text(
        "SMTP 端口 (587=STARTTLS, 465=SSL):",
        default=str(config["email"].get("smtp_port", 587)),
    ).unsafe_ask())

    config["email"]["sender_email"] = questionary.text(
        "发件人邮箱地址:",
        default=config["email"].get("sender_email", ""),
    ).unsafe_ask()

    config["email"]["sender_password"] = questionary.password(
        "SMTP 授权码:",
        default=config["email"].get("sender_password", ""),
    ).unsafe_ask()

    recipients_input = questionary.text(
        "收件人邮箱（多个用逗号分隔）:",
        default=", ".join(config["email"].get("recipients", [])),
    ).unsafe_ask()

    config["email"]["recipients"] = [
        r.strip() for r in recipients_input.replace("，", ",").split(",") if r.strip()
    ]

    # ============ AI 配置 ============
    print("\n【第三步：AI 建议配置】")
    print("-" * 30)
    print("用于生成穿衣建议和出行建议。")
    print("支持 OpenAI 兼容接口，可使用 OpenAI、DeepSeek、通义千问等。\n")

    config["ai"]["api_key"] = questionary.password(
        "AI API Key:",
        default=config["ai"].get("api_key", ""),
    ).unsafe_ask()

    config["ai"]["api_base"] = questionary.text(
        "API Base URL:",
        default=config["ai"].get("api_base", "https://api.openai.com/v1"),
    ).unsafe_ask()

    config["ai"]["model"] = questionary.text(
        "模型名称:",
        default=config["ai"].get("model", "gpt-3.5-turbo"),
    ).unsafe_ask()

    # ============ 定时配置 ============
    print("\n【第四步：定时发送配置】")
    print("-" * 30)

    hour = questionary.text(
        "每天几点发送？(0-23):",
        default="7",
    ).unsafe_ask()

    config["schedule"]["cron_time"] = f"0 {hour} * * *"

    # ============ 确认保存 ============
    print("\n" + "=" * 50)
    print("配置摘要:")
    print(f"  城市: {', '.join(config['weather']['city_names'])}")
    print(f"  发件人: {config['email']['sender_email']}")
    print(f"  收件人数: {len(config['email']['recipients'])}")
    print(f"  AI 模型: {config['ai']['model']}")
    print(f"  发送时间: 每天 {hour}:00")
    print("=" * 50)

    confirm = questionary.confirm("确认保存以上配置?", default=True).unsafe_ask()

    if confirm:
        save_config(config)
        print("\n🎉 配置完成！你现在可以运行以下命令测试发送：")
        print("   weather_mailer send")
        print("\n或者安装定时任务：")
        print("   weather_mailer schedule install")
        return True
    else:
        print("\n⚠️ 配置未保存，可重新运行 `weather_mailer setup` 进行配置。")
        return False