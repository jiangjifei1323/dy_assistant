# 抖音内容助手（dy_assistant）

个人/小团队自用的内容生产 + 半自动发布工作台。

- 前端：Vue 3 + Vite + TypeScript + Tailwind
- 后端：FastAPI
- 成片：火山即梦视频 API（文生 / 图生）
- 发布：导出 MP4 + 文案；抖音 H5 投稿为预留能力

## 快速开始

### 1. 配置密钥

```bash
cd apps/api
copy .env.example .env
```

编辑 `.env`，至少填写：

- `LLM_API_KEY`
- `VOLC_ACCESS_KEY` / `VOLC_SECRET_KEY`

### 2. 启动后端

```bash
cd apps/api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### 3. 启动前端

```bash
cd apps/web
npm install
npm run dev
```

打开 http://localhost:5173

### 4. 可选：Redis / Postgres

```bash
docker compose up -d
```

默认使用本地 Postgres（见 `apps/api/.env` 的 `DATABASE_URL`）。

## 使用流程

1. 创建账号档案与项目
2. 输入主题 → 生成选题 → 写脚本
3. 确认即梦 prompt → 提交文生/图生视频
4. 作品库下载；排期页导出视频或尝试 H5 投稿

## 说明

官方静默代发 API 个人不可用，本项目不做抓包/RPA。未开通抖音开放平台时，请使用导出通道手动发布。
