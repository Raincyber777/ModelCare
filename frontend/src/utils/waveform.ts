/** 演示用音频包络生成器：确定性伪随机，避免每次渲染跳动 */

function seeded(seed: number) {
  let value = seed
  return () => {
    value = (value * 16807) % 2147483647
    return value / 2147483647
  }
}

export function sampleEnvelope(count = 96, seed = 42, active = false): number[] {
  const rand = seeded(seed)
  return Array.from({ length: count }, (_, i) => {
    const base = active ? 0.35 + 0.32 * Math.abs(Math.sin(i / 5)) : 0.08
    const noise = active ? rand() * 0.45 : rand() * 0.06
    return Math.min(1, Math.max(0.04, base + noise))
  })
}
