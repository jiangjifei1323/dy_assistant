<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, type Render } from '../api/client'

const renders = ref<Render[]>([])

async function load() {
  const { data } = await api.get<Render[]>('/renders')
  renders.value = data
}

async function retry(id: number) {
  await api.post(`/renders/${id}/retry`)
  await load()
}

onMounted(load)
</script>

<template>
  <section class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">作品库</h1>
      <button class="rounded-lg border px-3 py-1 text-sm" @click="load">刷新</button>
    </div>
    <div class="grid gap-4 md:grid-cols-2">
      <article
        v-for="item in renders"
        :key="item.id"
        class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5"
      >
        <h2 class="font-medium">{{ item.title || `成片 #${item.id}` }}</h2>
        <p class="mt-1 text-sm text-stone-500">状态：{{ item.status }} · {{ item.aspect_ratio }} · {{ item.frames }}帧</p>
        <p class="mt-2 line-clamp-3 text-sm text-stone-600">{{ item.prompt }}</p>
        <div class="mt-4 flex flex-wrap gap-3 text-sm">
          <a
            v-if="item.status === 'succeeded'"
            class="text-[var(--accent)]"
            :href="`/api/renders/${item.id}/download`"
          >下载 MP4</a>
          <button v-if="item.status === 'failed'" class="text-red-600" @click="retry(item.id)">重试</button>
          <span v-if="item.error_message" class="text-red-600">{{ item.error_message }}</span>
        </div>
        <video
          v-if="item.status === 'succeeded' && item.output_path"
          class="mt-4 w-full rounded-xl bg-black"
          controls
          :src="`/storage/${item.output_path}`"
        />
      </article>
    </div>
    <p v-if="!renders.length" class="text-sm text-stone-500">暂无作品</p>
  </section>
</template>
