"""和风天气 API 模块 - 获取城市天气预报"""

from typing import Optional

import requests


class QWeatherAPI:
    """和风天气 API v7 封装"""

    def __init__(self, api_key: str, api_host: str = ""):
        """
        api_key: 和风天气 API Key
        api_host: API Host，在控制台-设置中查看 (如 abcxyz.qweatherapi.com)
                  如果不填，则使用 devapi.qweather.com 并添加 ?key= 参数（旧版兼容）
        """
        self.api_key = api_key
        self.api_host = api_host.strip() if api_host else ""

    def _request(self, path: str, params: dict = None) -> dict:
        """发送 GET 请求（支持 Gzip 解压）"""
        if self.api_host:
            # 新版认证方式：自定义 Host + 请求头认证
            url = f"https://{self.api_host}/{path.lstrip('/')}"
            headers = {"X-QW-Api-Key": self.api_key, "Accept-Encoding": "gzip"}
        else:
            # 旧版兼容：固定域名 + query param 认证
            url = f"https://devapi.qweather.com/{path.lstrip('/')}"
            headers = {"Accept-Encoding": "gzip"}
            if params is None:
                params = {}
            params["key"] = self.api_key

        try:
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != "200":
                print(f"⚠️  API 返回错误: code={data.get('code')}, {data.get('msg', '')}")
                return {}
            return data
        except requests.HTTPError as e:
            if resp.status_code == 403:
                print(f"❌ API 授权失败 (403)!")
                print(f"   可能原因:")
                if self.api_host:
                    print(f"   1. API Host 填写错误（控制台-设置中查看）")
                    print(f"   2. API Key 与 Host 不匹配")
                else:
                    print(f"   1. API Key 认证方式已更新，请配置 API Host")
                    print(f"   2. 前往 https://dev.qweather.com 控制台-设置查看你的 Host")
                print(f"   3. 可在配置向导中重新配置，或修改 config.yaml 中的 api_host 字段")
            elif resp.status_code == 404:
                print(f"❌ API 地址错误 (404)")
            else:
                print(f"❌ 网络请求失败: {e}")
            return {}
        except requests.RequestException as e:
            print(f"❌ 网络请求失败: {e}")
            return {}

    def search_city(self, city_name: str) -> Optional[str]:
        """根据城市中文名查找城市 ID（使用本地映射表）"""
        from weather_mailer.cities import lookup_city_id

        city_id = lookup_city_id(city_name)
        if city_id:
            print(f"✅ 找到城市: {city_name} → ID={city_id}")
            return city_id

        print(f"⚠️  未找到城市: {city_name}")
        print(f"   提示: 支持全国主要城市，或直接使用城市ID配置")
        return None

    def get_3day_forecast(self, city_id: str) -> Optional[list]:
        """
        获取指定城市 3 天天气预报
        返回列表，每项包含 date, weather, temp_max, temp_min, wind_dir, wind_scale, humidity, text
        """
        data = self._request("/v7/weather/3d", {"location": city_id})

        if not data or "daily" not in data:
            print(f"⚠️  获取天气预报失败, city_id={city_id}")
            return None

        forecast = []
        for day in data["daily"]:
            forecast.append({
                "date": day.get("fxDate", ""),
                "sunrise": day.get("sunrise", ""),
                "sunset": day.get("sunset", ""),
                "temp_max": int(day.get("tempMax", 0)),
                "temp_min": int(day.get("tempMin", 0)),
                "weather_day": day.get("textDay", ""),
                "weather_night": day.get("textNight", ""),
                "wind_dir": day.get("windDirDay", ""),
                "wind_scale": _parse_int(day.get("windScaleDay", 0)),
                "humidity": _parse_int(day.get("humidity", 0)),
                "precip": _parse_float(day.get("precip", 0)),
                "uv_index": _parse_int(day.get("uvIndex", 0)),
                "vis": _parse_int(day.get("vis", 0)),
            })

        return forecast


def _parse_int(value) -> int:
    """安全转换为整数，处理 '1-3' 这种范围字符串"""
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        # 取第一个数字，如 "1-3" → 1
        parts = value.split("-")
        try:
            return int(parts[0])
        except (ValueError, IndexError):
            return 0
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


def _parse_float(value) -> float:
    """安全转换为浮点数"""
    if isinstance(value, float):
        return value
    if isinstance(value, int):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.split("-")[0])
        except (ValueError, IndexError):
            return 0.0
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def get_forecast_for_cities(api_key: str, city_names: list, api_host: str = "") -> dict:
    """
    获取多个城市的次日天气预报
    api_key: 和风天气 API Key
    api_host: API Host (控制台-设置中查看)
    city_names: 城市名称列表
    返回: { "北京": {预报数据}, "上海": {预报数据} }
    """
    api = QWeatherAPI(api_key, api_host)

    result = {}
    for city_name in city_names:
        print(f"\n🔍 查询城市: {city_name}")
        city_id = api.search_city(city_name)
        if city_id is None:
            continue

        forecast_list = api.get_3day_forecast(city_id)
        if forecast_list is None or len(forecast_list) < 2:
            print(f"⚠️  {city_name} 获取预报数据不足")
            continue

        # 索引 0=今天, 1=明天(次日)
        tomorrow = forecast_list[1]
        tomorrow["city_name"] = city_name
        tomorrow["city_id"] = city_id
        result[city_name] = tomorrow
        print(f"📊 {city_name} 明日天气: {tomorrow['weather_day']}, "
              f"{tomorrow['temp_min']}~{tomorrow['temp_max']}°C")

    return result