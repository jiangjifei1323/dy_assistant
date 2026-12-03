from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class AccountCreate(BaseModel):
    name: str
    persona: str = ""
    niche: str = ""
    banned_words: str = ""


class AccountOut(ORMModel):
    id: int
    name: str
    persona: str
    niche: str
    banned_words: str
    created_at: datetime


class ProjectCreate(BaseModel):
    title: str
    description: str = ""
    account_id: Optional[int] = None


class ProjectOut(ORMModel):
    id: int
    title: str
    description: str
    account_id: Optional[int]
    created_at: datetime


class IdeaOut(ORMModel):
    id: int
    project_id: int
    title: str
    angle: str
    selected: int
    created_at: datetime


class IdeaGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    count: int = Field(default=8, ge=3, le=15)


class ScriptCreate(BaseModel):
    idea_id: Optional[int] = None
    hook: str = ""
    body: str = ""
    cta: str = ""
    topics: str = ""
    jimeng_prompt: str = ""


class ScriptGenerateRequest(BaseModel):
    idea_id: Optional[int] = None
    title: str = ""
    angle: str = ""


class ScriptOut(ORMModel):
    id: int
    project_id: int
    idea_id: Optional[int]
    hook: str
    body: str
    cta: str
    topics: str
    jimeng_prompt: str
    created_at: datetime


class AssetOut(ORMModel):
    id: int
    project_id: int
    kind: str
    filename: str
    path: str
    created_at: datetime


class RenderCreate(BaseModel):
    script_id: Optional[int] = None
    prompt: str = Field(..., min_length=1)
    title: str = ""
    topics: str = ""
    aspect_ratio: str = "9:16"
    frames: int = 121
    seed: int = -1
    asset_id: Optional[int] = None
    mode: str = "t2v"


class RenderOut(ORMModel):
    id: int
    project_id: int
    script_id: Optional[int]
    provider: str
    req_key: str
    jimeng_task_id: str
    prompt: str
    aspect_ratio: str
    frames: int
    seed: int
    status: str
    error_message: str
    output_path: str
    remote_url: str
    reference_image_path: str = ""
    title: str
    topics: str
    created_at: datetime
    updated_at: datetime


class PublishJobCreate(BaseModel):
    render_id: int
    scheduled_at: Optional[datetime] = None
    caption: str = ""
    topics: str = ""
    channel: str = "export"
    notes: str = ""


class PublishJobUpdate(BaseModel):
    scheduled_at: Optional[datetime] = None
    caption: Optional[str] = None
    topics: Optional[str] = None
    channel: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class PublishJobOut(ORMModel):
    id: int
    project_id: int
    render_id: int
    scheduled_at: Optional[datetime]
    caption: str
    topics: str
    channel: str
    status: str
    share_id: str
    notes: str
    created_at: datetime
    updated_at: datetime


class HealthOut(BaseModel):
    status: str
    app: str
