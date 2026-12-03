from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Account, Asset, Idea, Project, Script
from app.schemas.common import (
    AssetOut,
    IdeaGenerateRequest,
    IdeaOut,
    ScriptCreate,
    ScriptGenerateRequest,
    ScriptOut,
)
from app.services import llm
from app.services.storage import save_upload

router = APIRouter(tags=["content"])


async def _project_or_404(db: AsyncSession, project_id: int) -> Project:
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return project


@router.get("/projects/{project_id}/ideas", response_model=list[IdeaOut])
async def list_ideas(project_id: int, db: AsyncSession = Depends(get_db)):
    await _project_or_404(db, project_id)
    result = await db.execute(
        select(Idea).where(Idea.project_id == project_id).order_by(Idea.id.desc())
    )
    return result.scalars().all()


@router.post("/projects/{project_id}/ideas/generate", response_model=list[IdeaOut])
async def generate_ideas(
    project_id: int, payload: IdeaGenerateRequest, db: AsyncSession = Depends(get_db)
):
    project = await _project_or_404(db, project_id)
    persona = niche = ""
    if project.account_id:
        account = await db.get(Account, project.account_id)
        if account:
            persona, niche = account.persona, account.niche
    try:
        items = await llm.generate_ideas(payload.topic, payload.count, persona, niche)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc

    ideas: list[Idea] = []
    for item in items:
        idea = Idea(project_id=project_id, title=item["title"], angle=item["angle"])
        db.add(idea)
        ideas.append(idea)
    await db.commit()
    for idea in ideas:
        await db.refresh(idea)
    return ideas


@router.post("/ideas/{idea_id}/select", response_model=IdeaOut)
async def select_idea(idea_id: int, db: AsyncSession = Depends(get_db)):
    idea = await db.get(Idea, idea_id)
    if not idea:
        raise HTTPException(404, "选题不存在")
    result = await db.execute(select(Idea).where(Idea.project_id == idea.project_id))
    for other in result.scalars().all():
        other.selected = 1 if other.id == idea_id else 0
    await db.commit()
    await db.refresh(idea)
    return idea


@router.get("/projects/{project_id}/scripts", response_model=list[ScriptOut])
async def list_scripts(project_id: int, db: AsyncSession = Depends(get_db)):
    await _project_or_404(db, project_id)
    result = await db.execute(
        select(Script).where(Script.project_id == project_id).order_by(Script.id.desc())
    )
    return result.scalars().all()


@router.post("/projects/{project_id}/scripts", response_model=ScriptOut)
async def create_script(
    project_id: int, payload: ScriptCreate, db: AsyncSession = Depends(get_db)
):
    await _project_or_404(db, project_id)
    script = Script(project_id=project_id, **payload.model_dump())
    db.add(script)
    await db.commit()
    await db.refresh(script)
    return script


@router.post("/projects/{project_id}/scripts/generate", response_model=ScriptOut)
async def generate_script(
    project_id: int, payload: ScriptGenerateRequest, db: AsyncSession = Depends(get_db)
):
    project = await db.execute(
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.account))
    )
    project_obj = project.scalar_one_or_none()
    if not project_obj:
        raise HTTPException(404, "项目不存在")

    title, angle, idea_id = payload.title, payload.angle, payload.idea_id
    if idea_id:
        idea = await db.get(Idea, idea_id)
        if not idea or idea.project_id != project_id:
            raise HTTPException(404, "选题不存在")
        title = title or idea.title
        angle = angle or idea.angle

    persona = project_obj.account.persona if project_obj.account else ""
    try:
        data = await llm.generate_script(title, angle, persona)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc)) from exc

    script = Script(project_id=project_id, idea_id=idea_id, **data)
    db.add(script)
    await db.commit()
    await db.refresh(script)
    return script


@router.post("/projects/{project_id}/assets", response_model=AssetOut)
async def upload_asset(
    project_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    await _project_or_404(db, project_id)
    content = await file.read()
    rel, _ = save_upload(content, file.filename or "upload.bin", "assets")
    kind = "image"
    name = (file.filename or "").lower()
    if name.endswith((".mp4", ".mov", ".webm")):
        kind = "video"
    asset = Asset(
        project_id=project_id,
        kind=kind,
        filename=file.filename or "upload.bin",
        path=rel,
    )
    db.add(asset)
    await db.commit()
    await db.refresh(asset)
    return asset


@router.get("/projects/{project_id}/assets", response_model=list[AssetOut])
async def list_assets(project_id: int, db: AsyncSession = Depends(get_db)):
    await _project_or_404(db, project_id)
    result = await db.execute(
        select(Asset).where(Asset.project_id == project_id).order_by(Asset.id.desc())
    )
    return result.scalars().all()
