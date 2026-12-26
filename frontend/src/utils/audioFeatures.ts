/**
 * 从 Web Audio AnalyserNode 提取音频特征描述。
 * 麦克风采集（音频事件页）与演示视频音轨分析共用同一套口径，
 * 保证两条链路喂给千问的特征描述一致。
 */
export interface AudioFeatures {
  /** 平均音量 0-1 */
  volume: number
  /** 峰值音量 0-1 */
  peak: number
  /** 主频频段 */
  frequency: 'low' | 'mid' | 'high'
}

export function computeAudioFeatures(analyser: AnalyserNode): AudioFeatures {
  const data = new Uint8Array(analyser.frequencyBinCount)
  analyser.getByteFrequencyData(data)
  const sum = data.reduce((s, v) => s + v, 0)
  const volume = sum / data.length / 255
  const peak = Math.max(...data) / 255
  // 判断主频频段
  const low = data.slice(0, 40).reduce((s, v) => s + v, 0)
  const mid = data.slice(40, 100).reduce((s, v) => s + v, 0)
  const high = data.slice(100).reduce((s, v) => s + v, 0)
  const frequency = low > mid && low > high ? 'low' : high > mid && high > low ? 'high' : 'mid'
  return { volume, peak, frequency }
}
