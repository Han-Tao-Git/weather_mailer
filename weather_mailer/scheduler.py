"""Cron 定时任务管理模块 - 安装/卸载系统 cron 任务"""

import os
import subprocess
from pathlib import Path

# 当前脚本路径
SCRIPT_DIR = Path(__file__).resolve().parent.parent
CRON_COMMENT = "# Weather Mailer - 天气邮件通知"


def _get_python_path() -> str:
    """获取当前 Python 解释器路径"""
    return os.popen("which python3").read().strip()


def _get_cli_path() -> str:
    """获取 CLI 入口脚本路径"""
    return str(SCRIPT_DIR / "weather_mailer" / "cli.py")


def install_cron(cron_time: str = "0 7 * * *") -> bool:
    """
    安装 cron 定时任务

    参数: cron_time 如 "0 7 * * *" 表示每天 7:00
    """
    python_path = _get_python_path()
    cli_path = _get_cli_path()
    cmd = f"{python_path} {cli_path} send"

    cron_line = f"{CRON_COMMENT} - {cron_time}"
    cron_cmd = f"{cron_time} cd {SCRIPT_DIR} && {cmd} >> {Path.home()}/.config/weather_mailer/cron.log 2>&1"

    try:
        # 获取现有 crontab
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        existing = result.stdout.strip()

        # 检查是否已有 weather mailer 任务
        lines = existing.split("\n") if existing else []
        new_lines = [l for l in lines if CRON_COMMENT not in l]

        # 添加新任务
        new_lines.append(cron_line)
        new_lines.append(cron_cmd)

        new_crontab = "\n".join(new_lines) + "\n"

        # 写入新的 crontab
        proc = subprocess.Popen(
            ["crontab", "-"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        stdout, stderr = proc.communicate(input=new_crontab.encode())

        if proc.returncode == 0:
            print(f"✅ Cron 定时任务已安装！")
            print(f"   执行时间: {cron_time}")
            print(f"   命令: {cmd}")
            print(f"   日志文件: ~/.config/weather_mailer/cron.log")
            return True
        else:
            print(f"❌ 安装 cron 失败: {stderr.decode()}")
            return False

    except FileNotFoundError:
        print("❌ 未找到 crontab 命令，请先安装 cron: sudo apt install cron")
        return False
    except Exception as e:
        print(f"❌ 安装 cron 出错: {e}")
        return False


def uninstall_cron() -> bool:
    """卸载 cron 定时任务"""
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        existing = result.stdout.strip()

        lines = existing.split("\n") if existing else []
        # 删除 weather mailer 相关行（注释行和命令行）
        new_lines = []
        skip_next = False
        for line in lines:
            if CRON_COMMENT in line:
                skip_next = True
                continue
            if skip_next:
                skip_next = False
                continue
            new_lines.append(line)

        new_crontab = "\n".join(new_lines) + "\n"

        proc = subprocess.Popen(
            ["crontab", "-"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        stdout, stderr = proc.communicate(input=new_crontab.encode())

        if proc.returncode == 0:
            print("✅ Cron 定时任务已卸载！")
            return True
        else:
            print(f"❌ 卸载 cron 失败: {stderr.decode()}")
            return False

    except Exception as e:
        print(f"❌ 卸载 cron 出错: {e}")
        return False


def show_cron_status():
    """显示当前 cron 任务状态"""
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        existing = result.stdout.strip()

        if not existing:
            print("📋 当前没有已安装的 cron 任务")
            return

        lines = existing.split("\n")
        weather_lines = [l for l in lines if CRON_COMMENT in l]

        if weather_lines:
            print("✅ Weather Mailer 定时任务状态:")
            for line in weather_lines:
                print(f"   {line}")
        else:
            print("📋 当前没有安装 Weather Mailer 的定时任务")

    except Exception as e:
        print(f"❌ 查询 cron 状态出错: {e}")