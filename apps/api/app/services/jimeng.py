from __future__ import annotations

import json
from typing import Any, Optional

import httpx

from app.config import get_settings


class JimengError(RuntimeError):
    pass


class JimengClient:
    """火山即梦 Visual 异步视频接口封装。"""

    def __init__(self) -> None:
        settings = get_settings()
        self.ak = settings.volc_access_key
        self.sk = settings.volc_secret_key
        self.t2v_key = settings.jimeng_req_key
        self.i2v_key = settings.jimeng_i2v_req_key
        if not self.ak or not self.sk:
            raise JimengError("未配置 VOLC_ACCESS_KEY / VOLC_SECRET_KEY")

    def _service(self):
        from volcengine.visual.VisualService import VisualService

        svc = VisualService()
        svc.set_ak(self.ak)
        svc.set_sk(self.sk)
        return svc

    def submit_t2v(
        self,
        prompt: str,
        *,
        frames: int = 121,
        aspect_ratio: str = "9:16",
        seed: int = -1,
        req_key: Optional[str] = None,
    ) -> str:
        body = {
            "req_key": req_key or self.t2v_key,
            "prompt": prompt,
            "frames": frames,
            "aspect_ratio": aspect_ratio,
            "seed": seed,
        }
        return self._submit(body)

    def submit_i2v(
        self,
        prompt: str,
        image_path: str,
        *,
        frames: int = 121,
        aspect_ratio: str = "9:16",
        seed: int = -1,
        req_key: Optional[str] = None,
    ) -> str:
        import base64
        from pathlib import Path

        data = Path(image_path).read_bytes()
        b64 = base64.b64encode(data).decode("ascii")
        body = {
            "req_key": req_key or self.i2v_key,
            "prompt": prompt,
            "binary_data_base64": [b64],
            "frames": frames,
            "aspect_ratio": aspect_ratio,
            "seed": seed,
        }
        return self._submit(body)

    def _submit(self, body: dict[str, Any]) -> str:
        svc = self._service()
        resp = svc.cv_sync2async_submit_task(body)
        if not isinstance(resp, dict):
            raise JimengError(f"即梦提交返回异常: {resp}")
        if resp.get("code") not in (10000, "10000", None) and resp.get("status") not in (10000, None):
            # 兼容不同 SDK 包装
            code = resp.get("code", resp.get("status"))
            if code not in (0, "0", 10000, "10000"):
                raise JimengError(resp.get("message") or json.dumps(resp, ensure_ascii=False))
        data = resp.get("data") or resp
        task_id = data.get("task_id") if isinstance(data, dict) else None
        if not task_id:
            task_id = resp.get("task_id")
        if not task_id:
            raise JimengError(f"未拿到 task_id: {json.dumps(resp, ensure_ascii=False)}")
        return str(task_id)

    def get_result(self, task_id: str, req_key: Optional[str] = None) -> dict[str, Any]:
        svc = self._service()
        body = {
            "req_key": req_key or self.t2v_key,
            "task_id": task_id,
        }
        resp = svc.cv_sync2async_get_result(body)
        if not isinstance(resp, dict):
            raise JimengError(f"即梦查询返回异常: {resp}")
        return resp

    def parse_status(self, resp: dict[str, Any]) -> tuple[str, Optional[str], Optional[str]]:
        """返回 (status, video_url, error_message)。status: queued|running|succeeded|failed"""
        code = resp.get("code", resp.get("status"))
        message = str(resp.get("message") or "")
        data = resp.get("data") or {}
        if not isinstance(data, dict):
            data = {}

        status_raw = str(data.get("status") or data.get("task_status") or "").lower()
        video_url = data.get("video_url") or data.get("video") or ""
        if isinstance(video_url, dict):
            video_url = video_url.get("url") or ""

        if code not in (10000, "10000", 0, "0", None) and status_raw not in (
            "in_queue",
            "generating",
            "done",
        ):
            return "failed", None, message or json.dumps(resp, ensure_ascii=False)

        if status_raw in ("in_queue", "queued", "pending"):
            return "queued", None, None
        if status_raw in ("generating", "running", "processing"):
            return "running", None, None
        if status_raw in ("done", "succeeded", "success"):
            if video_url:
                return "succeeded", str(video_url), None
            # done 但无 url 视为失败
            return "failed", None, message or "任务完成但未返回 video_url"
        if status_raw in ("not_found", "expired", "failed", "error"):
            return "failed", None, message or status_raw

        # 有些版本直接在 data 里给 url
        if video_url:
            return "succeeded", str(video_url), None
        return "running", None, None


async def download_video(url: str) -> bytes:
    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.content
