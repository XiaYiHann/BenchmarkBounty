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
  protoSub: "overview",   // "overview" | "security" | "sdk"
  protocol: null,
  protocolLoading: false,
  protocolError: null,
  protocolStageIdx: 0,
  copiedCmd: null,
  // Security & Economics sub-tab
  security: null,
  securityLoading: false,
  securityError: null,
  // Custom SDK Playground sub-tab
  specsCatalog: null,
  specsLoading: false,
  specsError: null,
  sdk: {
    selectedFile: null,
    editorText: "",
    seed: 0,
    running: false,
    sealing: false,
    result: null,
    error: null,
    rootFilter: "all",
    diffQuery: "",
  },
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
  showToast("");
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
  if (tab === "protocol") {
    if (!state.protocol && !state.protocolLoading) loadProtocol(false);
    if (state.protoSub === "security" && !state.security && !state.securityLoading) loadSecurity(false);
    if (state.protoSub === "sdk" && !state.specsCatalog && !state.specsLoading) loadSpecsCatalog(false);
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
            "Verifiable evaluation contracts for every AI workload — anyone can build, challenge, prove, and evaluate."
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
   TAB 3: SUBNET PROTOCOL, SECURITY SUITE & CUSTOM SDK PLAYGROUND
   ========================================================================= */

const EXTENDED_CLI_COMMANDS = [
  {
    id: "cli-spec",
    cmd: "python -m subnet --spec examples/specs/tool_call_json_audit.json",
    label_zh: "运行自定义 JSON 规范 4 进程审计",
    label_en: "Run declarative JSON AuditSpec (4-process)",
    note_zh: "零 eval/exec · 内置工具调用 JSON 规范",
    note_en: "Zero eval/exec · bundled LLM tool-call spec",
  },
  {
    id: "cli-adv",
    cmd: "python -m subnet.adversarial",
    label_zh: "执行安全与激励压测套件",
    label_en: "Run adversarial & economic stress suite",
    note_zh: "8/8 攻击拦截 · 超几何抽检 · 女巫上限",
    note_en: "8/8 attack checks · hypergeometric · Sybil cap",
  },
  {
    id: "cli-node",
    cmd: "python -m subnet.node miner --help",
    label_zh: "查看独立 TCP 矿工节点参数",
    label_en: "Inspect standalone TCP miner daemon CLI",
    note_zh: "多主机 HTTP 签名通信 · /healthz & /metrics",
    note_en: "Multi-host signed HTTP · /healthz & /metrics",
  },
];

const ATTACK_LABELS = {
  altered_salt: { zh: "篡改揭示 Salt", en: "Altered Reveal Salt" },
  payload_swap_frontrun: { zh: "提交后偷换反例抢跑", en: "Payload Swap / Front-Run" },
  replayed_commitment_cross_uid: { zh: "跨矿工重放承诺哈希", en: "Cross-UID Commitment Replay" },
  swapped_record_digest: { zh: "伪造记录 SHA-256 摘要", en: "Swapped Record Digest" },
  out_of_order_reveal: { zh: "越序提前揭示", en: "Out-of-Order Reveal" },
  phase_timestamp_overlap: { zh: "阶段时间戳重叠越权", en: "Phase Timestamp Overlap" },
  forged_draw_opening: { zh: "验证者伪造抽样随机源", en: "Forged Draw Opening" },
  http_nonce_replay: { zh: "HTTP 签名 Nonce 重放", en: "HTTP Nonce Replay" },
};

const OUTCOME_LABELS_ZH = {
  "Invalid opening": "无效揭示（承诺不匹配）",
  "rejected": "结算校验驳回",
  "Incomplete or reordered round": "轮次不完整或越序",
  "A phase was opened before its dependencies completed": "前置阶段尚未完成即开启",
  "Draw opening differs from precommitment": "抽样开标与预承诺不一致",
  "ReplayedRequest": "重放请求已被 Nonce 拦截",
};

const UID0_STATE_LABELS = {
  full_two_version_order: { zh: "完整双版本订单", en: "Full two-version order" },
  both_challengers_absent_or_censored: { zh: "双挑战者缺席/审查", en: "Both challengers absent" },
  clean_v2_renewal_standalone: { zh: "干净 v2 续审单", en: "Clean v2 renewal" },
  frozen_round_disagreement_or_dropout: { zh: "争议/掉线冻结轮", en: "Frozen round (disagree/drop)" },
  netuid8_pooled_window: { zh: "NetUID 8 合并窗口", en: "NetUID 8 pooled window" },
};

const EPISTEMIC_PROVEN_ZH = [
  "单审计者作弊 100% 触发全量向量不一致冻结",
  "双审计者合谋盲抽的精确超几何检测概率公式",
  "只要 ≥1 名诚实挑战者提交真实缺陷，双审计者合谋 100% 拦截",
  "提交-揭示、UID 绑定承诺、记录摘要、阶段时序与 Nonce 重放防护",
  "单根因赏金严格守恒（≤ 70/m 模拟分）且零跨根因泄漏",
  "3 槽位防刷上限（挑战者最多触发 6 次基准核对）并拒收第 4 条报告",
  "分歧与审计者掉线自动冻结（0 赔付、0 凭证、0 权重）",
  "多单合并权重归一化，防止小单拉高审计者权重占比",
];

const EPISTEMIC_OPEN_ZH = [
  "独立密钥与进程无法证明背后是不同真实自然人/经济主体（非抗女巫身份）",
  "在槽位 0 同时并列对阵 1 名诚实挑战者时，M 个女巫可瓜分该根因池的 M/(M+1)",
  "4 矿工全合谋（双审计合谋 + 零诚实挑战者）下，MATH-500 k=64 检测率 61.48%（95% 需 k=199，99% 需 k=303）",
  "当前代码保证金罚没率为 0% 且无声誉衰减（γ=1.0）",
  "当前原型在挑战者缺席时尚未将未赚取权重销毁至 UID 0",
  "2-of-2 审计一致优先保障安全性而非活性（1 名审计离线即冻结）",
  "纯 ASCII 位串审计负载在干净 v2 响应下于 130,739 行触及 131,072 字节上限",
  "尚未观测到真实主网/dTAO 排放收入或商业付费客户需求",
];

function exactHypergeomProb(n, d, k) {
  if (d <= 0 || k <= 0) return 0;
  if (d >= n || k > n - d) return 1;
  let escape = 1;
  for (let i = 0; i < k; i++) {
    escape *= (n - d - i) / (n - i);
  }
  return Math.max(0, Math.min(1, 1 - escape));
}

function formatTeamCount(atIssue, afterNotice) {
  if (atIssue !== afterNotice) {
    if (!isEn()) return `${atIssue} → ${afterNotice} 组`;
    return `${atIssue} → ${afterNotice} ${afterNotice === 1 ? "team" : "teams"}`;
  }
  if (!isEn()) return `${afterNotice} 组`;
  return `${afterNotice} ${afterNotice === 1 ? "team" : "teams"}`;
}

function byteLenUtf8(str) {
  try {
    return new TextEncoder().encode(str || "").length;
  } catch (_) {
    return (str || "").length;
  }
}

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

async function loadSecurity(force = false) {
  if (state.securityLoading && !force) return;
  state.securityLoading = true;
  state.securityError = null;
  if (state.tab === "protocol" && state.protoSub === "security") renderProtocol();
  try {
    state.security = await api("/api/security");
  } catch (e) {
    state.securityError = e.message;
  } finally {
    state.securityLoading = false;
    if (state.tab === "protocol" && state.protoSub === "security") renderProtocol();
  }
}

async function loadSpecsCatalog(force = false) {
  if (state.specsLoading && !force) return;
  state.specsLoading = true;
  state.specsError = null;
  if (state.tab === "protocol" && state.protoSub === "sdk") renderProtocol();
  try {
    const data = await api("/api/specs");
    state.specsCatalog = data.specs || [];
    if (!state.sdk.selectedFile && state.specsCatalog.length) {
      const first = state.specsCatalog[0];
      state.sdk.selectedFile = first.filename;
      state.sdk.editorText = first.raw_json;
    }
  } catch (e) {
    state.specsError = e.message;
  } finally {
    state.specsLoading = false;
    if (state.tab === "protocol" && state.protoSub === "sdk") renderProtocol();
  }
}

function renderProtoSubnav() {
  const cur = state.protoSub || "overview";
  const items = [
    { key: "overview", num: "01", zh: "协议与归档证据", en: "Overview & Proofs" },
    { key: "security", num: "02", zh: "安全与激励压测", en: "Security & Economics" },
    { key: "sdk", num: "03", zh: "自定义规范实验台", en: "Custom SDK Playground" },
  ];
  return `
    <div class="proto-subnav" role="tablist" aria-label="${t("协议子视图", "Protocol sections")}">
      ${items
        .map(
          (it) => `
        <button
          class="proto-subnav-btn ${cur === it.key ? "active" : ""}"
          role="tab"
          type="button"
          aria-selected="${cur === it.key ? "true" : "false"}"
          data-psub="${it.key}"
        >
          <span class="proto-subnav-num">${it.num}</span>
          <span>${t(it.zh, it.en)}</span>
        </button>`
        )
        .join("")}
    </div>`;
}

function bindProtoSubnav(root) {
  root.querySelectorAll("button[data-psub]").forEach((btn) => {
    btn.onclick = () => {
      const next = btn.dataset.psub;
      state.protoSub = next;
      if (next === "security" && !state.security && !state.securityLoading) loadSecurity(false);
      if (next === "sdk" && !state.specsCatalog && !state.specsLoading) loadSpecsCatalog(false);
      renderProtocol();
    };
  });
}

function renderProtocol() {
  const root = document.getElementById("view-protocol");
  if (!root) return;

  const sub = state.protoSub || "overview";
  const headTitles = {
    overview: {
      eyebrow: "BITTENSOR SUBNET ARCHITECTURE · /API/PROTOCOL",
      title: t("6 阶段协议流水线与归档验真", "6-Stage Protocol & Archived Proofs"),
      desc: t(
        "面向评委的只读全景视图：完整呈现 Benchmark Bounty 如何把评分审计变成可复现、可去重、可撤销的 Bittensor 子网流程。",
        "Read-only judge overview: how Benchmark Bounty turns benchmark auditing into a reproducible, deduplicated, revocable Bittensor subnet loop."
      ),
    },
    security: {
      eyebrow: "ADVERSARIAL SECURITY & ECONOMICS · /API/SECURITY",
      title: t("对抗安全证明与激励经济学压测", "Adversarial Security & Economic Stress Suite"),
      desc: t(
        "直接在真实结算、承诺揭示与账本代码上执行的确定性压测：量化盲抽检率、女巫上限与 UID-0 销毁效应。",
        "Deterministic stress tests run directly against real settlement, commit-reveal, and ledger code — quantifying detection bounds, Sybil caps, and UID-0 burn."
      ),
    },
    sdk: {
      eyebrow: "DECLARATIVE AUDITSPEC SDK · /API/SPECS",
      title: t("自定义规范实验台（实时签名审计）", "Custom AuditSpec SDK Playground"),
      desc: t(
        "选择内置规范或直接编辑 JSON 规则，在内存中执行真实的双向 SR25519 签名竞标与双路复核（零数据库写入）。",
        "Inspect or customize safe declarative JSON specs and run a real in-memory SR25519-signed dual-audit round (zero DB or chain writes)."
      ),
    },
  };
  const h = headTitles[sub];

  const headerHtml = `
    <div class="page-head" style="margin-bottom:14px">
      <div>
        <span class="eyebrow blue">${h.eyebrow}</span>
        <h1 class="page-title">${h.title}</h1>
        <p class="page-desc">${h.desc}</p>
      </div>
      <div class="row-wrap">
        <span class="pill pill-live"><span class="live-dot" aria-hidden="true"></span>${t("API 实时只读", "Live Read-Only API")}</span>
        ${
          sub === "overview"
            ? `<button class="btn btn-sm" id="proto-refresh" type="button" ${state.protocolLoading ? "disabled" : ""}>${state.protocolLoading ? t("刷新中…", "Refreshing…") : t("↻ 刷新 /api/protocol", "↻ Refresh /api/protocol")}</button>`
            : sub === "security"
              ? `<button class="btn btn-sm" id="sec-refresh" type="button" ${state.securityLoading ? "disabled" : ""}>${state.securityLoading ? t("压测中…", "Running…") : t("↻ 重新读取 /api/security", "↻ Refresh /api/security")}</button>`
              : `<button class="btn btn-sm" id="sdk-refresh" type="button" ${state.specsLoading ? "disabled" : ""}>${state.specsLoading ? t("加载中…", "Loading…") : t("↻ 刷新规范列表", "↻ Reload Specs")}</button>`
        }
      </div>
    </div>
    ${renderProtoSubnav()}`;

  if (sub === "security") {
    root.innerHTML = headerHtml + renderSecuritySubtab();
    bindProtoSubnav(root);
    bindSecurityEvents(root);
    return;
  }

  if (sub === "sdk") {
    root.innerHTML = headerHtml + renderSdkSubtab();
    bindProtoSubnav(root);
    bindSdkEvents(root);
    return;
  }

  if (state.protocolLoading && !state.protocol) {
    root.innerHTML = headerHtml + `
      <div class="state-panel">
        <div class="row-wrap"><span class="spinner"></span><span>${t("正在从 /api/protocol 读取归档协议摘要…", "Fetching archived protocol summary from /api/protocol…")}</span></div>
      </div>`;
    bindProtoSubnav(root);
    return;
  }

  if (state.protocolError && !state.protocol) {
    root.innerHTML = headerHtml + `
      <div class="state-panel error">
        <div>
          <strong>${t("无法加载协议摘要 (/api/protocol)", "Failed to load protocol summary (/api/protocol)")}</strong>
          <div class="muted">${esc(state.protocolError)}</div>
        </div>
        <button class="btn btn-primary btn-sm" id="proto-retry" type="button">${t("重新加载", "Retry")}</button>
      </div>`;
    bindProtoSubnav(root);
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
  const allCmds = [...(p.repro_commands || []), ...EXTENDED_CLI_COMMANDS];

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

  root.innerHTML = headerHtml + `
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
              const teamLabel = formatTeamCount(r.teams_at_issuance, r.teams_after_notice);
              return `<div class="quorum-row"><span class="mono" style="font-size:11px">${esc(r.task)}</span><span class="row-wrap" style="gap:5px;flex-wrap:nowrap"><span class="mono tiny" style="white-space:nowrap">${esc(teamLabel)}</span><span class="pill ${st.cls}" style="padding:1px 5px;font-size:10px;white-space:nowrap">${esc(loc(st))}</span></span></div>`;
            })
            .join("")}
        </div>
        <div class="row-between" style="flex-wrap:wrap;gap:8px;padding-top:6px;border-top:1px solid var(--border)">
          <span class="tiny">distinct_operators_proven: false</span>
          <button class="btn btn-sm" data-inspect-proof="quorum" type="button">${t("详情", "Proof")}</button>
        </div>
      </article>
    </div>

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

    <!-- ONE-CLICK REPRODUCTION COMMANDS (CORE + SDK + SECURITY + NODE) -->
    <div class="card">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow">${t("REPRODUCIBILITY · 本地 CPU 一键复现与新 SDK CLI", "REPRODUCIBILITY · CORE, SDK, SECURITY & NODE CLIS")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("复制命令即可独立核验", "Copy & Run Independently")}</h2>
        </div>
        <div class="row-wrap">
          <button class="btn btn-sm" id="proto-jump-sdk" type="button">${t("打开 SDK 实验台 →", "Open SDK Playground →")}</button>
          <button class="btn btn-sm" id="proto-jump-verify" type="button">${t("打开 4 进程实时验真 →", "Live 4-Process Runner →")}</button>
        </div>
      </div>
      <div class="repro-grid">
        ${allCmds
          .map((c) => {
            const copied = state.copiedCmd === c.id;
            return `
              <div class="repro-card">
                <div>
                  <div style="font-weight:700;font-size:13.5px;color:var(--text-1)">${esc(isEn() ? c.label_en : c.label_zh)}</div>
                  <div class="tiny" style="margin-top:3px">${esc(isEn() ? c.note_en : c.note_zh)}</div>
                </div>
                <div class="cmd-box">
                  <code title="${esc(c.cmd)}">$ ${esc(c.cmd)}</code>
                  <button class="btn btn-sm ${copied ? "btn-emerald" : ""}" data-copy-cmd="${esc(c.cmd)}" data-copy-id="${esc(c.id)}" type="button" aria-label="${t(`复制 ${c.cmd}`, `Copy ${c.cmd}`)}">${copied ? t("已复制 ✓", "Copied ✓") : t("复制", "Copy")}</button>
                </div>
              </div>`;
          })
          .join("")}
      </div>
    </div>
  `;

  bindProtoSubnav(root);
  document.getElementById("proto-refresh").onclick = () => loadProtocol(true);
  document.getElementById("proto-jump-verify").onclick = () => {
    state.verifySub = "subnet";
    switchTab("verify");
  };
  document.getElementById("proto-jump-sdk").onclick = () => {
    state.protoSub = "sdk";
    if (!state.specsCatalog && !state.specsLoading) loadSpecsCatalog(false);
    renderProtocol();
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

/* -------------------------------------------------------------------------
   SUB-TAB 2: SECURITY & ECONOMICS (/api/security)
   ------------------------------------------------------------------------- */

function renderSpotCheckSvg(mathRegime, infraRegime) {
  const mathN = mathRegime.n || 5709;
  const mathD = mathRegime.d || 84;
  const infraN = infraRegime.n || 128;
  const infraD = infraRegime.d || 65;
  const bars = [
    { label: "MATH-500", sub: "k = 64", prob: exactHypergeomProb(mathN, mathD, 64), color: "#4D7CFF", note: "Current default" },
    { label: "MATH-500", sub: "k = 199", prob: exactHypergeomProb(mathN, mathD, 199), color: "#7098FF", note: "95% target" },
    { label: "MATH-500", sub: "k = 303", prob: exactHypergeomProb(mathN, mathD, 303), color: "#34D399", note: "99% target" },
    { label: "Infra", sub: "k = 64", prob: exactHypergeomProb(infraN, infraD, 64), color: "#34D399", note: "Pigeonhole" },
  ];

  // Curve points for MATH-500 P(detect) across k in [0..340]
  const w = 620;
  const h = 244;
  const padL = 48;
  const padR = 24;
  const padT = 28;
  const padB = 46;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;
  const maxK = 320;
  const xForK = (k) => padL + (Math.min(k, maxK) / maxK) * plotW;
  const yForP = (p) => padT + (1 - p) * plotH;

  const curvePts = [];
  for (let k = 0; k <= maxK; k += 8) {
    curvePts.push(`${xForK(k).toFixed(1)},${yForP(exactHypergeomProb(mathN, mathD, k)).toFixed(1)}`);
  }
  const mathMarkers = [
    { k: 64, p: exactHypergeomProb(mathN, mathD, 64), lbl: `k=64 (${(exactHypergeomProb(mathN, mathD, 64) * 100).toFixed(1)}%)`, col: "#4D7CFF", dy: 18, dx: 8 },
    { k: 199, p: exactHypergeomProb(mathN, mathD, 199), lbl: `k=199 (${(exactHypergeomProb(mathN, mathD, 199) * 100).toFixed(1)}%)`, col: "#FBBF24", dy: 24, dx: -24 },
    { k: 303, p: exactHypergeomProb(mathN, mathD, 303), lbl: `k=303 (${(exactHypergeomProb(mathN, mathD, 303) * 100).toFixed(1)}%)`, col: "#34D399", dy: -11, dx: -82 },
  ];
  const areaPath = `M ${xForK(0).toFixed(1)},${yForP(0).toFixed(1)} L ${curvePts.join(" L ")} L ${xForK(maxK).toFixed(1)},${yForP(0).toFixed(1)} Z`;

  return `
    <div class="svg-plot-wrap">
      <svg viewBox="0 0 ${w} ${h}" class="spot-svg" role="img" aria-label="${t("超几何盲抽检率曲线", "Exact hypergeometric detection curve")}">
        <title>${t("MATH-500 与 Infra 盲抽检检测概率曲线", "Exact hypergeometric detection probability curve for MATH-500 and Infra")}</title>
        ${[0, 0.25, 0.5, 0.75, 1]
          .map(
            (tick) => `
          <line x1="${padL}" y1="${yForP(tick).toFixed(1)}" x2="${w - padR}" y2="${yForP(tick).toFixed(1)}" stroke="#283344" stroke-dasharray="${tick === 0.95 ? "4 3" : "2 3"}" />
          <text x="${padL - 8}" y="${(yForP(tick) + 3.5).toFixed(1)}" fill="#94A3B8" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" text-anchor="end">${Math.round(tick * 100)}%</text>`
          )
          .join("")}
        <line x1="${padL}" y1="${yForP(0.95).toFixed(1)}" x2="${w - padR}" y2="${yForP(0.95).toFixed(1)}" stroke="#FBBF24" stroke-width="1" stroke-dasharray="4 4" opacity="0.65" />
        <path d="${areaPath}" fill="rgba(77, 124, 255, 0.14)" />
        <polyline fill="none" stroke="#4D7CFF" stroke-width="2.4" points="${curvePts.join(" ")}" />
        <line x1="${xForK(64).toFixed(1)}" y1="${yForP(1).toFixed(1)}" x2="${xForK(64).toFixed(1)}" y2="${yForP(0).toFixed(1)}" stroke="#34D399" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.55" />
        <circle cx="${xForK(64).toFixed(1)}" cy="${yForP(1).toFixed(1)}" r="5" fill="#34D399" stroke="#070A10" stroke-width="1.5" />
        <text x="${(xForK(64) + 8).toFixed(1)}" y="${(yForP(1) + 4).toFixed(1)}" fill="#34D399" font-size="10" font-weight="700" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">Infra N=128, d=65, k=64 → 100.0%</text>
        ${mathMarkers
          .map(
            (m) => `
          <circle cx="${xForK(m.k).toFixed(1)}" cy="${yForP(m.p).toFixed(1)}" r="4.5" fill="${m.col}" stroke="#070A10" stroke-width="1.5" />
          <text x="${(xForK(m.k) + m.dx).toFixed(1)}" y="${(yForP(m.p) + m.dy).toFixed(1)}" fill="${m.col}" font-size="10" font-weight="700" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">${m.lbl}</text>`
          )
          .join("")}
        ${[0, 64, 128, 199, 256, 303]
          .map(
            (k) => `
          <line x1="${xForK(k).toFixed(1)}" y1="${yForP(0).toFixed(1)}" x2="${xForK(k).toFixed(1)}" y2="${(yForP(0) + 5).toFixed(1)}" stroke="#37455B" />
          <text x="${xForK(k).toFixed(1)}" y="${(yForP(0) + 18).toFixed(1)}" fill="#94A3B8" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" text-anchor="middle">${k}</text>`
          )
          .join("")}
        <text x="${padL + plotW / 2}" y="${h - 10}" fill="#CBD5E1" font-size="10.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" text-anchor="middle">${t("随机抽检样本量 k（无放回抽样 · MATH-500 N=5,709, d=84）", "Sample size k without replacement (MATH-500 N=5,709, d=84)")}</text>
      </svg>
    </div>
    <div class="bar-mini-grid">
      ${bars
        .map(
          (b) => `
        <div class="bar-mini-card">
          <div class="tiny" style="white-space:nowrap">${esc(b.label)}</div>
          <div class="row-between" style="margin-top:2px;gap:4px"><span class="mono tiny" style="color:var(--text-3);white-space:nowrap">${esc(b.sub)}</span><strong class="mono" style="color:${b.color};font-size:12.5px;white-space:nowrap">${(b.prob * 100).toFixed(2)}%</strong></div>
          <div class="bar-track" style="height:5px;margin-top:5px"><div class="bar-fill" style="width:${(b.prob * 100).toFixed(2)}%;background:${b.color}"></div></div>
        </div>`
        )
        .join("")}
    </div>`;
}

function renderSecuritySubtab() {
  if (state.securityLoading && !state.security) {
    return `
      <div class="state-panel">
        <div class="row-wrap"><span class="spinner"></span><span>${t("正在对真实协议代码运行确定性安全与经济压测（首次约 2–3 秒）…", "Running deterministic adversarial & economic suite against real protocol code (~2–3s first load)…")}</span></div>
      </div>`;
  }
  if (state.securityError && !state.security) {
    return `
      <div class="state-panel error">
        <div>
          <strong>${t("无法加载安全压测报告 (/api/security)", "Failed to load security report (/api/security)")}</strong>
          <div class="muted">${esc(state.securityError)}</div>
        </div>
        <button class="btn btn-primary btn-sm" id="sec-retry" type="button">${t("重试", "Retry")}</button>
      </div>`;
  }
  const rep = state.security;
  if (!rep) return `<div class="state-panel"><div class="row-wrap"><span class="spinner"></span><span>${t("正在加载 /api/security…", "Loading /api/security…")}</span></div></div>`;

  const s1 = rep.spot_check_bounds || {};
  const single = s1.single_dishonest_auditor || {};
  const dual = s1.dual_colluding_auditors || {};
  const mathDual = dual.math_blind_spot_check_no_challenger || {};
  const infraDual = dual.infra_blind_spot_check || {};
  const mathChal = dual.math_with_single_honest_challenger || {};

  const s2 = rep.commit_reveal_integrity || {};
  const s3 = rep.sybil_invariance || {};
  const soloM1 = s3.solo_sybil_scaling?.single_cause_m1 || [];
  const dilM1 = s3.tie_split_dilution_vs_one_honest?.single_cause_m1 || [];
  const s5 = rep.liveness_and_economics || {};
  const uid0Scenarios = s5.uid0_unearned_weight_burn?.scenarios || [];
  const absentScenario = uid0Scenarios.find((x) => x.state === "both_challengers_absent_or_censored");
  const inflationFactor = absentScenario?.auditor_weight_inflation_without_prop_burn || 3.3333;
  const reserveRows = (s5.reaudit_reserve_sustainability || []).slice(0, 6);
  const ds = s5.denominator_separation || {};
  const ep = rep.epistemic_boundaries || {};
  const provenList = isEn() ? (ep.proven_in_code || []) : EPISTEMIC_PROVEN_ZH;
  const openList = isEn() ? (ep.open_assumptions_and_limitations || []) : EPISTEMIC_OPEN_ZH;

  return `
    <div class="honest-banner">
      <div>
        <strong>${t("DETERMINISTIC PROTOCOL SUITE · 模拟积分 ≠ 主网代币", "DETERMINISTIC PROTOCOL SUITE · SIMULATED POINTS ≠ MAINNET TAO")}</strong>
        <span style="margin-left:8px">${t(
          "全部攻击拦截与分账实验直接在 subnet.market / tasks / exchange / transport 代码上运行；买方积分与 Bittensor 排放严格分账。",
          "Every attack check and settlement run executes directly on subnet.market, tasks, exchange, and transport. Customer points and Bittensor emissions stay in strictly separate denominators."
        )}</span>
      </div>
      <button class="hash-copy-btn" data-copy-raw="${esc(rep.report_sha256 || "")}" data-copy-id="sec-sha" type="button" title="${esc(rep.report_sha256 || "")}">SHA-256: ${esc(shortHash(rep.report_sha256, 8, 6))} ⧉</button>
    </div>

    <div class="hero-kpi-grid">
      <div class="hero-kpi-card" style="--stagger:0">
        <div class="hero-kpi-val mono">${s2.attacks_blocked} / <span class="accent">${s2.total_attacks}</span></div>
        <div class="hero-kpi-label">${t("承诺揭示与鉴权攻击拦截", "Commit-Reveal & Auth Blocked")}</div>
        <div class="hero-kpi-sub">${t("全部攻击收益 = 0.00 pts", "Attacker payout = 0.00 pts")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:1">
        <div class="hero-kpi-val mono">${single.caught_cases} / <span class="accent">${single.total_cases}</span></div>
        <div class="hero-kpi-label">${t("单审计者作弊拦截率", "Single Dishonest Auditor Caught")}</div>
        <div class="hero-kpi-sub">${t("100% 全量向量不一致冻结", "100% full-vector mismatch freeze")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:2">
        <div class="hero-kpi-val mono">70.0 <span class="tiny">pts</span></div>
        <div class="hero-kpi-label">${t("单根因女巫封顶池", "Sybil-Capped Root Pool")}</div>
        <div class="hero-kpi-sub">${t("M=1..16 恒定封顶 · 收益 1/M 稀释", "Flat for M=1..16 · 1/M ROI decay")}</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:3">
        <div class="hero-kpi-val mono">${Number(inflationFactor).toFixed(2)}×</div>
        <div class="hero-kpi-label">${t("UID-0 销毁防止审计通胀", "Auditor Inflation Prevented")}</div>
        <div class="hero-kpi-sub">${t("挑战者缺席时销毁 70% 未赚取权重", "Burns 70% unearned weight to UID 0")}</div>
      </div>
    </div>

    <!-- 8/8 ATTACK MATRIX -->
    <div class="card card-glow" style="margin-bottom:18px">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow emerald">${t("COMMIT-REVEAL & CRYPTO INTEGRITY · 8/8 真实拦截", "COMMIT-REVEAL & CRYPTO INTEGRITY · 8/8 BLOCKED")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("8 类协议级密码学攻击矩阵", "Protocol-Level Cryptographic Attack Matrix")}</h2>
        </div>
        <span class="pill pill-live">${t("全部攻击收益 0.00 pts", "All Attacker Payouts 0.00 pts")}</span>
      </div>
      <div class="attack-grid">
        ${(s2.cases || [])
          .map((c) => {
            const nameObj = ATTACK_LABELS[c.attack];
            const title = nameObj ? loc(nameObj) : c.attack;
            const outcome = isEn() ? c.outcome : (OUTCOME_LABELS_ZH[c.outcome] || c.outcome);
            return `
              <article class="attack-card">
                <div class="row-between" style="gap:6px">
                  <span class="pill pill-live" style="font-size:10px;padding:2px 6px">${c.blocked ? "BLOCKED" : "OPEN"} · ${Number(c.attacker_payout_points).toFixed(2)} pts</span>
                  <span class="tiny">UID ${esc(c.target_uid)}</span>
                </div>
                <div style="font-weight:750;font-size:13.5px;color:var(--text-1)">${esc(title)}</div>
                <div class="mono tiny" style="color:var(--blue-strong)">${esc(c.attack)}</div>
                <div class="tiny" style="color:var(--text-2)">${esc(outcome)}</div>
                <div class="tiny" style="border-top:1px solid var(--border);padding-top:5px">${esc(c.enforced_by)}</div>
              </article>`;
          })
          .join("")}
      </div>
    </div>

    <!-- BLIND SPOT-CHECK CURVE -->
    <div class="card" style="margin-bottom:18px">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow blue">${t("HYPERGEOMETRIC DETECTION BOUNDS · 盲抽检与合谋检测", "HYPERGEOMETRIC DETECTION BOUNDS · LAZY AUDITOR CATCH")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("双审计者合谋盲抽检率：MATH-500 与 Infra 对比", "Blind Spot-Check Detection Curve: MATH-500 vs Infra")}</h2>
        </div>
        <span class="pill pill-muted">P = 1 − C(N−d, k) / C(N, k)</span>
      </div>
      <div class="sec-split-grid">
        <div>${renderSpotCheckSvg(mathDual, infraDual)}</div>
        <div class="stack-sm">
          <div class="code-well pass">
            <div class="code-label"><span>${t("单审计者作弊 / 敷衍", "Single Dishonest Auditor")}</span><span class="pill pill-live">100.0%</span></div>
            <div class="mono" style="font-size:18px;font-weight:800;color:var(--emerald)">${single.caught_cases} / ${single.total_cases} ${t("全拦截", "caught")}</div>
            <div class="tiny" style="margin-top:4px">${t("诚实第二审计者通过全量向量比对 100% 冻结（含 1-bit 隐蔽篡改）", "Honest peer catches rubber-stamping & 1-bit flips via full-vector mismatch freeze.")}</div>
          </div>
          <div class="code-well pass">
            <div class="code-label"><span>${t("双合谋 · Infra (N=128, d=65, k=64)", "Dual Collude · Infra (N=128, d=65, k=64)")}</span><span class="pill pill-live">100.0%</span></div>
            <div class="mono" style="font-size:15px;font-weight:700">${infraDual.caught} / ${infraDual.trials} ${t("实验拦截", "trials caught")}</div>
            <div class="tiny" style="margin-top:3px">${t("鸽巢原理保证：N − d = 63 < k = 64", "Pigeonhole guarantee: N − d = 63 < k = 64.")}</div>
          </div>
          <div class="code-well">
            <div class="code-label"><span>${t("双合谋 · MATH-500 无挑战者", "Dual Collude · MATH-500 (0 challengers)")}</span><span class="pill pill-amber">${(Number(mathDual.exact_rate || 0) * 100).toFixed(2)}%</span></div>
            <div class="mono" style="font-size:14px;font-weight:700">${mathDual.caught} / ${mathDual.trials} (${(Number(mathDual.empirical_rate || 0) * 100).toFixed(1)}% ${t("实测", "emp")} vs ${(Number(mathDual.exact_rate || 0) * 100).toFixed(2)}% ${t("精确", "exact")})</div>
            <div class="tiny" style="margin-top:3px">${t(`95% 需 k=${mathDual.k_for_95pct}，99% 需 k=${mathDual.k_for_99pct}`, `k=${mathDual.k_for_95pct} for 95%, k=${mathDual.k_for_99pct} for 99%.`)}</div>
          </div>
          <div class="code-well pass">
            <div class="code-label"><span>${t("双合谋 · MATH-500 + 1 诚实挑战者", "Dual Collude · MATH-500 + 1 honest challenger")}</span><span class="pill pill-live">100.0%</span></div>
            <div class="mono" style="font-size:14px;font-weight:700;color:var(--emerald)">${mathChal.caught} / ${mathChal.trials} ${t("全拦截", "caught")}</div>
            <div class="tiny" style="margin-top:3px">${t("验证者必复算 disputed ∪ challenged ∪ samples", "Validator always recomputes disputed ∪ challenged ∪ samples.")}</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SYBIL CAP INVARIANCE & AFFINE UID-0 BURN -->
    <div class="grid-2" style="margin-bottom:18px">
      <div class="card">
        <span class="eyebrow blue">${t("SYBIL INVARIANCE · 根因池恒定 70.0 pts", "SYBIL INVARIANCE · FLAT 70.0 PTS CAP")}</span>
        <h2 class="sec-title" style="margin-top:4px">${t("女巫扩量无法扩大总赏金池", "Sybil Identities Cannot Expand Root Payout")}</h2>
        <p class="muted" style="margin:4px 0 12px">${t(
          "当 M 个女巫攻击同一根因（m=1，配额 70.0 pts），总赔付严格恒定，单个女巫 ROI 按 1/M 衰减；但若与 1 名诚实者同槽位并列，联盟份额升至 M/(M+1)。",
          "Scaling M Sybils on one root cause (m=1, quota 70.0 pts) leaves total payout strictly flat while per-Sybil ROI drops 1/M. Simultaneous slot-0 ties against 1 honest challenger dilute the honest share to 1/(M+1)."
        )}</p>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th class="num">M</th>
                <th class="num">${t("总池", "Total Pool")}</th>
                <th class="num">${t("单女巫", "Per-Sybil")}</th>
                <th>${t("ROI (1/M)", "ROI (1/M)")}</th>
                <th class="num">${t("并列联盟", "Tie Coalition")}</th>
              </tr>
            </thead>
            <tbody>
              ${soloM1
                .map((row, idx) => {
                  const dil = dilM1[idx] || {};
                  return `
                    <tr>
                      <td class="num"><strong>${row.sybil_identities}</strong></td>
                      <td class="num" style="color:var(--emerald);font-weight:700">${Number(row.total_root_payout_points).toFixed(1)} pts</td>
                      <td class="num">${Number(row.mean_payout_per_sybil_points).toFixed(2)}</td>
                      <td style="min-width:95px">
                        <div class="row-between"><span class="tiny">${(row.per_sybil_roi_ratio * 100).toFixed(1)}%</span></div>
                        <div class="bar-track" style="height:5px;margin-top:3px"><div class="bar-fill" style="width:${(row.per_sybil_roi_ratio * 100).toFixed(1)}%"></div></div>
                      </td>
                      <td class="num tiny" style="color:var(--amber)">${dil.sybil_coalition_share != null ? `${(dil.sybil_coalition_share * 100).toFixed(1)}%` : "—"}</td>
                    </tr>`;
                })
                .join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <span class="eyebrow amber">${t("AFFINE-STYLE UID-0 BURN · 推荐主网治理策略", "AFFINE-STYLE UID-0 BURN · RECOMMENDED POLICY")}</span>
        <h2 class="sec-title" style="margin-top:4px">${t("销毁未赚取权重防止审计占比膨胀", "Burn Unearned Weight to Prevent Inflation")}</h2>
        <p class="muted" style="margin:4px 0 12px">${t(
          "当前原型在冻结轮不设权、在退款轮按已付矿工归一化；采用比例销毁至 UID 0 后，可阻断挑战者缺席导致的 3.33× 审计权重膨胀。",
          "Current code emits no weights on FrozenRound and normalizes over paid miners only. Proportional UID-0 burn prevents 3.33× auditor weight inflation when challengers drop out."
        )}</p>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th>${t("状态", "State")}</th>
                <th class="num">${t("现行审计", "Curr Aud")}</th>
                <th class="num">${t("UID-0 销毁", "UID-0 Burn")}</th>
                <th class="num">${t("膨胀倍数", "Inflation")}</th>
              </tr>
            </thead>
            <tbody>
              ${uid0Scenarios
                .map((sc) => {
                  const lbl = UID0_STATE_LABELS[sc.state];
                  const currAud = Number(sc.current_prototype_weights?.["3"] || 0) * 100;
                  const burnPct = Number(sc.uid0_burn_fraction_proportional || 0) * 100;
                  const infl = sc.auditor_weight_inflation_without_prop_burn;
                  return `
                    <tr>
                      <td style="font-size:12px">${esc(lbl ? loc(lbl) : sc.state)}</td>
                      <td class="num">${currAud.toFixed(1)}%</td>
                      <td class="num" style="color:${burnPct >= 70 ? "var(--amber)" : "var(--text-2)"};font-weight:700">${burnPct.toFixed(1)}%</td>
                      <td class="num" style="color:${infl && infl > 2 ? "var(--rose)" : "var(--text-2)"};font-weight:700">${infl != null ? `${Number(infl).toFixed(2)}×` : "n/a"}</td>
                    </tr>`;
                })
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- RESERVE BREAKEVEN & SEPARATE DENOMINATORS -->
    <div class="card" style="margin-bottom:18px">
      <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
        <div>
          <span class="eyebrow">${t("USAGE-FUNDED RESERVE & DENOMINATOR SEPARATION", "USAGE-FUNDED RESERVE & DENOMINATOR SEPARATION")}</span>
          <h2 class="sec-title" style="margin-top:4px">${t("按用量资助复审储备的盈亏平衡表", "Re-Audit Reserve Breakeven (Strict Denominator Separation)")}</h2>
        </div>
        <span class="pill pill-muted">${t("买方积分 ≠ 矿工权重 ≠ 排放占比", "Buyer Pts ≠ Miner Weights ≠ Emissions")}</span>
      </div>
      <div class="grid-3" style="margin-bottom:12px">
        <div class="code-well" style="padding:10px 12px">
          <div class="tiny">${t("买方计价单位", "Customer Accounting Unit")}</div>
          <div class="mono" style="font-weight:700;font-size:13px">${esc(ds.customer_accounting_unit || "simulated points")}</div>
        </div>
        <div class="code-well" style="padding:10px 12px">
          <div class="tiny">${t("本地 NetUID 8 实测池比例", "Observed Localnet NetUID 8 Split")}</div>
          <div class="mono" style="font-weight:700;font-size:13px">${((ds.observed_localnet_netuid8?.miner_pool_fraction_of_total_emission || 0.5) * 100).toFixed(1)}% ${t("矿工", "miners")} / ${((ds.observed_localnet_netuid8?.validator_fraction_of_total_emission || 0.5) * 100).toFixed(1)}% ${t("验证", "val")}</div>
        </div>
        <div class="code-well" style="padding:10px 12px">
          <div class="tiny">${t("dTAO 参考比例（非实测主网）", "Reference dTAO (Not Observed Mainnet)")}</div>
          <div class="mono" style="font-weight:700;font-size:13px">41% ${t("矿", "M")} / 41% ${t("验", "V")} / 18% ${t("主", "O")}</div>
        </div>
      </div>
      <div class="table-scroll">
        <table class="data-table">
          <thead>
            <tr>
              <th class="num">${t("单价 (pts)", "Fee (pts)")}</th>
              <th class="num">${t("储备率", "Reserve%")}</th>
              <th class="num">${t("复审托管", "Escrow")}</th>
              <th class="num">${t("解锁买单数", "Unlock Evals")}</th>
              <th class="num">${t("净成本(干净)", "Net Clean Evals")}</th>
              <th class="num">${t("净成本(缺陷)", "Net Defect Evals")}</th>
            </tr>
          </thead>
          <tbody>
            ${reserveRows
              .map(
                (r) => `
              <tr style="${r.is_current_exchange_default ? "background:var(--surface-2);font-weight:700" : ""}">
                <td class="num">${r.eval_fee_points.toFixed(1)}${r.is_current_exchange_default ? ` <span class="pill pill-blue" style="padding:0 5px;font-size:9.5px">${t("默认", "default")}</span>` : ""}</td>
                <td class="num">${(r.reserve_rate * 100).toFixed(0)}%</td>
                <td class="num">${r.review_escrow_budget_points.toFixed(1)}</td>
                <td class="num">${r.evals_to_unlock_first_reaudit}</td>
                <td class="num" style="color:var(--emerald)">${r.steady_state_evals_per_clean_reaudit.toFixed(2)}</td>
                <td class="num" style="color:var(--amber)">${r.steady_state_evals_per_defective_reaudit.toFixed(2)}</td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>

    <!-- HONEST EPISTEMIC BOUNDARY BANNER -->
    <div class="card epistemic-card">
      <div class="sec-title" style="margin:0 0 10px">${t("诚实认知边界：代码已证明 vs 仍待现实验证", "Honest Epistemic Boundaries: Proven in Code vs Open Assumptions")}</div>
      <div class="grid-2">
        <div class="code-well pass">
          <div class="code-label"><span>${t("代码已实证不变量", "PROVEN IN CODE")}</span><span class="pill pill-live">${provenList.length}</span></div>
          <ul class="epistemic-list">
            ${provenList.map((item) => `<li>${esc(item)}</li>`).join("")}
          </ul>
        </div>
        <div class="code-well" style="border-color:rgba(251,191,36,0.38);background:var(--amber-bg)">
          <div class="code-label"><span>${t("开放假设与局限", "OPEN ASSUMPTIONS & LIMITATIONS")}</span><span class="pill pill-amber">${openList.length}</span></div>
          <ul class="epistemic-list">
            ${openList.map((item) => `<li>${esc(item)}</li>`).join("")}
          </ul>
        </div>
      </div>
    </div>
  `;
}

function bindSecurityEvents(root) {
  const ref = document.getElementById("sec-refresh");
  if (ref) ref.onclick = () => loadSecurity(true);
  const ret = document.getElementById("sec-retry");
  if (ret) ret.onclick = () => loadSecurity(true);
  root.querySelectorAll("button[data-copy-raw]").forEach((btn) => {
    btn.onclick = () => copyText(btn.dataset.copyRaw, btn.dataset.copyId, "hash");
  });
}

/* -------------------------------------------------------------------------
   SUB-TAB 3: CUSTOM SDK PLAYGROUND (/api/specs, /api/specs/seal, /api/specs/run)
   ------------------------------------------------------------------------- */

function formatSpecFieldSummary(fields) {
  if (!fields || typeof fields !== "object") return "—";
  if ("output" in fields && "reference" in fields) {
    return `${fields.tool ? `[${fields.tool}] ` : ""}${String(fields.output)} vs ${String(fields.reference)}`;
  }
  if ("tokens" in fields && "queue_us" in fields && "prefill_us" in fields && "decode_us" in fields) {
    const total = Number(fields.queue_us) + Number(fields.prefill_us) + Number(fields.decode_us);
    return `tok ${fields.tokens}/${fields.required_tokens ?? "?"} · ${total}/${fields.deadline_us}µs`;
  }
  const s = JSON.stringify(fields);
  return s.length > 96 ? `${s.slice(0, 93)}…` : s;
}

function renderSdkSubtab() {
  if (state.specsLoading && !state.specsCatalog) {
    return `
      <div class="state-panel">
        <div class="row-wrap"><span class="spinner"></span><span>${t("正在从 /api/specs 加载内置规范…", "Loading bundled specs from /api/specs…")}</span></div>
      </div>`;
  }
  if (state.specsError && !state.specsCatalog) {
    return `
      <div class="state-panel error">
        <div>
          <strong>${t("无法加载规范目录 (/api/specs)", "Failed to load specs catalog (/api/specs)")}</strong>
          <div class="muted">${esc(state.specsError)}</div>
        </div>
        <button class="btn btn-primary btn-sm" id="sdk-retry" type="button">${t("重试", "Retry")}</button>
      </div>`;
  }
  const list = state.specsCatalog || [];
  const sk = state.sdk;
  const activePreset = list.find((s) => s.filename === sk.selectedFile) || list[0];
  const bytes = byteLenUtf8(sk.editorText);
  const overCap = bytes > 64 * 1024;
  const res = sk.result;

  const filteredDiffs = res
    ? (res.diff_rows || []).filter((r) => {
        if (sk.rootFilter !== "all" && r.root_cause !== sk.rootFilter) return false;
        const q = sk.diffQuery.trim().toLowerCase();
        if (!q) return true;
        return `${r.id} ${r.root_cause} ${JSON.stringify(r.fields)}`.toLowerCase().includes(q);
      })
    : [];

  let resultHtml = "";
  if (!res) {
    resultHtml = `
      <div class="card sdk-empty-card">
        <span class="eyebrow">${t("LIVE SIGNED ROUND · 内存执行", "LIVE SIGNED ROUND · IN-MEMORY")}</span>
        <h3 class="sec-title" style="margin-top:6px">${t("等待运行自定义规范审计", "Ready to Execute Signed Audit")}</h3>
        <p class="muted" style="margin:4px 0 0">${t(
          "点击左侧「运行实时签名审计 →」，系统会严格校验 JSON（禁 eval/exec、≤64 KB、SHA-256 摘要一致），并用 4 个新鲜 SR25519 密钥完成 Commit → Reveal → Dual Audit → Spot-Check → Settle，不写入任何数据库或链。",
          "Click Run Live Signed Audit → to strictly validate your JSON spec (zero eval/exec, ≤64 KB, verified SHA-256 digest) and execute a real in-memory SR25519-signed Commit → Reveal → Dual Audit → Spot-Check → Settle round with zero DB or chain writes."
        )}</p>
      </div>`;
  } else {
    const paid = res.simulated_points || {};
    const totalBudget = 100;
    const actors = [
      { uid: "1", actor: "Nova", cls: "seg-bounty", role: t("挑战矿工", "Challenger") },
      { uid: "2", actor: "Atlas", cls: "seg-bounty-2", role: t("挑战矿工", "Challenger") },
      { uid: "3", actor: "Iris", cls: "seg-audit-1", role: t("独立复核", "Auditor") },
      { uid: "4", actor: "Orion", cls: "seg-audit-2", role: t("独立复核", "Auditor") },
    ];
    const uniqueRoots = Array.from(new Set((res.diff_rows || []).map((r) => r.root_cause)));

    resultHtml = `
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:8px;margin-bottom:10px">
          <div>
            <span class="eyebrow emerald">${t("VERIFIED BY SUBNET.MARKET.VERIFY_MARKET", "VERIFIED BY SUBNET.MARKET.VERIFY_MARKET")}</span>
            <h3 class="sec-title" style="margin:4px 0 0">${esc(res.spec_id)} · ${res.record_count} ${t("条记录", "rows")}</h3>
          </div>
          <span class="pill ${res.certificate_status === "issued_at_snapshot" ? "pill-live" : "pill-amber"}">${esc(res.certificate_status)}</span>
        </div>

        <div class="row-wrap" style="margin-bottom:12px">
          <button class="hash-copy-btn" data-copy-raw="${esc(res.spec_digest)}" data-copy-id="sdk-dig" type="button" title="${esc(res.spec_digest)}">digest: ${esc(shortHash(res.spec_digest, 12, 8))} ⧉</button>
          <span class="pill pill-muted">${res.elapsed_ms} ms</span>
          <span class="pill pill-muted">${res.verified_exchanges} ${t("次验签交换", "signed exchanges")}</span>
        </div>

        <div class="sdk-kpi-row">
          <div class="code-well" style="padding:10px 12px">
            <div class="tiny">${t("v1 → v2 差异", "v1 → v2 Diffs")}</div>
            <div class="mono" style="font-size:20px;font-weight:800">${res.changes.length === 2 ? `${res.changes[0]} → <span style="color:var(--emerald)">${res.changes[1]}</span>` : res.changes[0]}</div>
          </div>
          <div class="code-well" style="padding:10px 12px">
            <div class="tiny">${t("验证者复算", "Recomputed")}</div>
            <div class="mono" style="font-size:20px;font-weight:800">${res.recomputed.join(" / ")}</div>
          </div>
          <div class="code-well" style="padding:10px 12px">
            <div class="tiny">${t("确认根因", "Roots Found")}</div>
            <div class="mono" style="font-size:20px;font-weight:800;color:var(--blue)">${(res.root_causes_found || []).length}</div>
          </div>
          <div class="code-well" style="padding:10px 12px">
            <div class="tiny">${t("退回预算", "Refund")}</div>
            <div class="mono" style="font-size:20px;font-weight:800">${Number(res.refund || 0).toFixed(1)}</div>
          </div>
        </div>

        <div style="margin:12px 0">
          <div class="tiny" style="margin-bottom:4px">${t("4 矿工模拟积分分配（70 / 30 规则）", "4-Miner Simulated Split (70 / 30 Rule)")}</div>
          <div class="split-bar" style="margin:4px 0 8px">
            ${actors
              .map((a) => {
                const amt = Number(paid[a.uid] || 0);
                const w = (amt / totalBudget) * 100;
                return w > 0 ? `<div class="split-seg ${a.cls}" style="width:${w.toFixed(2)}%">${w >= 11 ? `${a.actor} ${amt}` : ""}</div>` : "";
              })
              .join("")}
            ${res.refund > 0 ? `<div class="split-seg seg-refund" style="width:${((res.refund / totalBudget) * 100).toFixed(2)}%">${res.refund >= 12 ? `${t("退回", "Refund")} ${res.refund}` : ""}</div>` : ""}
          </div>
          <div class="grid-4" style="gap:8px">
            ${actors
              .map((a) => {
                const amt = Number(paid[a.uid] || 0);
                return `
                  <div class="proc-card ${amt > 0 ? "winner" : ""}" style="padding:9px 10px">
                    <div class="row-between"><strong style="font-size:12px">${a.actor}</strong><span class="tiny">UID ${a.uid}</span></div>
                    <div class="tiny">${a.role}</div>
                    <div class="mono" style="font-weight:800;font-size:14px;color:${amt > 0 ? "var(--emerald)" : "var(--text-3)"}">${amt.toFixed(1)} pts</div>
                  </div>`;
              })
              .join("")}
          </div>
        </div>

        <div style="margin-top:12px">
          <div class="row-between" style="flex-wrap:wrap;gap:8px;margin-bottom:8px">
            <div class="row-wrap" style="gap:5px">
              <button class="cat-pill ${sk.rootFilter === "all" ? "active" : ""}" style="padding:4px 9px;font-size:11.5px" data-sdk-rf="all" type="button">${t(`全部 (${res.diff_rows.length})`, `All (${res.diff_rows.length})`)}</button>
              ${uniqueRoots
                .map(
                  (rc) => `<button class="cat-pill ${sk.rootFilter === rc ? "active" : ""}" style="padding:4px 9px;font-size:11.5px" data-sdk-rf="${esc(rc)}" type="button">${esc(rc)}</button>`
                )
                .join("")}
            </div>
            <input id="sdk-diff-search" type="text" placeholder="${t("筛选 ID 或字段…", "Filter ID or field…")}" value="${esc(sk.diffQuery)}" style="width:170px;height:30px;font-size:12px" />
          </div>
          <div class="table-scroll" style="max-height:290px;overflow-y:auto">
            <table class="data-table">
              <thead>
                <tr>
                  <th style="white-space:nowrap">ID</th>
                  <th style="white-space:nowrap">${t("根因", "Root Cause")}</th>
                  <th style="white-space:nowrap">v1 → v2</th>
                  <th style="white-space:nowrap">${t("关键字段", "Key Fields")}</th>
                </tr>
              </thead>
              <tbody>
                ${filteredDiffs.length
                  ? filteredDiffs
                      .map(
                        (r) => `
                    <tr>
                      <td class="mono" style="color:var(--blue);white-space:nowrap">${esc(r.id)}</td>
                      <td class="mono tiny" style="color:var(--amber)">${esc(r.root_cause)}</td>
                      <td style="white-space:nowrap"><span class="pill ${r.v1_verdict !== r.v2_verdict ? "pill-live" : "pill-amber"}" style="font-size:10px;padding:1px 6px">${r.v1_verdict ? "1" : "0"} → ${r.v2_verdict ? "1" : "0"}</span></td>
                      <td class="mono tiny sdk-field-cell" title="${esc(JSON.stringify(r.fields))}">${esc(formatSpecFieldSummary(r.fields))}</td>
                    </tr>`
                      )
                      .join("")
                  : `<tr><td colspan="4" class="muted" style="text-align:center;padding:16px">${t("无匹配的差异记录。", "No diff records match this filter.")}</td></tr>`}
              </tbody>
            </table>
          </div>
          ${res.total_diff_rows > res.diff_rows.length ? `<div class="tiny" style="margin-top:6px">${t(`显示前 ${res.diff_rows.length} / ${res.total_diff_rows} 条差异记录`, `Showing first ${res.diff_rows.length} of ${res.total_diff_rows} diff rows`)}</div>` : ""}
        </div>
      </div>`;
  }

  return `
    <div class="preset-grid" style="margin-bottom:16px">
      ${list
        .map(
          (item) => `
        <button class="preset-card ${sk.selectedFile === item.filename ? "active" : ""}" data-sdk-preset="${esc(item.filename)}" type="button">
          <div class="row-between" style="gap:8px">
            <strong class="mono" style="font-size:12.5px;color:var(--text-1)">${esc(item.filename)}</strong>
            <span class="pill pill-muted" style="font-size:10px">${item.record_count} ${t("行", "rows")} · ${item.root_causes.length} ${t("根因", "roots")}</span>
          </div>
          <div style="font-weight:700;font-size:14px;color:var(--text-1);margin-top:4px">${esc(item.title)}</div>
          <div class="tiny" style="margin-top:4px">${item.root_causes.map((r) => esc(r)).join(" · ")}</div>
        </button>`
        )
        .join("")}
    </div>

    <div class="sdk-layout">
      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:8px;margin-bottom:8px">
          <span class="eyebrow blue">${t("DECLARATIVE JSON EDITOR · 严格无代码执行", "DECLARATIVE JSON EDITOR · SAFE NO-CODE RULES")}</span>
          <span class="mono tiny" id="sdk-byte-count" style="color:${overCap ? "var(--rose)" : "var(--text-3)"}">${bytes.toLocaleString("en-US")} / 65,536 B</span>
        </div>

        <textarea id="sdk-editor" class="sdk-textarea" spellcheck="false" aria-label="${t("AuditSpec JSON 编辑器", "AuditSpec JSON editor")}">${esc(sk.editorText)}</textarea>

        ${sk.error ? `<div class="toast" id="sdk-error" style="margin:10px 0 0"><span>${esc(sk.error)}</span></div>` : ""}

        <div class="sdk-controls">
          <div class="row-wrap" style="gap:8px">
            <label class="tiny" for="sdk-seed" style="margin:0">${t("种子", "Seed")}</label>
            <input id="sdk-seed" type="number" min="0" max="999" value="${sk.seed}" style="width:76px;height:36px" />
            <button class="btn btn-primary" id="sdk-run" type="button" ${sk.running || sk.sealing ? "disabled" : ""}>
              ${sk.running ? `<span class="spinner"></span> ${t("签名运行中…", "Signing & running…")}` : t("运行实时签名审计 →", "Run Live Signed Audit →")}
            </button>
          </div>
          <div class="row-wrap" style="gap:8px">
            <button class="btn btn-sm" id="sdk-seal" type="button" ${sk.running || sk.sealing ? "disabled" : ""}>${sk.sealing ? t("重算中…", "Sealing…") : t("重算摘要", "Re-seal Digest")}</button>
            <button class="btn btn-sm" id="sdk-reset" type="button" ${!activePreset ? "disabled" : ""}>${t("重置示例", "Reset Preset")}</button>
          </div>
        </div>
        <div class="tiny" style="margin-top:8px">${t(
          "提示：修改规则或记录后，后端会严格拒绝不匹配的 spec_digest（HTTP 400）。点击「重算摘要」可重新签名规范后再运行。",
          "Tip: The backend strictly rejects mismatched spec_digest (HTTP 400). After editing rules or records, click Re-seal Digest explicitly before running."
        )}</div>
      </div>

      <div class="sdk-results">${resultHtml}</div>
    </div>`;
}

function bindSdkEvents(root) {
  const ref = document.getElementById("sdk-refresh");
  if (ref) ref.onclick = () => loadSpecsCatalog(true);
  const ret = document.getElementById("sdk-retry");
  if (ret) ret.onclick = () => loadSpecsCatalog(true);

  root.querySelectorAll("button[data-sdk-preset]").forEach((btn) => {
    btn.onclick = () => {
      const item = (state.specsCatalog || []).find((s) => s.filename === btn.dataset.sdkPreset);
      if (!item) return;
      state.sdk.selectedFile = item.filename;
      state.sdk.editorText = item.raw_json;
      state.sdk.error = null;
      state.sdk.result = null;
      state.sdk.rootFilter = "all";
      state.sdk.diffQuery = "";
      renderProtocol();
    };
  });

  const editor = document.getElementById("sdk-editor");
  if (editor) {
    editor.oninput = () => {
      state.sdk.editorText = editor.value;
      const bc = document.getElementById("sdk-byte-count");
      if (bc) {
        const n = byteLenUtf8(editor.value);
        bc.textContent = `${n.toLocaleString("en-US")} / 65,536 B`;
        bc.style.color = n > 65536 ? "var(--rose)" : "var(--text-3)";
      }
    };
  }

  const seedEl = document.getElementById("sdk-seed");
  if (seedEl) {
    seedEl.onchange = () => {
      state.sdk.seed = Math.max(0, Math.min(999, parseInt(seedEl.value || "0", 10) || 0));
    };
  }

  const resetBtn = document.getElementById("sdk-reset");
  if (resetBtn) {
    resetBtn.onclick = () => {
      const item = (state.specsCatalog || []).find((s) => s.filename === state.sdk.selectedFile);
      if (!item) return;
      state.sdk.editorText = item.raw_json;
      state.sdk.error = null;
      renderProtocol();
      showToast(t(`已重置为 ${item.filename}`, `Reset to ${item.filename}`), true);
    };
  }

  const sealBtn = document.getElementById("sdk-seal");
  if (sealBtn) {
    sealBtn.onclick = async () => {
      state.sdk.sealing = true;
      state.sdk.error = null;
      renderProtocol();
      try {
        const sealed = await api("/api/specs/seal", {
          method: "POST",
          body: { spec: state.sdk.editorText },
        });
        state.sdk.editorText = sealed.raw_json;
        showToast(t(`已重算 canonical spec_digest：${shortHash(sealed.spec_digest, 10, 6)}`, `Re-sealed canonical digest: ${shortHash(sealed.spec_digest, 10, 6)}`), true);
      } catch (e) {
        state.sdk.error = e.message;
      } finally {
        state.sdk.sealing = false;
        renderProtocol();
      }
    };
  }

  const runBtn = document.getElementById("sdk-run");
  if (runBtn) {
    runBtn.onclick = async () => {
      state.sdk.running = true;
      state.sdk.error = null;
      renderProtocol();
      try {
        const data = await api("/api/specs/run", {
          method: "POST",
          body: { spec: state.sdk.editorText, seed: state.sdk.seed },
        });
        state.sdk.result = data;
        state.sdk.rootFilter = "all";
        showToast(
          t(`实时签名审计完成（${data.elapsed_ms} ms）：${data.verified_exchanges} 次交换全部验真！`, `Signed audit verified in ${data.elapsed_ms} ms (${data.verified_exchanges} exchanges verified).`),
          true
        );
      } catch (e) {
        state.sdk.error = e.message;
      } finally {
        state.sdk.running = false;
        renderProtocol();
      }
    };
  }

  root.querySelectorAll("button[data-sdk-rf]").forEach((btn) => {
    btn.onclick = () => {
      state.sdk.rootFilter = btn.dataset.sdkRf;
      renderProtocol();
    };
  });

  const diffSearch = document.getElementById("sdk-diff-search");
  if (diffSearch) {
    diffSearch.oninput = (ev) => {
      state.sdk.diffQuery = ev.target.value;
      preserveFocus(root, "sdk-diff-search", renderProtocol);
    };
  }

  root.querySelectorAll("button[data-copy-raw]").forEach((btn) => {
    btn.onclick = () => copyText(btn.dataset.copyRaw, btn.dataset.copyId, "hash");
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
