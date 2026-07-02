"""邮件 HTML 模板 - 生成美观的天气预报邮件"""

from typing import List, Dict


def build_email_html(city_forecasts: List[Dict]) -> str:
    """
    构建天气预报 HTML 邮件

    city_forecasts: 每个城市一条数据，格式：
    {
        "city_name": "北京",
        "date": "2026-07-03",
        "weather_day": "晴",
        "weather_night": "多云",
        "temp_max": 35,
        "temp_min": 26,
        "wind_dir": "南风",
        "wind_scale": 3,
        "humidity": 45,
        "precip": 0.0,
        "uv_index": 8,
        "vis": 10,
        "sunrise": "05:00",
        "sunset": "19:30",
        "dress_advice": "...",
        "travel_advice": "..."
    }
    """
    city_cards = "\n".join([_build_city_card(c) for c in city_forecasts])

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            margin: 0;
            padding: 0;
            background-color: #f0f4f8;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
        }}
        .container {{
            max-width: 600px;
            margin: 20px auto;
            background: #ffffff;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px 24px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
            font-weight: 600;
        }}
        .header p {{
            margin: 8px 0 0;
            opacity: 0.9;
            font-size: 14px;
        }}
        .city-card {{
            margin: 16px;
            padding: 20px;
            background: #f8fafc;
            border-radius: 12px;
            border-left: 4px solid #667eea;
        }}
        .city-name {{
            font-size: 20px;
            font-weight: 600;
            color: #1a202c;
            margin-bottom: 12px;
        }}
        .city-name span {{
            font-size: 14px;
            font-weight: 400;
            color: #718096;
            margin-left: 8px;
        }}
        .weather-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-bottom: 16px;
        }}
        .weather-item {{
            font-size: 14px;
            color: #4a5568;
            padding: 4px 0;
        }}
        .weather-item strong {{
            color: #2d3748;
            margin-right: 4px;
        }}
        .temp-range {{
            font-size: 28px;
            font-weight: 700;
            color: #e53e3e;
            text-align: center;
            padding: 12px 0;
            background: rgba(102, 126, 234, 0.06);
            border-radius: 8px;
            margin-bottom: 12px;
        }}
        .temp-range .temp-min {{
            color: #3182ce;
        }}
        .advice-box {{
            margin-top: 12px;
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 14px;
            line-height: 1.6;
        }}
        .advice-dress {{
            background: #fff5f5;
            border-left: 3px solid #e53e3e;
            color: #742a2a;
        }}
        .advice-travel {{
            background: #ebf8ff;
            border-left: 3px solid #3182ce;
            color: #2a4365;
        }}
        .advice-label {{
            font-weight: 600;
            margin-right: 4px;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #a0aec0;
            font-size: 12px;
        }}
        .separator {{
            height: 1px;
            background: #e2e8f0;
            margin: 0 16px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌤 明日天气预报</h1>
            <p>您的贴心天气助手 · 每日准时送达</p>
        </div>
        {city_cards}
        <div class="footer">
            <p>自动发送 | Weather Mailer</p>
            <p>如需退订，请联系管理员</p>
        </div>
    </div>
</body>
</html>"""

    return html


def _build_city_card(data: dict) -> str:
    """构建单个城市的天气卡片 HTML"""
    dress_advice = data.get("dress_advice", "")
    travel_advice = data.get("travel_advice", "")

    dress_section = ""
    if dress_advice:
        dress_section = (
            f'<div class="advice-box advice-dress">'
            f'<span class="advice-label">👔 穿衣建议：</span>{dress_advice}'
            f"</div>"
        )

    travel_section = ""
    if travel_advice:
        travel_section = (
            f'<div class="advice-box advice-travel">'
            f'<span class="advice-label">🚗 出行建议：</span>{travel_advice}'
            f"</div>"
        )

    return f"""
    <div class="city-card">
        <div class="city-name">
            {data['city_name']}
            <span>{data['date']} · {data['weather_day']}</span>
        </div>
        <div class="temp-range">
            <span class="temp-min">{data['temp_min']}°C</span>
            <span style="color:#a0aec0;font-size:20px"> ~ </span>
            <span>{data['temp_max']}°C</span>
        </div>
        <div class="weather-grid">
            <div class="weather-item"><strong>🌤 白天：</strong>{data['weather_day']}</div>
            <div class="weather-item"><strong>🌙 夜间：</strong>{data['weather_night']}</div>
            <div class="weather-item"><strong>💨 风力：</strong>{data['wind_dir']} {data['wind_scale']}级</div>
            <div class="weather-item"><strong>💧 湿度：</strong>{data['humidity']}%</div>
            <div class="weather-item"><strong>☔ 降水：</strong>{data['precip']}mm</div>
            <div class="weather-item"><strong>☀️ 紫外线：</strong>{data['uv_index']}</div>
            <div class="weather-item"><strong>👁 能见度：</strong>{data['vis']}km</div>
            <div class="weather-item"><strong>🌅 日出/日落：</strong>{data.get('sunrise','')}/{data.get('sunset','')}</div>
        </div>
        {dress_section}
        {travel_section}
    </div>"""