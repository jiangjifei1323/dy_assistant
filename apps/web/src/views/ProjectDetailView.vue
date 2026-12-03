<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { api, type Asset, type Idea, type Project, type Render, type Script } from '../api/client'

const props = defineProps<{ id: string }>()
const projectId = computed(() => Number(props.id))

const project = ref<Project | null>(null)
const topic = ref('')
const ideas = ref<Idea[]>([])
const scripts = ref<Script[]>([])
const assets = ref<Asset[]>([])
const renders = ref<Render[]>([])
const selectedScriptId = ref<number | null>(null)
const prompt = ref('')
const title = ref('')
const mode = ref<'t2v' | 'i2v'>('t2v')
const assetId = ref<number | null>(null)
const loading = ref('')
const error = ref('')
let timer: number | undefined

async function load() {
  const [p, i, s, a, r] = await Promise.all([
    api.get<Project>(`/projects/${projectId.value}`),
    api.get<Idea[]>(`/projects/${projectId.value}/ideas`),
    api.get<Script[]>(`/projects/${projectId.value}/scripts`),
    api.get<Asset[]>(`/projects/${projectId.value}/assets`),
    api.get<Render[]>(`/projects/${projectId.value}/renders`),
  ])
  project.value = p.data
  ideas.value = i.data
  scripts.value = s.data
  assets.value = a.data
  renders.value = r.data
  if (scripts.value[0] && !selectedScriptId.value) {
    useScript(scripts.value[0])
  }
}

function useScript(script: Script) {
  selectedScriptId.value = script.id
  prompt.value = script.jimeng_prompt
  title.value = script.hook || `脚本 #${script.id}`
}

async function generateIdeas() {
  error.value = ''
  loading.value = '生成选题中...'
  try {
    const { data } = await api.post<Idea[]>(`/projects/${projectId.value}/ideas/generate`, {
      topic: topic.value,
      count: 8,
    })
    ideas.value = [...data, ...ideas.value]
  } catch (e: any) {
    error.value = e?.response?.data?.detail || String(e)
  } finally {
    loading.value = ''
  }
}

async function selectIdea(idea: Idea) {
  await api.post(`/ideas/${idea.id}/select`)
  await load()
}

async function generateScript(idea: Idea) {
  error.value = ''
  loading.value = '生成脚本中...'
  try {
    const { data } = await api.post<Script>(`/projects/${projectId.value}/scripts/generate`, {
      idea_id: idea.id,
      title: idea.title,
      angle: idea.angle,
    })
    scripts.value = [data, ...scripts.value]
    useScript(data)
  } catch (e: any) {
    error.value = e?.response?.data?.detail || String(e)
  } finally {
    loading.value = ''
  }
}

async function uploadAsset(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const form = new FormData()
  form.append('file', file)
  await api.post(`/projects/${projectId.value}/assets`, form)
  await load()
  input.value = ''
}

async function createRender() {
  error.value = ''
  loading.value = '提交即梦任务...'
  try {
    await api.post(`/projects/${projectId.value}/renders`, {
      script_id: selectedScriptId.value,
      prompt: prompt.value,
      title: title.value,
      mode: mode.value,
      asset_id: mode.value === 'i2v' ? assetId.value : null,
      aspect_ratio: '9:16',
      frames: 121,
    })
    await load()
  } catch (e: any) {
    error.value = e?.response?.data?.detail || String(e)
  } finally {
    loading.value = ''
  }
}

onMounted(async () => {
  await load()
  timer = window.setInterval(async () => {
    const { data } = await api.get<Render[]>(`/projects/${projectId.value}/renders`)
    renders.value = data
  }, 5000)
})

onUnmounted(() => {
  if (timer) window.clearInterval(timer)
})
</script>

<template>
  <section class="space-y-6" v-if="project">
    <div>
      <h1 class="text-2xl font-semibold">{{ project.title }}</h1>
      <p class="text-stone-600">{{ project.description }}</p>
    </div>

    <p v-if="loading" class="text-sm text-[var(--accent)]">{{ loading }}</p>
    <p v-if="error" class="text-sm text-red-600">{{ error }}</p>

    <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 space-y-3">
      <h2 class="font-medium">1. 选题</h2>
      <div class="flex flex-wrap gap-2">
        <input v-model="topic" placeholder="输入主题，例如：职场沟通技巧" class="min-w-[240px] flex-1 rounded-lg border border-[var(--line)] px-3 py-2" />
        <button class="rounded-lg bg-[var(--accent)] px-4 py-2 text-white" @click="generateIdeas">生成选题</button>
      </div>
      <ul class="space-y-3">
        <li v-for="idea in ideas" :key="idea.id" class="rounded-xl border border-[var(--line)] p-3">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p class="font-medium">{{ idea.title }} <span v-if="idea.selected" class="text-xs text-[var(--accent)]">已选</span></p>
              <p class="text-sm text-stone-600">{{ idea.angle }}</p>
            </div>
            <div class="flex gap-2">
              <button class="rounded border px-3 py-1 text-sm" @click="selectIdea(idea)">选用</button>
              <button class="rounded border px-3 py-1 text-sm" @click="generateScript(idea)">写脚本</button>
            </div>
          </div>
        </li>
      </ul>
    </div>

    <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 space-y-3">
      <h2 class="font-medium">2. 脚本 / 即梦 Prompt</h2>
      <div class="flex flex-wrap gap-2">
        <button
          v-for="script in scripts"
          :key="script.id"
          class="rounded-full border px-3 py-1 text-sm"
          :class="selectedScriptId === script.id ? 'border-[var(--accent)] text-[var(--accent)]' : ''"
          @click="useScript(script)"
        >
          脚本 #{{ script.id }}
        </button>
      </div>
      <div v-if="selectedScriptId" class="grid gap-3 md:grid-cols-2 text-sm">
        <div class="rounded-xl bg-stone-50 p-3 whitespace-pre-wrap">{{ scripts.find(s => s.id === selectedScriptId)?.hook }}

{{ scripts.find(s => s.id === selectedScriptId)?.body }}

{{ scripts.find(s => s.id === selectedScriptId)?.cta }}</div>
        <textarea v-model="prompt" rows="10" class="w-full rounded-xl border border-[var(--line)] px-3 py-2" />
      </div>
      <p v-else class="text-sm text-stone-500">先生成脚本，或直接在下方填写 prompt。</p>
      <input v-model="title" placeholder="成片标题" class="w-full rounded-lg border border-[var(--line)] px-3 py-2" />
      <div class="flex flex-wrap items-center gap-3">
        <label class="text-sm"><input v-model="mode" type="radio" value="t2v" /> 文生视频</label>
        <label class="text-sm"><input v-model="mode" type="radio" value="i2v" /> 图生视频</label>
        <select v-if="mode === 'i2v'" v-model="assetId" class="rounded-lg border px-3 py-2 text-sm">
          <option :value="null">选择参考图</option>
          <option v-for="a in assets.filter(x => x.kind === 'image')" :key="a.id" :value="a.id">{{ a.filename }}</option>
        </select>
        <label class="text-sm">
          上传参考图
          <input type="file" accept="image/*" class="ml-2" @change="uploadAsset" />
        </label>
        <button class="rounded-lg bg-[var(--accent)] px-4 py-2 text-white" @click="createRender">提交即梦生成</button>
      </div>
    </div>

    <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5">
      <h2 class="font-medium">3. 本项目成片</h2>
      <ul class="mt-3 space-y-2 text-sm">
        <li v-for="r in renders" :key="r.id" class="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--line)] py-2">
          <span>#{{ r.id }} {{ r.title || '未命名' }} · {{ r.status }}</span>
          <a
            v-if="r.status === 'succeeded'"
            class="text-[var(--accent)]"
            :href="`/api/renders/${r.id}/download`"
          >下载</a>
          <span v-if="r.error_message" class="text-red-600">{{ r.error_message }}</span>
        </li>
      </ul>
    </div>
  </section>
</template>
