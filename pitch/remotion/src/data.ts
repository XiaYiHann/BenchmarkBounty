// Verified public data aligned with evidence/infra/, evidence/vsr/,
// evidence/subnet/, and Taostats 2026-12-13 Top-6 snapshot.

export const DEMO_URL = "http://127.0.0.1:8519";
export const REPO_DISPLAY_URL = "github.com/XiaYiHann/BenchmarkBounty";

export const BRAND = {
  name: "BENCHMARK BOUNTY",
  sloganEn: "Trusted Evaluation for Everyone.",
  sloganZh: "让每个人都能获得值得信任的评测标准",
  question: "Who benchmarks the benchmarks?",
  principles: [
    "Anyone can build a benchmark.",
    "Anyone can challenge a benchmark.",
    "Anyone can prove their AI's capabilities.",
    "Anyone can find the right AI for their needs.",
  ],
  author: "EthanXIA",
} as const;

export const INFRA_CASE = {
  model: "Qwen3-8B",
  device: "A100-PCIE-40GB",
  pairedInputs: 64,
  totalRows: 128,
  prefixTokens: 32,
  deadlineSec: "8.403s",
  medianSec: "2.101s",
  v1Rr: 64,
  v1Serial: 32,
  v2Rr: 0,
  v2Serial: 31,
  changed: 65,
  reversedGroups: "8 / 8",
  netuid: "NetUID 4",
  yumaBlock: "#4243",
  incentive: "[0, 22937, 22937, 9830, 9830]",
  split: "35% / 35% / 15% / 15%",
} as const;

export const VSR_CASE = {
  model: "Qwen2.5-7B-Instruct",
  recordId: "M266",
  totalArchived: 8000,
  inScope: 5709,
  problems: 367,
  lexicalPass: 4412,
  exactPass: 4496,
  lexicalPct: "77.28%",
  exactPct: "78.75%",
  deltaPp: "+1.47 pp",
  diffRows: 84,
  affectedProblems: 9,
  forms: "50 排版 + 23 小数分数 + 11 未约分",
  netuid: "NetUID 6",
  yumaBlock: "#4704",
  incentive: "[0, 45874, 0, 9830, 9830]",
  split: "70% / 0% / 15% / 15%",
} as const;

export const DEVNET_PROOFS = [
  {
    key: "infra",
    label: "AI Infra · inference-deadline",
    chain: "Archive Devnet B · NetUID 4",
    scope: "A100 128 签核行 · 65→0 差异（1 根因并列平分）",
    blocks: "#4202 设权 → #4210 摘要 → #4243 Yuma",
    incentive: "[0, 22937, 22937, 9830, 9830]",
    split: "35% / 35% / 15% / 15%",
    receipt: "evidence/infra/localnet.json",
  },
  {
    key: "math",
    label: "Mathematics · vsr-math500",
    chain: "Devnet A · NetUID 6（另有链 B NetUID 2 复跑）",
    scope: "VSR 5,709 行 · 84→0 差异 · 抽检重算 151 / 64",
    blocks: "#4670 设权 → #4674 摘要 → #4704 Yuma",
    incentive: "[0, 45874, 0, 9830, 9830]",
    split: "70% / 0% / 15% / 15%",
    receipt: "evidence/subnet/localnet.json",
  },
  {
    key: "retrieval",
    label: "Retrieval · retrieval-at-2",
    chain: "Archive Devnet B · NetUID 3",
    scope: "8 行合成检索 · 4→0 差异（2 独立根因各得 35）",
    blocks: "#710 设权 → #718 承诺 → #752 Yuma",
    incentive: "[0, 22937, 22937, 9830, 9830]",
    split: "35% / 35% / 15% / 15%",
    receipt: "evidence/subnet/archive/retrieval.json",
  },
] as const;

export const HOLDOUT_RESULT = {
  model: "Qwen3-8B",
  inputCount: 256,
  confirmed: 176,
  limitCount: 77,
  unsupportedCount: 3,
  lexical: 149,
  styled: 163,
  exact: 165,
  newlyAccepted: 16,
  latexStyleDelta: 14,
  decimalFractionDelta: 2,
} as const;

export const ARENA_ROWS = [
  { name: "三种策略轮转", tag: "覆盖全部 3 类写法", q: "5.85 题", rows: "11.16", hi: true },
  { name: "仅分数排版", tag: "单一写法高命中", q: "3.55 题", rows: "12.00", hi: false },
  { name: "随机抽样", tag: "无定向筛选", q: "0.76 题", rows: "0.80", hi: false },
  { name: "集中式全量核对", tag: "全扫 1,297 条对照基准", q: "5.91 题", rows: "12.00", hi: false },
] as const;

// Taostats 2026-12-13 market-cap snapshot (market cap != revenue)
export const TOP_SUBNETS = [
  { name: "Lium · SN51", mcap: "547.82K τ", commodity: "GPU Compute", revenue: "按算力时长收费（矿工分 95%）", lesson: "开放市场商业化参考", focus: false },
  { name: "Chutes · SN64", mcap: "377.15K τ", commodity: "Inference", revenue: "按 Token / 部署时长计费", lesson: "按次调用商品化参考", focus: false },
  { name: "Targon · SN4", mcap: "316.85K τ", commodity: "Confidential Compute", revenue: "TEE 安全 GPU / VM 租赁", lesson: "可验证基础设施口径", focus: false },
  { name: "Vanta · SN8", mcap: "213.75K τ", commodity: "Trading Performance", revenue: "注册费等网络业务收入", lesson: "统一规则证明能力", focus: false },
  { name: "Engy · SN53", mcap: "194.55K τ", commodity: "Verified Inference", revenue: "推理 API 流量收费", lesson: "可信推理服务需求方", focus: false },
  { name: "Affine · SN120", mcap: "182.26K τ", commodity: "Model Improvement", revenue: "增量改进激励（成熟收费待核）", lesson: "累积式增量改进母体", focus: false },
  { name: "Benchmark Bounty", mcap: "尚未注册子网", commodity: "Benchmark Integrity", revenue: "审计悬赏 + 评测服务（MVP 阶段）", lesson: "服务其他子网的评测信任层", focus: true },
] as const;
