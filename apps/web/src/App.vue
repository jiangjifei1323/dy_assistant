<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <div class="min-h-screen">
    <header class="border-b border-[var(--line)] bg-[rgba(255,253,248,0.88)] backdrop-blur">
      <div class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4">
        <RouterLink to="/" class="text-xl font-semibold tracking-wide text-[var(--accent)]">
          抖音内容助手
        </RouterLink>
        <nav class="flex flex-wrap gap-4 text-sm">
          <RouterLink class="hover:text-[var(--accent)]" to="/projects">项目</RouterLink>
          <RouterLink class="hover:text-[var(--accent)]" to="/library">作品库</RouterLink>
          <RouterLink class="hover:text-[var(--accent)]" to="/schedule">排期</RouterLink>
          <RouterLink class="hover:text-[var(--accent)]" to="/settings">设置</RouterLink>
        </nav>
      </div>
    </header>
    <main class="mx-auto max-w-6xl px-4 py-8">
      <RouterView />
    </main>
  </div>
</template>
