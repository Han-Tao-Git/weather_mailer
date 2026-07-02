"""AI 建议模块 - 调用 OpenAI 兼容 API 生成穿衣和出行建议"""

import json
from typing import Optional

import requests


def get_ai_suggestions(api_key: str, api_base: str, model: str, weather_data: dict) -> Optional[dict]:
    """
    根据天气数据生成穿衣建议和出行建议

    返回: {"dress_advice": "...", "travel_advice": "..."}
    """
    # 构建天气数据摘要
    weather_summary = (
        f"城市: {weather_data['city_name']}\n"
        f"日期: {weather_data['date']}\n"
        f"天气: {weather_data['weather_day']}\n"
        f"温度: {weather_data['temp_min']}°C ~ {weather_data['temp_max']}°C\n"
        f"风力: {weather_data['wind_dir']} {weather_data['wind_scale']}级\n"
        f"湿度: {weather_data['humidity']}%\n"
        f"降水量: {weather_data['precip']}mm\n"
        f"紫外线指数: {weather_data['uv_index']}\n"
        f"能见度: {weather_data['vis']}km\n"
        f"日出: {weather_data.get('sunrise', '')}\n"
        f"日落: {weather_data.get('sunset', '')}"
    )

    system_prompt = """你是一个贴心的天气助手，根据每天的天气数据为用户提供出行和穿衣建议。

请根据以下天气数据，输出简洁实用的建议，注意：
1. 穿衣建议：根据温度、风力、降水情况，推荐合适的着装，区分早晚温差
2. 出行建议：根据天气舒适度、风力、降水、紫外线等，给出出行提示
3. 语气亲切自然，每条建议不超过100字
4. 以JSON格式输出：{"dress_advice": "穿衣建议", "travel_advice": "出行建议"}
5. 只输出JSON，不要其他内容"""

    user_prompt = f"请为以下城市明天的天气给出出行和穿衣建议：\n\n{weather_summary}"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 500,
    }

    # 构建请求 URL
    if not api_base.endswith("/"):
        api_base += "/"
    url = f"{api_base}chat/completions"

    try:
        print(f"🤖 正在请求 AI 建议 (model={model})...")
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()

        result = resp.json()
        content = result["choices"][0]["message"]["content"].strip()

        # 尝试解析 JSON 响应
        # 有的模型可能返回 markdown 包裹的 JSON
        if content.startswith("```"):
            content = content.strip("`")
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        suggestions = json.loads(content)
        return {
            "dress_advice": suggestions.get("dress_advice", ""),
            "travel_advice": suggestions.get("travel_advice", ""),
        }

    except json.JSONDecodeError:
        print(f"⚠️  AI 返回格式不正确，尝试直接解析文本...")
        # 兜底：直接返回原始内容
        return {
            "dress_advice": content[:200] if "content" in dir() else "暂无法获取建议",
            "travel_advice": "",
        }
    except Exception as e:
        print(f"❌ AI 请求失败: {e}")
        return None


def get_fallback_suggestions(weather_data: dict) -> dict:
    """
    当 AI 不可用时的备选方案：基于规则的简单建议
    """
    temp_max = weather_data["temp_max"]
    temp_min = weather_data["temp_min"]
    weather = weather_data["weather_day"]
    wind_scale = weather_data["wind_scale"]
    precip = weather_data["precip"]

    # 穿衣建议
    avg_temp = (temp_max + temp_min) / 2
    if avg_temp >= 28:
        dress = "天气炎热，建议穿短袖、短裤、裙子等清凉透气的衣物，出门注意防晒。"
    elif avg_temp >= 20:
        dress = "气温适宜，建议穿单衣、薄外套或长袖T恤，早晚可加一件薄外套。"
    elif avg_temp >= 10:
        dress = "温度偏凉，建议穿毛衣、卫衣或夹克，注意保暖。"
    else:
        dress = "天气寒冷，建议穿羽绒服、棉衣、围巾等保暖衣物。"

    if temp_max - temp_min > 10:
        dress += " 早晚温差大，注意适时增减衣物。"

    # 出行建议
    if "雨" in weather or "雪" in weather or precip > 0:
        travel = "有降水，建议携带雨具，路面湿滑注意安全。"
    elif wind_scale >= 5:
        travel = "风力较大，注意防风，远离广告牌等危险物。"
    elif avg_temp >= 20:
        travel = "天气不错，适合户外活动，不过紫外线较强时注意防晒。"
    elif avg_temp >= 10:
        travel = "天气尚可，建议适当户外活动，注意保暖。"
    else:
        travel = "天气较冷，建议减少户外活动，如需外出注意保暖。"

    if weather_data["uv_index"] >= 5:
        travel += " 紫外线较强，建议涂抹防晒霜，佩戴太阳镜。"

    return {
        "dress_advice": dress,
        "travel_advice": travel,
    }