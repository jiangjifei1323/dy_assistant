<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, type PublishJob, type Render } from '../api/client'

const jobs = ref<PublishJob[]>([])
const renders = ref<Render[]>([])
const renderId = ref<number | null>(null)
const projectId = ref<number | null>(null)
const scheduledAt = ref('')
const caption = ref('')
const topics = ref('')
const message = ref('')

async function load() {
  const [j, r] = await Promise.all([
    api.get<PublishJob[]>('/publish-jobs'),
    api.get<Render[]>('/renders'),
  ])
  jobs.value = j.data
  renders.value = r.data.filter((x) => x.status === 'succeeded')
}

function onSelectRender() {
  const item = renders.value.find((x) => x.id === renderId.value)
  if (!item) return
  projectId.value = item.project_id
  caption.value = item.title
  topics.value = item.topics
}

async function createJob() {
  if (!projectId.value || !renderId.value) return
  message.value = ''
  try {
    await api.post(`/projects/${projectId.value}/publish-jobs`, {
      render_id: renderId.value,
      scheduled_at: scheduledAt.value ? new Date(scheduledAt.value).toISOString() : null,
      caption: caption.value,
      topics: topics.value,
      channel: 'export',
    })
    await load()
  } catch (e: any) {
    message.value = e?.response?.data?.detail || String(e)
  }
}

async function exportJob(id: number) {
  window.open(`/api/publish-jobs/${id}/export`, '_blank')
}

async function h5Share(id: number) {
  const { data } = await api.post(`/publish-jobs/${id}/h5-share`)
  message.value = data.message || JSON.stringify(data)
}

onMounted(load)
</script>

<template>
  <section class="space-y-6">
    <h1 class="text-2xl font-semibold">排期发布</h1>

    <form class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 space-y-3" @submit.prevent="createJob">
      <h2 class="font-medium">新建排期</h2>
      <select v-model="renderId" class="w-full rounded-lg border px-3 py-2" @change="onSelectRender" required>
        <option :value="null">选择已成功成片</option>
        <option v-for="r in renders" :key="r.id" :value="r.id">#{{ r.id }} {{ r.title }}</option>
      </select>
      <input v-model="scheduledAt" type="datetime-local" class="w-full rounded-lg border px-3 py-2" />
      <input v-model="caption" placeholder="标题/文案" class="w-full rounded-lg border px-3 py-2" />
      <input v-model="topics" placeholder="话题" class="w-full rounded-lg border px-3 py-2" />
      <button class="rounded-lg bg-[var(--accent)] px-4 py-2 text-white" type="submit">加入排期</button>
    </form>

    <p v-if="message" class="text-sm text-[var(--accent)]">{{ message }}</p>

    <ul class="space-y-3">
      <li v-for="job in jobs" :key="job.id" class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="font-medium">{{ job.caption || `任务 #${job.id}` }}</p>
            <p class="text-sm text-stone-500">
              成片 #{{ job.render_id }} · {{ job.status }} · {{ job.scheduled_at || '未定时' }}
            </p>
          </div>
          <div class="flex gap-2 text-sm">
            <button class="rounded border px-3 py-1" @click="exportJob(job.id)">导出视频</button>
            <button class="rounded border px-3 py-1" @click="h5Share(job.id)">H5 投稿</button>
          </div>
        </div>
      </li>
    </ul>
  </section>
</template>
