#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QQ 机器人收发消息（QQ 开放平台）
- 读取 .cursor/config/QQ机器人配置.txt
- 发消息：获取 access_token 后向指定频道发送
- 收消息：可选 HTTP 回调服务，供开放平台推送事件
"""
import os
import re
import sys
import json
import argparse
import http.server
import urllib.request
import urllib.error
from pathlib import Path

# 项目根：脚本在 项目/.cursor/skills/agent-task-via-messaging/scripts/
ROOT = Path(__file__).resolve().parents[4]
CONFIG_PATH = ROOT / ".cursor" / "config" / "QQ机器人配置.txt"

API_GET_TOKEN = "https://bots.qq.com/app/getAppAccessToken"
API_BASE = "https://api.sgroup.qq.com"


def read_config():
    """解析 QQ机器人配置.txt，返回 dict。"""
    if not CONFIG_PATH.exists():
        return None
    raw = CONFIG_PATH.read_text(encoding="utf-8")
    cfg = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([^：:]+)[：:]\s*(.*)$", line)
        if m:
            key, val = m.group(1).strip(), m.group(2).strip()
            cfg[key] = val
    return cfg if cfg else None


def write_config_key(key: str, value: str):
    """在配置文件中新增或更新一行 key：value。"""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    found = False
    key_pattern = re.escape(key)
    if CONFIG_PATH.exists():
        for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
            if re.match(r"^\s*" + key_pattern + r"\s*[：:]", line):
                lines.append(f"{key}：{value}")
                found = True
            else:
                lines.append(line)
    if not found:
        lines.append(f"{key}：{value}")
    CONFIG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def get_access_token(app_id: str, client_secret: str) -> str:
    """获取 QQ 开放平台 access_token。"""
    body = json.dumps({"appId": app_id, "clientSecret": client_secret}).encode("utf-8")
    req = urllib.request.Request(
        API_GET_TOKEN,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    if "access_token" not in data:
        raise RuntimeError("获取 access_token 失败: %s" % data)
    return data["access_token"]


def send_channel_message(access_token: str, channel_id: str, content: str) -> dict:
    """向 QQ 频道子频道发送文本消息。"""
    url = f"{API_BASE}/channels/{channel_id}/messages"
    body = json.dumps({"content": content}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"QQBot {access_token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def create_dm(access_token: str, recipient_id: str, source_guild_id: str) -> dict:
    """创建私信会话。机器人与用户必须在同一频道内。返回含 guild_id、channel_id 的 DMS 对象。"""
    url = f"{API_BASE}/users/@me/dms"
    body = json.dumps({
        "recipient_id": recipient_id,
        "source_guild_id": source_guild_id,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"QQBot {access_token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def send_dm_message(access_token: str, dm_guild_id: str, content: str) -> dict:
    """向私信会话发送文本消息。dm_guild_id 来自创建私信会话或私信事件。"""
    url = f"{API_BASE}/dms/{dm_guild_id}/messages"
    body = json.dumps({"content": content}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"QQBot {access_token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def cmd_send(text: str, channel_id: str = None, use_dm: bool = False):
    """读取配置并发送一条消息。支持频道或私信（发给自己）。"""
    cfg = read_config()
    if not cfg:
        print("错误：未找到配置，请将 QQ 机器人配置放入 .cursor/config/QQ机器人配置.txt", file=sys.stderr)
        return 1
    app_id = cfg.get("App ID") or cfg.get("appId")
    secret = cfg.get("App Secret") or cfg.get("clientSecret") or cfg.get("Client Secret")
    if not app_id or not secret:
        print("错误：配置缺少 App ID 或 App Secret", file=sys.stderr)
        return 1

    try:
        token = get_access_token(app_id, secret)
    except Exception as e:
        print("获取 access_token 失败:", e, file=sys.stderr)
        return 1

    # 私信：发给自己 QQ（不发给群/频道）
    if use_dm or cfg.get("私信GuildID") or (cfg.get("我的用户ID") and cfg.get("源频道ID")):
        dm_guild_id = (
            cfg.get("私信GuildID") or cfg.get("dm_guild_id") or os.environ.get("QQ_DM_GUILD_ID")
        )
        if not dm_guild_id:
            # 尝试用 我的用户ID + 源频道ID 创建私信会话
            recipient_id = cfg.get("我的用户ID") or cfg.get("recipient_id") or os.environ.get("QQ_MY_USER_ID")
            source_guild_id = cfg.get("源频道ID") or cfg.get("source_guild_id") or os.environ.get("QQ_SOURCE_GUILD_ID")
            if recipient_id and source_guild_id:
                try:
                    dms = create_dm(token, recipient_id, source_guild_id)
                    dm_guild_id = dms.get("guild_id")
                    if not dm_guild_id:
                        print("错误：创建私信会话失败，返回无 guild_id", file=sys.stderr)
                        return 1
                except urllib.error.HTTPError as e:
                    print("创建私信会话失败:", e.code, e.read().decode("utf-8", errors="replace"), file=sys.stderr)
                    return 1
            else:
                print(
                    "错误：私信需配置「私信GuildID」或「我的用户ID」+「源频道ID」。"
                    " 私信GuildID 可从「收消息」回调里私信事件的 guild_id 获取并保存。",
                    file=sys.stderr,
                )
                return 1
        result = send_dm_message(token, dm_guild_id, text)
        print("发送成功(私信):", result.get("id", result))
        return 0

    # 频道
    cid = channel_id or cfg.get("频道ID") or cfg.get("channel_id") or os.environ.get("QQ_CHANNEL_ID")
    if not cid:
        print(
            "错误：未指定频道或私信。发频道请配置「频道ID」；发给自己请配置「私信GuildID」或「我的用户ID」+「源频道ID」，或用 --dm",
            file=sys.stderr,
        )
        return 1
    try:
        result = send_channel_message(token, cid, text)
        print("发送成功(频道):", result.get("id", result))
        return 0
    except urllib.error.HTTPError as e:
        print("请求失败:", e.code, e.read().decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    except Exception as e:
        print("错误:", e, file=sys.stderr)
        return 1


def _try_save_dm_guild_id(data: dict) -> None:
    """若为私信相关事件且含 guild_id，则自动写入配置 私信GuildID。"""
    # 开放平台可能把事件放在 data.d 或直接是 data
    d = data.get("d", data)
    if not isinstance(d, dict):
        return
    guild_id = d.get("guild_id")
    if not guild_id or not str(guild_id).strip():
        return
    # 仅私信事件写入（事件类型含 DIRECT，如 DIRECT_MESSAGE_CREATE）
    t = (data.get("t") or data.get("type") or "").upper()
    if "DIRECT" not in t:
        return
    write_config_key("私信GuildID", str(guild_id).strip())
    print("[已自动写入配置] 私信GuildID：%s（之后可用 send --dm 发私信给自己）" % guild_id)


class CallbackHandler(http.server.BaseHTTPRequestHandler):
    """接收 QQ 开放平台 HTTP 回调，打印 body；私信事件时自动把 guild_id 写入配置。"""

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8", errors="replace") if length else ""
        try:
            data = json.loads(body) if body else {}
            print("收到回调:", json.dumps(data, ensure_ascii=False, indent=2))
            _try_save_dm_guild_id(data)
        except Exception:
            print("收到原始 body:", body)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"code":0}')

    def log_message(self, format, *args):
        pass


def cmd_receive(port: int = 8787):
    """启动简易 HTTP 服务，用于接收 QQ 开放平台推送的事件（需在开放平台配置此 URL）。"""
    server = http.server.HTTPServer(("0.0.0.0", port), CallbackHandler)
    print("收消息回调服务已启动，端口 %s。请在 QQ 开放平台将回调 URL 配置为 http://<本机外网IP>:%s" % (port, port))
    server.serve_forever()
    return 0


def main():
    parser = argparse.ArgumentParser(description="QQ 机器人收发消息（先读 .cursor/config/QQ机器人配置.txt）")
    sub = parser.add_subparsers(dest="cmd", required=True)
    send_p = sub.add_parser("send", help="发送一条消息（频道或私信给自己）")
    send_p.add_argument("text", nargs="?", default="", help="消息内容；为空则从 stdin 读一行")
    send_p.add_argument("--channel", "-c", help="子频道 ID（也可在配置中写 频道ID）")
    send_p.add_argument("--dm", action="store_true", help="发私信给自己（使用配置中的私信相关项）")
    recv_p = sub.add_parser("receive", help="启动收消息回调服务（HTTP）")
    recv_p.add_argument("--port", "-p", type=int, default=8787, help="端口，默认 8787")
    args = parser.parse_args()
    if args.cmd == "send":
        text = args.text or (sys.stdin.readline().strip() if sys.stdin.isatty() is False else "")
        if not text:
            print("错误：请提供消息内容（参数或 stdin）", file=sys.stderr)
            return 1
        return cmd_send(text, args.channel, use_dm=args.dm)
    if args.cmd == "receive":
        return cmd_receive(args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
