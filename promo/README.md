# Benchmark Bounty · 60 秒黑客松短片

[播放成片](Benchmark-Bounty.mp4)　·　[流参数](qa/ffprobe-summary.json)　·　[验收帧](qa/)

署名 EthanXIA。全片 1,800 帧，1920 × 1080，30 fps。画面由本机 Chrome 实拍静帧与 Remotion 排版、缩放和切换组成。配乐由脚本生成。

| 时间 | 内容 | 画面来源 |
|---|---|---|
| 00–09 s | 谁来保证评测可信？首 Token 和完整交付的胜负反转 | 排版 |
| 09–22 s | 轮转与串行调度、M266 等值误拒 | View 01 的 infra1、infra2、math |
| 22–34 s | 评测发现、产业位置与修复循环 | View 01 的 infra1、utility、coding |
| 34–46 s | 四进程签名和三组 Yuma 读回 | View 03 的 subnet |
| 46–54 s | MATH-500 回执、全审报酬和价值框架 | View 01 复跑后的 receipt |
| 54–60 s | 品牌、仓库和署名 | 第 1675 帧起固定 |

64 对输出各自匹配，分为 8 个负载组。MATH-500 的 84 条误拒以 5,709 条可核对记录为分母。三组 Yuma 比例按矿工侧归一，来自单验证者本地开发链。回执中的 100 模拟积分另行记账，无真实 TAO。价值公式用于说明需求、可信度和效用的关系，业务效用仍待试点。

## 本机复现

从 promo 目录执行。使用 macOS 的 Chrome、系统 Python 3（Playwright、NumPy）和 render-work/node_modules 中已有的 Remotion 4.0.549。实拍需要 8519 服务已启动。脚本用独立浏览器配置直连回环地址，点击一键复跑会新增一笔本地模拟订单。只需按已有素材重渲时可跳过采集并复用 public/captures。

```bash
python3 scripts/capture_ui.py
python3 scripts/generate_audio.py
mkdir -p render-work/src render-work/public
cp -R src/. render-work/src/
cp -R public/. render-work/public/
diff -rq src render-work/src
(
  cd render-work
  node_modules/.bin/tsc &&
  node_modules/.bin/remotion render src/index.ts BenchmarkBounty final-silent.mp4 \
    --muted --image-format=png --codec=h264 --pixel-format=yuv420p --crf=17 --concurrency=5
) && bash scripts/finish.sh
```

Chrome 视口为 1440 × 900，设备像素比为 2。脚本保存整页 PNG。Shot 按页面宽度 480 单位取景，前端布局变化后应复查焦点。预览时 Remotion 直接播放 WAV，导出时先渲染无声画面，再用随附 FFmpeg 混入 48 kHz 双声道音轨，视频流直接复制。

finish.sh 先检查临时成片，通过后覆盖同名成片并再次校验。另有旧片时请先自行保留副本。单独执行 `python3 scripts/qa_verify.py` 可重新生成流参数和 10 张关键帧。检查覆盖 60 秒、1,800 帧、30 fps、1080p、H.264 yuv420p 和 AAC 双声道 48 kHz。还需目视核对实拍内容、文字边界与片尾署名。
