<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, AudioLines, Cpu, Lock, ShieldCheck, User, WifiOff } from 'lucide-vue-next'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppCheckbox from '@/components/ui/AppCheckbox.vue'
import BrandMark from '@/components/BrandMark.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import { useSessionStore } from '@/stores/session'
import { useUiStore } from '@/stores/ui'

const router = useRouter()
const route = useRoute()
const session = useSessionStore()
const ui = useUiStore()

const account = ref('demo')
const password = ref('')
const remember = ref(session.remember)
const loading = ref(false)
const errors = ref<{ account?: string; password?: string; form?: string }>({})

function validate() {
  const next: typeof errors.value = {}
  if (!account.value.trim()) next.account = '请输入登录账号'
  if (!password.value) next.password = '请输入登录密码'
  else if (password.value.length < 6) next.password = '密码长度不少于 6 位'
  errors.value = next
  return Object.keys(next).length === 0
}

async function onSubmit() {
  errors.value = {}
  if (!validate()) return
  loading.value = true
  await new Promise((resolve) => setTimeout(resolve, 720))
  session.signIn(account.value.trim(), remember.value)
  ui.notify('已进入演示工作台', {
    description: '当前为演示会话，未接入统一认证；页面数据均为演示数据。',
    tone: 'ok',
  })
  loading.value = false
  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/overview'
  router.push(redirect)
}

function forgotPassword() {
  ui.notify('演示环境未开放密码找回', {
    description: '请联系机构管理员重置账号，或使用演示账号 demo 登录。',
    tone: 'warn',
  })
}
</script>

<template>
  <div class="min-h-screen bg-canvas lg:grid lg:grid-cols-[1.08fr_1fr]">
    <!-- 品牌侧 -->
    <section class="relative hidden overflow-hidden bg-brand-900 px-12 py-10 lg:flex lg:flex-col lg:justify-between xl:px-16">
      <div
        class="pointer-events-none absolute inset-0"
        style="
          background:
            radial-gradient(90% 60% at 12% 0%, rgba(62, 142, 128, 0.3) 0%, transparent 58%),
            radial-gradient(70% 60% at 92% 100%, rgba(38, 94, 130, 0.42) 0%, transparent 60%);
        "
      />
      <div class="pointer-events-none absolute inset-0 opacity-[0.06] login-grid" />

      <!-- 抽象照护视觉 -->
      <svg
        class="pointer-events-none absolute -right-24 top-1/2 h-[620px] w-[620px] -translate-y-1/2 opacity-[0.55]"
        viewBox="0 0 400 400"
        fill="none"
      >
        <circle cx="200" cy="200" r="188" stroke="rgba(226,235,241,0.1)" stroke-width="1" />
        <circle cx="200" cy="200" r="150" stroke="rgba(111,179,165,0.22)" stroke-width="1" stroke-dasharray="2 6" />
        <circle cx="200" cy="200" r="112" stroke="rgba(226,235,241,0.12)" stroke-width="1" />
        <circle cx="200" cy="200" r="72" stroke="rgba(111,179,165,0.3)" stroke-width="1" />
        <path
          class="arc"
          d="M64 246c0-68 60-118 136-118s136 50 136 118"
          stroke="rgba(111,179,165,0.75)"
          stroke-width="1.6"
          stroke-linecap="round"
        />
        <path
          d="M92 268h58l18-34 22 62 20-46 16 18h74"
          stroke="rgba(226,235,241,0.5)"
          stroke-width="1.4"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <circle cx="200" cy="200" r="3" fill="rgba(226,235,241,0.7)" />
      </svg>

      <div class="relative flex items-center gap-3">
        <BrandMark :size="38" />
        <div>
          <p class="font-serif text-[22px] font-semibold leading-6 tracking-[0.22em] text-white">护程</p>
          <p class="mt-1 text-[9px] font-medium uppercase tracking-[0.24em] text-shell-dim/70">
            Care Process Monitoring
          </p>
        </div>
      </div>

      <div class="relative mt-16 max-w-[460px] animate-fade-up">
        <p class="mb-5 flex items-center gap-2 text-[11px] font-medium uppercase tracking-[0.18em] text-teal-500">
          <span class="h-px w-8 bg-teal-500/60" />
          多模态边缘计算 · V1.0
        </p>
        <h1 class="font-serif text-[42px] leading-[1.28] tracking-[0.02em] text-white">
          让每一次照护<br />都被完整记录
        </h1>
        <p class="mt-6 max-w-[400px] text-sm leading-7 text-shell-dim/85">
          面向养老机构与长期照护场景，通过视频流、环境音频与边缘侧智能识别，
          对照护行为进行实时感知、辅助判断与结构化记录。
        </p>

        <div class="mt-10 flex flex-wrap gap-2">
          <span
            v-for="chip in ['视频流接入', '环境音频', '边缘侧推理', '断网续传']"
            :key="chip"
            class="rounded-pill border border-white/[0.12] bg-white/[0.04] px-3 py-1 text-[11px] text-shell-dim/85 backdrop-blur"
          >
            {{ chip }}
          </span>
        </div>
      </div>

      <div class="relative mt-16 grid grid-cols-3 gap-6 border-t border-white/[0.08] pt-6">
        <div>
          <AudioLines class="mb-2 h-4 w-4 text-teal-500" />
          <p class="text-xs font-medium text-white/85">多模态感知</p>
          <p class="mt-1 text-[11px] leading-5 text-shell-dim/65">视觉与音频联合判断，降低单一信号误判。</p>
        </div>
        <div>
          <Cpu class="mb-2 h-4 w-4 text-teal-500" />
          <p class="text-xs font-medium text-white/85">边缘侧处理</p>
          <p class="mt-1 text-[11px] leading-5 text-shell-dim/65">识别在本地完成，减少网络依赖与延迟。</p>
        </div>
        <div>
          <WifiOff class="mb-2 h-4 w-4 text-teal-500" />
          <p class="text-xs font-medium text-white/85">断网续传</p>
          <p class="mt-1 text-[11px] leading-5 text-shell-dim/65">本地缓存识别记录，网络恢复后自动补传。</p>
        </div>
      </div>
    </section>

    <!-- 登录侧 -->
    <section class="relative flex min-h-screen flex-col px-6 py-8 sm:px-12">
      <div class="flex items-center justify-between lg:hidden">
        <div class="flex items-center gap-2.5">
          <BrandMark :size="30" />
          <div>
            <p class="font-serif text-lg font-semibold leading-5 tracking-[0.18em] text-ink-900">护程</p>
            <p class="text-[8px] uppercase tracking-[0.16em] text-ink-400">Care Process Monitoring</p>
          </div>
        </div>
        <DemoBadge text="演示环境" />
      </div>

      <div class="hidden justify-end lg:flex">
        <div class="flex items-center gap-2">
          <span class="flex items-center gap-1.5 text-[11px] text-ink-400">
            <ShieldCheck class="h-3.5 w-3.5 text-ok-500" />
            本地部署 · 数据不出院区
          </span>
          <DemoBadge text="演示环境" />
        </div>
      </div>

      <div class="flex flex-1 items-center justify-center py-10">
        <div class="w-full max-w-[372px] animate-fade-up">
          <p class="eyebrow mb-3 flex items-center gap-2">
            <span class="h-px w-6 bg-line-strong" />
            登录工作台
          </p>
          <h2 class="text-[26px] font-semibold tracking-tight text-ink-900">欢迎回到护程</h2>
          <p class="mt-2 text-sm leading-6 text-ink-500">
            使用机构分配的账号登录照护行为实时监测工作台。
          </p>

          <form class="mt-8 flex flex-col gap-4" novalidate @submit.prevent="onSubmit">
            <div>
              <label for="login-account" class="mb-1.5 block text-xs font-medium text-ink-600">账号</label>
              <AppInput
                id="login-account"
                v-model="account"
                placeholder="请输入账号"
                size="lg"
                prefix-icon
                autocomplete="username"
                :invalid="Boolean(errors.account)"
                @input="errors.account = undefined"
              >
                <template #prefix><User class="h-4 w-4" /></template>
              </AppInput>
              <p v-if="errors.account" class="mt-1.5 text-xs text-danger-600">{{ errors.account }}</p>
            </div>

            <div>
              <label for="login-password" class="mb-1.5 block text-xs font-medium text-ink-600">密码</label>
              <AppInput
                id="login-password"
                v-model="password"
                type="password"
                placeholder="请输入登录密码"
                size="lg"
                prefix-icon
                autocomplete="current-password"
                :invalid="Boolean(errors.password)"
                @input="errors.password = undefined"
              >
                <template #prefix><Lock class="h-4 w-4" /></template>
              </AppInput>
              <p v-if="errors.password" class="mt-1.5 text-xs text-danger-600">{{ errors.password }}</p>
            </div>

            <div class="flex items-center justify-between">
              <AppCheckbox v-model="remember" label="记住账号">记住账号</AppCheckbox>
              <button
                type="button"
                class="text-xs text-brand-600 transition-colors hover:text-brand-700 hover:underline"
                @click="forgotPassword"
              >
                忘记密码？
              </button>
            </div>

            <Transition name="slide-fade">
              <div
                v-if="errors.form"
                class="rounded-sm border border-danger-500/25 bg-danger-100/60 px-3 py-2 text-xs text-danger-600"
              >
                {{ errors.form }}
              </div>
            </Transition>

            <AppButton type="submit" variant="primary" size="md" :loading="loading" block class="mt-1 !h-11">
              {{ loading ? '正在验证…' : '登录' }}
              <ArrowRight v-if="!loading" class="h-4 w-4" />
            </AppButton>
          </form>

          <div class="mt-6 rounded-md border border-line/80 bg-surface-muted/60 px-3.5 py-3">
            <div class="flex items-center justify-between">
              <p class="text-xs font-medium text-ink-700">演示登录说明</p>
              <DemoBadge text="Mock 会话" :icon="false" />
            </div>
            <p class="mt-1.5 text-xs leading-5 text-ink-500">
              演示账号 <code class="rounded-xs bg-surface px-1 py-0.5 font-mono text-[11px] text-brand-700">demo</code>，
              密码为任意不少于 6 位的字符。当前未接入统一认证，仅建立本地演示会话。
            </p>
          </div>

          <p class="mt-6 flex items-center gap-1.5 text-[11px] text-ink-400">
            <span class="h-1.5 w-1.5 rounded-full bg-ok-500" />
            前端演示服务运行正常 · 后端接口等待连接
          </p>
        </div>
      </div>

      <p class="text-center text-[11px] text-ink-300">
        © 2026 护程 CARE PROCESS MONITORING · 演示版本，非生产环境
      </p>
    </section>
  </div>
</template>

<style scoped>
.login-grid {
  background-image: linear-gradient(rgba(255, 255, 255, 0.55) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.55) 1px, transparent 1px);
  background-size: 40px 40px;
}

.arc {
  stroke-dasharray: 240;
  animation: draw 1.8s cubic-bezier(0.22, 0.61, 0.36, 1) both;
}

@keyframes draw {
  from {
    stroke-dashoffset: 240;
  }
  to {
    stroke-dashoffset: 0;
  }
}
</style>
