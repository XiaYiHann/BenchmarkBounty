# Benchmark Bounty · Remotion 交互式演示稿

**Trusted Evaluation for Everyone.** · Track 1 · EthanXIA

[查看七页 PDF](../Benchmark-Bounty-Track1.pdf) · [210 秒讲稿与切换时间](../README.md)

黑底电光蓝，16:9。交互 HTML 由本地构建生成。投屏时第 6 页切换到工作台或终端。

## 产物与源码

- `Benchmark-Bounty.html`：单文件离线演示稿（浏览器直接打开即可播放）
- `build.mjs`：esbuild 打包与单文件内联脚本（含离线外链及私有路径校验）
- `src/data.ts`：演示数据常量。数据来源见[实验和链上证据索引](../../evidence/README.md)
- `src/theme.tsx`：黑底 / 电光蓝视觉令牌、安全画幅与动效工具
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

每页切入后自动播放短动画并停在末帧：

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
- 就绪后在 `<html>` 上写入 `data-print-ready="true"`，可使用 Playwright 导出 PDF。

## 附：原台下留档的 1,000 次策略对战对照（VSR 开发集）

从 `evidence/vsr/archive.json` 的 `1,297` 条初筛未通过数值回答中，按 `1,000` 种随机排列各提交 `k = 12` 条候选的平均结果（仅衡量固定提交名额下的候选覆盖，各策略本地筛选成本不同，不能证明去中心化优于集中式全扫）：

| 策略 | 平均覆盖题数（/ 9 题） | 平均确认条数 | 平均覆盖写法类数 |
|---|---:|---:|---:|
| 三种策略轮转（`round_robin`） | 5.849 | 11.156 | 3.00 |
| 仅分数排版（`latex_style`） | 3.546 | 12.000 | 1.00 |
| 随机抽样（`random`） | 0.755 | 0.798 | 0.68 |
| 集中式全量核对（`exact_scan` 对照上界） | 5.905 | 12.000 | 2.83 |
