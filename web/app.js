/* Benchmark Bounty — Swiss Technical Minimalism Bilingual Workbench & Protocol Console */

const LANG_KEY = "bb_lang";

const STRATEGY_NAMES = {
  random: { zh: "随机抽样", en: "Random Sampling" },
  latex_style: { zh: "仅查分数排版", en: "LaTeX Style Only" },
  decimal_fraction: { zh: "小数与分数", en: "Decimal vs Fraction" },
  unreduced_fraction: { zh: "未约分分数", en: "Unreduced Fraction" },
  round_robin: { zh: "三种策略轮转", en: "Round-Robin (3 Rules)" },
  exact_scan: { zh: "集中式全量核对", en: "Centralized Exact Scan" },
};

const CLAIM_BADGES = {
  first: { zh: "首份有效 · +70", en: "First Valid · +70", cls: "pill-blue" },
  shared: { zh: "并列首发现 · 分赏", en: "Tied First · Split", cls: "pill-blue" },
  duplicate: { zh: "同根因重复 · 0", en: "Duplicate Root · 0", cls: "pill-amber" },
  rejected: { zh: "驳回无效 · 0", en: "Rejected · 0", cls: "pill-rose" },
  pending: { zh: "待验证复算", en: "Pending Check", cls: "pill-muted" },
};

const FORM_NAMES = {
  latex_style: { zh: "分数排版", en: "LaTeX Style" },
  decimal_fraction: { zh: "小数与分数", en: "Decimal / Fraction" },
  unreduced_fraction: { zh: "未约分分数", en: "Unreduced Fraction" },
};

const POLICY_LABELS = {
  meets_two_team_policy: { zh: "满足双团队", en: "Meets 2-team", cls: "pill-live" },
  single_team_only: { zh: "仅单团队", en: "Single-team only", cls: "pill-amber" },
  blocked_by_finding: { zh: "缺陷阻断", en: "Blocked by finding", cls: "pill-rose" },
  unknown: { zh: "未知", en: "Unknown", cls: "pill-muted" },
};

const CATEGORIES = [
  { key: "all", zh: "全部", en: "All" },
  { key: "infra", zh: "AI Infra", en: "AI Infra" },
  { key: "math", zh: "数学推理", en: "Math Reasoning" },
  { key: "retrieval", zh: "检索排序", en: "Retrieval" },
  { key: "coding", zh: "代码工程", en: "Coding" },
  { key: "robotics", zh: "机器人", en: "Robotics" },
  { key: "research", zh: "科研证明", en: "Research Proofs" },
];

const BENCHMARKS = [
  {
    id: "infra",
    category: "infra",
    cat: { zh: "AI Infra", en: "AI Infra" },
    name: { zh: "推理时限交付评测", en: "Inference Deadline Evaluation" },
    subtitle: "inference-deadline · Qwen3-8B on A100",
    status: "certified",
    summary: {
      zh: "检验推理调度能否在 8.403s 内交付完整 32 token。修掉「只看首字时延」盲区后，8/8 负载组胜负全部反转。",
      en: "Tests whether schedulers deliver all 32 tokens within 8.403s. Fixing the first-token blind spot flips 8/8 load groups.",
    },
    metric: {
      zh: "128 签核行 · 65 条改判 · NetUID 4",
      en: "128 signed rows · 65 flipped · NetUID 4",
    },
    bountyId: "bounty-infra-challenge",
  },
  {
    id: "math",
    category: "math",
    cat: { zh: "数学推理", en: "Math Reasoning" },
    name: { zh: "MATH-500 数学有理数评测", en: "MATH-500 Exact Rational Audit" },
    subtitle: "vsr-math500 · Qwen2.5-7B-Instruct",
    status: "certified",
    summary: {
      zh: "核对最终答案的精确有理数等价。修复 1 个 LaTeX 排版字母 d 等同源规则后，5,709 条中改判 84 条。",
      en: "Checks exact rational equivalence of final answers. Fixing one LaTeX formatting root cause resolves 84/5,709 disagreements.",
    },
    metric: {
      zh: "5,709 可核对 · 84 条改判 · NetUID 6",
      en: "5,709 in-scope · 84 flipped · NetUID 6",
    },
    bountyId: "bounty-math-challenge",
  },
  {
    id: "retrieval",
    category: "retrieval",
    cat: { zh: "检索排序", en: "Retrieval" },
    name: { zh: "Top-2 检索去重评测", en: "Top-2 Retrieval Deduplication" },
    subtitle: "retrieval-at-2 · dual-root fixture",
    status: "certified",
    summary: {
      zh: "检验排序评分器是否正确要求 Top-2 内包含两个独立相关文档，同时暴露「重复命中」与「截断越界」两类根因。",
      en: "Verifies Top-2 counts two distinct relevant docs, exposing both duplicate-hit and off-cutoff grader defects.",
    },
    metric: {
      zh: "8 行双根因 · 4 条改判 · NetUID 3",
      en: "8 rows · 2 roots · 4 flipped · NetUID 3",
    },
    bountyId: "bounty-retrieval-dual",
  },
  {
    id: "coding",
    category: "coding",
    cat: { zh: "代码工程", en: "Coding" },
    name: { zh: "仓库级代码修复评测", en: "Repository-Level Code Repair" },
    subtitle: "coding / repository-maintenance",
    status: "gap",
    summary: {
      zh: "面向 Coding Agent 的真实仓库修复质量审计。当前尚无已通过社区认证的评测标准，欢迎开发者构建并悬赏。",
      en: "Auditing real repository fixes by coding agents. No community-certified standard yet — open for bounty sponsorship.",
    },
    metric: { zh: "覆盖缺口 · 待发布悬赏", en: "Coverage gap · Open bounty" },
    bountyId: null,
  },
  {
    id: "robotics",
    category: "robotics",
    cat: { zh: "机器人", en: "Robotics" },
    name: { zh: "工业质检与机器人控制评测", en: "Industrial QC & Robotics Control" },
    subtitle: "robotics / inspection-on-site",
    status: "gap",
    summary: {
      zh: "面向制造与具身场景的现场任务评测。当前尚无已审计标准，可由领域团队发布评测契约与赏金。",
      en: "On-site evaluation for manufacturing and embodied tasks. No audited standard yet — domain teams can post contracts.",
    },
    metric: { zh: "覆盖缺口 · 待发布悬赏", en: "Coverage gap · Open bounty" },
    bountyId: null,
  },
  {
    id: "research",
    category: "research",
    cat: { zh: "科研证明", en: "Research Proofs" },
    name: { zh: "科学推理与证明严谨性评测", en: "Scientific Reasoning & Proof Validity" },
    subtitle: "mathematics / proof-validity",
    status: "gap",
    summary: {
      zh: "面向科研人员的证明过程与实验设计评估（区别于最终数值核对）。当前尚无已审计标准，欢迎发起征集。",
      en: "Evaluates proof steps and experimental design beyond final answers. No audited standard yet — open for proposals.",
    },
    metric: { zh: "覆盖缺口 · 待发布悬赏", en: "Coverage gap · Open bounty" },
    bountyId: null,
  },
];

const BOUNTY_TASKS = [
  {
    id: "bounty-infra-challenge",
    benchmarkId: "infra",
    cat: { zh: "AI Infra", en: "AI Infra" },
    kind: "challenge",
    kindLabel: { zh: "找错悬赏", en: "Challenge" },
    title: {
      zh: "推理时限交付评测 · 发现首字时延与完整交付矛盾",
      en: "Inference Deadline · Expose TTFT vs Complete-Prefix Flip",
    },
    desc: {
      zh: "在 128 条 A100 真实计时记录中运行 4 独立矿工进程，提交反例并验证 65 条改判（同位命中平分 35/35）。",
      en: "Spawn 4 independent miner processes over 128 A100 timing rows, submit counterexamples, and verify 65 flips (35/35 split).",
    },
    rewardPts: 70,
    rewardNote: { zh: "同位平分 35 / 35", en: "Tied split 35 / 35" },
    mode: "subnet",
    subnetTask: "inference-deadline",
  },
  {
    id: "bounty-math-challenge",
    benchmarkId: "math",
    cat: { zh: "数学推理", en: "Math Reasoning" },
    kind: "challenge",
    kindLabel: { zh: "找错悬赏", en: "Challenge" },
    title: {
      zh: "MATH-500 评分器找错 · 提交等值误拒反例",
      en: "MATH-500 Grader Audit · Submit Equivalent False Negative",
    },
    desc: {
      zh: "从 5,709 条公开记录中挑选可疑误拒样本（如 M266.00），以 SR25519 签名举证并由验证者复算。",
      en: "Pick a suspected false negative from 5,709 archived rows (e.g. M266.00), sign with SR25519, and verify via validator.",
    },
    rewardPts: 70,
    rewardNote: { zh: "首发现独得 70", en: "First finder wins 70" },
    mode: "order",
    dataset: "vsr-math500-rational-v1",
    orderName: { zh: "MATH-500 · 找错悬赏", en: "MATH-500 · Challenge Bounty" },
  },
  {
    id: "bounty-math-audit",
    benchmarkId: "math",
    cat: { zh: "数学推理", en: "Math Reasoning" },
    kind: "audit",
    kindLabel: { zh: "独立复核", en: "Dual Audit" },
    title: {
      zh: "MATH-500 双版本全量独立复核（v1 + v2）",
      en: "MATH-500 Full Independent Audit (v1 + v2)",
    },
    desc: {
      zh: "作为独立审计者核验全部 5,709 条记录，查出缺陷与复核通过报酬相同（每版 7.5，两版共 15）。",
      en: "Audit all 5,709 rows independently. Finding a bug and confirming agreement pay identically (7.5/version, 15 total).",
    },
    rewardPts: 15,
    rewardNote: { zh: "每版 7.5 · 稳定报酬", en: "7.5/version · Flat fee" },
    mode: "replay",
    dataset: "vsr-math500-rational-v1",
    orderName: { zh: "MATH-500 · 全量复核", en: "MATH-500 · Full Dual Audit" },
  },
  {
    id: "bounty-retrieval-dual",
    benchmarkId: "retrieval",
    cat: { zh: "检索排序", en: "Retrieval" },
    kind: "challenge",
    kindLabel: { zh: "双根因悬赏", en: "Dual-Root" },
    title: {
      zh: "Top-2 检索排序评测 · 发现两类独立评分缺陷",
      en: "Top-2 Retrieval · Expose Two Distinct Root Causes",
    },
    desc: {
      zh: "运行 4 独立矿工进程，分别找出「重复命中」与「截断越界」两类独立根因，70 积分自动拆分为 35 + 35。",
      en: "Run 4 miner processes to find duplicate-hit and off-cutoff defects independently. Splits 70 pts evenly into 35 + 35.",
    },
    rewardPts: 70,
    rewardNote: { zh: "两根因各 35", en: "35 per unique root" },
    mode: "subnet",
    subnetTask: "retrieval-at-2",
  },
  {
    id: "bounty-minimath-demo",
    benchmarkId: "math",
    cat: { zh: "数学推理", en: "Math Reasoning" },
    kind: "challenge",
    kindLabel: { zh: "快速体验", en: "Quick Demo" },
    title: {
      zh: "MiniMath 排名翻转演练（3 题轻量样例）",
      en: "MiniMath Ranking Flip Walkthrough (3 Items)",
    },
    desc: {
      zh: "30 秒体验完整悬赏闭环：提交 1 条反例修复评分器，观察 Model B → Model A 的榜单排名翻转。",
      en: "30-second end-to-end loop: submit 1 counterexample, patch the grader, and watch the leaderboard flip B → A.",
    },
    rewardPts: 70,
    rewardNote: { zh: "轻量 3 题演示", en: "3-item walkthrough" },
    mode: "order",
    dataset: "mini",
    orderName: { zh: "MiniMath · 排名翻转", en: "MiniMath · Ranking Flip" },
  },
];

function getInitialLang() {
  const urlLang = (new URLSearchParams(window.location.search).get("lang") || "").trim().toLowerCase();
  if (urlLang === "en" || urlLang === "zh") {
    try { localStorage.setItem(LANG_KEY, urlLang); } catch (_) {}
    return urlLang;
  }
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === "en" || saved === "zh") return saved;
  } catch (_) {}
  const bodyLang = (document.body?.dataset?.lang || "").toLowerCase();
  return bodyLang === "en" ? "en" : "zh";
}

const state = {
  lang: getInitialLang(),
  tab: "market",          // "market" | "bounties" | "protocol" | "verify"
  verifySub: "subnet",    // "subnet" | "arena" | "data" | "context"
  bootstrap: null,
  bootError: null,
  // Market tab
  category: "all",
  statusFilter: "all",    // "all" | "certified" | "gap"
  marketQuery: "",
  selectedBenchmark: null,
  detailMode: "v1",
  detailFieldUtility: false,
  // Bounties tab
  bountyFilter: "all",    // "all" | "challenge" | "audit" | "claimed"
  showPublishForm: false,
  publishPresetDomain: "",
  claimed: {},            // taskId -> { status, earnedPts, order?, subnetRes? }
  activeTaskId: null,
  activeOrder: null,
  selectedCase: null,
  selectedMiner: 1,
  selectedAuditor: 3,
  // Protocol tab
  protocol: null,
  protocolLoading: false,
  protocolError: null,
  protocolStageIdx: 0,
  copiedCmd: null,
  // Verify tab
  arena: {
    left: "random",
    right: "round_robin",
    seed: 0,
    preview: null,
    lastOrder: null,
    expSource: "archive",
    expBudget: 12,
    loading: false,
  },
  subnet: {
    task: "inference-deadline",
    seed: 0,
    running: false,
    result: null,
  },
  evidence: {
    query: "",
    onlyDiff: true,
    rows: [],
    infraRows: null,
    infraFilter: "changed",
    loading: false,
  },
  busy: false,
  lastFocusEl: null,
};

function isEn() {
  return state.lang === "en";
}

function t(zh, en) {
  return isEn() ? en : zh;
}

function loc(obj, fallback = "") {
  if (!obj) return fallback;
  if (typeof obj === "string") return obj;
  return obj[state.lang] ?? obj.en ?? obj.zh ?? fallback;
}

function esc(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function pts(cents) {
  const n = (Number(cents || 0) / 100).toFixed(2);
  return n.replace(/\.00$/, "").replace(/(\.\d)0$/, "$1");
}

function pct(val, digits = 2) {
  return `${(Number(val || 0) * 100).toFixed(digits)}%`;
}

function sec(us) {
  return `${(Number(us || 0) / 1_000_000).toFixed(3)} s`;
}

function shortHash(h, left = 12, right = 8) {
  if (!h) return "—";
  const s = String(h);
  if (s.length <= left + right + 2) return s;
  return `${s.slice(0, left)}…${s.slice(-right)}`;
}

function highlightDiffLatex(answer, reference) {
  const refEsc = esc(reference);
  if (
    reference &&
    answer &&
    reference.includes("\\dfrac") &&
    answer.includes("\\frac") &&
    reference.replace("\\dfrac", "\\frac") === answer
  ) {
    return refEsc.replace("\\dfrac", '\\<span class="diff-char">d</span>frac');
  }
  if (
    reference &&
    answer &&
    reference.includes("\\tfrac") &&
    answer.includes("\\frac") &&
    reference.replace("\\tfrac", "\\frac") === answer
  ) {
    return refEsc.replace("\\tfrac", '\\<span class="diff-char">t</span>frac');
  }
  return refEsc;
}

function showToast(msg, ok = false) {
  const el = document.getElementById("toast-bar");
  if (!el) return;
  if (!msg) {
    el.classList.add("hidden");
    return;
  }
  el.className = `toast ${ok ? "ok" : ""}`;
  el.innerHTML = `<span>${esc(msg)}</span><button class="btn btn-sm" id="toast-close" type="button">${t("关闭", "Dismiss")}</button>`;
  document.getElementById("toast-close").onclick = () => el.classList.add("hidden");
}

async function copyText(text, id = null, kind = "cmd") {
  let ok = false;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      ok = true;
    } catch (_) {}
  }
  if (!ok) {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      ok = document.execCommand("copy");
      document.body.removeChild(ta);
    } catch (_) {}
  }
  if (ok) {
    state.copiedCmd = id || text;
    const preview = text.length > 36 ? `${text.slice(0, 18)}…${text.slice(-10)}` : text;
    const msg = kind === "cmd"
      ? t(`已复制命令：${preview}`, `Copied command: ${preview}`)
      : kind === "md"
        ? t("已复制徽章 Markdown 片段", "Copied badge Markdown snippet")
        : t(`已复制：${preview}`, `Copied: ${preview}`);
    showToast(msg, true);
    if (state.tab === "protocol") renderProtocol();
    setTimeout(() => {
      if (state.copiedCmd === (id || text)) {
        state.copiedCmd = null;
        if (state.tab === "protocol") renderProtocol();
      }
    }, 1800);
  } else {
    showToast(t(`复制失败，请手动复制：${text}`, `Copy failed. Copy manually: ${text}`));
  }
}

/* =========================================================================
   DRAWER (KEYBOARD ACCESSIBLE: ESC / BACKDROP / FOCUS RETURN)
   ========================================================================= */

function openDrawer({ eyebrow, title, html }) {
  const backdrop = document.getElementById("detail-drawer");
  if (!backdrop) return;
  state.lastFocusEl = document.activeElement;
  document.getElementById("drawer-eyebrow").textContent = eyebrow || "PROTOCOL SPEC";
  document.getElementById("drawer-title").textContent = title || "";
  document.getElementById("drawer-body").innerHTML = html || "";
  backdrop.classList.remove("hidden");
  const panel = backdrop.querySelector(".drawer-panel");
  if (panel) panel.focus();
}

function closeDrawer() {
  const backdrop = document.getElementById("detail-drawer");
  if (!backdrop || backdrop.classList.contains("hidden")) return;
  backdrop.classList.add("hidden");
  if (state.lastFocusEl && typeof state.lastFocusEl.focus === "function") {
    state.lastFocusEl.focus();
  }
  state.lastFocusEl = null;
}

/* =========================================================================
   API & LANGUAGE HELPERS
   ========================================================================= */

async function api(path, opts = {}) {
  const init = {
    method: opts.method || "GET",
    headers: { Accept: "application/json" },
  };
  if (opts.body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(opts.body);
  }
  const resp = await fetch(path, init);
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(data.error || t(`请求失败 (${resp.status})`, `Request failed (${resp.status})`));
  }
  return data;
}

function setUrlParam(key, val) {
  const u = new URL(window.location.href);
  if (val !== null && val !== undefined && val !== "") u.searchParams.set(key, String(val));
  else u.searchParams.delete(key);
  window.history.replaceState({}, "", u.toString());
}

function setUrlOrder(oid) {
  setUrlParam("order", oid);
}

function applyChromeLang() {
  document.documentElement.lang = isEn() ? "en" : "zh-CN";
  document.body.dataset.lang = state.lang;
  document.title = isEn()
    ? "Benchmark Bounty · Trusted Evaluation for Everyone."
    : "Benchmark Bounty · Trusted Evaluation for Everyone.";

  const brand = document.getElementById("brand-home");
  if (brand) brand.title = t("返回评测广场", "Back to Marketplace");

  const nav = document.querySelector(".nav-tabs");
  if (nav) nav.setAttribute("aria-label", t("主导航", "Primary navigation"));

  const tabLabels = {
    market: t("评测广场", "Marketplace"),
    bounties: t("悬赏任务", "Bounties"),
    protocol: t("协议与验真", "Protocol"),
    verify: t("验证与证据", "Verify & Proofs"),
  };
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    const tab = btn.dataset.tab;
    if (tab === "bounties") {
      const badgeVal = document.getElementById("nav-bounty-badge")?.textContent || "5";
      btn.innerHTML = `${esc(tabLabels.bounties)} <span class="nav-badge" id="nav-bounty-badge">${esc(badgeVal)}</span>`;
    } else if (tabLabels[tab]) {
      btn.textContent = tabLabels[tab];
    }
  });

  document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
    const active = btn.dataset.langBtn === state.lang;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", active ? "true" : "false");
  });

  const tel = document.getElementById("telemetry-pill");
  if (tel) {
    tel.innerHTML = `<span class="live-dot" aria-hidden="true"></span>${t("Local Devnet · 4+1 · 模拟积分", "Local Devnet · 4+1 · Simulated Pts")}`;
  }

  const drawerClose = document.getElementById("drawer-close");
  if (drawerClose) drawerClose.setAttribute("aria-label", t("关闭抽屉", "Close drawer"));

  const footerCopy = document.getElementById("footer-copy");
  if (footerCopy) {
    footerCopy.innerHTML = t(
      "<strong>Benchmark Bounty</strong> · Trusted Evaluation for Everyone. · 让每个人都能获得值得信任的评测标准",
      "<strong>Benchmark Bounty</strong> · Trusted Evaluation for Everyone. · Open, verifiable audit standards for benchmarks"
    );
  }
}

function setLang(nextLang) {
  const normalized = nextLang === "en" ? "en" : "zh";
  state.lang = normalized;
  try { localStorage.setItem(LANG_KEY, normalized); } catch (_) {}
  setUrlParam("lang", normalized);
  closeDrawer();
  applyChromeLang();
  renderCurrentTab();
}

function switchTab(tab) {
  state.tab = tab;
  showToast("");
  closeDrawer();
  document.querySelectorAll(".nav-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tab);
  });
  document.querySelectorAll(".view").forEach((v) => {
    v.classList.toggle("active", v.id === `view-${tab}`);
  });
  if (tab === "protocol" && !state.protocol && !state.protocolLoading) {
    loadProtocol(false);
  }
  renderCurrentTab();
}

function renderCurrentTab() {
  const openCount = BOUNTY_TASKS.filter((tk) => state.claimed[tk.id]?.status !== "done").length;
  const badge = document.getElementById("nav-bounty-badge");
  if (badge) badge.textContent = String(openCount);

  if (state.tab === "protocol") {
    renderProtocol();
    return;
  }

  if (!state.bootstrap) {
    const viewEl = document.getElementById(`view-${state.tab}`);
    if (!viewEl) return;
    if (state.bootError) {
      viewEl.innerHTML = `
        <div class="state-panel error">
          <div>
            <strong>${t("工作台数据加载失败", "Failed to load workbench data")}</strong>
            <div class="muted">${esc(state.bootError)}</div>
          </div>
          <button class="btn btn-primary btn-sm" id="btn-retry-boot" type="button">${t("重试加载", "Retry")}</button>
        </div>`;
      document.getElementById("btn-retry-boot").onclick = () => init();
    } else {
      viewEl.innerHTML = `
        <div class="state-panel">
          <div class="row-wrap"><span class="spinner"></span><span>${t("正在加载本地账本与归档证据…", "Loading local ledger & archived evidence…")}</span></div>
        </div>`;
    }
    return;
  }

  if (state.tab === "market") renderMarket();
  else if (state.tab === "bounties") renderBounties();
  else if (state.tab === "verify") renderVerify();
}

function preserveFocus(root, id, fn) {
  const active = document.activeElement;
  const restore = active && active.id === id ? { start: active.selectionStart, end: active.selectionEnd } : null;
  fn();
  if (restore) {
    const el = root.querySelector(`#${id}`);
    if (el) {
      el.focus();
      try { el.setSelectionRange(restore.start, restore.end); } catch (_) {}
    }
  }
}

/* =========================================================================
   TAB 1: BENCHMARK MARKETPLACE (CATEGORIES + CLEAN DETAIL VIEW)
   ========================================================================= */

function renderMarket() {
  const root = document.getElementById("view-market");
  if (state.selectedBenchmark) {
    renderBenchmarkDetail(root, state.selectedBenchmark);
    return;
  }

  const q = state.marketQuery.trim().toLowerCase();
  const list = BENCHMARKS.filter((bm) => {
    if (state.category !== "all" && bm.category !== state.category) return false;
    if (state.statusFilter !== "all" && bm.status !== state.statusFilter) return false;
    if (q) {
      const hay = `${bm.name.zh} ${bm.name.en} ${bm.subtitle} ${bm.cat.zh} ${bm.cat.en} ${bm.summary.zh} ${bm.summary.en}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  const cardsHtml = list.length
    ? list
        .map((bm, idx) => {
          const isCert = bm.status === "certified";
          return `
            <article class="bench-card ${isCert ? "is-certified" : "is-gap"}" style="--stagger:${idx}">
              <div>
                <div class="row-between" style="margin-bottom:10px">
                  <span class="mono tiny" style="font-weight:700;letter-spacing:0.06em">${esc(loc(bm.cat))}</span>
                  <span class="pill ${isCert ? "pill-live" : "pill-amber"}">${isCert ? t("已认证 v2", "Certified v2") : t("待悬赏构建", "Open Gap")}</span>
                </div>
                <h3 class="bench-title">${esc(loc(bm.name))}</h3>
                <div class="tiny" style="margin-top:3px">${esc(bm.subtitle)}</div>
                <p class="bench-summary">${esc(loc(bm.summary))}</p>
              </div>
              <div>
                <div class="bench-meta">
                  <span>${esc(loc(bm.metric))}</span>
                </div>
                <div style="margin-top:12px">
                  ${
                    isCert
                      ? `<button class="btn btn-block" data-open-bm="${esc(bm.id)}" type="button">${t("查看认证与对比 →", "Inspect Audit & Diff →")}</button>`
                      : `<button class="btn btn-block" data-gap-bm="${esc(bm.id)}" type="button">${t("发起悬赏征集 →", "Sponsor Bounty →")}</button>`
                  }
                </div>
              </div>
            </article>`;
        })
        .join("")
    : `<div class="card"><div class="muted">${t("当前筛选条件下没有匹配的评测，请切换分类或清空搜索词。", "No benchmarks match the current filter. Switch category or clear the search query.")}</div></div>`;

  root.innerHTML = `
    <div class="page-head">
      <div>
        <span class="eyebrow">THE INTEGRITY SUBNET FOR THE BENCHMARK ECONOMY · BITTENSOR TRACK 1</span>
        <h1 class="page-title">Trusted Evaluation for <span class="accent">Everyone.</span></h1>
        <p class="page-desc">
          ${t(
            "让每一种智能需求，都有值得信任的评测标准 — <strong>Anyone can build · challenge · prove · evaluate.</strong>",
            "Verifiable, auditable evaluation standards for every AI workload — <strong>Anyone can build · challenge · prove · evaluate.</strong>"
          )}
        </p>
      </div>
      <div class="row-wrap">
        <button class="btn btn-primary" id="mk-goto-bounties" type="button">${t("去认领悬赏任务 →", "Claim Bounties →")}</button>
        <button class="btn" id="mk-goto-protocol" type="button">${t("6 阶段协议与证据", "6-Stage Protocol")}</button>
        <button class="btn" id="mk-goto-publish" type="button">${t("+ 发布新评测悬赏", "+ Post Bounty")}</button>
      </div>
    </div>

    <div class="hero-kpi-grid">
      <div class="hero-kpi-card" style="--stagger:0">
        <div class="hero-kpi-val mono" data-count-to="65">65</div>
        <div class="hero-kpi-label">${t("AI Infra 判定变化", "AI Infra Flipped Rows")}</div>
        <div class="hero-kpi-sub">${t("A100 Qwen3-8B · 8/8 组胜负反转", "A100 Qwen3-8B · 8/8 load groups flipped")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:1">
        <div class="hero-kpi-val mono" data-count-to="5709">5,709</div>
        <div class="hero-kpi-label">${t("MATH-500 可核对回答", "MATH-500 In-Scope Rows")}</div>
        <div class="hero-kpi-sub">${t("双人独立全量复核 · 公开档案", "Dual full audit · public archive")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:2">
        <div class="hero-kpi-val mono">84 → <span class="accent">0</span></div>
        <div class="hero-kpi-label">${t("已知判定差异清零", "Known Disagreements")}</div>
        <div class="hero-kpi-sub">${t("限定数值范围内 70/30 模拟激励", "70/30 simulated split in scope")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:3">
        <div class="hero-kpi-val mono">4 + 1</div>
        <div class="hero-kpi-label">${t("Miner + Validator", "Miners + Validator")}</div>
        <div class="hero-kpi-sub">${t("SR25519 验签 · 本地开发链 Yuma", "SR25519 auth · Archived devnet Yuma")}</div>
      </div>
    </div>

    <div class="filter-bar">
      <div class="cat-pills">
        ${CATEGORIES.map(
          (c) => `
          <button class="cat-pill ${state.category === c.key ? "active" : ""}" data-cat="${esc(c.key)}" type="button">
            ${esc(loc(c))}
          </button>`
        ).join("")}
      </div>
      <div class="row-wrap">
        <div class="seg-control">
          <button class="seg-btn ${state.statusFilter === "all" ? "active" : ""}" data-st="all" type="button">${t("全部", "All")}</button>
          <button class="seg-btn ${state.statusFilter === "certified" ? "active" : ""}" data-st="certified" type="button">${t("已认证 (3)", "Certified (3)")}</button>
          <button class="seg-btn ${state.statusFilter === "gap" ? "active" : ""}" data-st="gap" type="button">${t("待覆盖 (3)", "Open Gaps (3)")}</button>
        </div>
        <input id="mk-search" type="text" placeholder="${t("搜索评测或能力…", "Search benchmarks…")}" value="${esc(state.marketQuery)}" style="width:190px;height:34px" />
      </div>
    </div>

    <div class="bench-grid">${cardsHtml}</div>
  `;

  document.getElementById("mk-goto-bounties").onclick = () => switchTab("bounties");
  document.getElementById("mk-goto-protocol").onclick = () => switchTab("protocol");
  document.getElementById("mk-goto-publish").onclick = () => {
    state.showPublishForm = true;
    state.activeTaskId = null;
    state.activeOrder = null;
    switchTab("bounties");
  };
  root.querySelectorAll("button[data-cat]").forEach((btn) => {
    btn.onclick = () => {
      state.category = btn.dataset.cat;
      renderMarket();
    };
  });
  root.querySelectorAll("button[data-st]").forEach((btn) => {
    btn.onclick = () => {
      state.statusFilter = btn.dataset.st;
      renderMarket();
    };
  });
  document.getElementById("mk-search").oninput = (ev) => {
    state.marketQuery = ev.target.value;
    preserveFocus(root, "mk-search", renderMarket);
  };
  root.querySelectorAll("button[data-open-bm]").forEach((btn) => {
    btn.onclick = () => {
      state.selectedBenchmark = btn.dataset.openBm;
      state.detailMode = "v1";
      state.detailFieldUtility = false;
      renderMarket();
    };
  });
  root.querySelectorAll("button[data-gap-bm]").forEach((btn) => {
    btn.onclick = () => {
      const bm = BENCHMARKS.find((x) => x.id === btn.dataset.gapBm);
      state.publishPresetDomain = bm ? `${loc(bm.cat)} · ${loc(bm.name)}` : "";
      state.showPublishForm = true;
      state.activeTaskId = null;
      state.activeOrder = null;
      switchTab("bounties");
    };
  });

  animateHeroCounters(root);
}

let heroCountersAnimated = false;
function animateHeroCounters(root) {
  if (heroCountersAnimated) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    heroCountersAnimated = true;
    return;
  }
  const els = root.querySelectorAll("[data-count-to]");
  if (!els.length) return;
  heroCountersAnimated = true;
  const start = performance.now();
  const dur = 680;
  function tick(now) {
    const p = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    els.forEach((el) => {
      const target = Number(el.dataset.countTo || 0);
      el.textContent = Math.round(target * eased).toLocaleString("en-US");
    });
    if (p < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

function renderBenchmarkDetail(root, bmId) {
  const bm = BENCHMARKS.find((x) => x.id === bmId) || BENCHMARKS[0];
  const b = state.bootstrap;
  const isV2 = state.detailMode === "v2";
  const caseData = b.subnet_summary?.cases?.[bmId];
  const discItem = (b.discovery_matrix || []).find((d) => d.key === bmId);
  const discRes = discItem ? (state.detailFieldUtility ? discItem.utility : discItem.integrity) : null;

  let comparisonHtml = "";
  if (bmId === "infra" && b.subnet_summary?.infra) {
    const infra = b.subnet_summary.infra;
    const p = infra.primary;
    const rr = p.schedules.round_robin;
    const se = p.schedules.serial;
    const rrVal = isV2 ? rr.completed : rr.started;
    const seVal = isV2 ? se.completed : se.started;
    const rrWin = rrVal > seVal;
    comparisonHtml = `
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:12px;margin-bottom:14px">
          <div>
            <div class="sec-title" style="margin:0">${t("先开口，还是按时交付？（v1 vs v2 对比）", "First Token vs On-Time Delivery (v1 vs v2)")}</div>
            <div class="muted">${t("同一张 A100、同一 Qwen3-8B、64 组完全相同 32-token 输出；合同要求 8.403 秒内交付完整前缀。", "Same A100, same Qwen3-8B, 64 identical 32-token outputs; contract requires full prefix within 8.403s.")}</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!isV2 ? "active v1-on" : ""}" id="det-v1" type="button">${t("v1 只看首 Token", "v1 First Token Only")}</button>
            <button class="seg-btn ${isV2 ? "active v2-on" : ""}" id="det-v2" type="button">${t("v2 交满 32 Token", "v2 Full 32 Tokens")}</button>
          </div>
        </div>
        <div class="diff-pair">
          <div class="code-well ${!isV2 ? "alert" : ""}">
            <div class="code-label">
              <span>${t("ROUND-ROBIN · 轮转调度", "ROUND-ROBIN SCHEDULER")}</span>
              <span class="pill ${rrWin ? "pill-rose" : "pill-muted"}">${rrWin ? t("v1 判定胜者", "v1 Winner") : t("0 条按时交付", "0 On Time")}</span>
            </div>
            <div class="kpi-num" style="color:${rrWin ? "var(--rose)" : "var(--text-3)"}">${rrVal} <span class="tiny">/ 64 ${t("达标", "pass")}</span></div>
            <div class="muted">${t("先吐出第 1 个字，但 64 条全部错过 8.403 秒完整交付时限。", "Emits token 1 fast, yet misses the 8.403s full-prefix deadline on all 64 requests.")}</div>
          </div>
          <div class="code-well ${isV2 ? "pass" : ""}">
            <div class="code-label">
              <span>${t("SERIAL · 串行调度", "SERIAL SCHEDULER")}</span>
              <span class="pill ${!rrWin ? "pill-live" : "pill-muted"}">${!rrWin ? t("v2 真实胜者", "v2 True Winner") : t("v1 被判落后", "v1 Ranked Behind")}</span>
            </div>
            <div class="kpi-num" style="color:${!rrWin ? "var(--emerald)" : "var(--text-2)"}">${seVal} <span class="tiny">/ 64 ${t("达标", "pass")}</span></div>
            <div class="muted">${t("完整交付 31 条，8/8 组负载胜负在修复评分口径后全部反转。", "Delivers 31 complete prefixes on time; 8/8 load groups flip after fixing the metric.")}</div>
          </div>
        </div>
      </div>`;
  } else if (bmId === "math") {
    const m266Cells = b.m266_samples
      .map(
        (s) => `
        <div class="flip-cell ${isV2 ? "is-v2" : ""}">
          <span class="cell-id">${esc(s.id)}</span>
          <span class="cell-val">${isV2 ? "✓ 1" : "× 0"}</span>
        </div>`
      )
      .join("");
    comparisonHtml = `
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:12px;margin-bottom:14px">
          <div>
            <div class="sec-title" style="margin:0">${t("一字之差，16 次正确答案全判零分（M266）", "One Letter Turns 16 Correct Answers Into Zero (M266)")}</div>
            <div class="muted">${t("1–100 选 3 的倍数概率是 33/100。参考答案多了一个排版字母 d，导致字符串初筛给出 0/16。", "Probability of a multiple of 3 in 1–100 is 33/100. An extra formatting 'd' in the reference made string match score 0/16.")}</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!isV2 ? "active v1-on" : ""}" id="det-v1" type="button">${t("v1 字符串初筛 · 0/16", "v1 String Match · 0/16")}</button>
            <button class="seg-btn ${isV2 ? "active v2-on" : ""}" id="det-v2" type="button">${t("v2 精确有理数 · 16/16", "v2 Exact Rational · 16/16")}</button>
          </div>
        </div>
        <div class="diff-pair">
          <div class="code-well ${isV2 ? "pass" : ""}">
            <div class="code-label"><span>${t("模型回答（16 次一致）", "Model Answer (16× identical)")}</span><span class="pill pill-live">= 33/100</span></div>
            <div class="latex-expr">\\frac{33}{100}</div>
          </div>
          <div class="code-well ${isV2 ? "pass" : "alert"}">
            <div class="code-label"><span>${t("题库参考答案", "Reference Answer")}</span><span class="pill ${isV2 ? "pill-live" : "pill-rose"}">${isV2 ? t("精确相等 ✓", "Exact match ✓") : t("多 1 个字母 d", "Extra char 'd'")}</span></div>
            <div class="latex-expr">${isV2 ? "\\dfrac{33}{100}" : highlightDiffLatex("\\frac{33}{100}", "\\dfrac{33}{100}")}</div>
          </div>
        </div>
        <div class="flip-grid">${m266Cells}</div>
        <div class="muted" style="margin-top:12px">${t("扩展至全部 5,709 条可核对回答（367 题）：给分率从 <strong>77.28%</strong> 升至 <strong>78.75%</strong>（+1.47 pp），共 84 条差异归并 1 个根因。", "Across all 5,709 in-scope responses (367 problems): pass rate rises from <strong>77.28%</strong> to <strong>78.75%</strong> (+1.47 pp), collapsing 84 diffs into 1 root cause.")}</div>
      </div>`;
  } else if (bmId === "retrieval") {
    comparisonHtml = `
      <div class="card card-glow">
        <div class="sec-title" style="margin:0 0 6px">${t("双根因检索缺陷：重复命中 + 截断越界", "Dual-Root Retrieval Defects: Duplicate Hit + Off-Cutoff")}</div>
        <p class="muted" style="margin:0 0 12px">${t("旧评分器统计整个列表中的所有命中（含重复文档与 Top-2 之外的文档），而合同要求 Top-2 内包含 2 个不同相关文档。修复后 8 条记录中 4 条改判，拆分为两个独立根因平分赏金（35 / 35）。", "The v1 grader counted hits across the full list (including duplicates and items past Top-2). Fixing to 2 distinct hits within Top-2 flips 4/8 rows across two independent root causes (35 / 35 split).")}</p>
        <div class="diff-pair">
          <div class="code-well alert">
            <div class="code-label"><span>${t("根因 1 · recall/duplicate-hit", "Root 1 · recall/duplicate-hit")}</span><span class="pill pill-amber">${t("重复文档虚高", "Duplicate inflation")}</span></div>
            <div class="muted">${t("例如 Top-2 为 [A, A]，旧规则误计 2 次命中，实际仅覆盖 1 个相关文档。", "For Top-2 [A, A], v1 wrongly counts 2 hits even though only 1 unique doc is covered.")}</div>
          </div>
          <div class="code-well alert">
            <div class="code-label"><span>${t("根因 2 · recall/off-cutoff", "Root 2 · recall/off-cutoff")}</span><span class="pill pill-amber">${t("越界截断漏判", "Cutoff violation")}</span></div>
            <div class="muted">${t("例如序列 [X, A, B]，第 3 位的 B 被旧规则计入 Top-2 命中。", "For [X, A, B], item B at rank 3 is wrongly counted inside Top-2.")}</div>
          </div>
        </div>
      </div>`;
  }

  const chain = caseData?.chain;
  const techDrawerHtml = caseData
    ? `
      <details class="tech-drawer">
        <summary>
          <span>${t("查看密码学凭证与本地开发链 Yuma 读回（技术细节）", "Cryptographic Certificate & Archived Devnet Yuma Readback")}</span>
          <span class="tiny">${t("点击展开 ▾", "Expand ▾")}</span>
        </summary>
        <div class="grid-3" style="margin-bottom:10px">
          <div class="code-well" style="padding:10px 12px"><div class="tiny">${t("本地开发链实例", "Archived Devnet Instance")}</div><div class="mono" style="font-weight:700">NetUID ${esc(chain.netuid)} · ${t("链", "Chain")} ${esc(chain.instance)}</div></div>
          <div class="code-well" style="padding:10px 12px"><div class="tiny">${t("设权 → 摘要 → Yuma", "Weights → Commit → Yuma")}</div><div class="mono" style="font-weight:700">#${chain.weights_block} → #${chain.commitment_block} → #${chain.yuma_block}</div></div>
          <div class="code-well" style="padding:10px 12px"><div class="tiny">${t("矿工激励分配", "Miner Incentive Split")}</div><div class="mono" style="font-weight:700;color:var(--emerald)">${caseData.nodes.map((n) => `${Math.round(n.incentive_share * 100)}%`).join(" / ")}</div></div>
        </div>
        <div class="row-wrap">
          <span class="sig-chip">CERT: ${esc(caseData.offer.certificate.slice(0, 24))}…</span>
          <span class="sig-chip">BLAKE2B: ${esc(chain.commitment_blake2b.slice(0, 20))}…</span>
          <span class="sig-chip">RECEIPT: ${esc(caseData.receipt)}</span>
        </div>
      </details>`
    : "";

  root.innerHTML = `
    <div class="stack">
      <div class="row-between" style="flex-wrap:wrap;gap:12px">
        <div class="row-wrap">
          <button class="btn btn-sm" id="det-back" type="button">${t("← 返回评测广场", "← Back to Marketplace")}</button>
          <span class="pill pill-muted">${esc(loc(bm.cat))}</span>
          <span class="pill pill-live">${t("已认证 v2 · 限定范围", "Certified v2 · Scoped")}</span>
        </div>
        <button class="btn btn-primary" id="det-claim" type="button">${t("认领此评测的悬赏任务 →", "Claim Bounty for This Benchmark →")}</button>
      </div>

      <div>
        <h2 class="page-title" style="margin-top:0">${esc(loc(bm.name))}</h2>
        <div class="muted">${esc(bm.subtitle)} · ${esc(loc(bm.metric))}</div>
      </div>

      ${comparisonHtml}

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
          <div>
            <div class="sec-title" style="margin:0">${t("认证边界：可信度 (Integrity) ≠ 业务效用 (Utility)", "Audit Boundary: Integrity ≠ Field Utility")}</div>
            <div class="muted">${t("切换口径，查看当前认证实际能为您担保什么。", "Toggle mode to inspect what this certificate actually guarantees.")}</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!state.detailFieldUtility ? "active" : ""}" id="det-int" type="button">${t("范围审计 (Integrity)", "Scoped Integrity")}</button>
            <button class="seg-btn ${state.detailFieldUtility ? "active" : ""}" id="det-util" type="button">${t("业务实证 (Utility)", "Field Utility")}</button>
          </div>
        </div>
        <div class="code-well ${!state.detailFieldUtility ? "pass" : ""}">
          <div class="code-label">
            <span>${!state.detailFieldUtility ? t("范围审计通过 · 已完成双路独立全审", "Scoped integrity passed · dual full audit complete") : t("真实业务效用尚需客户侧实测", "Field utility requires real buyer-side pilots")}</span>
            <span class="pill ${!state.detailFieldUtility ? "pill-live" : "pill-amber"}">${esc(discRes?.status || "audited_scope_only")}</span>
          </div>
          <div class="muted">
            ${
              !state.detailFieldUtility
                ? t("此认证证明在约定数据快照与评分规则下无已知未解决缺陷（覆盖率 100%、双审一致、发现新问题可撤销）。", "Certifies zero known unresolved defects under the frozen snapshot and grader rules (100% coverage, dual agreement, revocable on new findings).")
                : t("社区审计只能验证评分严谨性，无法自动证明该指标契合您的真实业务目标；上线前仍需在自身负载上做留出对照。", "Community auditing verifies grader rigor, not business fit. Teams must still validate against held-out production traffic before deployment.")
            }
          </div>
        </div>
      </div>

      ${techDrawerHtml}
    </div>
  `;

  document.getElementById("det-back").onclick = () => {
    state.selectedBenchmark = null;
    renderMarket();
  };
  document.getElementById("det-claim").onclick = () => {
    const taskId = bm.bountyId || "bounty-math-challenge";
    state.selectedBenchmark = null;
    switchTab("bounties");
    claimBountyTask(taskId);
  };
  const v1Btn = document.getElementById("det-v1");
  if (v1Btn) v1Btn.onclick = () => { state.detailMode = "v1"; renderMarket(); };
  const v2Btn = document.getElementById("det-v2");
  if (v2Btn) v2Btn.onclick = () => { state.detailMode = "v2"; renderMarket(); };
  document.getElementById("det-int").onclick = () => { state.detailFieldUtility = false; renderMarket(); };
  document.getElementById("det-util").onclick = () => { state.detailFieldUtility = true; renderMarket(); };
}

/* =========================================================================
   TAB 2: CLAIMABLE BOUNTY BOARD + FOCUSED 3-STEP TASK WORKSPACE
   ========================================================================= */

function displayOrderName(name) {
  for (const tk of BOUNTY_TASKS) {
    if (tk.orderName && (name === tk.orderName.zh || name === tk.orderName.en)) {
      return loc(tk.orderName);
    }
  }
  return name;
}

async function claimBountyTask(taskId) {
  const task = BOUNTY_TASKS.find((tk) => tk.id === taskId);
  if (!task) return;
  if (!state.claimed[taskId]) {
    state.claimed[taskId] = { status: "claimed", earnedPts: 0 };
  }
  state.activeTaskId = taskId;
  state.showPublishForm = false;

  if (task.mode === "order") {
    if (state.claimed[taskId].order) {
      state.activeOrder = state.claimed[taskId].order;
      renderBounties();
      return;
    }
    await runBusy(async () => {
      const order = await api("/api/orders", {
        method: "POST",
        body: { name: loc(task.orderName), budget: 100, version: "v1", dataset: task.dataset },
      });
      state.claimed[taskId].order = order;
      state.activeOrder = order;
      await refreshBootstrapOrders();
      showToast(
        t(`已认领「${task.title.zh}」并锁定 100 模拟积分。请提交证据或一键体验闭环。`, `Claimed "${task.title.en}" with 100 simulated pts escrowed. Submit evidence or run the fast replay.`),
        true
      );
    });
    return;
  }

  if (task.mode === "replay") {
    if (state.claimed[taskId].order) {
      state.activeOrder = state.claimed[taskId].order;
      renderBounties();
      return;
    }
    await runBusy(async () => {
      const order = await api("/api/orders/replay", { method: "POST" });
      state.claimed[taskId].order = order;
      state.claimed[taskId].status = "done";
      state.claimed[taskId].earnedPts = 15;
      state.activeOrder = order;
      await refreshBootstrapOrders();
      showToast(
        t("已完成 v1 + v2 全量双版本复核，获得独立审计报酬 +15 模拟积分。", "Completed full v1 + v2 dual audit. Earned +15 simulated pts."),
        true
      );
    });
    return;
  }

  state.activeOrder = null;
  renderBounties();
}

function renderBounties() {
  const root = document.getElementById("view-bounties");
  if (state.activeTaskId || state.activeOrder) {
    renderTaskWorkspace(root);
    return;
  }

  const claimedVals = Object.values(state.claimed);
  const claimedCount = claimedVals.length;
  const earnedTotal = claimedVals.reduce((acc, x) => acc + (x.earnedPts || 0), 0);

  const visibleTasks = BOUNTY_TASKS.filter((tk) => {
    if (state.bountyFilter === "challenge") return tk.kind === "challenge";
    if (state.bountyFilter === "audit") return tk.kind === "audit";
    if (state.bountyFilter === "claimed") return Boolean(state.claimed[tk.id]);
    return true;
  });

  const publishCardHtml = state.showPublishForm
    ? `
      <div class="card card-glow" style="margin-bottom:20px">
        <div class="row-between" style="margin-bottom:12px">
          <div>
            <div class="sec-title" style="margin:0">${t("发布新的 Benchmark 审计悬赏", "Post a New Benchmark Audit Bounty")}</div>
            <div class="muted">${t("锁定模拟积分预算后，任务会立即开放给社区矿工认领与复核。", "Escrow a simulated points budget to open the audit task to miners.")}</div>
          </div>
          <button class="btn btn-sm" id="pub-cancel" type="button">${t("收起", "Close")}</button>
        </div>
        <div class="grid-4" style="align-items:end">
          <div class="field">
            <label>${t("任务名称", "Task Name")}</label>
            <input id="pub-name" type="text" maxlength="48" value="${esc(state.publishPresetDomain || t("MATH-500 · 自定义悬赏", "MATH-500 · Custom Bounty"))}" />
          </div>
          <div class="field">
            <label>${t("选择评测快照", "Benchmark Snapshot")}</label>
            <select id="pub-dataset">
              <option value="vsr-math500-rational-v1">${t("MATH-500 公开档案（5,709 条）", "MATH-500 Archive (5,709 rows)")}</option>
              <option value="mini">${t("MiniMath 排名翻转（3 题快速）", "MiniMath Ranking Flip (3 items)")}</option>
            </select>
          </div>
          <div class="field">
            <label>${t("锁定预算（模拟积分）", "Escrow Budget (sim pts)")}</label>
            <input id="pub-budget" type="number" min="10" max="10000" step="10" value="100" />
          </div>
          <button class="btn btn-primary btn-block" id="pub-submit" type="button" ${state.busy ? "disabled" : ""}>${t("发布并进入认领 →", "Publish & Open →")}</button>
        </div>
      </div>`
    : "";

  const rowsHtml = visibleTasks.length
    ? visibleTasks
        .map((tk) => {
          const c = state.claimed[tk.id];
          const isDone = c?.status === "done";
          const isClaimed = Boolean(c) && !isDone;
          return `
            <div class="bounty-row ${isDone ? "is-done" : isClaimed ? "is-claimed" : ""}">
              <div>
                <div class="row-wrap" style="margin-bottom:6px">
                  <span class="pill pill-muted">${esc(loc(tk.cat))}</span>
                  <span class="pill ${tk.kind === "audit" ? "pill-live" : "pill-blue"}">${esc(loc(tk.kindLabel))}</span>
                  ${
                    isDone
                      ? `<span class="pill pill-live">${t("已完成结算", "Settled")}</span>`
                      : isClaimed
                        ? `<span class="pill pill-blue">${t("我已认领 · 进行中", "Claimed · Active")}</span>`
                        : `<span class="tiny">${t("开放认领", "Open")}</span>`
                  }
                </div>
                <div style="font-size:16px;font-weight:750;color:var(--text-1)">${esc(loc(tk.title))}</div>
                <div class="muted" style="margin-top:4px">${esc(loc(tk.desc))}</div>
              </div>

              <div class="bounty-reward">
                <div class="pts-big">${tk.rewardPts} <span class="tiny">${t("积分", "pts")}</span></div>
                <div class="tiny">${esc(loc(tk.rewardNote))}</div>
              </div>

              <div>
                <button class="btn ${isDone ? "" : "btn-primary"} btn-block" data-claim-id="${esc(tk.id)}" type="button" ${state.busy ? "disabled" : ""}>
                  ${isDone ? t("查看结算回执 →", "View Receipt →") : isClaimed ? t("继续执行任务 →", "Resume Task →") : t("认领此任务", "Claim Bounty")}
                </button>
              </div>
            </div>`;
        })
        .join("")
    : `<div class="card"><div class="muted">${t("暂无已认领任务，点击上方「全部任务」即可认领。", "No claimed tasks yet. Switch to All Tasks to claim one.")}</div></div>`;

  root.innerHTML = `
    <div class="page-head">
      <div>
        <span class="eyebrow">OPEN BOUNTY BOARD · ${t("悬赏买审计，认证靠证据", "Fund Audits, Certify With Proof")}</span>
        <h1 class="page-title">${t("认领审计任务，靠可复现证据赚取奖励", "Claim Audit Tasks, Earn via Reproducible Proof")}</h1>
        <p class="page-desc">
          ${t(
            "挑一个开放任务点击「认领」：找出有效评分缺陷按唯一根因领 70 积分；担任独立复核者两版全审拿 15 积分，查错与通过同价。",
            "Claim any open task: valid counterexamples pay 70 simulated pts per unique root cause; independent dual audits pay a flat 15 pts across v1 + v2."
          )}
        </p>
      </div>
      <button class="btn btn-primary" id="btn-toggle-publish" type="button">${t("+ 发布新悬赏", "+ Post Bounty")}</button>
    </div>

    <div class="grid-3" style="margin-bottom:18px">
      <div class="kpi-box">
        <div class="tiny">${t("开放可认领任务", "Open Claimable Tasks")}</div>
        <div class="kpi-num">${BOUNTY_TASKS.length}</div>
        <div class="kpi-label">${t("覆盖 AI Infra · 数学 · 检索三类评测", "AI Infra · Math · Retrieval")}</div>
      </div>
      <div class="kpi-box">
        <div class="tiny">${t("我已认领任务", "Claimed This Session")}</div>
        <div class="kpi-num">${claimedCount}</div>
        <div class="kpi-label">${t("每项任务均由真实引擎签名验证", "Verified with SR25519 signatures")}</div>
      </div>
      <div class="kpi-box">
        <div class="tiny">${t("本次会话已获模拟积分", "Simulated Points Earned")}</div>
        <div class="kpi-num" style="color:var(--emerald)">+${earnedTotal} <span class="tiny">pts</span></div>
        <div class="kpi-label">${t("本地模拟记账 · 不含真实 TAO", "Local simulated ledger · No real TAO")}</div>
      </div>
    </div>

    ${publishCardHtml}

    <div class="filter-bar">
      <div class="cat-pills">
        <button class="cat-pill ${state.bountyFilter === "all" ? "active" : ""}" data-bf="all" type="button">${t(`全部任务 (${BOUNTY_TASKS.length})`, `All Tasks (${BOUNTY_TASKS.length})`)}</button>
        <button class="cat-pill ${state.bountyFilter === "challenge" ? "active" : ""}" data-bf="challenge" type="button">${t("找错悬赏 (70 积分)", "Challenges (70 pts)")}</button>
        <button class="cat-pill ${state.bountyFilter === "audit" ? "active" : ""}" data-bf="audit" type="button">${t("独立复核 (15 积分)", "Dual Audits (15 pts)")}</button>
        <button class="cat-pill ${state.bountyFilter === "claimed" ? "active" : ""}" data-bf="claimed" type="button">${t(`我已认领 (${claimedCount})`, `Claimed (${claimedCount})`)}</button>
      </div>
    </div>

    <div class="bounty-list">${rowsHtml}</div>
  `;

  document.getElementById("btn-toggle-publish").onclick = () => {
    state.showPublishForm = !state.showPublishForm;
    renderBounties();
  };
  const cancelBtn = document.getElementById("pub-cancel");
  if (cancelBtn) {
    cancelBtn.onclick = () => {
      state.showPublishForm = false;
      renderBounties();
    };
  }
  const submitBtn = document.getElementById("pub-submit");
  if (submitBtn) {
    submitBtn.onclick = async () => {
      const name = document.getElementById("pub-name").value.trim() || t("自定义审计悬赏", "Custom Audit Bounty");
      const dataset = document.getElementById("pub-dataset").value;
      const budget = parseInt(document.getElementById("pub-budget").value, 10) || 100;
      await runBusy(async () => {
        const order = await api("/api/orders", {
          method: "POST",
          body: { name, budget, version: "v1", dataset },
        });
        state.showPublishForm = false;
        state.activeTaskId = null;
        state.activeOrder = order;
        setUrlOrder(order.id);
        await refreshBootstrapOrders();
        showToast(
          t(`新悬赏「${name}」已发布并锁定 ${budget} 模拟积分。`, `Published "${name}" with ${budget} simulated pts locked.`),
          true
        );
      });
    };
  }

  root.querySelectorAll("button[data-bf]").forEach((btn) => {
    btn.onclick = () => {
      state.bountyFilter = btn.dataset.bf;
      renderBounties();
    };
  });
  root.querySelectorAll("button[data-claim-id]").forEach((btn) => {
    btn.onclick = () => claimBountyTask(btn.dataset.claimId);
  });
}

function renderTaskWorkspace(root) {
  const task = state.activeTaskId ? BOUNTY_TASKS.find((tk) => tk.id === state.activeTaskId) : null;

  if (task && task.mode === "subnet") {
    const claimed = state.claimed[task.id] || { status: "claimed", earnedPts: 0 };
    const res = claimed.subnetRes || null;
    const step = res ? 3 : 2;

    root.innerHTML = `
      <div class="stack">
        <div class="row-between" style="flex-wrap:wrap;gap:10px">
          <div class="row-wrap">
            <button class="btn btn-sm" id="ws-back" type="button">${t("← 返回悬赏板", "← Back to Bounties")}</button>
            <span class="pill pill-blue">${esc(loc(task.kindLabel))} · ${task.rewardPts} ${t("积分", "pts")}</span>
            <span class="pill ${res ? "pill-live" : "pill-amber"}">${res ? t("已完成结算", "Settled") : t("已认领 · 待执行", "Claimed · Ready")}</span>
          </div>
        </div>

        <div class="stepper" style="grid-template-columns:repeat(3,1fr)">
          <div class="step-item done"><span class="step-idx">01</span><span>${t("已认领任务", "Task Claimed")}</span></div>
          <div class="step-item ${step > 2 ? "done" : "now"}"><span class="step-idx">02</span><span>${t("4 进程提交证据与双路复核", "4-Process Proof & Dual Audit")}</span></div>
          <div class="step-item ${step === 3 ? "now" : ""}"><span class="step-idx">03</span><span>${t("自动分账与签发限定凭证", "Auto-Split & Scoped Cert")}</span></div>
        </div>

        <div class="card card-glow">
          <h2 class="sec-title" style="margin-top:0">${esc(loc(task.title))}</h2>
          <p class="muted" style="margin:4px 0 16px">${esc(loc(task.desc))}</p>

          ${
            !res
              ? `
                <button class="btn btn-primary" id="ws-run-subnet" type="button" ${state.busy ? "disabled" : ""}>
                  ${
                    state.busy
                      ? `<span class="spinner"></span> ${t("正在派生 4 个独立矿工进程并验签…", "Spawning 4 independent miner processes & verifying…")}`
                      : t("立即执行：派生 4 进程提交证据并结算 →", "Execute: Spawn 4 Processes & Settle →")
                  }
                </button>`
              : `
                <div class="code-well pass" style="margin-bottom:14px">
                  <div class="code-label">
                    <span>${t(`结算完成 · 耗时 ${res.elapsed_s}s · 8 次双向 SR25519 签名全过`, `Settled in ${res.elapsed_s}s · 8/8 Mutual SR25519 Signatures Verified`)}</span>
                    <span class="pill pill-live">${t("凭证已签发", "Cert Issued")}</span>
                  </div>
                  <div style="font-size:16px;font-weight:750;margin-bottom:6px">
                    ${t(
                      `确认 ${res.benchmark.roots.length} 类根因（${res.benchmark.roots.map((r) => esc(r)).join(" / ")}），100 模拟积分已自动分账！`,
                      `Confirmed ${res.benchmark.roots.length} root cause(s) (${res.benchmark.roots.map((r) => esc(r)).join(" / ")}) — 100 simulated pts distributed.`
                    )}
                  </div>
                  <div class="muted">
                    ${t(
                      "挑战矿工按规则分得赏金，两名独立复核者各得 15 积分；v2 修复后未解决根因清零，签发限定范围凭证。",
                      "Challengers split the root bounty and two independent auditors earn 15 pts each; scoped certificate issued after v2 reaches zero open causes."
                    )}
                  </div>
                </div>

                <div class="grid-4" style="margin-bottom:14px">
                  ${Object.values(res.peers)
                    .map((p) => {
                      const paid = res.paid[p.uid] || 0;
                      return `
                        <div class="proc-card ${paid > 0 ? "winner" : ""}">
                          <div class="row-between" style="margin-bottom:4px">
                            <strong>${esc(p.actor)}</strong>
                            <span class="tiny">PID ${p.pid}</span>
                          </div>
                          <div class="tiny" style="margin-bottom:6px">${p.role === "audit" ? t("独立复核者", "Auditor") : t("挑战矿工", "Challenger")}</div>
                          <div class="mono" style="font-size:18px;font-weight:800;color:${paid ? "var(--emerald)" : "var(--text-3)"}">+${pts(paid)} pts</div>
                        </div>`;
                    })
                    .join("")}
                </div>

                <details class="tech-drawer">
                  <summary><span>${t("查看 8 次双向签名 HTTP 通信明细与凭证哈希", "8 Mutual-Auth HTTP Exchanges & Certificate Hash")}</span><span class="tiny">${t("展开 ▾", "Expand ▾")}</span></summary>
                  <div class="sig-chip" style="margin-bottom:10px">CERT: ${esc(res.certificate.id)} · ATTESTATION: ${esc(res.attestation_sig)}</div>
                  <div class="table-scroll">
                    <table class="data-table">
                      <thead><tr><th>${t("端点", "Endpoint")}</th><th>${t("矿工", "Miner")}</th><th>${t("版本", "Ver")}</th><th>${t("负载摘要", "Payload Summary")}</th><th class="num">${t("耗时", "Latency")}</th></tr></thead>
                      <tbody>
                        ${res.transcript
                          .map(
                            (tr) => `
                          <tr>
                            <td class="mono" style="color:var(--blue)">POST /${esc(tr.op)}</td>
                            <td class="mono">${esc(tr.actor)}</td>
                            <td class="mono">${esc(tr.version)}</td>
                            <td class="mono tiny">${esc(tr.detail)}</td>
                            <td class="num">${tr.elapsed_ms.toFixed(1)} ms</td>
                          </tr>`
                          )
                          .join("")}
                      </tbody>
                    </table>
                  </div>
                </details>`
          }
        </div>
      </div>
    `;

    document.getElementById("ws-back").onclick = () => {
      state.activeTaskId = null;
      renderBounties();
    };
    const runBtn = document.getElementById("ws-run-subnet");
    if (runBtn) {
      runBtn.onclick = async () => {
        await runBusy(async () => {
          const data = await api("/api/subnet/run", {
            method: "POST",
            body: { task: task.subnetTask, seed: 0 },
          });
          state.claimed[task.id] = { status: "done", earnedPts: 35, subnetRes: data };
          showToast(
            t("任务完成！4 个独立进程全部验签通过，获得挑战者分成 +35 模拟积分。", "Completed! All 4 independent processes verified — +35 simulated pts earned."),
            true
          );
        });
      };
    }
    return;
  }

  const order = state.activeOrder;
  if (!order) {
    state.activeTaskId = null;
    renderBounties();
    return;
  }
  const v = order.version;
  const vs = order.versions[v];
  const cert = vs.certificate;
  const checked = vs.checked;
  const total = order.total_rows;
  const stepNum = cert || order.closed ? 3 : checked || vs.settled || v === "v2" ? 2 : 1;

  const budget = order.budget;
  const segs = [];
  order.ledger
    .filter((tx) => tx.kind === "bounty")
    .forEach((tx, i) => segs.push({ cls: i === 0 ? "seg-bounty" : "seg-bounty-2", w: (tx.amount / budget) * 100, label: `${tx.actor} ${pts(tx.amount)}` }));
  const auditByUid = {};
  order.ledger.filter((tx) => tx.kind === "audit").forEach((tx) => { auditByUid[tx.uid] = (auditByUid[tx.uid] || 0) + tx.amount; });
  Object.entries(auditByUid).forEach(([u, amt], i) => {
    segs.push({ cls: i === 0 ? "seg-audit-1" : "seg-audit-2", w: (amt / budget) * 100, label: `${state.bootstrap.actors[u] || u} ${pts(amt)}` });
  });
  if (order.refunded > 0) segs.push({ cls: "seg-refund", w: (order.refunded / budget) * 100, label: `${t("退回", "Refund")} ${pts(order.refunded)}` });
  if (order.balance > 0) segs.push({ cls: "seg-pending", w: (order.balance / budget) * 100, label: `${t("待结算", "Pending")} ${pts(order.balance)}` });
  const splitBarHtml = segs
    .filter((s) => s.w > 0)
    .map((s) => `<div class="split-seg ${s.cls}" style="width:${s.w.toFixed(2)}%">${s.w >= 12 ? esc(s.label) : ""}</div>`)
    .join("");

  let mainStepHtml = "";
  if (cert) {
    const rev = cert.revoked;
    mainStepHtml = `
      <div class="card card-cert ${rev ? "revoked" : ""}">
        <div class="row-between" style="flex-wrap:wrap;gap:10px">
          <div>
            <span class="eyebrow ${rev ? "rose" : "emerald"}">${rev ? t("限定认证已撤销", "Certificate Revoked") : t("任务已完成 · 已签发限定凭证", "Completed · Scoped Certificate Issued")}</span>
            <h2 class="sec-title">${rev ? t("认证已撤销，历史结算账本完整保留", "Certificate revoked; historical settlement ledger preserved") : t(`双轮审计通过，${pts(order.paid)} 模拟积分已结算入账`, `Dual audit passed — ${pts(order.paid)} simulated pts settled`)}</h2>
          </div>
          ${!rev ? `<button class="btn btn-danger btn-sm" id="btn-revoke" type="button">${t("演练撤销认证", "Simulate Revocation")}</button>` : `<span class="pill pill-rose">${t("已撤销", "Revoked")}</span>`}
        </div>
        <p class="muted" style="margin:6px 0 12px">
          ${rev ? `${t("撤销原因：", "Reason: ")}${esc(rev.reason)}` : t(`两名独立审计者各完成 ${total.toLocaleString()} 条 100% 全量复核，未解决根因为 0。`, `Two independent auditors verified 100% of ${total.toLocaleString()} rows with 0 open root causes.`)}
        </p>
        <div class="split-bar">${splitBarHtml}</div>
        <div class="row-wrap" style="margin-top:10px">
          <span class="sig-chip">CERT: ${esc(cert.id.slice(0, 22))}…</span>
          <a class="btn btn-sm" href="/api/orders/${esc(order.id)}/export">${t("导出完整回执 JSON ↓", "Export Receipt JSON ↓")}</a>
        </div>
      </div>`;
    const m = order.market;
    if (m) {
      const buyer = m.buyers[0];
      mainStepHtml += `
        <div class="card" id="market" style="margin-top:14px">
          <span class="eyebrow emerald">${t("同单评测服务 · 模拟积分", "Same-Order Evaluation Service · Simulated Pts")}</span>
          <h2 class="sec-title">${m.review ? t("收入已资助双人复审", "Revenue Funded Dual Re-Audit") : t("按认证版本重评固定答案", "Regrade Fixed Archive Under Certified Version")} · ${m.sales}/5 ${t("位买家", "buyers")}</h2>
          <p class="muted">${t("每单 10 分，作者得 8 分，复审池存入 2 分。五位买家各购买一次后，可发起本轮复审。", "10 pts per run: 8 pts to creator, 2 pts to review reserve. After 5 distinct buyers purchase, launch the funded re-audit.")}</p>
          <div class="row-wrap" style="margin:12px 0">
            <span class="sig-chip">${t("收入", "Revenue")} ${pts(m.revenue)}</span>
            <span class="sig-chip">${t("作者", "Creator")} ${pts(m.creator)}</span>
            <span class="sig-chip">${t("复审支出", "Re-audit Paid")} ${pts(m.paid)}</span>
            <span class="sig-chip">${t("池内余额", "Reserve")} ${pts(m.reserve)}</span>
          </div>
          ${m.result ? `<p>${t(`最近交付 · ${m.result.accepted} / ${m.result.total} 条判为正确 · `, `Latest delivery · ${m.result.accepted} / ${m.result.total} accepted · `)}${esc(m.result.decisions_sha256.slice(0, 12))}…</p>` : ""}
          ${m.review ? `<p>${t(`复审 ${esc(m.review.slice(0, 12))}… · 交叉相乘与 Math-Verify 全量一致，两位复审员各获 0.75 分。签名见完整回执。`, `Review ${esc(m.review.slice(0, 12))}… · Cross-multiplication & Math-Verify match 100%; two reviewers earned 0.75 pts each. Signatures in exported receipt.`)}</p>` : ""}
          ${
            rev
              ? t("凭证已撤销，停止销售和复审。", "Certificate revoked — sales and re-audits halted.")
              : m.review
                ? ""
                : buyer
                  ? `<button type="button" class="btn btn-primary" id="btn-buy" ${state.busy ? "disabled" : ""}>${esc(buyer)} · ${t("支付 10 分并评测", "Pay 10 pts & Run Eval")}</button>`
                  : `<button type="button" class="btn btn-primary" id="btn-reaudit" ${state.busy ? "disabled" : ""}>${t("使用评测收入发起双人复审", "Trigger Revenue-Funded Dual Re-Audit")}</button>`
          }
        </div>`;
    }
  } else if (vs.settled) {
    mainStepHtml = `
      <div class="card card-warn">
        <span class="eyebrow amber">${t("V1 初审已结算 · 需修复重审", "V1 Settled · Patch & Re-Audit Required")}</span>
        <h2 class="sec-title">${t("初审确认评分缺陷（不可发证），请发布本地修复版 v2", "Defects confirmed on v1 (no certificate); publish patched v2")}</h2>
        <p class="muted" style="margin:4px 0 14px">${t(`已结算首轮 85 积分（发现者 70 + 双审各 7.5）。发布 v2 后需从零重新复核全部 ${total.toLocaleString()} 条。`, `Round 1 settled 85 pts (70 finder + 7.5 × 2 auditors). Publishing v2 triggers a fresh audit of all ${total.toLocaleString()} rows.`)}</p>
        <button class="btn btn-primary" id="btn-repair" type="button" ${state.busy ? "disabled" : ""}>${t("发布本地修复版 v2 并重审 →", "Publish Patched v2 & Re-Audit →")}</button>
      </div>`;
  } else if (checked) {
    const mc = vs.mismatch_count || 0;
    const usedUids = new Set([...vs.claims.map((c) => c.uid), ...vs.audits.map((a) => a.uid)]);
    const allAuditors = [3, 4, 1, 2];
    if (usedUids.has(state.selectedAuditor)) {
      state.selectedAuditor = allAuditors.find((u) => !usedUids.has(u)) || 3;
    }
    mainStepHtml = `
      <div class="card card-glow">
        <span class="eyebrow ${mc ? "amber" : "emerald"}">${t(`第 2 步 · 独立全量复核（${vs.audits.length} / 2）`, `Step 2 · Independent Full Audits (${vs.audits.length} / 2)`)}</span>
        <h2 class="sec-title">${mc ? t(`验证者已确认 ${mc} 条误拒（归并 1 个根因）`, `Validator confirmed ${mc} mismatches (1 unique root cause)`) : t(`全部 ${total.toLocaleString()} 条复核一致，0 差异`, `All ${total.toLocaleString()} rows agree — 0 discrepancies`)}</h2>
        <p class="muted" style="margin:4px 0 14px">${t("请由两名未参与本版挑战的独立审计者分别复核，达成一致后即可结算。", "Select two independent auditors who did not challenge this version. Settle once both agree.")}</p>
        ${
          vs.audits.length < 2
            ? `
              <div class="row-wrap">
                <select id="auditor-select" style="max-width:280px">
                  ${allAuditors
                    .map((u) => `<option value="${u}" ${u === state.selectedAuditor ? "selected" : ""} ${usedUids.has(u) ? "disabled" : ""}>UID ${u} · ${esc(state.bootstrap.actors[u])}${usedUids.has(u) ? t("（禁自审/已交）", " (no self-audit / submitted)") : ""}</option>`)
                    .join("")}
                </select>
                <button class="btn btn-primary" id="btn-audit" type="button" ${state.busy ? "disabled" : ""}>${t(`提交第 ${vs.audits.length + 1} 份全量复核 →`, `Submit Full Audit #${vs.audits.length + 1} →`)}</button>
              </div>`
            : `<button class="btn btn-primary" id="btn-settle" type="button" ${state.busy ? "disabled" : ""}>${t("结算本版奖励并检查发证条件 →", "Settle Version & Check Certificate Gate →")}</button>`
        }
      </div>`;
  } else if (v === "v2") {
    mainStepHtml = `
      <div class="card card-glow">
        <span class="eyebrow">${t("V2 从零复审", "V2 Fresh Re-Audit")}</span>
        <h2 class="sec-title">${t(`修复版 v2 已就绪，先由验证者重算全部 ${total.toLocaleString()} 条`, `Patched v2 ready — recompute all ${total.toLocaleString()} rows first`)}</h2>
        <p class="muted" style="margin:4px 0 14px">${t("规则禁止继承 v1 审计结果，必须从零完成双人复核。", "Zero carryover from v1: both audits must be re-run from scratch.")}</p>
        <button class="btn btn-primary" id="btn-verify" type="button" ${state.busy ? "disabled" : ""}>${t("验证者复算 v2 全部记录 →", "Verify All v2 Rows →")}</button>
      </div>`;
  } else {
    const presets = order.is_real
      ? order.presets
      : Object.values(order.mini.current_rows).slice(0, 3).map((r) => ({
          id: r.id,
          prompt: r.question,
          prompt_en: r.question,
          answer: r.answer,
          reference: r.reference,
          accepted: r.accepted,
        }));
    const defaultPick = presets[Math.min(vs.claims.length, presets.length - 1)]?.id || presets[0]?.id;
    if (!state.selectedCase || !presets.some((p) => p.id === state.selectedCase)) {
      state.selectedCase = defaultPick;
    }
    mainStepHtml = `
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:10px">
          <div>
            <span class="eyebrow">${t("第 1 步 · 挑选可疑记录提交签名异议", "Step 1 · Pick a Suspected Row & Submit Signed Challenge")}</span>
            <h2 class="sec-title">${t("点选下方任意一条可疑判分记录并提交", "Select any suspected grading record below")}</h2>
          </div>
          ${order.is_real ? `<button class="btn btn-sm" id="btn-fast-replay" type="button" ${state.busy ? "disabled" : ""}>${t("懒得一步步点？一键跑完双轮演示 →", "One-Click Full Dual-Round Replay →")}</button>` : ""}
        </div>

        <div class="choice-grid">
          ${presets
            .map((p) => {
              const promptTxt = isEn() ? (p.prompt_en || p.prompt || "") : (p.prompt || "");
              return `
            <button class="choice-card ${p.id === state.selectedCase ? "selected" : ""}" data-pick-case="${esc(p.id)}" type="button">
              <div class="row-between" style="margin-bottom:6px">
                <strong class="mono">${esc(p.id)}</strong>
                <span class="pill ${p.accepted ? "pill-live" : "pill-rose"}">${p.accepted ? t("原判 给分", "v1: Pass") : t("原判 0分", "v1: Fail")}</span>
              </div>
              <div class="mono" style="font-size:12.5px;margin-bottom:6px">${esc(p.answer)} vs ${highlightDiffLatex(p.answer, p.reference)}</div>
              <div class="tiny">${esc(promptTxt.slice(0, 44))}…</div>
            </button>`;
            })
            .join("")}
        </div>

        <div class="row-wrap" style="margin-top:8px">
          <button class="btn btn-primary" id="btn-challenge" type="button" ${state.busy ? "disabled" : ""}>${t(`提交选中记录（${state.selectedCase}）作为证据`, `Submit Challenge (${state.selectedCase})`)}</button>
          <button class="btn" id="btn-verify" type="button" ${state.busy ? "disabled" : ""}>${vs.claims.length ? t(`已提交 ${vs.claims.length} 条，进入验证复算 →`, `${vs.claims.length} submitted — Verify Now →`) : t("跳过举证，直接复验 →", "Skip Challenge & Verify →")}</button>
        </div>
      </div>`;
  }

  let miniSummaryHtml = "";
  if (!order.is_real && order.mini) {
    const m = order.mini;
    const sc = v === "v2" ? m.v2_scores : m.v1_scores;
    miniSummaryHtml = `
      <div class="card">
        <div class="row-between" style="margin-bottom:8px">
          <span class="eyebrow">${t(`榜单排名对比 · ${v.toUpperCase()}`, `Leaderboard Comparison · ${v.toUpperCase()}`)}</span>
          <span class="pill ${v === "v2" ? "pill-live" : "pill-amber"}">${v === "v2" ? t("冠军已翻转：B → A", "Leader Flipped: B → A") : t("v1 原始排名：B 领先", "v1 Original: B Leads")}</span>
        </div>
        <div class="diff-pair" style="margin:0">
          <div class="code-well"><div class="code-label"><span>Model A</span><strong>${sc.A.correct} / 3</strong></div><div class="bar-track"><div class="bar-fill emerald" style="width:${sc.A.pct}%"></div></div></div>
          <div class="code-well"><div class="code-label"><span>Model B</span><strong>${sc.B.correct} / 3</strong></div><div class="bar-track"><div class="bar-fill muted" style="width:${sc.B.pct}%"></div></div></div>
        </div>
      </div>`;
  }

  const allClaims = Object.entries(order.versions).flatMap(([vn, vd]) => vd.claims.map((c) => ({ ...c, version: vn })));
  const allAudits = Object.entries(order.versions).flatMap(([vn, vd]) => vd.audits.map((a) => ({ ...a, version: vn })));

  root.innerHTML = `
    <div class="stack">
      <div class="row-between" style="flex-wrap:wrap;gap:10px">
        <div class="row-wrap">
          <button class="btn btn-sm" id="ws-back" type="button">${t("← 返回悬赏板", "← Back to Bounties")}</button>
          <strong style="font-size:16px">${esc(displayOrderName(order.name))}</strong>
          <span class="pill pill-blue">${esc(v)}.0</span>
          <span class="tiny">${t(`预算 ${pts(budget)} · 已发 ${pts(order.paid)} · 余额 ${pts(order.balance)}`, `Budget ${pts(budget)} · Paid ${pts(order.paid)} · Bal ${pts(order.balance)}`)}</span>
        </div>
      </div>

      <div class="stepper" style="grid-template-columns:repeat(3,1fr)">
        <div class="step-item ${stepNum > 1 ? "done" : "now"}"><span class="step-idx">01</span><span>${t("认领并提交缺陷证据", "Claim & Submit Evidence")}</span></div>
        <div class="step-item ${stepNum > 2 ? "done" : stepNum === 2 ? "now" : ""}"><span class="step-idx">02</span><span>${t("验证复算与双人全量复核", "Verify & Dual Full Audit")}</span></div>
        <div class="step-item ${stepNum === 3 ? "now" : ""}"><span class="step-idx">03</span><span>${t("自动分账与签发限定凭证", "Auto-Split & Scoped Cert")}</span></div>
      </div>

      ${mainStepHtml}
      ${miniSummaryHtml}

      <details class="tech-drawer">
        <summary>
          <span>${t(`查看账本流水与 SR25519 签名回执（${order.ledger.length} 笔流水 · ${allClaims.length + allAudits.length} 份签名）`, `Ledger & SR25519 Receipts (${order.ledger.length} txs · ${allClaims.length + allAudits.length} sigs)`)}</span>
          <span class="tiny">${t("展开 ▾", "Expand ▾")}</span>
        </summary>
        <div class="split-bar">${splitBarHtml}</div>
        ${order.ledger
          .map((tx) => `<div class="kv-line"><span><span class="tiny">${esc(tx.version)}</span> <strong>${esc(tx.actor)}</strong></span><strong class="mono" style="color:var(--emerald)">+${pts(tx.amount)} pts</strong></div>`)
          .join("") || `<div class="muted">${t("完成复核结算后生成流水。", "Entries appear after settlement.")}</div>`}
        ${allClaims
          .map((c) => {
            const bdg = CLAIM_BADGES[c.status] || CLAIM_BADGES.pending;
            return `<div class="kv-line"><span class="mono" style="font-size:12px">${esc(c.actor)} · ${esc(c.case)} ${c.proof ? `· SIG ${esc(c.proof.signature_short)}` : ""}</span><span class="pill ${bdg.cls}">${esc(loc(bdg))}</span></div>`;
          })
          .join("")}
      </details>
    </div>
  `;

  document.getElementById("ws-back").onclick = () => {
    state.activeTaskId = null;
    state.activeOrder = null;
    setUrlOrder(null);
    renderBounties();
  };
  root.querySelectorAll("button[data-pick-case]").forEach((btn) => {
    btn.onclick = () => {
      state.selectedCase = btn.dataset.pickCase;
      renderBounties();
    };
  });
  const fastBtn = document.getElementById("btn-fast-replay");
  if (fastBtn) {
    fastBtn.onclick = async () => {
      await runBusy(async () => {
        const replayed = await api("/api/orders/replay", { method: "POST" });
        state.activeOrder = replayed;
        if (state.activeTaskId) {
          state.claimed[state.activeTaskId] = { status: "done", earnedPts: 70, order: replayed };
        }
        setUrlOrder(replayed.id);
        await refreshBootstrapOrders();
        showToast(
          t("已一键跑通完整双轮订单：7 份签名验证通过，签发限定凭证！", "Full dual-round replay completed: 7 signatures verified & scoped certificate issued!"),
          true
        );
      });
    };
  }
  const chBtn = document.getElementById("btn-challenge");
  if (chBtn) chBtn.onclick = () => doOrderAction("challenge", { uid: state.selectedMiner, case: state.selectedCase });
  const verBtn = document.getElementById("btn-verify");
  if (verBtn) verBtn.onclick = () => doOrderAction("verify");
  const audSel = document.getElementById("auditor-select");
  if (audSel) audSel.onchange = () => { state.selectedAuditor = parseInt(audSel.value, 10); };
  const audBtn = document.getElementById("btn-audit");
  if (audBtn) audBtn.onclick = () => doOrderAction("audit", { uid: state.selectedAuditor });
  const setBtn = document.getElementById("btn-settle");
  if (setBtn) setBtn.onclick = () => doOrderAction("settle");
  const repBtn = document.getElementById("btn-repair");
  if (repBtn) repBtn.onclick = () => doOrderAction("repair");
  const buyBtn = document.getElementById("btn-buy");
  if (buyBtn) buyBtn.onclick = () => doOrderAction("purchase", { buyer: state.activeOrder.market.buyers[0] });
  const reviewBtn = document.getElementById("btn-reaudit");
  if (reviewBtn) reviewBtn.onclick = () => doOrderAction("reaudit");
  const revBtn = document.getElementById("btn-revoke");
  if (revBtn) revBtn.onclick = () => doOrderAction("revoke", { reason: t("演练：一份审计失去独立性，触发限定凭证撤销。", "Drill: an audit lost independence, triggering scoped revocation.") });
}

/* =========================================================================
   TAB 3: SUBNET PROTOCOL & ARCHIVED VERIFICATION (NEW HACKATHON VIEW)
   ========================================================================= */

async function loadProtocol(force = false) {
  if (state.protocolLoading && !force) return;
  state.protocolLoading = true;
  state.protocolError = null;
  if (state.tab === "protocol") renderProtocol();
  try {
    state.protocol = await api("/api/protocol");
  } catch (e) {
    state.protocolError = e.message;
  } finally {
    state.protocolLoading = false;
    if (state.tab === "protocol") renderProtocol();
  }
}

function renderProtocol() {
  const root = document.getElementById("view-protocol");
  if (!root) return;

  if (state.protocolLoading && !state.protocol) {
    root.innerHTML = `
      <div class="state-panel">
        <div class="row-wrap"><span class="spinner"></span><span>${t("正在从 /api/protocol 读取归档协议摘要…", "Fetching archived protocol summary from /api/protocol…")}</span></div>
      </div>`;
    return;
  }

  if (state.protocolError && !state.protocol) {
    root.innerHTML = `
      <div class="state-panel error">
        <div>
          <strong>${t("无法加载协议摘要 (/api/protocol)", "Failed to load protocol summary (/api/protocol)")}</strong>
          <div class="muted">${esc(state.protocolError)}</div>
        </div>
        <button class="btn btn-primary btn-sm" id="proto-retry" type="button">${t("重新加载", "Retry")}</button>
      </div>`;
    document.getElementById("proto-retry").onclick = () => loadProtocol(true);
    return;
  }

  const p = state.protocol || state.bootstrap?.protocol_summary;
  if (!p) {
    loadProtocol(true);
    return;
  }

  const stages = p.stages || [];
  const activeIdx = Math.max(0, Math.min(stages.length - 1, state.protocolStageIdx));
  const stage = stages[activeIdx] || {};
  const py = p.pooled_yuma || {};
  const inf = p.infra_flip || {};
  const mf = p.math_fix || {};
  const ut = p.utility_delivery || {};
  const bq = p.buyer_quorum || {};
  const cmds = p.repro_commands || [];

  const yWeights = py.weights || {};
  const yPts = py.miner_points || {};
  const yInc = py.miner_incentive || {};
  const yNodes = [
    { uid: "1", actor: "Nova", cls: "seg-bounty", role: t("挑战矿工", "Challenger") },
    { uid: "2", actor: "Atlas", cls: "seg-bounty-2", role: t("挑战矿工", "Challenger") },
    { uid: "3", actor: "Iris", cls: "seg-audit-1", role: t("独立复核", "Auditor") },
    { uid: "4", actor: "Orion", cls: "seg-audit-2", role: t("独立复核", "Auditor") },
  ].map((n) => ({
    ...n,
    w: Number(yWeights[n.uid] ?? 0),
    inc: Number(yInc[n.uid] ?? 0),
    pts: Number(yPts[n.uid] ?? 0),
  }));
  const yumaSplitLabel = yNodes.map((n) => `${(n.w * 100).toFixed(2)}%`).join(" / ");

  root.innerHTML = `
    <div class="page-head" style="margin-bottom:16px">
      <div>
        <span class="eyebrow blue">BITTENSOR SUBNET ARCHITECTURE · /API/PROTOCOL</span>
        <h1 class="page-title">${t("6 阶段协议流水线与归档验真", "6-Stage Protocol & Archived Proofs")}</h1>
        <p class="page-desc">
          ${t(
            "面向评委的只读全景视图：完整呈现 Benchmark Bounty 如何把评分审计变成可复现、可去重、可撤销的 Bittensor 子网流程。",
            "Read-only judge overview: how Benchmark Bounty turns benchmark auditing into a reproducible, deduplicated, revocable Bittensor subnet loop."
          )}
        </p>
      </div>
      <div class="row-wrap">
        <span class="pill pill-live"><span class="live-dot" aria-hidden="true"></span>${t("API 实时只读", "Live Read-Only API")}</span>
        <button class="btn btn-sm" id="proto-refresh" type="button" ${state.protocolLoading ? "disabled" : ""}>${state.protocolLoading ? t("刷新中…", "Refreshing…") : t("↻ 刷新 /api/protocol", "↻ Refresh /api/protocol")}</button>
      </div>
    </div>

    <div class="honest-banner">
      <div>
        <strong>${t("HONEST SCOPE · 归档开发链 / 模拟积分", "HONEST SCOPE · ARCHIVED DEVNET / SIMULATED POINTS")}</strong>
        <span style="margin-left:8px">${t(
          "以下所有链上权重与买单均为本地开发链归档与模拟积分实验 — 非主网、无真实 TAO、不代表真实客户付费。",
          "All on-chain weights and buyer runs below are archived local devnet captures using simulated points — no mainnet, no real TAO, and not observed organic revenue."
        )}</span>
      </div>
      <span class="pill pill-amber">${t("Archived Devnet · No Real TAO", "Archived Devnet · No Real TAO")}</span>
    </div>

    <!-- 6-STAGE INTERACTIVE PIPELINE -->
    <div class="card card-glow" style="margin-bottom:18px">
      <div class="row-between" style="flex-wrap:wrap;gap:10px">
        <div>
          <span class="eyebrow">${t("END-TO-END PIPELINE · 点击或方向键切换阶段", "END-TO-END PIPELINE · CLICK OR USE ARROW KEYS")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("从契约发布到 Yuma 权重的 6 个可验证环节", "Six Verifiable Stages From Contract to Yuma Weights")}</h2>
        </div>
        <button class="btn btn-sm" id="proto-open-stage-drawer" type="button">${t("查看阶段详情抽屉 →", "Inspect Spec Drawer →")}</button>
      </div>

      <div class="protocol-pipeline" role="tablist" aria-label="${t("6 阶段协议流水线", "6-stage protocol pipeline")}">
        ${stages
          .map(
            (st, idx) => `
          <button
            class="stage-card ${idx === activeIdx ? "active" : ""}"
            role="tab"
            type="button"
            aria-selected="${idx === activeIdx ? "true" : "false"}"
            data-stage-idx="${idx}"
          >
            <div class="stage-card-head">
              <span class="stage-num">0${st.index}</span>
              ${idx < stages.length - 1 ? `<span class="stage-arrow" aria-hidden="true">→</span>` : `<span class="pill pill-amber" style="padding:1px 5px;font-size:9.5px">${t("Devnet", "Devnet")}</span>`}
            </div>
            <div>
              <div class="stage-title">${esc(isEn() ? st.title_en : st.title_zh)}</div>
              <div class="stage-sub">${esc(isEn() ? st.subtitle_en : st.subtitle_zh)}</div>
            </div>
          </button>`
          )
          .join("")}
      </div>

      <div class="stage-detail-panel">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:6px">
          <div class="row-wrap">
            <span class="pill pill-blue">STAGE 0${stage.index}</span>
            <strong style="font-size:15.5px">${esc(isEn() ? stage.title_en : stage.title_zh)}</strong>
          </div>
          <span class="pill pill-live">${esc(isEn() ? stage.guarantee_en : stage.guarantee_zh)}</span>
        </div>
        <p class="muted" style="margin:6px 0 10px">${esc(isEn() ? stage.detail_en : stage.detail_zh)}</p>
        <div class="row-wrap">
          <span class="sig-chip">SOURCE: ${esc(stage.artifact || "—")}</span>
          <span class="pill pill-muted">${esc(isEn() ? stage.badge_en : stage.badge_zh)}</span>
        </div>
      </div>
    </div>

    <!-- 5 LIVE READ-ONLY SUMMARY CARDS -->
    <div class="metric-proof-grid" style="margin-bottom:18px">
      <!-- Card 1 (Wide): Archived NetUID 8 Pooled Yuma Weights -->
      <article class="proof-card is-wide">
        <div class="row-between" style="flex-wrap:wrap;gap:8px">
          <span class="eyebrow blue">${t("ARCHIVED NETUID 8 · 合并窗口 YUMA 权重", "ARCHIVED NETUID 8 · POOLED YUMA WEIGHTS")}</span>
          <span class="pill pill-amber">${t("归档开发链 · 模拟积分", "Archived Devnet · Simulated Pts")}</span>
        </div>
        <div>
          <div class="proof-card-val">${esc(yumaSplitLabel)}</div>
          <div class="tiny" style="margin-top:4px">
            ${t(
              `实例 ${esc(py.instance)} · 设权 #${py.weights_block} → 摘要 #${py.commitment_block} → Yuma #${py.yuma_block} · 实付 ${py.metered_runs} 单 (${py.sales_points} 模拟分)`,
              `Instance ${esc(py.instance)} · Weights #${py.weights_block} → Commit #${py.commitment_block} → Yuma #${py.yuma_block} · ${py.metered_runs} metered runs (${py.sales_points} sim pts)`
            )}
          </div>
        </div>
        <div>
          <div class="yuma-bar" aria-label="${t("NetUID 8 Yuma 权重分配条", "NetUID 8 Yuma weight bar")}">
            ${yNodes
              .map(
                (n) =>
                  `<div class="yuma-seg ${n.cls}" style="width:${(n.w * 100).toFixed(2)}%" title="${esc(n.actor)}: ${(n.w * 100).toFixed(2)}%">${esc(n.actor)} ${(n.w * 100).toFixed(2)}%</div>`
              )
              .join("")}
          </div>
          <div class="yuma-legend">
            ${yNodes
              .map(
                (n) => `
              <div class="yuma-legend-item">
                <div class="row-between"><strong class="mono" style="font-size:12px">${esc(n.actor)}</strong><span class="tiny">UID ${n.uid}</span></div>
                <div class="mono" style="font-size:12.5px;font-weight:700;color:var(--text-1)">${(n.inc * 100).toFixed(2)}%</div>
                <div class="tiny">${n.pts} pts · ${esc(n.role)}</div>
              </div>`
              )
              .join("")}
          </div>
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="sig-chip">BLAKE2B: ${esc(shortHash(py.commitment_blake2b, 14, 8))}</span>
          <button class="btn btn-sm" data-inspect-proof="yuma" type="button">${t("查看回执 JSON", "Inspect Proof")}</button>
        </div>
      </article>

      <!-- Card 2: A100 Infra 65/128 Flip -->
      <article class="proof-card is-emerald-top">
        <div class="row-between" style="flex-wrap:wrap;gap:6px">
          <span class="eyebrow emerald">${t("A100 INFRA · 判定反转", "A100 INFRA · METRIC FLIP")}</span>
          <span class="pill pill-muted">${t("历史 GPU 实测", "Archived GPU Trace")}</span>
        </div>
        <div>
          <div class="proof-card-val">${inf.differences} <span class="accent">/ ${inf.total_rows}</span></div>
          <div class="muted" style="margin-top:4px">${t(`${inf.reversed_releases}/8 组负载胜负完全反转（8.403s · 32 tok）`, `${inf.reversed_releases}/8 load groups flip (8.403s · 32 tok)`)}</div>
        </div>
        <div class="stack-sm">
          <div class="quorum-row"><span class="mono">round_robin</span><span class="mono" style="color:var(--rose)">${inf.round_robin_started} → <strong>${inf.round_robin_completed}</strong></span></div>
          <div class="quorum-row"><span class="mono">serial</span><span class="mono" style="color:var(--emerald)">${inf.serial_started} → <strong>${inf.serial_completed}</strong></span></div>
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="tiny">${esc(inf.model)} · A100</span>
          <button class="btn btn-sm" data-inspect-proof="infra" type="button">${t("详情", "Proof")}</button>
        </div>
      </article>

      <!-- Card 3: MATH-500 84 -> 0 Fix -->
      <article class="proof-card">
        <div class="row-between" style="flex-wrap:wrap;gap:6px">
          <span class="eyebrow blue">${t("MATH-500 · 差异清零", "MATH-500 · BUG FIX")}</span>
          <span class="pill pill-muted">${t("公开归档数据集", "Public Archive")}</span>
        </div>
        <div>
          <div class="proof-card-val">${mf.v1_changes} → <span class="ok">${mf.v2_changes}</span></div>
          <div class="muted" style="margin-top:4px">${t(`${(mf.in_scope || 0).toLocaleString()} 条范围回答 · 给分 ${mf.v1_rate}% → ${mf.v2_rate}% (+${mf.delta_pp} pp)`, `${(mf.in_scope || 0).toLocaleString()} in-scope · Pass ${mf.v1_rate}% → ${mf.v2_rate}% (+${mf.delta_pp} pp)`)}</div>
        </div>
        <div class="stack-sm">
          <div class="quorum-row"><span>${t("Qwen2.5 v1 → v2", "Qwen2.5 v1 → v2")}</span><span class="mono">${mf.v1_positive} → <strong>${mf.v2_positive}</strong></span></div>
          <div class="quorum-row"><span>${t("Qwen3-8B 留出", "Qwen3-8B holdout")}</span><span class="mono" style="color:var(--emerald)">${mf.holdout?.lexical} → ${mf.holdout?.exact} / ${mf.holdout?.denominator}</span></div>
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="tiny">${esc(mf.receipt)}</span>
          <button class="btn btn-sm" data-inspect-proof="math" type="button">${t("详情", "Proof")}</button>
        </div>
      </article>

      <!-- Card 4: Held-out Utility +16 Deliveries -->
      <article class="proof-card is-muted-top">
        <div class="row-between" style="flex-wrap:wrap;gap:6px">
          <span class="eyebrow amber">${t("留出效用 · +16 完整交付", "HELD-OUT UTILITY · +16")}</span>
          <span class="pill pill-amber">${t("仅实验室 · 不影响分账", "Lab Only · No Payout")}</span>
        </div>
        <div>
          <div class="proof-card-val"><span class="ok">+${ut.load8_completed_delta}</span> <span class="tiny">${t("完整交付 @ 负载 8", "deliveries @ load 8")}</span></div>
          <div class="muted" style="margin-top:4px">${t(`配对增量 ${(ut.paired_completion_deltas || []).map((x) => `+${x}`).join(" / ")} · 首字差 ${ut.load8_first_token_delta}`, `Burst deltas ${(ut.paired_completion_deltas || []).map((x) => `+${x}`).join(" / ")} · TTFT Δ ${ut.load8_first_token_delta}`)}</div>
        </div>
        <div class="stack-sm">
          <div class="quorum-row"><span>${t("负载 8 (32 请求)", "Load 8 (32 req)")}</span><span class="mono">${ut.load8_rr_complete} vs <strong style="color:var(--emerald)">${ut.load8_serial_complete}</strong></span></div>
          <div class="quorum-row"><span>${t("对照负载 2 (8 请求)", "Control Load 2 (8 req)")}</span><span class="mono">${ut.load2_rr_complete} vs ${ut.load2_serial_complete} (Δ=${ut.load2_delta})</span></div>
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="tiny">${ut.measurements} ${t("次配对测量", "measurements")}</span>
          <button class="btn btn-sm" data-inspect-proof="utility" type="button">${t("详情", "Proof")}</button>
        </div>
      </article>

      <!-- Card 5: Disjoint-Key Buyer Quorum -->
      <article class="proof-card is-muted-top">
        <div class="row-between" style="flex-wrap:wrap;gap:6px">
          <span class="eyebrow amber">${t("独立密钥买方 Quorum", "DISJOINT-KEY QUORUM")}</span>
          <span class="pill pill-amber">${t("密钥 ≠ 抗女巫", "Keys ≠ Sybil-Proof")}</span>
        </div>
        <div>
          <div class="proof-card-val">${bq.distinct_buyer_keys} <span class="tiny">/ ${bq.min_buyers} ${t("独立买方密钥", "distinct buyer keys")}</span></div>
          <div class="muted" style="margin-top:4px">${t(`社区双团队策略（阈值=${bq.required_teams}）· 单验证者/子网`, `Two-team policy (req=${bq.required_teams}) · 1 validator/subnet`)}</div>
        </div>
        <div class="quorum-list">
          ${(bq.releases || [])
            .map((r) => {
              const st = POLICY_LABELS[r.status_after_notice] || POLICY_LABELS.unknown;
              const delta = r.teams_at_issuance !== r.teams_after_notice ? `${r.teams_at_issuance}→${r.teams_after_notice}` : `${r.teams_after_notice}`;
              return `<div class="quorum-row"><span class="mono" style="font-size:11px">${esc(r.task)}</span><span class="row-wrap" style="gap:5px"><span class="mono tiny">${delta} ${t("队", "t")}</span><span class="pill ${st.cls}" style="padding:1px 5px;font-size:10px">${esc(loc(st))}</span></span></div>`;
            })
            .join("")}
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="tiny">distinct_operators_proven: false</span>
          <button class="btn btn-sm" data-inspect-proof="quorum" type="button">${t("详情", "Proof")}</button>
        </div>
      </article>
    </div>

    <!-- CRYPTOGRAPHIC PROVENANCE CARDS & EMBEDDABLE SVG BADGES -->
    ${
      (p.provenance || []).length
        ? `
    <div class="card" style="margin-bottom:18px">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow blue">${t("CRYPTOGRAPHIC PROVENANCE · 可复制哈希溯源与 SVG 徽章", "CRYPTOGRAPHIC PROVENANCE · COPYABLE DIGESTS & SVG BADGES")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("每个认证均绑定 BLAKE2b 承诺、收据 SHA-256 与 SS58 签名者", "Every Scoped Audit Binds BLAKE2b, Receipt SHA-256 & SS58 Issuer")}</h2>
        </div>
        <span class="pill pill-amber">${t("仅限本地开发链归档", "Archived Local Devnet Only")}</span>
      </div>
      <div class="prov-grid">
        ${(p.provenance || [])
          .map((item) => {
            const md = `![Benchmark Bounty · ${item.task}](${window.location.origin}${item.badge_url})`;
            return `
          <article class="prov-card">
            <div class="row-between" style="flex-wrap:wrap;gap:6px">
              <strong class="mono" style="font-size:12.5px">${esc(item.task)}</strong>
              <span class="pill pill-muted" style="font-size:10px">${esc(isEn() ? item.tier_en : item.tier_zh)}</span>
            </div>
            <div>
              <div class="prov-kv">
                <span class="tiny">${t("区块 / NetUID", "Block / NetUID")}</span>
                <span class="mono">NetUID ${esc(item.netuid)} · ${t("链", "Chain")} ${esc(item.instance)} · #${esc(item.yuma_block)}</span>
              </div>
              <div class="prov-kv">
                <span class="tiny">ISSUER (SS58)</span>
                <button class="hash-copy-btn" data-copy-raw="${esc(item.issuer)}" data-copy-id="iss-${esc(item.key)}" type="button" title="${esc(item.issuer)}">${esc(item.issuer_short)} ⧉</button>
              </div>
              <div class="prov-kv">
                <span class="tiny">BLAKE2b-256</span>
                <button class="hash-copy-btn" data-copy-raw="${esc(item.commitment_blake2b)}" data-copy-id="b2b-${esc(item.key)}" type="button" title="${esc(item.commitment_blake2b)}">${esc(shortHash(item.commitment_blake2b, 8, 6))} ⧉</button>
              </div>
              <div class="prov-kv">
                <span class="tiny">RECEIPT SHA-256</span>
                <button class="hash-copy-btn" data-copy-raw="${esc(item.receipt_sha256)}" data-copy-id="sha-${esc(item.key)}" type="button" title="${esc(item.receipt_sha256)}">${esc(shortHash(item.receipt_sha256, 8, 6))} ⧉</button>
              </div>
            </div>
            <div class="badge-preview-row">
              <img src="${esc(item.badge_url)}" alt="${esc(item.task)} badge" />
              <div class="badge-preview-actions">
                <a class="tiny" href="${esc(item.badge_url)}" target="_blank" rel="noopener">${t("打开 SVG ↗", "Open SVG ↗")}</a>
                <button class="btn btn-sm ${state.copiedCmd === `md-${item.key}` ? "btn-emerald" : ""}" data-copy-raw="${esc(md)}" data-copy-id="md-${esc(item.key)}" data-copy-kind="md" type="button">${state.copiedCmd === `md-${item.key}` ? t("已复制 ✓", "Copied ✓") : t("复制徽章 MD", "Copy MD")}</button>
              </div>
            </div>
          </article>`;
          })
          .join("")}
      </div>
    </div>`
        : ""
    }

    <!-- ONE-CLICK REPRODUCTION COMMANDS -->
    <div class="card">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow">${t("REPRODUCIBILITY · 本地 CPU 一键复现", "REPRODUCIBILITY · LOCAL CPU COMMANDS")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("复制命令即可独立核验", "Copy & Run Independently")}</h2>
        </div>
        <button class="btn btn-sm" id="proto-jump-verify" type="button">${t("打开 4 进程实时验真 →", "Open Live 4-Process Runner →")}</button>
      </div>
      <div class="repro-grid">
        ${cmds
          .map((c) => {
            const copied = state.copiedCmd === c.id;
            return `
              <div class="repro-card">
                <div>
                  <div style="font-weight:700;font-size:13.5px;color:var(--text-1)">${esc(isEn() ? c.label_en : c.label_zh)}</div>
                  <div class="tiny" style="margin-top:3px">${esc(isEn() ? c.note_en : c.note_zh)}</div>
                </div>
                <div class="cmd-box">
                  <code>$ ${esc(c.cmd)}</code>
                  <button class="btn btn-sm ${copied ? "btn-emerald" : ""}" data-copy-cmd="${esc(c.cmd)}" data-copy-id="${esc(c.id)}" type="button" aria-label="${t(`复制 ${c.cmd}`, `Copy ${c.cmd}`)}">${copied ? t("已复制 ✓", "Copied ✓") : t("复制", "Copy")}</button>
                </div>
              </div>`;
          })
          .join("")}
      </div>
    </div>
  `;

  document.getElementById("proto-refresh").onclick = () => loadProtocol(true);
  document.getElementById("proto-jump-verify").onclick = () => {
    state.verifySub = "subnet";
    switchTab("verify");
  };
  document.getElementById("proto-open-stage-drawer").onclick = () => openStageDrawer(stage);

  const stageBtns = Array.from(root.querySelectorAll("button[data-stage-idx]"));
  stageBtns.forEach((btn) => {
    btn.onclick = () => {
      state.protocolStageIdx = parseInt(btn.dataset.stageIdx, 10);
      renderProtocol();
    };
    btn.onkeydown = (ev) => {
      let next = null;
      if (ev.key === "ArrowRight") next = (activeIdx + 1) % stages.length;
      else if (ev.key === "ArrowLeft") next = (activeIdx - 1 + stages.length) % stages.length;
      else if (ev.key === "Home") next = 0;
      else if (ev.key === "End") next = stages.length - 1;
      if (next !== null) {
        ev.preventDefault();
        state.protocolStageIdx = next;
        renderProtocol();
        const target = root.querySelector(`button[data-stage-idx="${next}"]`);
        if (target) target.focus();
      }
    };
  });

  root.querySelectorAll("button[data-copy-cmd]").forEach((btn) => {
    btn.onclick = () => copyText(btn.dataset.copyCmd, btn.dataset.copyId);
  });

  root.querySelectorAll("button[data-copy-raw]").forEach((btn) => {
    btn.onclick = () => copyText(btn.dataset.copyRaw, btn.dataset.copyId, btn.dataset.copyKind || "hash");
  });

  root.querySelectorAll("button[data-inspect-proof]").forEach((btn) => {
    btn.onclick = () => openProofDrawer(btn.dataset.inspectProof, p);
  });
}

function openStageDrawer(stage) {
  openDrawer({
    eyebrow: `STAGE 0${stage.index} · ${isEn() ? stage.badge_en : stage.badge_zh}`,
    title: isEn() ? stage.title_en : stage.title_zh,
    html: `
      <div class="code-well pass">
        <div class="code-label"><span>${t("密码学 / 机制保障", "Guarantee")}</span><span class="pill pill-live">${esc(isEn() ? stage.badge_en : stage.badge_zh)}</span></div>
        <div>${esc(isEn() ? stage.guarantee_en : stage.guarantee_zh)}</div>
      </div>
      <div>
        <div class="tiny" style="margin-bottom:4px">${t("说明", "Description")}</div>
        <p class="muted" style="margin:0">${esc(isEn() ? stage.detail_en : stage.detail_zh)}</p>
      </div>
      <div>
        <div class="tiny" style="margin-bottom:4px">${t("对应代码与证据文件", "Source Code & Evidence Artifact")}</div>
        <pre class="drawer-pre">${esc(stage.artifact || "—")}</pre>
      </div>
      <div class="honest-banner" style="margin:0">
        <span><strong>${t("注意：", "Note: ")}</strong>${t("所有链上状态均来自归档本地开发链，不含主网与真实 TAO。", "All on-chain state reflects archived local devnet captures — no mainnet or real TAO.")}</span>
      </div>`,
  });
}

function openProofDrawer(key, proto) {
  const map = {
    yuma: {
      title: t("NetUID 8 合并窗口 Yuma 读回", "NetUID 8 Pooled Yuma Readback"),
      eyebrow: "ARCHIVED DEVNET · SIMULATED POINTS",
      data: proto.pooled_yuma,
    },
    infra: {
      title: t("A100 Infra 65/128 反转摘要", "A100 Infra 65/128 Flip Summary"),
      eyebrow: "HISTORICAL GPU TRACE",
      data: proto.infra_flip,
    },
    math: {
      title: t("MATH-500 84→0 修复与留出验证", "MATH-500 84→0 Fix & Holdout"),
      eyebrow: "PUBLIC ARCHIVE",
      data: proto.math_fix,
    },
    utility: {
      title: t("留出效用 +16 完整交付", "Held-out Utility +16 Deliveries"),
      eyebrow: "LAB ONLY · DOES NOT AFFECT PAYOUT",
      data: proto.utility_delivery,
    },
    quorum: {
      title: t("独立买方密钥 Quorum 与双团队策略", "Disjoint-Key Quorum & Two-Team Policy"),
      eyebrow: "KEYS ≠ SYBIL-PROOF OPERATORS",
      data: proto.buyer_quorum,
    },
  };
  const item = map[key];
  if (!item) return;
  openDrawer({
    eyebrow: item.eyebrow,
    title: item.title,
    html: `
      <div class="muted">${t("以下 JSON 直接来自只读接口 /api/protocol（溯源至仓库归档文件）。", "Raw JSON payload fetched read-only from /api/protocol (backed by archived repository evidence).")}</div>
      <pre class="drawer-pre">${esc(JSON.stringify(item.data, null, 2))}</pre>`,
  });
}

/* =========================================================================
   TAB 4: DEEP VERIFICATION & ON-CHAIN EVIDENCE
   ========================================================================= */

async function ensureArenaPreview() {
  const a = state.arena;
  a.loading = true;
  try {
    a.preview = await api(
      `/api/arena/preview?left=${encodeURIComponent(a.left)}&right=${encodeURIComponent(a.right)}&seed=${a.seed}`
    );
  } finally {
    a.loading = false;
  }
}

async function searchEvidenceRows() {
  const e = state.evidence;
  e.loading = true;
  try {
    const data = await api(`/api/vsr/search?q=${encodeURIComponent(e.query)}&diff=${e.onlyDiff ? "1" : "0"}`);
    e.rows = data.rows;
  } finally {
    e.loading = false;
  }
}

async function ensureInfraRows() {
  if (state.evidence.infraRows !== null) return;
  try {
    const data = await api("/api/infra/rows");
    state.evidence.infraRows = data.rows || [];
  } catch (_) {
    state.evidence.infraRows = [];
  }
}

async function renderVerify() {
  const root = document.getElementById("view-verify");
  const b = state.bootstrap;
  const sub = state.verifySub;

  if (sub === "arena" && !state.arena.preview) {
    try { await ensureArenaPreview(); } catch (_) {}
  }
  if (sub === "data") {
    if (!state.evidence.rows.length && state.evidence.onlyDiff && !state.evidence.query) {
      try { await searchEvidenceRows(); } catch (_) {}
    }
    await ensureInfraRows();
  }

  let bodyHtml = "";
  if (sub === "subnet") bodyHtml = renderVerifySubnetBody(b);
  else if (sub === "arena") bodyHtml = renderVerifyArenaBody(b);
  else if (sub === "data") bodyHtml = renderVerifyDataBody(b);
  else bodyHtml = renderVerifyContextBody(b);

  root.innerHTML = `
    <div class="page-head" style="margin-bottom:16px">
      <div>
        <span class="eyebrow">VERIFICATION &amp; ON-CHAIN PROOFS</span>
        <h1 class="page-title">${t("评委与开发者深度核验区", "Deep Verification & Live Subprocess Lab")}</h1>
        <p class="page-desc">${t("实时派生 4 个独立 OS 进程、核验三任务本地开发链 Yuma 读回、体验双矿工策略对战或抽查全部原始数据。", "Spawn 4 live OS miner processes, inspect archived devnet Yuma readbacks, duel miner strategies, and query every raw record.")}</p>
      </div>
      <button class="btn btn-sm" id="ver-goto-protocol" type="button">${t("查看 6 阶段总览 →", "6-Stage Overview →")}</button>
    </div>

    <div class="subtabs">
      <button class="cat-pill ${sub === "subnet" ? "active" : ""}" data-vsub="subnet" type="button">${t("多进程子网与 Yuma 读回", "Multi-Process Subnet & Yuma")}</button>
      <button class="cat-pill ${sub === "arena" ? "active" : ""}" data-vsub="arena" type="button">${t("双矿工策略对战", "Miner Strategy Arena")}</button>
      <button class="cat-pill ${sub === "data" ? "active" : ""}" data-vsub="data" type="button">${t("原始数据账本（128 / 5,709）", "Raw Ledgers (128 / 5,709)")}</button>
      <button class="cat-pill ${sub === "context" ? "active" : ""}" data-vsub="context" type="button">${t("外部研究与透明边界", "External Context & Boundaries")}</button>
    </div>

    <div id="verify-body">${bodyHtml}</div>
  `;

  document.getElementById("ver-goto-protocol").onclick = () => switchTab("protocol");
  root.querySelectorAll("button[data-vsub]").forEach((btn) => {
    btn.onclick = () => {
      state.verifySub = btn.dataset.vsub;
      renderVerify();
    };
  });

  bindVerifyEvents(root, b, sub);
}

function renderVerifySubnetBody(b) {
  const s = state.subnet;
  const cases = b.subnet_summary?.cases || {};
  const orderKeys = ["infra", "math", "retrieval"].filter((k) => cases[k]);
  const titles = { infra: "AI Infra · inference-deadline", math: "MATH-500 · vsr-math500", retrieval: "Retrieval · retrieval-at-2" };
  const res = s.result || b.last_subnet_runs?.[s.task] || null;

  return `
    <div class="stack">
      <div class="card card-glow">
        <div class="sec-title" style="margin-top:0">${t("三类跨领域任务本地开发链 Yuma 共识读回（均不含真实 TAO）", "Archived Devnet Yuma Readbacks Across 3 Domains (No Real TAO)")}</div>
        <div class="grid-3" style="margin-top:12px">
          ${orderKeys
            .map((k) => {
              const c = cases[k];
              const ch = c.chain;
              const splitText = c.nodes.map((n) => `${Math.round(n.incentive_share * 100)}%`).join(" / ");
              return `
                <div class="chain-card">
                  <div class="row-between" style="margin-bottom:6px;flex-wrap:wrap;gap:6px">
                    <strong class="mono" style="font-size:12px">${esc(titles[k])}</strong>
                    <span class="pill pill-live">NetUID ${esc(ch.netuid)} · ${t("链", "Chain")} ${esc(ch.instance)}</span>
                  </div>
                  <hr class="chain-divider" />
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">${t("设权 → 摘要 → Yuma", "Weights → Commit → Yuma")}</span><span class="mono">#${ch.weights_block} → #${ch.commitment_block} → <strong>#${ch.yuma_block}</strong></span></div>
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">${t("矿工激励分配", "Incentive Split")}</span><strong class="mono" style="color:var(--emerald)">${esc(splitText)}</strong></div>
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">RAW INCENTIVE</span><span class="mono tiny">[${ch.incentive.join(", ")}]</span></div>
                  <div class="tiny" style="margin-top:6px">${t("收据：", "Receipt: ")}${esc(c.receipt)}</div>
                </div>`;
            })
            .join("")}
        </div>
        <div class="terminal-cmd" style="margin-top:14px">
          <span class="prompt">$</span>.venv/bin/python -m subnet --verify evidence/infra/localnet.json &amp;&amp; .venv/bin/python -m subnet --verify evidence/subnet/localnet.json
        </div>
      </div>

      <div class="card">
        <div class="sec-title" style="margin-top:0">${t("本机实时派生 4 个独立 OS 进程重跑一轮", "Spawn 4 Live Independent OS Miner Processes")}</div>
        <div class="grid-3" style="align-items:end;margin-top:12px">
          <div class="field">
            <label>${t("任务适配器", "Task Adapter")}</label>
            <select id="subnet-task">
              <option value="inference-deadline" ${s.task === "inference-deadline" ? "selected" : ""}>${t("inference-deadline · AI Infra 128 行（35 / 35）", "inference-deadline · AI Infra 128 rows (35 / 35)")}</option>
              <option value="retrieval-at-2" ${s.task === "retrieval-at-2" ? "selected" : ""}>${t("retrieval-at-2 · 检索双根因（35 / 35）", "retrieval-at-2 · Dual-root (35 / 35)")}</option>
              <option value="vsr-math500" ${s.task === "vsr-math500" ? "selected" : ""}>${t("vsr-math500 · MATH-500 5,709 条（70 / 0）", "vsr-math500 · MATH-500 5,709 rows (70 / 0)")}</option>
            </select>
          </div>
          <div class="field">
            <label>${t("随机种子 (0–999)", "Seed (0–999)")}</label>
            <input id="subnet-seed" type="number" min="0" max="999" value="${s.seed}" />
          </div>
          <button class="btn btn-primary btn-block" id="btn-subnet-run" type="button" ${s.running ? "disabled" : ""}>
            ${s.running ? `<span class="spinner"></span> ${t("正在派生 4 个独立 HTTP 进程…", "Spawning 4 HTTP miner processes…")}` : t("启动 4 进程实时跑一轮 →", "Run 4-Process Round →")}
          </button>
        </div>

        ${
          res
            ? `
          <div class="grid-4" style="margin-top:14px">
            ${Object.values(res.peers)
              .map((p) => {
                const paid = res.paid[p.uid] || 0;
                return `
                  <div class="proc-card ${paid > 0 ? "winner" : ""}">
                    <div class="row-between"><strong>${esc(p.actor)}</strong><span class="pill pill-live">PID ${p.pid}</span></div>
                    <div class="tiny" style="margin:4px 0">127.0.0.1:${p.port} · ${esc(p.role)}</div>
                    <div class="mono" style="font-weight:700;color:${paid ? "var(--emerald)" : "var(--text-3)"}">+${pts(paid)} pts · w=${pct(res.proposed_weights[p.uid] || 0, 1)}</div>
                  </div>`;
              })
              .join("")}
          </div>`
            : ""
        }
      </div>
    </div>`;
}

function renderVerifyArenaBody(b) {
  const a = state.arena;
  const minerOpts = (sel) =>
    b.miners.map((m) => `<option value="${esc(m)}" ${m === sel ? "selected" : ""}>${esc(loc(STRATEGY_NAMES[m], m))}</option>`).join("");
  const exp = b.experiments[a.expSource] || b.experiments.archive;
  const bud = exp.comparison.by_budget[String(a.expBudget)];
  const maxQ = Math.max(...Object.values(bud.means).map((m) => m.questions), 1);

  return `
    <div class="stack">
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
          <div>
            <div class="sec-title" style="margin:0">${t("双矿工策略对战（Nova vs Atlas）", "Dual-Miner Strategy Duel (Nova vs Atlas)")}</div>
            <div class="muted">${t("换一套选题策略或随机种子，首个命中唯一根因的赢家立刻易主。", "Swap strategies or seeds to watch the first-mover winner flip instantly.")}</div>
          </div>
          <div class="row-wrap">
            <button class="btn btn-sm ${a.seed === 0 ? "btn-primary" : ""}" id="seed-0" type="button">${t("Seed 0 · Nova 先发", "Seed 0 · Nova First")}</button>
            <button class="btn btn-sm ${a.seed === 1 ? "btn-primary" : ""}" id="seed-1" type="button">${t("Seed 1 · Atlas 先发", "Seed 1 · Atlas First")}</button>
          </div>
        </div>
        <div class="grid-4" style="align-items:end">
          <div class="field"><label>${t("Nova 策略", "Nova Strategy")}</label><select id="arena-left">${minerOpts(a.left)}</select></div>
          <div class="field"><label>${t("Atlas 策略", "Atlas Strategy")}</label><select id="arena-right">${minerOpts(a.right)}</select></div>
          <div class="field"><label>${t("种子 (0–999)", "Seed (0–999)")}</label><input id="arena-seed" type="number" min="0" max="999" value="${a.seed}" /></div>
          <button class="btn btn-primary btn-block" id="btn-arena-run" type="button" ${state.busy ? "disabled" : ""}>${t("运行这场对战 →", "Run Duel →")}</button>
        </div>
        <div class="turn-grid">
          ${(a.preview?.turns || [])
            .map(
              (tr) => `
            <div class="turn-card u${tr.uid}">
              <div class="row-between"><strong class="mono" style="font-size:11.5px">#0${tr.turn} ${esc(tr.actor)}</strong><span class="tiny">${esc(tr.case)}</span></div>
              <div class="mono" style="font-size:12px;margin-top:4px">${esc(tr.answer)} vs ${esc(tr.reference)}</div>
            </div>`
            )
            .join("")}
        </div>
        ${
          a.lastOrder
            ? (() => {
                const bt = a.lastOrder.ledger.find((x) => x.kind === "bounty");
                return `<div class="code-well pass" style="margin-top:14px"><strong>${t("对战已结算：", "Duel settled: ")}</strong>${bt ? t(`${esc(bt.actor)} 抢先命中唯一根因，独得 +${pts(bt.amount)} 模拟积分。`, `${esc(bt.actor)} found the unique root cause first and earned +${pts(bt.amount)} simulated pts.`) : t("无人命中，70 积分退回发布者。", "No valid counterexample found — 70 pts refunded to sponsor.")}</div>`;
              })()
            : ""
        }
      </div>

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
          <div class="sec-title" style="margin:0">${t(`1,000 次排列对照（提交预算 K = ${bud.submitted}）`, `1,000-Seed Comparison (Budget K = ${bud.submitted})`)}</div>
          <div class="row-wrap">
            <div class="seg-control">
              <button class="seg-btn ${a.expSource === "archive" ? "active" : ""}" id="exp-archive" type="button">${t("Qwen2.5 档案", "Qwen2.5 Archive")}</button>
              ${b.experiments.holdout ? `<button class="seg-btn ${a.expSource === "holdout" ? "active" : ""}" id="exp-holdout" type="button">${t("Qwen3-8B 新题", "Qwen3-8B Holdout")}</button>` : ""}
            </div>
            <div class="seg-control">
              ${[6, 12, 24].map((k) => `<button class="seg-btn ${a.expBudget === k ? "active" : ""}" data-bud="${k}" type="button">K=${k}</button>`).join("")}
            </div>
          </div>
        </div>
        <div class="table-scroll">
          <table class="data-table">
            <thead><tr><th>${t("策略", "Strategy")}</th><th class="num">${t("平均确认条数", "Avg Confirmed Rows")}</th><th>${t("平均覆盖题数", "Avg Problems Covered")}</th><th class="num">${t("根因发现率", "Root Discovery")}</th></tr></thead>
            <tbody>
              ${Object.entries(bud.means)
                .map(
                  ([m, st]) => `
                <tr>
                  <td><strong>${esc(loc(STRATEGY_NAMES[m], m))}</strong></td>
                  <td class="num">${st.rows.toFixed(2)}</td>
                  <td style="min-width:160px"><div class="row-between"><span class="mono">${st.questions.toFixed(2)} ${t("题", "q")}</span><span class="tiny">${st.forms.toFixed(2)} ${t("类", "forms")}</span></div><div class="bar-track"><div class="bar-fill ${m === "round_robin" ? "emerald" : "muted"}" style="width:${(st.questions / maxQ) * 100}%"></div></div></td>
                  <td class="num">${pct(st.root_found, 1)}</td>
                </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>`;
}

function renderVerifyDataBody(b) {
  const e = state.evidence;
  const infra = b.subnet_summary?.infra;
  const infraAll = e.infraRows || [];
  const filteredInfra = infraAll.filter((r) => {
    if (e.infraFilter === "changed") return r.v1 !== r.v2;
    if (e.infraFilter === "round_robin") return r.schedule === "round_robin";
    if (e.infraFilter === "serial") return r.schedule === "serial";
    return true;
  });
  const sensRows = [];
  if (infra?.sensitivity?.["3x"]) sensRows.push([t("3× 中位数（6.302s）", "3× median (6.302s)"), infra.sensitivity["3x"], false]);
  if (infra?.primary) sensRows.push([t("4× 中位数（8.403s · 主合同）", "4× median (8.403s · primary)"), infra.primary, true]);
  if (infra?.sensitivity?.["5x"]) sensRows.push([t("5× 中位数（10.504s）", "5× median (10.504s)"), infra.sensitivity["5x"], false]);
  if (infra?.all_complete) sensRows.push([t("最慢完成时刻（17.091s · 上界对照）", "Max completion (17.091s · upper control)"), infra.all_complete, false]);
  const holdout = b.experiments.holdout;

  return `
    <div class="stack">
      ${
        infraAll.length
          ? `
        <div class="card card-glow">
          <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
            <div class="sec-title" style="margin:0">${t("AI Infra · 4 档时限敏感性与 128 行微秒计时账本", "AI Infra · 4-Threshold Sensitivity & 128 Timing Rows")}</div>
            <div class="seg-control">
              <button class="seg-btn ${e.infraFilter === "changed" ? "active" : ""}" data-ifilt="changed" type="button">${t("仅看 65 改判", "65 Flipped")}</button>
              <button class="seg-btn ${e.infraFilter === "all" ? "active" : ""}" data-ifilt="all" type="button">${t("全部 128", "All 128")}</button>
              <button class="seg-btn ${e.infraFilter === "round_robin" ? "active" : ""}" data-ifilt="round_robin" type="button">${t("轮转", "Round-Robin")}</button>
              <button class="seg-btn ${e.infraFilter === "serial" ? "active" : ""}" data-ifilt="serial" type="button">${t("串行", "Serial")}</button>
            </div>
          </div>
          <div class="table-scroll" style="margin-bottom:14px">
            <table class="data-table">
              <thead><tr><th>${t("时限阈值", "Deadline Threshold")}</th><th class="num">${t("v1 首 Token", "v1 First Token")}</th><th class="num">${t("v2 完整 32 Token", "v2 Full 32 Tokens")}</th><th class="num">${t("反转组数", "Flipped Groups")}</th></tr></thead>
              <tbody>
                ${sensRows
                  .map(([lbl, sv, main]) => `<tr style="${main ? "background:var(--surface-2);font-weight:700" : ""}"><td class="mono">${esc(lbl)}</td><td class="num">${sv.schedules.round_robin.started} vs ${sv.schedules.serial.started}</td><td class="num" style="color:var(--emerald)">${sv.schedules.round_robin.completed} vs ${sv.schedules.serial.completed}</td><td class="num" style="color:${sv.reversed_releases ? "var(--rose)" : "var(--text-3)"}">${sv.reversed_releases} / 8</td></tr>`)
                  .join("")}
              </tbody>
            </table>
          </div>
          <div class="row-wrap" style="margin-bottom:8px;font-size:11.5px">
            <span class="pill pill-muted">${t("蓝竖线 = 首 Token", "Blue tick = TTFT")}</span>
            <span class="pill pill-live">${t("绿条 = 达标交付", "Green bar = On time")}</span>
            <span class="pill pill-rose">${t("红条 = 超时", "Red bar = Missed deadline")}</span>
            <span class="pill pill-amber">${t("黄虚线 = 8.403s 时限", "Amber dash = 8.403s deadline")}</span>
          </div>
          <div class="table-scroll" style="max-height:300px;overflow-y:auto">
            <table class="data-table">
              <thead><tr><th>${t("请求 ID", "Request ID")}</th><th>${t("调度", "Sched")}</th><th>${t("微秒时延对比 (0–18s)", "Latency Timeline (0–18s)")}</th><th class="num">${t("首 / 32-Tok", "First / End")}</th><th>v1 → v2</th><th>Token SHA-256</th></tr></thead>
              <tbody>
                ${filteredInfra
                  .slice(0, 64)
                  .map((r) => {
                    const maxUs = 18_000_000;
                    const firstPct = Math.min(100, (r.first_us / maxUs) * 100).toFixed(2);
                    const endPct = Math.min(100, (r.end_us / maxUs) * 100).toFixed(2);
                    const dlPct = Math.min(100, (r.deadline_us / maxUs) * 100).toFixed(2);
                    const onTime = r.end_us <= r.deadline_us;
                    return `<tr><td class="mono" style="color:var(--blue)">${esc(r.id)} <span class="tiny">G${r.group}</span></td><td class="mono tiny">${esc(r.schedule)}</td><td class="latency-cell"><div class="latency-track" title="first=${sec(r.first_us)}, end=${sec(r.end_us)}, deadline=${sec(r.deadline_us)}"><div class="latency-fill ${onTime ? "pass" : "miss"}" style="width:${endPct}%"></div><div class="latency-first-tick" style="left:${firstPct}%"></div><div class="latency-deadline-line" style="left:${dlPct}%"></div></div></td><td class="num tiny">${sec(r.first_us)} / <span style="color:${onTime ? "var(--emerald)" : "var(--rose)"}">${sec(r.end_us)}</span></td><td><span class="pill ${r.v1 !== r.v2 ? "pill-amber" : r.v2 ? "pill-live" : "pill-muted"}">${r.v1 ? "1" : "0"} → ${r.v2 ? "1" : "0"}</span></td><td class="mono tiny">${esc(r.token_sha256.slice(0, 12))}…</td></tr>`;
                  })
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>`
          : ""
      }

      ${
        holdout
          ? `
        <div class="card">
          <div class="sec-title" style="margin:0 0 10px">${t("Qwen3-8B 独立新题留出验证（256 题 → 176 可核对 · 改判 +16）", "Qwen3-8B Math Holdout (256 → 176 Confirmed · +16 Accepted)")}</div>
          <div class="grid-4">
            <div class="code-well"><div class="tiny">${t("纳入可核对", "In-Scope Confirmed")}</div><div class="kpi-num">${holdout.denominator} <span class="tiny">/ 256</span></div></div>
            <div class="code-well"><div class="tiny">${t("字符串匹配", "Lexical Match")}</div><div class="kpi-num">${holdout.score.lexical}</div></div>
            <div class="code-well"><div class="tiny">${t("统一分数排版", "Styled Match")}</div><div class="kpi-num" style="color:var(--blue)">${holdout.score.styled}</div></div>
            <div class="code-well pass"><div class="tiny">${t("精确数值等价", "Exact Rational")}</div><div class="kpi-num" style="color:var(--emerald)">${holdout.score.exact}</div></div>
          </div>
        </div>`
          : ""
      }

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
          <div class="sec-title" style="margin:0">${t("MATH-500 5,709 条公开档案检索", "MATH-500 Archive Explorer (5,709 Rows)")}</div>
          <div class="row-wrap">
            <input id="ev-search" type="text" placeholder="${t("搜题号如 M266 或 dfrac", "Search M266 or dfrac")}" value="${esc(e.query)}" style="width:220px;height:34px" />
            <button class="btn btn-sm ${e.onlyDiff ? "btn-primary" : ""}" id="ev-only-diff" type="button">${t("仅看 84 差异", "84 Diffs Only")}</button>
            <a class="btn btn-sm" href="/api/vsr/differences.csv">${t("导出 CSV ↓", "Export CSV ↓")}</a>
          </div>
        </div>
        <div class="table-scroll" style="max-height:300px;overflow-y:auto">
          <table class="data-table">
            <thead><tr><th>${t("记录 ID", "Row ID")}</th><th>${t("原答", "Answer")}</th><th>${t("参考值", "Reference")}</th><th>${t("原判 → 复核", "v1 → v2")}</th><th>${t("轨迹 / SHA-256", "Trace / SHA-256")}</th></tr></thead>
            <tbody>
              ${e.rows
                .slice(0, 60)
                .map((r) => `<tr class="clickable" data-vsr-id="${esc(r.id)}"><td class="mono" style="color:var(--blue)">${esc(r.id)}</td><td class="mono">${esc(r.answer)}</td><td class="mono">${highlightDiffLatex(r.answer, r.reference)}</td><td><span class="pill ${r.mismatch ? "pill-amber" : "pill-live"}">${r.accepted ? "1" : "0"} → ${r.expected ? "1" : "0"}</span></td><td class="mono tiny">${esc(r.sha256.slice(0, 12))}… · ${t("展开", "Trace")} →</td></tr>`)
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>`;
}

function renderVerifyContextBody(b) {
  return `
    <div class="stack">
      <div class="card card-warn">
        <span class="eyebrow amber">HONEST BOUNDARIES · ${t("透明边界", "SCOPE & NON-CLAIMS")}</span>
        <div class="grid-2" style="margin-top:10px">
          <div class="muted">${t(
            `<strong>MVP 已实证（Integrity）：</strong>Bittensor v${esc(b.sdk_version)} SR25519 双向验签、4 独立 OS HTTP 进程、AI Infra 128 行 + MATH-500 5,709 行 + Qwen3-8B 176 行离线重算、本地开发链三任务 Yuma 读回与可撤销凭证。`,
            `<strong>Verified in MVP (Integrity):</strong> Bittensor v${esc(b.sdk_version)} mutual SR25519 auth, 4 independent OS HTTP processes, offline recomputation of 128 AI Infra + 5,709 MATH-500 + 176 Qwen3-8B rows, archived local devnet Yuma readbacks, and revocable certificates.`
          )}</div>
          <div class="muted">${t(
            "<strong>明确未宣称（Utility &amp; 主网）：</strong>无主网/测试网/真实 TAO；模拟积分与开发链排放分账；真实付费意愿、抗女巫与下游业务效用（Economic Value ∝ D × I × U）需由外部试点验证。",
            "<strong>Explicitly Not Claimed:</strong> No mainnet/testnet or real TAO; simulated points stay separate from devnet emissions; organic demand, Sybil resistance, and production field utility require external pilots."
          )}</div>
        </div>
      </div>

      ${
        b.featured_order_id
          ? `
        <div class="card">
          <div class="row-between" style="flex-wrap:wrap;gap:10px">
            <div><strong>${t("历史订单与短片回执核验", "Archived Demo Order Receipt")}</strong><div class="muted">${t(`可一键打开 SQLite 历史演示订单 #${esc(b.featured_order_id.slice(0, 8))} 检查全部签名。`, `Open archived SQLite order #${esc(b.featured_order_id.slice(0, 8))} to inspect every signature.`)}</div></div>
            <button class="btn btn-sm" id="ctx-open-featured" type="button">${t(`打开短片订单 #${esc(b.featured_order_id.slice(0, 8))} →`, `Open Order #${esc(b.featured_order_id.slice(0, 8))} →`)}</button>
          </div>
        </div>`
          : ""
      }

      <div class="card">
        <div class="sec-title" style="margin:0 0 12px">${t("5 份外部公开研究背景（严格与自跑账本隔离）", "5 External Research Contexts (Strictly Isolated From Own Ledger)")}</div>
        <div class="grid-2">
          ${b.cases
            .map(
              (c) => `
            <div class="code-well">
              <div class="code-label"><span>${esc(c.kind.toUpperCase())}</span><a href="${esc(c.source)}" target="_blank" rel="noopener">${t("原始来源 ↗", "Source ↗")}</a></div>
              <div style="font-weight:700;margin-bottom:4px">${esc(c.title)}</div>
              <div class="muted" style="margin-bottom:6px">${esc(c.scope)}</div>
              <div class="tiny">${t("边界：", "Boundary: ")}${esc(c.boundary)}</div>
            </div>`
            )
            .join("")}
        </div>
      </div>
    </div>`;
}

function bindVerifyEvents(root, b, sub) {
  if (sub === "subnet") {
    const s = state.subnet;
    document.getElementById("subnet-task").onchange = () => {
      s.task = document.getElementById("subnet-task").value;
      s.result = b.last_subnet_runs?.[s.task] || null;
      renderVerify();
    };
    document.getElementById("subnet-seed").onchange = () => {
      s.seed = Math.max(0, Math.min(999, parseInt(document.getElementById("subnet-seed").value || "0", 10)));
    };
    document.getElementById("btn-subnet-run").onclick = async () => {
      s.running = true;
      renderVerify();
      try {
        const data = await api("/api/subnet/run", { method: "POST", body: { task: s.task, seed: s.seed } });
        s.result = data;
        b.last_subnet_runs = b.last_subnet_runs || {};
        b.last_subnet_runs[s.task] = data;
        showToast(
          t(`4 独立进程运行完成（${data.elapsed_s}s）：8 次双向签名全部验真。`, `4-process run finished (${data.elapsed_s}s): 8/8 mutual signatures verified.`),
          true
        );
      } catch (e) {
        showToast(e.message);
      } finally {
        s.running = false;
        renderVerify();
      }
    };
  } else if (sub === "arena") {
    const a = state.arena;
    const refresh = async () => {
      a.left = document.getElementById("arena-left").value;
      a.right = document.getElementById("arena-right").value;
      a.seed = Math.max(0, Math.min(999, parseInt(document.getElementById("arena-seed").value || "0", 10)));
      try {
        await ensureArenaPreview();
      } catch (e) {
        showToast(e.message);
      }
      renderVerify();
    };
    document.getElementById("arena-left").onchange = refresh;
    document.getElementById("arena-right").onchange = refresh;
    document.getElementById("arena-seed").onchange = refresh;
    document.getElementById("seed-0").onclick = async () => { a.seed = 0; await ensureArenaPreview(); renderVerify(); };
    document.getElementById("seed-1").onclick = async () => { a.seed = 1; await ensureArenaPreview(); renderVerify(); };
    document.getElementById("btn-arena-run").onclick = async () => {
      await runBusy(async () => {
        a.lastOrder = await api("/api/arena/run", { method: "POST", body: { left: a.left, right: a.right, seed: a.seed } });
        await refreshBootstrapOrders();
        showToast(
          t(`对战完成！订单 #${a.lastOrder.id.slice(0, 8)} 已入账。`, `Duel settled! Order #${a.lastOrder.id.slice(0, 8)} recorded.`),
          true
        );
      });
    };
    document.getElementById("exp-archive").onclick = () => { a.expSource = "archive"; renderVerify(); };
    const hb = document.getElementById("exp-holdout");
    if (hb) hb.onclick = () => { a.expSource = "holdout"; renderVerify(); };
    root.querySelectorAll("button[data-bud]").forEach((btn) => {
      btn.onclick = () => { a.expBudget = parseInt(btn.dataset.bud, 10); renderVerify(); };
    });
  } else if (sub === "data") {
    root.querySelectorAll("button[data-ifilt]").forEach((btn) => {
      btn.onclick = () => { state.evidence.infraFilter = btn.dataset.ifilt; renderVerify(); };
    });
    document.getElementById("ev-search").oninput = async (ev) => {
      const val = ev.target.value;
      const start = ev.target.selectionStart;
      const end = ev.target.selectionEnd;
      state.evidence.query = val;
      try {
        await searchEvidenceRows();
      } catch (e) {
        showToast(e.message);
      }
      renderVerify();
      const input = root.querySelector("#ev-search");
      if (input) {
        input.focus();
        try { input.setSelectionRange(start, end); } catch (_) {}
      }
    };
    document.getElementById("ev-only-diff").onclick = async () => {
      state.evidence.onlyDiff = !state.evidence.onlyDiff;
      try {
        await searchEvidenceRows();
      } catch (e) {
        showToast(e.message);
      }
      renderVerify();
    };
    root.querySelectorAll("tr[data-vsr-id]").forEach((tr) => {
      tr.onclick = async () => {
        const rid = tr.dataset.vsrId;
        try {
          const row = await api(`/api/vsr/row?id=${encodeURIComponent(rid)}`);
          const promptTxt = isEn() ? (row.prompt_en || row.prompt || "") : (row.prompt || "");
          const formTxt = row.form && FORM_NAMES[row.form] ? loc(FORM_NAMES[row.form]) : esc(row.form || "exact");
          openDrawer({
            eyebrow: `MATH-500 · ${t("精确有理数对比轨迹", "EXACT RATIONAL TRACE")}`,
            title: `${row.id} · ${row.problem_id}`,
            html: `
              <div class="muted">${esc(promptTxt)}</div>
              <div class="diff-pair" style="margin:0">
                <div class="code-well"><div class="code-label"><span>${t("模型回答", "Model Answer")}</span></div><div class="latex-expr" style="font-size:18px">${esc(row.answer)}</div></div>
                <div class="code-well ${row.mismatch ? "alert" : "pass"}"><div class="code-label"><span>${t("题库参考", "Reference")}</span></div><div class="latex-expr" style="font-size:18px">${highlightDiffLatex(row.answer, row.reference)}</div></div>
              </div>
              <div class="rational-trace">
                <div class="trace-step ${row.accepted ? "pass" : "fail"}"><div class="tiny">01 · v1 LEXICAL</div><strong class="mono">${row.accepted ? "PASS (1)" : "FAIL (0)"}</strong></div>
                <div class="trace-step"><div class="tiny">02 · ${t("差异分类", "FORM CLASS")}</div><strong class="mono" style="font-size:12px">${formTxt}</strong></div>
                <div class="trace-step ${row.expected ? "pass" : "fail"}"><div class="tiny">03 · v2 RATIONAL</div><strong class="mono">${row.expected ? "PASS (1)" : "FAIL (0)"}</strong></div>
                <div class="trace-step ${row.mismatch ? "fail" : "pass"}"><div class="tiny">04 · ${t("仲裁结果", "VERDICT")}</div><strong class="mono">${row.mismatch ? t("误拒已修正", "FLIPPED") : t("一致", "AGREED")}</strong></div>
              </div>
              <div>
                <div class="tiny" style="margin-bottom:4px">SHA-256 · Line ${row.line}</div>
                <pre class="drawer-pre">${esc(row.sha256)}</pre>
              </div>`,
          });
        } catch (err) {
          showToast(err.message);
        }
      };
    });
  } else if (sub === "context") {
    const fb = document.getElementById("ctx-open-featured");
    if (fb) {
      fb.onclick = async () => {
        await runBusy(async () => {
          const ord = await api(`/api/orders/${encodeURIComponent(b.featured_order_id)}`);
          state.activeTaskId = null;
          state.activeOrder = ord;
          setUrlOrder(ord.id);
          switchTab("bounties");
        });
      };
    }
  }
}

/* =========================================================================
   STATE HELPERS & BOOTSTRAP
   ========================================================================= */

async function doOrderAction(action, extra = {}) {
  if (!state.activeOrder) return;
  await runBusy(async () => {
    const updated = await api(`/api/orders/${encodeURIComponent(state.activeOrder.id)}/action`, {
      method: "POST",
      body: { revision: state.activeOrder.revision, action, ...extra },
    });
    state.activeOrder = updated;
    if (state.activeTaskId) {
      const done = Boolean(updated.versions[updated.version]?.certificate || updated.closed);
      state.claimed[state.activeTaskId] = {
        status: done ? "done" : "claimed",
        earnedPts: done ? 70 : state.claimed[state.activeTaskId]?.earnedPts || 0,
        order: updated,
      };
    }
    await refreshBootstrapOrders();
  });
}

async function refreshBootstrapOrders() {
  try {
    const fresh = await api("/api/bootstrap");
    state.bootstrap.orders = fresh.orders;
    state.bootstrap.localnet_proofs = fresh.localnet_proofs;
    state.bootstrap.subnet_summary = fresh.subnet_summary;
    state.bootstrap.discovery_matrix = fresh.discovery_matrix;
    if (fresh.protocol_summary) state.bootstrap.protocol_summary = fresh.protocol_summary;
  } catch (_) {}
}

async function runBusy(fn) {
  state.busy = true;
  renderCurrentTab();
  try {
    await fn();
  } catch (e) {
    showToast(e.message);
  } finally {
    state.busy = false;
    renderCurrentTab();
  }
}

async function init() {
  applyChromeLang();

  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.onclick = () => {
      if (btn.dataset.tab === "market") state.selectedBenchmark = null;
      if (btn.dataset.tab === "bounties") { state.activeTaskId = null; state.activeOrder = null; }
      switchTab(btn.dataset.tab);
    };
  });

  document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
    btn.onclick = () => setLang(btn.dataset.langBtn);
  });

  const brand = document.getElementById("brand-home");
  const goHome = () => {
    state.selectedBenchmark = null;
    switchTab("market");
  };
  brand.onclick = goHome;
  brand.onkeydown = (ev) => {
    if (ev.key === "Enter" || ev.key === " ") {
      ev.preventDefault();
      goHome();
    }
  };

  // Global keyboard & drawer dismissal
  const drawer = document.getElementById("detail-drawer");
  if (drawer) {
    drawer.addEventListener("click", (ev) => {
      if (ev.target === drawer) closeDrawer();
    });
  }
  const drawerClose = document.getElementById("drawer-close");
  if (drawerClose) drawerClose.onclick = closeDrawer;

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      if (drawer && !drawer.classList.contains("hidden")) {
        ev.preventDefault();
        closeDrawer();
      } else {
        const toast = document.getElementById("toast-bar");
        if (toast && !toast.classList.contains("hidden")) {
          toast.classList.add("hidden");
        }
      }
    }
  });

  state.bootError = null;
  renderCurrentTab();

  try {
    state.bootstrap = await api("/api/bootstrap");
    if (state.bootstrap.protocol_summary && !state.protocol) {
      state.protocol = state.bootstrap.protocol_summary;
    }
    const initialOrder = new URLSearchParams(window.location.search).get("order");
    if (initialOrder) {
      try {
        state.activeOrder = await api(`/api/orders/${encodeURIComponent(initialOrder)}`);
        state.tab = "bounties";
        document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === "bounties"));
        document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === "view-bounties"));
      } catch (_) {
        setUrlOrder(null);
      }
    }
    renderCurrentTab();
  } catch (e) {
    state.bootError = e.message;
    renderCurrentTab();
    showToast(t(`初始化失败：${e.message}`, `Initialization failed: ${e.message}`));
  }
}

init();
