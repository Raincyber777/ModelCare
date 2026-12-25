import { onBeforeUnmount, onMounted, ref, watch, type Ref } from 'vue'
import * as echarts from 'echarts'

/** ECharts 生命周期封装：初始化、响应容器尺寸、销毁 */
export function useChart(el: Ref<HTMLElement | null>, option: Ref<echarts.EChartsOption>) {
  let chart: echarts.ECharts | null = null
  let observer: ResizeObserver | null = null

  const ready = ref(false)

  onMounted(() => {
    if (!el.value) return
    chart = echarts.init(el.value, undefined, { renderer: 'canvas' })
    chart.setOption(option.value)
    ready.value = true
    observer = new ResizeObserver(() => chart?.resize())
    observer.observe(el.value)
  })

  watch(
    option,
    (next) => {
      chart?.setOption(next, { notMerge: false })
    },
    { deep: true },
  )

  onBeforeUnmount(() => {
    observer?.disconnect()
    chart?.dispose()
    chart = null
  })

  return { ready }
}
