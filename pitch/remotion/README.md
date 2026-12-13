# Benchmark Bounty · 交互式 Remotion 现场演示稿

单文件离线 16:9 交互式演讲稿（7 页），基于 React 19 + `@remotion/player` 4.0.549 + `remotion` + `esbuild` 构建。全部 JS 与 CSS 均内联于 `Benchmark-Bounty.html`，打开时无任何外部网络请求与远程字体依赖，可直接离线演示。

项目仓库：[github.com/XiaYiHann/BenchmarkBounty](https://github.com/XiaYiHann/BenchmarkBounty) · 本地实时演示：[http://127.0.0.1:8519](http://127.0.0.1:8519)

## 产物与源码

- `Benchmark-Bounty.html`：单文件离线演示稿（浏览器直接打开即可播放）
- `build.mjs`：esbuild 打包与单文件内联脚本（自动校验离线无外链与私有路径清理）
- `src/data.ts`：对齐公开证据（`evidence/vsr/archive.json`、`derivations.json`、`receipt.json`、`holdout.json`、`answers.json`、`competition.py`）的数据常量
- `src/theme.tsx`：森林绿 / 明亮青柠 / 象牙白视觉令牌、安全画幅框架与动效工具
- `src/slides/Slide01Hook.tsx` – `Slide07Boundaries.tsx`：7 页 Remotion 场景组件
- `src/App.tsx`：交互式 Remotion Player 演示壳与 `?print` 静态终帧打印视图

## 本地构建

在 `pitch/remotion/` 目录执行（首次构建先安装锁定依赖）：

```bash
npm ci
npm run build
```

构建产物直接输出为 `pitch/remotion/Benchmark-Bounty.html`。

## 现场快捷键

每页切入后自动播放短动画（约 2.3–2.5 秒）并自动停在末帧：

| 按键 | 功能 |
|---|---|
| `→` / `Space` / `PageDown` | 下一页 |
| `←` / `Shift+Space` / `PageUp` | 上一页 |
| `Home` / `End` | 跳至首页 / 尾页 |
| `1` – `7` | 直接跳转至对应页 |
| `R` | 从第 0 帧重播当前页动画 |
| `F` | 进入 / 退出全屏（不支持原生全屏时自动回退为窗口内满屏） |
| `Esc` | 退出全屏或窗口内满屏 |
| `D` | 在新标签页打开本地实时演示 `http://127.0.0.1:8519` |

> 说明：部分本地 `file://` 或无头浏览器环境会拒绝 `requestFullscreen()`，此时按 `F` 或点击底部全屏按钮将自动切换为窗口内满屏，再按 `F`、点击按钮或按 `Esc` 均可退出。Player 默认开启静音（`initiallyMuted`）以兼容浏览器自动播放策略。

## 静态终帧打印（`?print`）

在 URL 后附加 `?print`（例如 `file:///.../pitch/remotion/Benchmark-Bounty.html?print`）：

- 全部 7 页以 `@remotion/player` 的 `<Thumbnail>` 渲染于各自终帧（`durationInFrames - 1`）。
- 每页容器固定 `1280px × 720px`（16:9，对应 `@page { size: 1280px 720px; margin: 0; }`），带有 `data-slide="1"` … `data-slide="7"` 属性。
- 就绪后会在 `<html>` 上写入 `data-print-ready="true"`，便于 Playwright 导出 PDF 或按 `[data-slide]` 核验静态终帧。
