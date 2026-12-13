# Benchmark Bounty · Black × Electric Blue

[播放 60 秒成片](Benchmark-Bounty.mp4) · [七页 PDF](../pitch/Benchmark-Bounty-Track1.pdf) · [运行 MVP](../evidence/demo/README.md)

当客户需要按时交付，评分器却只看谁先回复，排行榜就可能奖励错误的行为。Benchmark Bounty 让评测维护者发布悬赏，让矿工用反例挑战评分规则。修复后的版本要经过独立全审与验证，才能获得限定范围、可撤销的证书。

| 时间 | 画面 | 内容 |
|---|---|---|
| 00–09 s | 两条交付时间线 | Agent A 与 B 是概念示意，说明首字与完整交付的区别 |
| 09–20 s | AI Infra 详情实拍 | 同一批输出，修改评分口径后 65 条改判、8 组胜负全部反转 |
| 20–32 s | 评测广场、悬赏板、认证结果 | 发布、挑战、双人全审和验证、修复后重新认证 |
| 32–44 s | 模拟积分与三任务 Yuma 读回 | 70 分按根因分配，两位审计者每版各 7.5 分 |
| 44–53 s | 六领域与采用流程 | AI Infra、Math、Retrieval 为已验原型，另外三项为规划示例 |
| 53–60 s | 品牌与仓库 | EthanXIA · Bittensor Track 1 |

AI Infra 的 128 行来自两种调度各 64 条请求，64 对输出逐一相同。调度结果反转不能证明主动作弊。MATH-500 的 5,709 条可核对记录中有 84 条等值误拒，包括 50 条排版差异、23 条小数与分数差异、11 条未约分。片尾的 84 → 0 对应这组记录。

100 模拟积分与开发链排放单独记账。三任务读回均来自本地单验证者开发链，画面展示矿工侧分配。AI Infra 与 Retrieval 分别使用链 B 的 NetUID 4、3，MATH-500 使用链 A 的 NetUID 6。没有真实 TAO。

## 复现

先在项目根目录执行 `./start.sh`，等本机 8519 端口就绪。以下命令在另一个终端的 `promo/` 目录运行。当前环境为 macOS、Chrome、Python 3（Playwright、NumPy、Pillow）与已有的 render-work/node_modules（Remotion 4.0.549）。中文使用 PingFang SC 或 Noto Sans SC。重新渲染前需自行在 `public/fonts/` 准备 `Inter-latin.woff2`、`IBMPlexMono-Medium-latin.woff2` 和相应许可。字体与本机验收目录 `qa/` 未随仓库分发。观看成片无需这些文件。

```bash
set -e
mkdir -p render-work/src render-work/public
cp package.json package-lock.json tsconfig.json remotion.config.ts render-work/
(cd render-work && npm ci)
python3 scripts/capture_ui.py
python3 scripts/generate_audio.py
cp -R src/. render-work/src/
cp -R public/. render-work/public/
diff -rq src render-work/src
diff -rq public render-work/public
(
  cd render-work
  node_modules/.bin/tsc
  node_modules/.bin/remotion render src/index.ts BenchmarkBounty black-blue.mp4 \
    --muted --image-format=png --codec=h264 --pixel-format=yuv420p --crf=16 --concurrency=5
)
bash scripts/finish.sh
```

采集脚本用新的 Chrome 上下文直连本机 8519，检查深色背景和可见数据，保存 1440 × 900 视口、2 倍像素比的整页 PNG。页面操作只切换标签和评分版本，不认领或发布悬赏。已有实拍可跳过采集。镜头以宽 720 单位的参考页面为坐标系。页面布局变化时，请复查 src/Motivation.tsx 与 src/Protocol.tsx 的裁切位置。

配乐由脚本合成，预览时直接读取 WAV。导出时 finish.sh 保留视频流并封装 48 kHz 双声道 AAC，预检通过后替换成片，再次检查。重新验收可单独运行 `python3 scripts/qa_verify.py`，脚本检查完整解码帧数、时长、流参数、10 张关键帧的底色和亮度，并对最后 105 帧逐帧检查稳定性。
