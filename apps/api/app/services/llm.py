from __future__ import annotations

import json
import re
from typing import Any

from openai import AsyncOpenAI

from app.config import get_settings


def _client() -> AsyncOpenAI:
    settings = get_settings()
    if not settings.llm_api_key:
        raise RuntimeError("未配置 LLM_API_KEY，请在 .env 中填写后重试")
    return AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


def _extract_json(text: str) -> Any:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
        if not match:
            raise
        return json.loads(match.group(1))


async def generate_ideas(topic: str, count: int, persona: str = "", niche: str = "") -> list[dict]:
    settings = get_settings()
    prompt = f"""你是抖音短视频选题策划。请围绕主题生成 {count} 条选题。
账号人设：{persona or "未设置"}
赛道：{niche or "未设置"}
主题：{topic}

只返回 JSON 数组，每项字段：title, angle。不要 markdown。"""
    client = _client()
    resp = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
    )
    content = resp.choices[0].message.content or "[]"
    data = _extract_json(content)
    if not isinstance(data, list):
        raise RuntimeError("LLM 返回格式不是数组")
    ideas = []
    for item in data[:count]:
        ideas.append(
            {
                "title": str(item.get("title", "")).strip(),
                "angle": str(item.get("angle", "")).strip(),
            }
        )
    return [i for i in ideas if i["title"]]


async def generate_script(title: str, angle: str, persona: str = "") -> dict:
    settings = get_settings()
    prompt = f"""你是抖音口播脚本写手。根据选题写短视频脚本（约 45-75 秒口播量）。
人设：{persona or "未设置"}
标题：{title}
角度：{angle}

只返回 JSON 对象，字段：
hook（开头钩子）、body（正文）、cta（结尾行动号召）、topics（话题标签，空格分隔，含#）、jimeng_prompt（给即梦文生视频的镜头化中文画面描述，强调画面、运镜、主体动作，不要口号堆砌，适合竖屏 9:16）。
不要 markdown。"""
    client = _client()
    resp = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    content = resp.choices[0].message.content or "{}"
    data = _extract_json(content)
    return {
        "hook": str(data.get("hook", "")).strip(),
        "body": str(data.get("body", "")).strip(),
        "cta": str(data.get("cta", "")).strip(),
        "topics": str(data.get("topics", "")).strip(),
        "jimeng_prompt": str(data.get("jimeng_prompt", "")).strip(),
    }


async def rewrite_jimeng_prompt(script_text: str) -> str:
    settings = get_settings()
    prompt = f"""把下面口播内容改写成即梦文生视频提示词：竖屏 9:16，镜头化、画面优先，中文，不超过 400 字。
只返回提示词纯文本。

口播内容：
{script_text}"""
    client = _client()
    resp = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
    )
    return (resp.choices[0].message.content or "").strip()
