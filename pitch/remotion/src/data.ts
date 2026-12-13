// Verified public data from evidence/vsr/archive.json, derivations.json,
// receipt.json, holdout.json, answers.json, and competition.py.

export const DEMO_URL = "http://127.0.0.1:8519";
export const REPO_DISPLAY_URL = "github.com/XiaYiHann/BenchmarkBounty";

export const VSR_HOOK = {
  model: "Qwen2.5-7B-Instruct",
  benchmark: "MATH-500",
  recordId: "M266",
  problemId: "test/prealgebra/1742.json",
  questionZh: "从 1 到 100 等概率随机选一个整数，选中 3 的倍数的概率是多少？",
  modelAnswer: "\\frac{33}{100}",
  referenceAnswer: "\\dfrac{33}{100}",
  exactValue: "33 / 100",
  stringScore: "0 / 16",
  exactScore: "16 / 16",
};

export const VSR_ARCHIVE = {
  totalArchived: 8000,
  inScopeRows: 5709,
  inScopeProblems: 367,
  outsideReference: 2128,
  outsideResponse: 163,
  lexicalPass: 4412,
  exactPass: 4496,
  lexicalPct: 77.28,
  exactPct: 78.75,
  deltaPp: 1.47,
  diffRows: 84,
  affectedProblems: 9,
  payableRootCauses: 1,
  falsePositive: 0,
  forms: [
    {
      key: "latex_style",
      label: "分数排版命令差异",
      count: 50,
      exampleLeft: "\\frac{33}{100}",
      exampleRight: "\\dfrac{33}{100}",
    },
    {
      key: "decimal_fraction",
      label: "有限小数与分数等价",
      count: 23,
      exampleLeft: "5.5 / 0.09",
      exampleRight: "\\frac{11}{2} / \\frac{9}{100}",
    },
    {
      key: "unreduced_fraction",
      label: "未约分等值分数",
      count: 11,
      exampleLeft: "\\frac{2240}{78125}",
      exampleRight: "\\frac{448}{15625}",
    },
  ],
};

// Public receipt: evidence/vsr/receipt.json
export const INCENTIVE_LEDGER = {
  budget: 100,
  rows: [
    {
      actor: "Nova",
      role: "挑战矿工 · 首个有效根因",
      sample: "M266.00 (v1)",
      v1: 70,
      v2: 0,
      total: 70,
      weight: "0.70",
      status: "first" as const,
    },
    {
      actor: "Atlas",
      role: "挑战矿工 · 同根因重复",
      sample: "M162.00 (v1)",
      v1: 0,
      v2: 0,
      total: 0,
      weight: "0.00",
      status: "duplicate" as const,
    },
    {
      actor: "无效举证",
      role: "挑战矿工 · 确为错答",
      sample: "M326.05 (v1)",
      v1: 0,
      v2: 0,
      total: 0,
      weight: "0.00",
      status: "rejected" as const,
    },
    {
      actor: "Iris",
      role: "独立复核者 · 交叉相乘",
      sample: "v1 & v2 全量 5,709 条",
      v1: 7.5,
      v2: 7.5,
      total: 15,
      weight: "0.15",
      status: "audit" as const,
    },
    {
      actor: "Orion",
      role: "独立复核者 · Math-Verify",
      sample: "v1 & v2 全量 5,709 条",
      v1: 7.5,
      v2: 7.5,
      total: 15,
      weight: "0.15",
      status: "audit" as const,
    },
  ],
};

// From evidence/vsr/archive.json -> comparison.by_budget["12"].means (1,000 permutations)
export const ARENA_EXPERIMENT = {
  seeds: 1000,
  candidatePool: 1297,
  budgetK: 12,
  livePickPerMiner: 3,
  strategies: [
    {
      id: "round_robin",
      name: "三种策略轮转",
      tag: "三类写法轮流筛选",
      questions: 5.849,
      questionsDisplay: "5.85",
      rows: 11.156,
      rowsDisplay: "11.16",
      formsLabel: "3 类",
      isBaseline: false,
      highlight: true,
    },
    {
      id: "latex_style",
      name: "仅分数排版",
      tag: "单一规则定向筛选",
      questions: 3.546,
      questionsDisplay: "3.55",
      rows: 12.0,
      rowsDisplay: "12.00",
      formsLabel: "1 类",
      isBaseline: false,
      highlight: false,
    },
    {
      id: "random",
      name: "随机抽样",
      tag: "无定向筛选",
      questions: 0.755,
      questionsDisplay: "0.76",
      rows: 0.798,
      rowsDisplay: "0.80",
      formsLabel: "0.68 类",
      isBaseline: false,
      highlight: false,
    },
    {
      id: "exact_scan",
      name: "集中式全量核对",
      tag: "全扫 1,297 条对照基准",
      questions: 5.905,
      questionsDisplay: "5.91",
      rows: 12.0,
      rowsDisplay: "12.00",
      formsLabel: "2.83 类",
      isBaseline: true,
      highlight: false,
    },
  ],
};

// From evidence/vsr/holdout.json & answers.json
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
};
