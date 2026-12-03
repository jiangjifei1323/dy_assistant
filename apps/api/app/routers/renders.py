import asyncio

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models import Asset, Project, Render, Script
from app.schemas.common import RenderCreate, RenderOut
from app.services.render_runner import process_render
from app.services.storage import absolute_path

router = APIRouter(tags=["renders"])


@router.get("/projects/{project_id}/renders", response_model=list[RenderOut])
async def list_renders(project_id: int, db: AsyncSession = Depends(get_db)):
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    result = await db.execute(
        select(Render).where(Render.project_id == project_id).order_by(Render.id.desc())
    )
    return result.scalars().all()


@router.get("/renders", response_model=list[RenderOut])
async def list_all_renders(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Render).order_by(Render.id.desc()))
    return result.scalars().all()


@router.get("/renders/{render_id}", response_model=RenderOut)
async def get_render(render_id: int, db: AsyncSession = Depends(get_db)):
    render = await db.get(Render, render_id)
    if not render:
        raise HTTPException(404, "成片不存在")
    return render


@router.post("/projects/{project_id}/renders", response_model=RenderOut)
async def create_render(
    project_id: int, payload: RenderCreate, db: AsyncSession = Depends(get_db)
):
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")

    settings = get_settings()
    prompt = payload.prompt.strip()
    title = payload.title
    topics = payload.topics
    script_id = payload.script_id

    if script_id:
        script = await db.get(Script, script_id)
        if not script or script.project_id != project_id:
            raise HTTPException(404, "脚本不存在")
        if not prompt:
            prompt = script.jimeng_prompt
        title = title or f"{script.hook[:40]}"
        topics = topics or script.topics

    if not prompt:
        raise HTTPException(400, "缺少即梦 prompt")

    req_key = settings.jimeng_req_key
    reference_image_path = ""
    if payload.mode == "i2v":
        req_key = settings.jimeng_i2v_req_key
        if not payload.asset_id:
            raise HTTPException(400, "图生视频需要 asset_id")
        asset = await db.get(Asset, payload.asset_id)
        if not asset or asset.project_id != project_id:
            raise HTTPException(404, "素材不存在")
        reference_image_path = asset.path

    render = Render(
        project_id=project_id,
        script_id=script_id,
        provider="jimeng",
        req_key=req_key,
        prompt=prompt,
        aspect_ratio=payload.aspect_ratio or settings.jimeng_default_aspect_ratio,
        frames=payload.frames or settings.jimeng_default_frames,
        seed=payload.seed,
        status="queued",
        title=title,
        topics=topics,
        reference_image_path=reference_image_path,
    )
    db.add(render)
    await db.commit()
    await db.refresh(render)

    asyncio.create_task(process_render(render.id))
    return render


@router.post("/renders/{render_id}/retry", response_model=RenderOut)
async def retry_render(render_id: int, db: AsyncSession = Depends(get_db)):
    render = await db.get(Render, render_id)
    if not render:
        raise HTTPException(404, "成片不存在")
    render.status = "queued"
    render.error_message = ""
    render.jimeng_task_id = ""
    await db.commit()
    await db.refresh(render)
    asyncio.create_task(process_render(render.id))
    return render


@router.get("/renders/{render_id}/download")
async def download_render(render_id: int, db: AsyncSession = Depends(get_db)):
    render = await db.get(Render, render_id)
    if not render or not render.output_path:
        raise HTTPException(404, "成片文件不存在")
    path = absolute_path(render.output_path)
    if not path.exists():
        raise HTTPException(404, "文件已丢失")
    return FileResponse(path, filename=f"render_{render_id}.mp4", media_type="video/mp4")
