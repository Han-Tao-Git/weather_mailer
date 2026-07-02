"""核心业务逻辑 - 编排天气查询、AI 建议、邮件发送"""

from datetime import datetime

from weather_mailer.config import load_config
from weather_mailer.weather import get_forecast_for_cities
from weather_mailer.adviser import get_ai_suggestions, get_fallback_suggestions
from weather_mailer.mailer import send_weather_email
from weather_mailer.templates import build_email_html


def run_weather_mailer():
    """
    执行一次完整的天气邮件发送流程
    """
    print("=" * 50)
    print(f"🌤  Weather Mailer - 开始执行 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    print("=" * 50)

    # 1. 加载配置
    config = load_config()
    weather_cfg = config.get("weather", {})
    email_cfg = config.get("email", {})
    ai_cfg = config.get("ai", {})

    # 检查必要配置
    if not weather_cfg.get("api_key"):
        print("❌ 未配置和风天气 API Key，请先运行 `weather_mailer setup`")
        return False

    if not weather_cfg.get("city_names"):
        print("❌ 未配置城市，请先运行 `weather_mailer setup`")
        return False

    if not email_cfg.get("sender_email") or not email_cfg.get("sender_password"):
        print("❌ 未配置邮箱信息，请先运行 `weather_mailer setup`")
        return False

    if not email_cfg.get("recipients"):
        print("❌ 未配置收件人，请先运行 `weather_mailer setup`")
        return False

    # 2. 获取天气预报
    print("\n📡 获取天气预报...")
    forecasts = get_forecast_for_cities(
        weather_cfg["api_key"],
        weather_cfg["city_names"],
        api_host=weather_cfg.get("api_host", ""),
    )

    if not forecasts:
        print("❌ 获取天气预报失败，请检查网络和 API Key 配置")
        return False

    # 3. 为每个城市生成建议
    print("\n💡 生成出行和穿衣建议...")
    city_data_list = []

    for city_name, forecast in forecasts.items():
        # 尝试 AI 建议
        suggestions = None
        if ai_cfg.get("api_key"):
            suggestions = get_ai_suggestions(
                ai_cfg["api_key"],
                ai_cfg.get("api_base", "https://api.openai.com/v1"),
                ai_cfg.get("model", "gpt-3.5-turbo"),
                forecast,
            )

        # AI 不可用时使用规则备选
        if suggestions is None:
            print(f"  ⚠️  AI 不可用，使用规则建议作为备选")
            suggestions = get_fallback_suggestions(forecast)

        # 合并数据
        city_data = {
            **forecast,
            "dress_advice": suggestions.get("dress_advice", ""),
            "travel_advice": suggestions.get("travel_advice", ""),
        }
        city_data_list.append(city_data)

    # 4. 构建 HTML 邮件
    print("\n📝 构建邮件内容...")
    html_content = build_email_html(city_data_list)

    # 5. 发送邮件
    print("\n📧 发送邮件...")
    success = send_weather_email(
        smtp_host=email_cfg["smtp_host"],
        smtp_port=email_cfg["smtp_port"],
        sender_email=email_cfg["sender_email"],
        sender_password=email_cfg["sender_password"],
        recipients=email_cfg["recipients"],
        html_content=html_content,
        subject=f"明日天气预报 ({datetime.now().strftime('%m/%d')})",
    )

    if success:
        city_names = ", ".join(forecasts.keys())
        print(f"\n🎉 天气邮件发送完成！城市: {city_names}")
        return True
    else:
        print(f"\n❌ 邮件发送失败，请检查配置")
        return False