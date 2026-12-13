# Benchmark Bounty — Launch Film (`promo/`)

**Benchmark 社区认证与激励子网** 48 秒中文大屏宣传片（Track 1 · Build a Subnet / 数据与模型评估，署名 `EthanXIA`）。使用 Remotion `4.0.549` 程序化渲染，搭配本地 DSP 合成原创配乐，静音条件下可凭大字动效与结构视觉完整理解。

- **主成片**：`Benchmark-Bounty.mp4`
- **品牌口径**：`Benchmark Bounty` / `Who benchmarks the benchmarks?` / 悬赏买审计，认证靠证据
- **边界口径**：本地演示 · 模拟积分 · 无真实代币

## 1. 外部参考与方法来源

- [Remotion Showcase](https://www.remotion.dev/showcase) 与 [remotion-dev/github-unwrapped](https://github.com/remotion-dev/github-unwrapped)：将真实统计、状态翻转与账本结算直接编译为帧精确 React 动效，避开静态平移与截图轮播。
- [Remotion Animating Properties](https://www.remotion.dev/docs/animating-properties) 与 [Remotion CLI Render](https://www.remotion.dev/docs/cli/render)：全部动效由 `useCurrentFrame()` 驱动 `spring()` 与 `interpolate()`，采用无损 PNG 中间帧输出 `H.264 yuv420p` MP4。
- **视觉与节奏**：沿用主应用 `style.css` 配色（深森林绿 `#071c16 / #103a30`、青柠 `#caff85`、暖纸白 `#f3f5ef`、陶土警示 `#d95626`），120 BPM（15 帧/拍、60 帧/小节，24 小节 = 1,440 帧）对齐关键翻格、计数与印章。

## 2. 分镜与核验口径（48.0s · 1,440 帧 @ 30fps）

| 幕次 | 时间 / 帧段 | 核心画面与事实口径 |
|---|---|---|
| **Act 1 · 一字之差** | `00:00–00:08` (`0–240`) | MATH-500 题 `#266`（`test/prealgebra/1742.json`，1–100 选 3 的倍数，答案 `33/100`）：首秒切入 `\frac{33}{100}` 与 `\dfrac{33}{100}` 对比，f=45 点亮字母 `d`，f=68–90 显示「16 次最终答案都对」「原判 `0/16`」与 4×4 网格，f=135 扫光翻转为精确有理数复核 `16/16`。 |
| **Act 2 · 品牌定位** | `00:08–00:13` (`240–390`) | 「判分器错了，榜单还算数吗？」→ `B² Benchmark Bounty`、`Who benchmarks the benchmarks?`、副题 `Benchmark 社区认证与激励子网` 及赛道与本地演示短注。 |
| **Act 3 · 真实档案漏斗** | `00:13–00:21` (`390–630`) | `Qwen2.5-7B-Instruct` 在 MATH-500 的 VSR 公开记录（原标字符串初筛）：`8,000` 份真实回答 → `5,709` 份精确有理数可核对（367 题）→ `84` 条等值误拒（集中于 9 题，本批数值判定 `0` 误放，拆解为 50 排版 / 23 小数与分数 / 11 未约分）。 |
| **Act 4 · 局部给分变化** | `00:21–00:27` (`630–810`) | 同一批 5,709 份回答：原初筛 `77.28%`（`4,412/5,709`）→ 本地精确数值修正 `78.75%`（`4,496/5,709`，`+1.47 pp`），标注 75%–80% 局部放大刻度，明示仅限 5,709 子集，不代表全榜。 |
| **Act 5 · 悬赏结算机制** | `00:27–00:35` (`810–1050`) | 100 模拟积分实时分配条与 5 行流水：Nova `M266.00` 首个有效 `+70`、Atlas `M162.00` 同根因重复 `0`、Atlas `M326.05` 无效挑战驳回 `0`、Iris 与 Orion 独立双版复核各 `+15`（每版 `7.5`）。明确规则：同根因只奖一次，无效挑战得 0，查出问题和复核通过同样拿审计费。 |
| **Act 6 · 修复后重审与认证** | `00:35–00:42` (`1050–1260`) | 强调「修复后，还要重新审计」与 `V2 复审通过`：5,709 条全部复核 · 2 个复核身份 · 0 个未解决根因，社区认证绑定本版最终数值与范围且可撤销，Bittensor SDK 本地验签 · 本地演示 · 模拟积分 · 无真实代币。分栏标明 `Nova 挑战签名（v1 · M266.00）0x38c69a...84b6b80` 与 `v2 限定证书编号（复审签发）3358845a...161d56e9`。 |
| **Act 7 · 品牌落版** | `00:42–00:48` (`1260–1440`) | `B² Benchmark Bounty`、`Who benchmarks the benchmarks?`、`悬赏买审计，认证靠证据`、`Benchmark 社区认证与激励子网`、`Track 1 · Build a Subnet / 数据与模型评估`，底部署名 `EthanXIA` 与 `本地演示 · 模拟积分 · 无真实代币`。 |

## 3. 从零复现与重渲染

### 环境要求

- **Node.js & npm**：根目录 `package-lock.json` 锁定 Remotion `4.0.549` 依赖。
- **Python 3 + `numpy`**：供 `scripts/generate_audio.py` 本地合成 48s 48kHz 立体声原创配乐（写入 `public/soundtrack.wav`，零外部音频素材）。
- **Chrome / Chromium**：`remotion.config.ts` 在 macOS 自动探测 `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`，Linux/Windows 或自定义路径请设置 `REMOTION_BROWSER_EXECUTABLE=/path/to/chrome`（或传入 `--browser-executable=...`）。

### 命令

```bash
cd promo
npm ci                       # 已有本地缓存可用 npm ci --prefer-offline
python3 scripts/generate_audio.py
npm run render               # 输出 promo/Benchmark-Bounty.mp4
python3 scripts/qa_verify.py # 可选：校验流参数并导出 10 帧 QA 截图到 promo/qa/
```

### 发布文件与本地产物边界

- **发布与仓库核心文件**：`Benchmark-Bounty.mp4`、`README.md`、`package.json`、`package-lock.json`、`tsconfig.json`、`remotion.config.ts`、`src/`、`scripts/`。
- **脚本产出与本地临时目录（非发布必需）**：`public/soundtrack.wav` 由 `scripts/generate_audio.py` 生成，仓库仅保留生成脚本。`node_modules/`、`qa/`、`.npm-cache/` 与本地构建临时目录 `render-work/` 均为局部构建或验收产物，外部复现不依赖任何私有文件。

## 4. 实测 QA 与限制

- **容器与视频流（`ffprobe`）**：`Benchmark-Bounty.mp4`，`10,448,959` 字节（`9.96 MiB`），时长 `48.000s`，总码率 `1741.5 kbps`。视频流 `H.264`（High / profile 100）、`yuv420p`、`1920×1080`、`30/1 fps`、`1,440` 帧。
- **音频流（`ffprobe`）**：`AAC`、`48000 Hz`、2 声道立体声、`48.000s`。源 WAV 峰值 `0.84`（`-1.5 dBFS`）、0 削波。
- **视觉质检**：抽取全部 7 幕及 Act 1 扫光中段共 10 帧人工核验，大字清晰、无重叠截断，定位、赛道、署名 `EthanXIA` 与真实签名/证书编号区分清晰。
- **限制**：配乐为本地程序化合成。中文无衬线字体依赖系统字体（macOS 用 `PingFang SC / Hiragino Sans GB`，Linux 需安装 `Noto Sans CJK SC` 等中文字体）。影片展示本地演示与模拟积分，未宣称主网上线或链上注册已完成。
