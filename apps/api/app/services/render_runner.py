from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models import Render
from app.services.jimeng import JimengClient, JimengError, download_video
from app.services.storage import absolute_path, save_remote_video

logger = logging.getLogger(__name__)


async def process_render(render_id: int) -> None:
    settings = get_settings()
    async with SessionLocal() as db:
        render = await db.get(Render, render_id)
        if not render:
            return
        render.status = "running"
        await db.commit()

        try:
            client = JimengClient()
            if render.jimeng_task_id:
                task_id = render.jimeng_task_id
            else:
                # 若有首帧图路径存在于 prompt 旁的约定：asset 已在创建时写入 notes? 这里仅 t2v/i2v 通过 req_key 区分
                if render.req_key == settings.jimeng_i2v_req_key and render.reference_image_path:
                    task_id = client.submit_i2v(
                        render.prompt,
                        str(absolute_path(render.reference_image_path)),
                        frames=render.frames,
                        aspect_ratio=render.aspect_ratio,
                        seed=render.seed,
                        req_key=render.req_key,
                    )
                else:
                    task_id = client.submit_t2v(
                        render.prompt,
                        frames=render.frames,
                        aspect_ratio=render.aspect_ratio,
                        seed=render.seed,
                        req_key=render.req_key or settings.jimeng_req_key,
                    )
                render.jimeng_task_id = task_id
                await db.commit()

            # 轮询
            for _ in range(120):
                resp = client.get_result(task_id, req_key=render.req_key or settings.jimeng_req_key)
                status, video_url, err = client.parse_status(resp)
                if status == "succeeded" and video_url:
                    content = await download_video(video_url)
                    rel, _ = save_remote_video(content, render.id)
                    render.status = "succeeded"
                    render.output_path = rel
                    render.remote_url = video_url
                    render.error_message = ""
                    await db.commit()
                    return
                if status == "failed":
                    render.status = "failed"
                    render.error_message = err or "即梦生成失败"
                    await db.commit()
                    return
                render.status = status
                await db.commit()
                await asyncio.sleep(5)

            render.status = "failed"
            render.error_message = "轮询超时"
            await db.commit()
        except JimengError as exc:
            logger.exception("jimeng error")
            render.status = "failed"
            render.error_message = str(exc)
            await db.commit()
        except Exception as exc:  # noqa: BLE001
            logger.exception("render failed")
            render.status = "failed"
            render.error_message = str(exc)
            await db.commit()


async def recover_pending_renders() -> None:
    async with SessionLocal() as db:
        result = await db.execute(
            select(Render).where(Render.status.in_(["queued", "running", "pending"]))
        )
        renders = result.scalars().all()
        for render in renders:
            asyncio.create_task(process_render(render.id))
