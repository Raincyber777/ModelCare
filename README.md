# 护程 · CARE PROCESS MONITORING

基于多模态边缘计算的照护行为实时识别软件 **V1.0**。

面向养老机构与长期照护场景，通过视频流、环境音频与边缘侧智能识别，对照护人员的照护行为进行
实时感知、辅助判断与结构化记录。本仓库当前交付的是**完整工程架构 + 统一设计系统 + 11 个业务页面 + Django 接口骨架**，
不包含真实模型推理实现。

---

## 1. 技术栈

| 层次 | 技术 |
| --- | --- |
| 前端 | Vue 3 + TypeScript + Vite + Vue Router + Pinia + Axios + ECharts + Tailwind CSS + Sass |
| 图标 | Lucide Icons |
| 动效 | CSS Transition / Tailwind Keyframes（`prefers-reduced-motion` 已适配） |
| 后端 | Python + Django 5 + Django REST Framework + SQLite（开发） |
| AI 预留 | OpenCV / FFmpeg / PyTorch / ONNX Runtime / Librosa（`ai_engine/` 仅骨架） |
| 包管理 | pnpm（仅前端依赖），后端独立虚拟环境 |

---

## 2. 目录结构

```
ModelCare/
├── frontend/                 # Vue 3 前端
│   ├── src/
│   │   ├── api/              # Axios 实例 + Mock/真实接口门面
│   │   ├── components/       # 组件系统（UI 原语 / 业务组件 / 图表）
│   │   ├── layouts/          # 主框架：侧边栏 + 顶栏
│   │   ├── mock/             # 独立演示数据层（全部标记 demo）
│   │   ├── router/           # 路由与登录守卫
│   │   ├── stores/           # Pinia：会话 / UI 状态
│   │   ├── styles/           # 设计令牌 tokens.css + 全局样式
│   │   ├── types/            # 领域类型定义
│   │   ├── utils/            # 格式化 / 状态语义 / 时间范围 / 导出
│   │   └── views/            # 11 个业务页面 + 登录页
│   └── vite.config.ts
├── backend/                  # Django + DRF
│   ├── config/               # settings / urls / asgi
│   └── apps/
│       ├── core/             # 健康检查、总览、趋势、缓存与同步
│       ├── video/            # 视频源管理与连接测试
│       ├── devices/          # 边缘节点
│       ├── audio/            # 音频输入与音频事件
│       ├── recognition/      # 行为类别、识别事件、模型登记
│       ├── records/          # 记录汇总与 CSV 导出
│       ├── tasks/            # 服务工单与标签上报
│       └── realtime/         # WebSocket 事件协议（预留）
├── ai_engine/                # 推理骨架：video / audio / fusion / inference
├── models/                   # 模型文件目录（按 video / audio 分类）
├── data/                     # 运行时数据目录
├── docs/                     # 设计系统与接口文档
├── scripts/                  # 后端初始化 / 启动脚本
├── package.json              # 根命令（统一前端启动与构建）
└── pnpm-workspace.yaml
```

---

## 3. 快速开始

### 3.1 前端

```bash
pnpm install          # 安装前端依赖（首次可能需要 pnpm approve-builds --all）
pnpm dev              # 启动 http://127.0.0.1:5173
pnpm build            # 生产构建（含 vue-tsc 类型检查）
```

登录页为演示认证：账号 `demo`，密码任意 ≥ 6 位。未接入统一认证，仅建立本地会话。

### 3.2 后端

```bash
pnpm setup:backend    # 创建 backend/.venv、安装依赖、迁移数据库、写入演示数据
pnpm dev:backend      # 启动 http://127.0.0.1:8000
```

也可手动执行：

```bash
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements.txt
backend/.venv/Scripts/python backend/manage.py migrate
backend/.venv/Scripts/python backend/manage.py seed_demo
backend/.venv/Scripts/python backend/manage.py runserver 127.0.0.1:8000
```

健康检查：`GET http://127.0.0.1:8000/api/v1/system/health/`

### 3.3 前后端数据来源

前端默认已接入本地 Django 后端（`frontend/.env.development` 与 `.env.production`）：

```env
# frontend/.env.development
VITE_API_BASE_URL=/api/v1
VITE_USE_MOCK=false
```

- `VITE_USE_MOCK=false`（默认）：前端通过 Axios 调用 Django 接口，数据写入 SQLite；种子数据仍保留 `origin=demo` 标记，界面照常显示「演示数据」徽标。
- `VITE_USE_MOCK=true`：断开后端，所有页面数据来自 `src/mock/*`，用于纯前端演示。
- 登录目前为前端本地演示会话（无后端认证接口），数据接口不依赖登录态。

Vite 已配置 `/api` → `127.0.0.1:8000` 代理，后端已配置 CORS 允许 `5173` 端口。

---

## 4. 页面清单

| # | 路由 | 页面 | 关键交互 |
| --- | --- | --- | --- |
| 01 | `/login` | 登录 | 表单校验、密码显隐、记住账号、错误提示 |
| 02 | `/overview` | 系统总览 | 态势面板、趋势区间切换、分布图、最近事件 |
| 03 | `/monitor` | 实时监控 | 四宫格 / 主画面 / 单路布局切换、区域筛选、实时事件流（可暂停）、画面信息 |
| 04 | `/recognition` | 护理行为识别 | 12 类别槽位、多维筛选、分页、详情抽屉、人工复核 |
| 05 | `/audio` | 音频事件 | 波形播放（示例）、输入未接入态、事件筛选、音视频关联说明 |
| 06 | `/devices/video` | 视频设备 | 新增 / 编辑 / 删除、RTSP 脱敏与显隐、连接测试 |
| 07 | `/devices/edge` | 边缘设备 | 节点卡片、资源占用、硬件与算力「未配置」说明 |
| 08 | `/models` | 模型管理 | 视频/音频模型分组、加载/卸载、启用开关、模型信息 |
| 09 | `/records` | 识别记录 | 时间范围、表格/时间轴双视图、CSV 导出 |
| 10 | `/cache` | 数据缓存与续传 | 同步进度、自动续传、失败批次重试、存储占用 |
| 11 | `/settings` | 系统设置 | 7 个分组表单、滑块参数、脏值提示、保存反馈 |

---

## 5. 设计系统

设计令牌集中在 `frontend/src/styles/tokens.css`，Tailwind 主题通过 `rgb(var(--token) / <alpha-value>)` 引用，
保证「单一数据源」。

- **画布**：暖白 `#F5F6F4` + 极浅蓝灰表面，避免纯白刺眼。
- **品牌主色**：深海军蓝 `#0C2438`；辅助色为低饱和青绿 `#3E8E80`。
- **状态语义**：绿色=正常/运行、橙色=警告/待处理、红色=异常/离线、灰色=未启用/未知；不混用。
- **层级**：同一页面至少区分「主态势面板（深色）/ 常规面板（白卡）/ 内嵌区块（浅底）」三种质感，
  圆角分别为 `22px / 16px / 12px`，避免全站同一张卡片。
- **排版**：正文 14px、辅助 12–13px、指标采用等宽数字（`tnum`）防止跳动；品牌字使用衬线体（护程 logotype）。
- **动效**：140–360ms，`cubic-bezier(.22,.61,.36,1)`；动画仅服务于状态变化与层级引导。

组件清单（`frontend/src/components`）：`PageHeader`、`PanelCard`、`StatCard`、`StatusIndicator`、`DeviceCard`、
`VideoMonitorCard`、`RecognitionEventItem`、`AudioWaveform`、`DataTable`、`FilterBar`、`EmptyState`、
`LoadingState`、`ErrorState`、`DetailDrawer`、`ConfirmDialog`、`TimeRangePicker`、`DemoBadge`、`BrandMark`，
以及 `ui/` 下的按钮、输入、选择、开关、模态、抽屉、分段控件、进度条、Toast 等原语。

---

## 6. 真实性约定（重要）

当前阶段**不包含真实 AI 推理**，因此：

1. 所有演示记录带 `origin: 'demo'`，页面通过 `DemoBadge` 显式标注；顶部状态条展示「演示模式」。
2. 视频监控画面为**测试信号占位图**，明确标注「测试信号 · 未接入 RTSP」，不伪装成真实视频流。
3. 视频源在线状态、帧率、延迟、边缘节点 CPU/内存、推理延迟均为演示数据，不会自动伪装为真实上报。
4. 硬件型号、TOPS 算力、加速卡类型保持**未配置 / 未上报**，系统不做默认假设。
5. 音频采集设备未接入，波形需手动切换「示例波形」才能查看，并标注为示例。
6. 12 类护理行为仅 4 类为演示配置，其余 8 类为「待配置」；音频 5 类中仅确认「呼叫 / 水声 / 碰撞声」。
7. 模型加载、复核、同步、设备增删等操作只作用于前端 Mock 层或后端演示数据，不会影响真实业务。

---

## 7. 后端接口

统一前缀 `/api/v1`，详见 [docs/api.md](docs/api.md)。主要接口：

```
GET    /system/health/                       健康检查
GET    /system/overview/                     工作台总览
GET    /system/trend/?range=24h|7d|30d       识别趋势
GET    /system/cache/                        缓存与同步状态
POST   /system/cache/sync/                   触发同步
GET    /video/sources/                       视频源列表（支持 CRUD）
POST   /video/sources/{id}/test-connection/  连接测试
GET    /recognition/events/                  识别事件（筛选 / 分页）
POST   /recognition/events/{id}/review/      人工复核
GET    /recognition/categories/              12 类行为槽位
GET    /recognition/models/                  模型列表
POST   /recognition/models/{id}/toggle/      启用 / 停用
GET    /audio/events/                        音频事件
GET    /audio/inputs/                        音频输入
GET    /devices/edge/                        边缘设备
GET    /realtime/stream-info/                WebSocket 事件协议（预留）
```

---

## 8. 后续接入真实 AI 的路径

1. 在 `ai_engine/` 中实现 `VideoPipeline` / `AudioPipeline`，按抽帧频率调用 ONNX 模型。
2. 识别结果写入边缘节点本地 SQLite 缓存（离线可用），由同步模块批量补传。
3. 通过 `/ws/v1/events/`（协议定义见 `backend/apps/realtime/protocol.py`）推送事件；
   前端只需把 `src/mock/realtime.ts` 替换为 WebSocket 客户端，页面与组件无需改动。
4. 在「视频设备」页面填写真实 RTSP 地址，在「模型管理」中登记并下发模型版本。
5. 在「边缘设备」中补齐实际硬件型号与上报算力后，性能图表会自动呈现真实数据。

Django 视图层不执行视频解码与模型推理，避免阻塞 Web 进程。

---

## 9. 常用脚本

| 命令 | 说明 |
| --- | --- |
| `pnpm dev` | 启动前端开发服务器 |
| `pnpm build` | 类型检查 + 生产构建 |
| `pnpm typecheck` | 仅执行 `vue-tsc` 类型检查 |
| `pnpm setup:backend` | 初始化后端（虚拟环境 / 迁移 / 演示数据） |
| `pnpm dev:backend` | 启动 Django 开发服务器 |
