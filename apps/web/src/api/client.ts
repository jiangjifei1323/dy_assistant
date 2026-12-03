import axios from 'axios'

export const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export type Account = {
  id: number
  name: string
  persona: string
  niche: string
  banned_words: string
}

export type Project = {
  id: number
  title: string
  description: string
  account_id: number | null
}

export type Idea = {
  id: number
  project_id: number
  title: string
  angle: string
  selected: number
}

export type Script = {
  id: number
  project_id: number
  idea_id: number | null
  hook: string
  body: string
  cta: string
  topics: string
  jimeng_prompt: string
}

export type Asset = {
  id: number
  project_id: number
  kind: string
  filename: string
  path: string
}

export type Render = {
  id: number
  project_id: number
  script_id: number | null
  status: string
  prompt: string
  title: string
  topics: string
  output_path: string
  error_message: string
  aspect_ratio: string
  frames: number
}

export type PublishJob = {
  id: number
  project_id: number
  render_id: number
  scheduled_at: string | null
  caption: string
  topics: string
  channel: string
  status: string
  notes: string
}
