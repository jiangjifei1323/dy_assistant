from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Project, PublishJob, Render
from app.schemas.common import PublishJobCreate, PublishJobOut, PublishJobUpdate
from app.services.douyin_h5 import build_share_payload
from app.services.storage import absolute_path, build_export_package

router = APIRouter(tags=["publish"])


@router.get("/publish-jobs", response_model=list[PublishJobOut])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PublishJob).order_by(PublishJob.id.desc()))
    return result.scalars().all()


@router.post("/projects/{project_id}/publish-jobs", response_model=PublishJobOut)
async def create_job(
    project_id: int, payload: PublishJobCreate, db: AsyncSession = Depends(get_db)
):
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    render = await db.get(Render, payload.render_id)
    if not render or render.project_id != project_id:
        raise HTTPException(404, "成片不存在")
    if render.status != "succeeded":
        raise HTTPException(400, "成片尚未成功，无法排期")

    job = PublishJob(
        project_id=project_id,
        render_id=payload.render_id,
        scheduled_at=payload.scheduled_at,
        caption=payload.caption or render.title,
        topics=payload.topics or render.topics,
        channel=payload.channel,
        status="queued" if payload.scheduled_at else "ready",
        notes=payload.notes,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


@router.patch("/publish-jobs/{job_id}", response_model=PublishJobOut)
async def update_job(
    job_id: int, payload: PublishJobUpdate, db: AsyncSession = Depends(get_db)
):
    job = await db.get(PublishJob, job_id)
    if not job:
        raise HTTPException(404, "任务不存在")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, key, value)
    await db.commit()
    await db.refresh(job)
    return job


@router.get("/publish-jobs/today", response_model=list[PublishJobOut])
async def today_jobs(db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    result = await db.execute(
        select(PublishJob).where(
            PublishJob.scheduled_at.is_not(None),
            PublishJob.scheduled_at >= start,
            PublishJob.scheduled_at <= end,
        )
    )
    return result.scalars().all()


@router.post("/publish-jobs/{job_id}/export")
async def export_job(job_id: int, db: AsyncSession = Depends(get_db)):
    job = await db.get(PublishJob, job_id)
    if not job:
        raise HTTPException(404, "任务不存在")
    render = await db.get(Render, job.render_id)
    if not render or not render.output_path:
        raise HTTPException(400, "成片文件不存在")
    export_dir = build_export_package(render.id, render.output_path, job.caption, job.topics)
    job.status = "ready"
    job.channel = "export"
    job.notes = f"导出目录: {export_dir}"
    await db.commit()
    # 返回视频文件，caption 在同目录
    video = export_dir / "video.mp4"
    if not video.exists():
        raise HTTPException(500, "导出失败")
    return FileResponse(video, filename=f"publish_{job_id}.mp4", media_type="video/mp4")


@router.post("/publish-jobs/{job_id}/h5-share")
async def h5_share(job_id: int, db: AsyncSession = Depends(get_db)):
    job = await db.get(PublishJob, job_id)
    if not job:
        raise HTTPException(404, "任务不存在")
    render = await db.get(Render, job.render_id)
    if not render or not render.output_path:
        raise HTTPException(400, "成片文件不存在")
    # 需要公网 video_url；本地开发返回占位说明
    try:
        payload = build_share_payload(
            video_path_hint=str(absolute_path(render.output_path)),
            title=job.caption,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc
    job.channel = "h5"
    job.status = "shared"
    job.share_id = payload.get("share_id", "")
    await db.commit()
    return payload


@router.get("/media/{file_path:path}")
async def media_file(file_path: str):
    from app.services.storage import storage_root

    path = absolute_path(file_path).resolve()
    try:
        path.relative_to(storage_root().resolve())
    except ValueError as exc:
        raise HTTPException(404, "文件不存在") from exc
    if not path.exists():
        raise HTTPException(404, "文件不存在")
    media = "video/mp4" if path.suffix.lower() == ".mp4" else "application/octet-stream"
    return FileResponse(path, media_type=media)
