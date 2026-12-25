/**
 * 实时事件模拟器（仅前端演示）
 * 真实环境下由 WebSocket /api/v1/realtime/stream-info/ 推送，事件结构见后端 realtime app。
 * 该模拟器产生的全部事件均标记 origin: 'demo'。
 */
import type { AudioEvent, RecognitionEvent } from '@/types'
import { behaviorCategories, videoSources } from './dataset'

export interface LiveTick {
  recognition: RecognitionEvent
  audio: AudioEvent | null
}

const configured = behaviorCategories.filter((c) => c.state === 'configured')
const streaming = videoSources.filter((s) => s.status === 'online' || s.status === 'degraded')

let seq = 0

function pick<T>(list: T[]): T {
  return list[Math.floor(Math.random() * list.length)]
}

export function createLiveTick(): LiveTick {
  seq += 1
  const category = pick(configured)
  const source = pick(streaming)
  const startedAt = new Date()
  const confidence = Number((0.78 + Math.random() * 0.2).toFixed(2))
  const recognition: RecognitionEvent = {
    id: `rec-live-${Date.now()}-${seq}`,
    categoryCode: category.code,
    categoryName: category.name,
    confidence,
    startedAt: startedAt.toISOString(),
    endedAt: null,
    durationSec: null,
    sourceId: source.id,
    sourceName: source.name,
    area: source.area,
    audioEventIds: [],
    status: 'processing',
    modelVersion: 'care-vision v0.9.2（演示）',
    origin: 'demo',
  }

  let audio: AudioEvent | null = null
  if (category.code === 'assist_drinking' || category.code === 'call_response') {
    const type = category.code === 'assist_drinking' ? 'water' : 'call'
    audio = {
      id: `aud-live-${Date.now()}-${seq}`,
      type,
      confidence: Number((confidence - 0.05).toFixed(2)),
      occurredAt: startedAt.toISOString(),
      inputId: null,
      linkedRecognitionId: recognition.id,
      status: 'review',
      origin: 'demo',
    }
    recognition.audioEventIds = [audio.id]
  }
  return { recognition, audio }
}

/** 订阅模拟实时事件流；返回取消订阅函数 */
export function subscribeLiveFeed(onTick: (tick: LiveTick) => void, intervalMs = 7000): () => void {
  let timer = window.setTimeout(function tick() {
    onTick(createLiveTick())
    timer = window.setTimeout(tick, intervalMs + Math.random() * 3000)
  }, 1200)
  return () => window.clearTimeout(timer)
}
