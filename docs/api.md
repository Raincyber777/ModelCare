# 接口说明（/api/v1）

所有响应为 JSON；分页接口统一返回 `{ count, next, previous, results }`。
前端 Mock 层返回 `{ items, total }`，在 `src/api/index.ts` 中完成映射，页面不感知差异。

## 系统

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/system/health/` | 健康检查：服务、数据库、推理连接状态 |
| GET | `/system/overview/` | 工作台总览：指标、趋势、分布、最近事件、视频源、缓存 |
| GET | `/system/trend/?range=24h` | 趋势数据，支持 `24h` / `7d` / `30d` |
| GET | `/system/info/` | 系统能力概览（推理连接、节点数、模型数） |
| GET | `/system/cache/` | 缓存与同步状态 |
| GET | `/system/cache/batches/` | 同步批次列表 |
| POST | `/system/cache/sync/` | 触发补传，返回 `{ uploaded, remaining }` |
| POST | `/system/cache/batches/{batchId}/retry/` | 重试失败批次 |
| POST | `/system/cache/auto-resume/` | 开关自动续传 `{ value: boolean }` |

## 视频设备

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/video/sources/` | 视频源列表 |
| POST | `/video/sources/` | 新增视频源（`name/area/rtsp/resolution/recognitionEnabled`） |
| PATCH | `/video/sources/{id}/` | 编辑视频源 |
| DELETE | `/video/sources/{id}/` | 删除视频源 |
| POST | `/video/sources/{id}/test-connection/` | 连接测试（返回 `ok/latencyMs/message`，不执行真实握手） |

## 识别与模型

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/recognition/events/` | 识别事件，支持 `search/categoryCode/sourceId/status/minConfidence/from/to/page/page_size/sort` |
| POST | `/recognition/events/{id}/review/` | 人工复核 `{ action: "confirm" \| "dismiss" }` |
| GET | `/recognition/categories/` | 12 个行为类别槽位（4 类 configured，8 类 unconfigured） |
| GET | `/recognition/models/` | 模型登记列表 |
| POST | `/recognition/models/{id}/toggle/` | 启用 / 停用 `{ enabled: boolean }` |
| POST | `/recognition/models/{id}/load/` | 加载 / 卸载 `{ action: "load" \| "unload" }` |

## 音频

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/audio/events/` | 音频事件，支持 `type=call\|water\|impact` 与 `linked=all\|linked\|unlinked` |
| GET | `/audio/inputs/` | 音频输入列表（未接入时 `status=unconfigured`） |

## 边缘设备

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/devices/edge/` | 节点列表 |
| PATCH | `/devices/edge/{id}/` | 登记硬件型号 / 算力（`hardwareModel`、`tops`、`accelerator`） |

## 记录与工单

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/records/summary/` | 记录汇总（状态分布 + 近 7 天） |
| GET | `/records/export/?from=&to=&categoryCode=` | 导出 CSV（带 BOM，含「数据来源」列） |
| GET/POST | `/tasks/tickets/` | 服务工单列表 / 创建 |
| GET/POST | `/tasks/labels/` | 标签上报列表 / 提交 |

## 实时事件（预留）

`GET /realtime/stream-info/` 返回 WebSocket 路径与事件结构：

```json
{
  "protocol": "websocket",
  "path": "/ws/v1/events/",
  "status": "reserved",
  "implemented": false,
  "channels": {
    "recognition.event": { "payload": { "...": "..." } },
    "audio.event": {},
    "device.status": {},
    "sync.status": {}
  }
}
```

事件信封（与 `backend/apps/realtime/protocol.py` 一致）：

```json
{
  "eventId": "uuid",
  "channel": "recognition.event",
  "occurredAt": "2026-01-01T10:00:00+08:00",
  "origin": "live",
  "payload": {}
}
```
