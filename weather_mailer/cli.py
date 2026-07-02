"""命令行入口 - 使用 click 构建 CLI"""

import sys
from pathlib import Path

# 确保包路径在搜索范围内（适用于未通过 pip install 安装的情况）
_package_root = str(Path(__file__).resolve().parent.parent)
if _package_root not in sys.path:
    sys.path.insert(0, _package_root)

import click


@click.group()
def cli():
    """🌤  Weather Mailer - 天气邮件通知助手

    向指定邮箱发送指定地区的次日天气预报、穿衣建议和出行建议。
    """
    pass


@cli.command()
def setup():
    """运行交互式配置向导"""
    from weather_mailer.setup_wizard import run_setup_wizard
    run_setup_wizard()


@cli.command()
def send():
    """手动发送一次天气预报邮件（用于测试或手动触发）"""
    from weather_mailer.main import run_weather_mailer
    success = run_weather_mailer()
    sys.exit(0 if success else 1)


@cli.command()
@click.argument("action", type=click.Choice(["install", "uninstall", "status"]))
def schedule(action):
    """管理 cron 定时任务 (install/uninstall/status)"""
    from weather_mailer.config import load_config
    from weather_mailer.scheduler import install_cron, uninstall_cron, show_cron_status

    if action == "install":
        config = load_config()
        cron_time = config.get("schedule", {}).get("cron_time", "0 7 * * *")
        install_cron(cron_time)
    elif action == "uninstall":
        uninstall_cron()
    elif action == "status":
        show_cron_status()


@cli.command()
def config():
    """显示当前配置信息"""
    from weather_mailer.config import show_config
    show_config()


def main():
    cli()


if __name__ == "__main__":
    main()