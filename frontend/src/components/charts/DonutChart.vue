<script setup lang="ts">
import { computed, ref } from 'vue'
import type { EChartsOption } from 'echarts'
import { useChart } from './useChart'

const props = withDefaults(
  defineProps<{
    data: { name: string; value: number }[]
    height?: number
    unit?: string
    variant?: 'light' | 'dark'
  }>(),
  { height: 200, unit: '条', variant: 'light' },
)

const el = ref<HTMLElement | null>(null)

const total = computed(() => props.data.reduce((sum, item) => sum + item.value, 0))

const palette =
  props.variant === 'dark'
    ? ['#8fd1c2', '#c8d9e4', '#5f93b8', '#40627f']
    : ['#1a4868', '#3e8e80', '#93aab8', '#c9d4d9']

const option = computed<EChartsOption>(() => ({
  animationDuration: 800,
  tooltip: {
    trigger: 'item',
    backgroundColor: 'rgba(255,255,255,0.98)',
    borderColor: 'rgba(221,227,224,1)',
    textStyle: { color: '#0e2436', fontSize: 12 },
    formatter: (params: unknown) => {
      const p = params as { name: string; value: number; percent: number }
      return `${p.name}<br/><b>${p.value}</b> ${props.unit} · ${p.percent}%`
    },
  },
  series: [
    {
      type: 'pie',
      radius: ['62%', '86%'],
      center: ['50%', '50%'],
      avoidLabelOverlap: true,
      padAngle: 2,
      itemStyle: { borderRadius: 3, borderWidth: 0 },
      label: { show: false },
      labelLine: { show: false },
      emphasis: { scale: true, scaleSize: 4 },
      data: props.data.map((item, i) => ({
        ...item,
        itemStyle: { color: palette[i % palette.length] },
      })),
    },
  ],
  graphic: [
    {
      type: 'text',
      left: 'center',
      top: '42%',
      style: {
        text: String(total.value),
        fill: props.variant === 'dark' ? '#e2ebf1' : '#0e2436',
        fontSize: 26,
        fontWeight: 600,
        fontFamily: 'Inter, sans-serif',
      },
    },
    {
      type: 'text',
      left: 'center',
      top: '58%',
      style: {
        text: `今日${props.unit}`,
        fill: props.variant === 'dark' ? 'rgba(226,235,241,0.6)' : 'rgba(100,118,130,0.9)',
        fontSize: 11,
      },
    },
  ],
}))

useChart(el, option)
</script>

<template>
  <div ref="el" :style="{ height: `${props.height}px` }" class="w-full" />
</template>
