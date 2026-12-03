from __future__ import annotations

import hashlib
import time
import uuid
from typing import Any

from app.config import get_settings


def build_share_payload(*, video_path_hint: str, title: str = "") -> dict[str, Any]:
    """预留抖音 H5 投稿签名。未配置 client_key 时返回可联调的占位信息。"""
    settings = get_settings()
    share_id = uuid.uuid4().hex
    if not settings.douyin_client_key or not settings.douyin_client_secret:
        return {
            "enabled": False,
            "message": "未配置 DOUYIN_CLIENT_KEY/SECRET。请先使用导出通道，开通 H5 投稿后再联调。",
            "share_id": share_id,
            "title": title,
            "video_path_hint": video_path_hint,
            "schema": None,
        }

    # 真实联调需：client_token -> open_ticket -> MD5 签名 -> schema
    # 此处提供骨架字段，避免未开通能力时误导为已可发布。
    nonce_str = uuid.uuid4().hex[:16]
    timestamp = str(int(time.time()))
    # 占位签名：正式环境必须按官方 ticket 规则计算
    signature = hashlib.md5(f"{nonce_str}{timestamp}{settings.douyin_client_key}".encode()).hexdigest()
    schema = (
        "snssdk1128://openplatform/share?"
        f"share_type=h5&client_key={settings.douyin_client_key}"
        f"&nonce_str={nonce_str}&timestamp={timestamp}&signature={signature}"
        f"&state={share_id}&share_to_publish=1"
    )
    return {
        "enabled": True,
        "message": "已生成签名骨架。正式上线前请按抖音文档用 open_ticket 计算 signature，并提供公网 video_path。",
        "share_id": share_id,
        "schema": schema,
        "title": title,
        "video_path_hint": video_path_hint,
    }
