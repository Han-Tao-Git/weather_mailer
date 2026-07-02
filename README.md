# 🌤 Weather Mailer - 天气邮件通知助手

一个运行在 Ubuntu 22.04 上的命令行工具，**每天定时向指定邮箱发送指定地区的次日天气预报、穿衣建议和出行建议**。

## ✨ 功能特性

- 🌤 **天气查询**：通过和风天气 API 获取城市天气预报
- 👔 **穿衣建议**：基于 AI 生成或规则模板的穿衣推荐
- 🚗 **出行建议**：结合天气、风力、降水等因素的出行提示
- 📧 **邮件发送**：精美的 HTML 邮件，支持多个收件人
- ⏰ **定时发送**：通过系统 cron 实现每日自动发送
- 🎨 **配置向导**：交互式命令行配置，简单易用
- 🛡 **备选方案**：AI 不可用时自动切换为规则建议

## 📦 安装

### 1. 克隆项目

```bash
cd ~
git clone <your-repo-url> weather_mailer
cd weather_mailer
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

或者通过 pip 安装（推荐）：

```bash
pip install -e .
```

### 3. 准备 API Key

| 服务 | 用途 | 获取地址 |
|------|------|----------|
| **和风天气** ⭐ 必需 | 获取天气预报 | https://dev.qweather.com (免费订阅) |
| **AI API** （可选） | 生成建议 | OpenAI / DeepSeek / 国内中转 |

> 💡 AI API 是可选的。如果未配置，会自动使用内置的规则模板生成建议。

## 🚀 快速开始

### 第一步：配置

```bash
weather_mailer setup
```

交互式向导会依次引导你配置：
1. 和风天气 API Key + 城市
2. 邮箱 SMTP 信息
3. AI API 信息（可选）
4. 定时发送时间

### 第二步：测试发送

```bash
weather_mailer send
```

### 第三步：安装定时任务

```bash
weather_mailer schedule install
```

### 其他命令

```bash
# 查看定时任务状态
weather_mailer schedule status

# 卸载定时任务
weather_mailer schedule uninstall

# 查看当前配置
weather_mailer config
```

## ⚙️ 配置文件

配置文件路径：`~/.config/weather_mailer/config.yaml`

你也可以手动编辑此文件，参考 `config.example.yaml` 模板。

## 📋 邮件效果

邮件内容采用精美的 HTML 设计，包含：
- 城市名称和日期
- 温度范围（高/低温）
- 天气状况（白天/夜间）
- 风力、湿度、降水、紫外线等详细数据
- 👔 穿衣建议
- 🚗 出行建议

## 🔧 常见问题

**Q: 需要科学上网吗？**
A: 和风天气 API 在国内可直接访问。AI API 取决于你使用的服务商。

**Q: 收不到邮件怎么办？**
A: 检查 SMTP 授权码是否正确，QQ邮箱需要在设置中开启 SMTP 服务并生成授权码。

**Q: 如何更换 AI 模型？**
A: 重新运行 `weather_mailer setup` 或在配置文件中修改 `ai.model` 字段。

**Q: 可以添加更多城市吗？**
A: 可以，在配置向导或配置文件的 `city_names` 中添加即可。

## 📄 License

MIT