<script setup lang="ts">
const items = [
  { key: 'LLM_API_KEY', desc: 'DeepSeek / 通义等 OpenAI 兼容 Key' },
  { key: 'LLM_BASE_URL', desc: '默认 https://api.deepseek.com' },
  { key: 'LLM_MODEL', desc: '默认 deepseek-chat' },
  { key: 'VOLC_ACCESS_KEY', desc: '火山引擎 Access Key' },
  { key: 'VOLC_SECRET_KEY', desc: '火山引擎 Secret Key' },
  { key: 'JIMENG_REQ_KEY', desc: '文生视频 req_key，默认 jimeng_t2v_v30' },
  { key: 'JIMENG_I2V_REQ_KEY', desc: '图生视频 req_key，默认 jimeng_i2v_first_v30' },
  { key: 'DOUYIN_CLIENT_KEY', desc: '抖音开放平台（H5 投稿可选）' },
  { key: 'DOUYIN_CLIENT_SECRET', desc: '抖音开放平台 Secret（可选）' },
]
</script>

<template>
  <section class="space-y-6">
    <h1 class="text-2xl font-semibold">设置说明</h1>
    <p class="text-stone-600">
      密钥请写在 <code class="rounded bg-stone-200 px-1">apps/api/.env</code>，不要提交到 Git。
      复制 <code class="rounded bg-stone-200 px-1">.env.example</code> 后填入真实值，重启 API 生效。
    </p>
    <ul class="space-y-3">
      <li
        v-for="item in items"
        :key="item.key"
        class="rounded-xl border border-[var(--line)] bg-[var(--panel)] px-4 py-3"
      >
        <code class="text-[var(--accent)]">{{ item.key }}</code>
        <p class="text-sm text-stone-600">{{ item.desc }}</p>
      </li>
    </ul>
  </section>
</template>
