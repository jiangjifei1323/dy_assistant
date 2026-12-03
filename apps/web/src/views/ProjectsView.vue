<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, type Account, type Project } from '../api/client'

const projects = ref<Project[]>([])
const accounts = ref<Account[]>([])
const title = ref('')
const description = ref('')
const accountId = ref<number | null>(null)
const accountName = ref('')
const error = ref('')

async function load() {
  const [p, a] = await Promise.all([
    api.get<Project[]>('/projects'),
    api.get<Account[]>('/accounts'),
  ])
  projects.value = p.data
  accounts.value = a.data
}

async function createAccount() {
  if (!accountName.value.trim()) return
  await api.post('/accounts', { name: accountName.value.trim(), persona: '', niche: '' })
  accountName.value = ''
  await load()
}

async function createProject() {
  error.value = ''
  try {
    await api.post('/projects', {
      title: title.value.trim(),
      description: description.value.trim(),
      account_id: accountId.value,
    })
    title.value = ''
    description.value = ''
    await load()
  } catch (e: any) {
    error.value = e?.response?.data?.detail || String(e)
  }
}

onMounted(load)
</script>

<template>
  <section class="space-y-6">
    <h1 class="text-2xl font-semibold">项目</h1>

    <div class="grid gap-6 md:grid-cols-2">
      <form class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 space-y-3" @submit.prevent="createProject">
        <h2 class="font-medium">新建项目</h2>
        <input v-model="title" required placeholder="项目标题" class="w-full rounded-lg border border-[var(--line)] px-3 py-2" />
        <textarea v-model="description" placeholder="简介" class="w-full rounded-lg border border-[var(--line)] px-3 py-2" rows="3" />
        <select v-model="accountId" class="w-full rounded-lg border border-[var(--line)] px-3 py-2">
          <option :value="null">不绑定账号</option>
          <option v-for="a in accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
        </select>
        <button class="rounded-lg bg-[var(--accent)] px-4 py-2 text-white" type="submit">创建</button>
        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      </form>

      <form class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 space-y-3" @submit.prevent="createAccount">
        <h2 class="font-medium">新建运营账号档案</h2>
        <input v-model="accountName" required placeholder="账号昵称" class="w-full rounded-lg border border-[var(--line)] px-3 py-2" />
        <button class="rounded-lg border border-[var(--line)] px-4 py-2" type="submit">保存账号</button>
      </form>
    </div>

    <div class="grid gap-4">
      <RouterLink
        v-for="p in projects"
        :key="p.id"
        :to="`/projects/${p.id}`"
        class="rounded-2xl border border-[var(--line)] bg-[var(--panel)] p-5 hover:border-[var(--accent)]"
      >
        <h3 class="text-lg font-medium">{{ p.title }}</h3>
        <p class="mt-1 text-sm text-stone-600">{{ p.description || '暂无简介' }}</p>
      </RouterLink>
      <p v-if="!projects.length" class="text-sm text-stone-500">还没有项目，先创建一个。</p>
    </div>
  </section>
</template>
