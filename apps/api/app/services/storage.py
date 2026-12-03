from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from app.config import get_settings


def storage_root() -> Path:
    settings = get_settings()
    configured = Path(settings.storage_dir)
    if configured.is_absolute():
        root = configured
    else:
        # 默认落到仓库根目录 /storage
        root = Path(__file__).resolve().parents[4] / "storage"
    (root / "assets").mkdir(parents=True, exist_ok=True)
    (root / "renders").mkdir(parents=True, exist_ok=True)
    (root / "exports").mkdir(parents=True, exist_ok=True)
    return root


def save_upload(file_bytes: bytes, filename: str, subdir: str = "assets") -> tuple[str, Path]:
    root = storage_root()
    suffix = Path(filename).suffix or ".bin"
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    target = root / subdir / stored_name
    target.write_bytes(file_bytes)
    rel = str(Path(subdir) / stored_name).replace("\\", "/")
    return rel, target


def absolute_path(rel_path: str) -> Path:
    return storage_root() / rel_path


def save_remote_video(url_bytes: bytes, render_id: int) -> tuple[str, Path]:
    root = storage_root()
    stored_name = f"{render_id}_{uuid.uuid4().hex}.mp4"
    target = root / "renders" / stored_name
    target.write_bytes(url_bytes)
    rel = str(Path("renders") / stored_name).replace("\\", "/")
    return rel, target


def build_export_package(render_id: int, video_rel: str, caption: str, topics: str) -> Path:
    root = storage_root()
    export_dir = root / "exports" / f"job_{render_id}_{uuid.uuid4().hex[:8]}"
    export_dir.mkdir(parents=True, exist_ok=True)
    src = absolute_path(video_rel)
    if src.exists():
        shutil.copy2(src, export_dir / "video.mp4")
    (export_dir / "caption.txt").write_text(
        f"{caption.strip()}\n\n{topics.strip()}\n", encoding="utf-8"
    )
    return export_dir
