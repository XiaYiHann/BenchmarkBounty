# Benchmark Bounty · Remotion 交互式现场演示稿

**Benchmark Bounty** — *Trusted Benchmarks for Every AI Need.*（让每一种智能需求，都有值得信任的评测标准。）  
定位：Benchmark Discovery & Validation / Bittensor Benchmark 社区认证与激励子网 · 赛道一 Build a Subnet · 数据与模型评估 · **EthanXIA**

单文件离线 16:9 交互式演讲稿（7 页），基于 React 19 + `@remotion/player` 4.0.549 + `remotion` + `esbuild` 构建。全部 JS 与 CSS 均内联于 `Benchmark-Bounty.html`，打开时无外部网络请求与远程字体依赖，可完全离线演示。

项目仓库：[https://github.com/XiaYiHann/BenchmarkBounty](https://github.com/XiaYiHann/BenchmarkBounty) · 本地工作台：[http://127.0.0.1:8519](http://127.0.0.1:8519)

## 七页结构概要

1. **官方封面与需求切入**：品牌、定位、`EthanXIA` 与 `AI Infra Agent` 选型情景，配 `Infra / Coding / Research / Robotics` 需求示意。
2. **真实痛点与首个案例**：MATH-500 题 `M266`（`33/100` 两种写法 `0/16 → 16/16`）放大至 `8,000 → 5,709 → 84` 条差异、9 题、只付 1 个根因（VSR 为字符串初筛，非作弊证据）。
3. **架构与开发链 Yuma 实证**：1 验证者 + 4 矿工进程、Bittensor v11 双向签名 HTTP、挑战层承诺揭示、双全审与 `151 / 64` 定点抽检，`#4670` 权重、`#4674` 摘要、`#4704` Yuma、`#4713` 定稿读回（本次实例 NetUID 6），矿工 Incentive 归一约 `70% / 0% / 15% / 15%`（取整）、该轮总排放约一半归验证者、无真实 TAO。
4. **激励与防作弊**：初审 `85` + 复审 `15`、双审同价、重复根因只付一次、平行同位平分、失效占 `1/3` 名额、未用退款；针对偷答案/刷屏/交空表/串谋与自审的反制，并注明单机一人多号未解决。
5. **官方评估标准与跨场景迁移**：覆盖 `100%`、双审一致、严重未解 `0`、绑定范围与版本且可撤销；呈现 `Qwen3-8B` 新题 `256 → 176`（`149 → 165`）与独立开发链合成检索 `8` 条两根因 `35 / 35 / 15 / 15`。
6. **商业模式与增长闭环（计划）**：需求长尾 → 开发者供给 → 开放审计认证 → 买卖双方采信 → 服务费 → 资助新评测；明确谁付谁得、购买审计不保证通过，以及市场闭环尚未验证。
7. **愿景与落地**：`Coverage` / `Integrity` / `Utility` 三支柱、认证范围与真实业务验证边界、`今天 MVP → 下一步等预算外部试点 → 未来按次服务回流` 路线图与品牌收尾。

## 产物与源码

- `Benchmark-Bounty.html`：单文件离线演示稿（浏览器直接打开即可播放）
- `build.mjs`：esbuild 打包与单文件内联脚本（含离线外链及私有路径校验）
- `src/data.ts`：对齐公开证据（`evidence/vsr/{archive,derivations,receipt,holdout,answers}.json`、`evidence/subnet/{localnet,readback,archive/math,archive/retrieval}.json`）的常量
- `src/theme.tsx`：森林绿 / 明亮青柠 / 象牙白视觉令牌、安全画幅与动效工具
- `src/slides/Slide01Hook.tsx` – `Slide07Boundaries.tsx`：7 页 Remotion 场景组件
- `src/App.tsx`：交互式 Remotion Player 演示壳（含原生全屏与窗口内满屏回退）与 `?print` 静态终帧视图

## 本地构建

在 `pitch/remotion/` 目录执行（首次构建先安装锁定依赖）：

```bash
npm ci
npm run build
```

构建产物直接输出为 `pitch/remotion/Benchmark-Bounty.html`。

## 现场快捷键

每页切入后自动播放短动画（约 2.3–2.5 秒）并停在末帧：

| 按键 | 功能 |
|---|---|
| `→` / `Space` / `PageDown` | 下一页 |
| `←` / `Shift+Space` / `PageUp` | 上一页 |
| `Home` / `End` | 跳至首页 / 尾页 |
| `1` – `7` | 直接跳转至对应页 |
| `R` | 从第 0 帧重播当前页动画 |
| `F` | 进入 / 退出全屏（不支持原生全屏时自动回退为窗口内满屏） |
| `Esc` | 退出全屏或窗口内满屏 |
| `D` | 在新标签页打开本地交互工作台 `http://127.0.0.1:8519` |

> 说明：部分本地 `file://` 或无头浏览器环境会拒绝 `requestFullscreen()`，此时按 `F` 或点击底部全屏按钮将自动切换为窗口内满屏，再按 `F`、点击按钮或按 `Esc` 均可退出。Player 默认静音（`initiallyMuted`）以兼容浏览器自动播放策略。

## 静态终帧打印（`?print`）

在 URL 后附加 `?print`（例如 `file:///.../pitch/remotion/Benchmark-Bounty.html?print`）：

- 全部 7 页以 `@remotion/player` 的 `<Thumbnail>` 渲染于各自终帧（`durationInFrames - 1`）。
- 每页容器固定 `1280px × 720px`（16:9，对应 `@page { size: 1280px 720px; margin: 0; }`），带有 `data-slide="1"` … `data-slide="7"` 属性。
- 就绪后在 `<html>` 上写入 `data-print-ready="true"`，便于主会话使用 Playwright 导出 PDF。

## 附：原台下留档的 1,000 次策略对战对照（VSR 开发集）

从 `evidence/vsr/archive.json` 的 `1,297` 条初筛未通过数值回答中，按 `1,000` 种随机排列各提交 `k = 12` 条候选的平均结果（仅衡量固定提交名额下的候选覆盖，各策略本地筛选成本不同，不能证明去中心化优于集中式全扫）：

| 策略 | 平均覆盖题数（/ 9 题） | 平均确认条数 | 平均覆盖写法类数 |
|---|---:|---:|---:|
| 三种策略轮转（`round_robin`） | 5.849 | 11.156 | 3.00 |
| 仅分数排版（`latex_style`） | 3.546 | 12.000 | 1.00 |
| 随机抽样（`random`） | 0.755 | 0.798 | 0.68 |
| 集中式全量核对（`exact_scan` 对照上界） | 5.905 | 12.000 | 2.83 |
