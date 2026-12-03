"""可选 ARQ worker。本地默认用 FastAPI Background asyncio 任务处理渲染。"""

from arq import cron
from arq.connections import RedisSettings

from app.config import get_settings
from app.services.render_runner import process_render


async def render_jimeng(ctx, render_id: int):
    await process_render(render_id)


class WorkerSettings:
    functions = [render_jimeng]
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    cron_jobs = []
