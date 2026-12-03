<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, type PublishJob, type Render } from '../api/client'

const health = ref('检查中...')
const today = ref<PublishJob[]>([])
const renders = ref<Render[]>([])

onMounted(async () => {
  try {
    const res = await fetch('/health')
    const data = await res.json()
    health.value = data.status === 'ok' ? '后端已连接' : '后端异常'
  } catch {
    health.value = '后端未启动（请先启动 FastAPI :8000）'
  }
  try {
    const [t, r] = await Promise.all([
      api.get<PublishJob[]>('/publish-jobs/today'),
      api.get<Render[]>('/renders'),
    ])
    today.value = t.data
    renders.value = r.data.slice(0, 5)
  } catch {
    // ignore until backend ready
  }
})
</script>

<template>
  <section class="space-y-8">
    <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-8 shadow-sm">
      <p class="text-sm uppercase tracking-[0.2em] text-stone-500">dy_assistant</p>
      <h1 class="mt-2 text-3xl font-semibold">内容生产 + 半自动发布工作台</h1>
      <p class="mt-3 max-w-2xl text-stone-600">
        选题与脚本由 LLM 生成，成片调用火山即梦文生/图生视频，排期后导出或走抖音 H5 投稿确认。
      </p>
      <p class="mt-4 text-sm text-[var(--accent)]">{{ health }}</p>
      <div class="mt-6 flex flex-wrap gap-3">
        <RouterLink
          class="rounded-lg bg-[var(--accent)] px-4 py-2 text-white"
          to="/projects"
        >
          进入项目
        </RouterLink>
        <RouterLink
          class="rounded-lg border border-[var(--line)] px-4 py-2"
          to="/library"
        >
          查看作品库
        </RouterLink>
      </div>
    </div>

    <div class="grid gap-6 md:grid-cols-2">
      <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-6">
        <h2 class="text-lg font-medium">今日待发</h2>
        <ul v-if="today.length" class="mt-4 space-y-2 text-sm">
          <li v-for="job in today" :key="job.id" class="flex justify-between gap-2">
            <span>{{ job.caption || `任务 #${job.id}` }}</span>
            <span class="text-stone-500">{{ job.status }}</span>
          </li>
        </ul>
        <p v-else class="mt-4 text-sm text-stone-500">暂无排期</p>
      </div>
      <div class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-6">
        <h2 class="text-lg font-medium">最近成片</h2>
        <ul v-if="renders.length" class="mt-4 space-y-2 text-sm">
          <li v-for="item in renders" :key="item.id" class="flex justify-between gap-2">
            <span>{{ item.title || `成片 #${item.id}` }}</span>
            <span class="text-stone-500">{{ item.status }}</span>
          </li>
        </ul>
        <p v-else class="mt-4 text-sm text-stone-500">还没有生成记录</p>
      </div>
    </div>
  </section>
</template>
