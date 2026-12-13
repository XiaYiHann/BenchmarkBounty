/* Benchmark Bounty — User-First Marketplace, Claimable Bounties & Verification Console */

const STRATEGY_NAMES = {
  random: "随机抽样",
  latex_style: "仅查分数排版",
  decimal_fraction: "小数与分数",
  unreduced_fraction: "未约分分数",
  round_robin: "三种策略轮转",
  exact_scan: "集中式全量核对",
};

const CLAIM_BADGES = {
  first: { text: "首份有效 · +70", cls: "pill-blue" },
  shared: { text: "并列首发现 · 分赏", cls: "pill-blue" },
  duplicate: { text: "同根因重复 · 0", cls: "pill-amber" },
  rejected: { text: "驳回无效 · 0", cls: "pill-rose" },
  pending: { text: "待验证复算", cls: "pill-muted" },
};

const FORM_NAMES = {
  latex_style: "分数排版",
  decimal_fraction: "小数与分数",
  unreduced_fraction: "未约分分数",
};

const CATEGORIES = [
  { key: "all", label: "全部" },
  { key: "infra", label: "AI Infra" },
  { key: "math", label: "数学推理" },
  { key: "retrieval", label: "检索排序" },
  { key: "coding", label: "代码工程" },
  { key: "robotics", label: "机器人" },
  { key: "research", label: "科研证明" },
];

const BENCHMARKS = [
  {
    id: "infra",
    category: "infra",
    catLabel: "AI Infra",
    name: "推理时限交付评测",
    subtitle: "inference-deadline · Qwen3-8B on A100",
    status: "certified",
    summary: "检验推理调度能否在 8.403s 内交付完整 32 token。修掉「只看首字时延」盲区后，8/8 负载组胜负全部反转。",
    metric: "128 签核行 · 65 条改判 · NetUID 4",
    bountyId: "bounty-infra-challenge",
  },
  {
    id: "math",
    category: "math",
    catLabel: "数学推理",
    name: "MATH-500 数学有理数评测",
    subtitle: "vsr-math500 · Qwen2.5-7B-Instruct",
    status: "certified",
    summary: "核对最终答案的精确有理数等价。修复 1 个 LaTeX 排版字母 d 等同源规则后，5,709 条中改判 84 条。",
    metric: "5,709 可核对 · 84 条改判 · NetUID 6",
    bountyId: "bounty-math-challenge",
  },
  {
    id: "retrieval",
    category: "retrieval",
    catLabel: "检索排序",
    name: "Top-2 检索去重评测",
    subtitle: "retrieval-at-2 · 异构双根因适配",
    status: "certified",
    summary: "检验排序评分器是否正确要求 Top-2 内包含两个独立相关文档，同时暴露「重复命中」与「截断越界」两类根因。",
    metric: "8 行双根因 · 4 条改判 · NetUID 3",
    bountyId: "bounty-retrieval-dual",
  },
  {
    id: "coding",
    category: "coding",
    catLabel: "代码工程",
    name: "仓库级代码修复评测",
    subtitle: "coding / repository-maintenance",
    status: "gap",
    summary: "面向 Coding Agent 的真实仓库修复质量审计。当前尚无已通过社区认证的评测标准，欢迎开发者构建并悬赏。",
    metric: "覆盖缺口 · 待发布悬赏",
    bountyId: null,
  },
  {
    id: "robotics",
    category: "robotics",
    catLabel: "机器人",
    name: "工业质检与机器人控制评测",
    subtitle: "robotics / inspection-on-site",
    status: "gap",
    summary: "面向制造与具身场景的现场任务评测。当前尚无已审计标准，可由领域团队发布评测契约与赏金。",
    metric: "覆盖缺口 · 待发布悬赏",
    bountyId: null,
  },
  {
    id: "research",
    category: "research",
    catLabel: "科研证明",
    name: "科学推理与证明严谨性评测",
    subtitle: "mathematics / proof-validity",
    status: "gap",
    summary: "面向科研人员的证明过程与实验设计评估（区别于最终数值核对）。当前尚无已审计标准，欢迎发起征集。",
    metric: "覆盖缺口 · 待发布悬赏",
    bountyId: null,
  },
];

const BOUNTY_TASKS = [
  {
    id: "bounty-infra-challenge",
    benchmarkId: "infra",
    catLabel: "AI Infra",
    kind: "challenge",
    kindLabel: "找错悬赏",
    title: "推理时限交付评测 · 发现首字时延与完整交付矛盾",
    desc: "在 128 条 A100 真实计时记录中运行 4 独立矿工进程，提交反例并验证 65 条改判（同位命中平分 35/35）。",
    rewardPts: 70,
    rewardNote: "同位平分 35 / 35",
    mode: "subnet",
    subnetTask: "inference-deadline",
  },
  {
    id: "bounty-math-challenge",
    benchmarkId: "math",
    catLabel: "数学推理",
    kind: "challenge",
    kindLabel: "找错悬赏",
    title: "MATH-500 评分器找错 · 提交等值误拒反例",
    desc: "从 5,709 条公开记录中挑选可疑误拒样本（如 M266.00），以 SR25519 签名举证并由验证者复算。",
    rewardPts: 70,
    rewardNote: "首发现独得 70",
    mode: "order",
    dataset: "vsr-math500-rational-v1",
    orderName: "MATH-500 · 找错悬赏",
  },
  {
    id: "bounty-math-audit",
    benchmarkId: "math",
    catLabel: "数学推理",
    kind: "audit",
    kindLabel: "独立复核",
    title: "MATH-500 双版本全量独立复核（v1 + v2）",
    desc: "作为独立审计者核验全部 5,709 条记录，查出缺陷与复核通过报酬相同（每版 7.5，两版共 15）。",
    rewardPts: 15,
    rewardNote: "每版 7.5 · 稳定报酬",
    mode: "replay",
    dataset: "vsr-math500-rational-v1",
    orderName: "MATH-500 · 全量复核",
  },
  {
    id: "bounty-retrieval-dual",
    benchmarkId: "retrieval",
    catLabel: "检索排序",
    kind: "challenge",
    kindLabel: "双根因悬赏",
    title: "Top-2 检索排序评测 · 发现两类独立评分缺陷",
    desc: "运行 4 独立矿工进程，分别找出「重复命中」与「截断越界」两类独立根因，70 积分自动拆分为 35 + 35。",
    rewardPts: 70,
    rewardNote: "两根因各 35",
    mode: "subnet",
    subnetTask: "retrieval-at-2",
  },
  {
    id: "bounty-minimath-demo",
    benchmarkId: "math",
    catLabel: "数学推理",
    kind: "challenge",
    kindLabel: "快速体验",
    title: "MiniMath 排名翻转演练（3 题轻量样例）",
    desc: "30 秒体验完整悬赏闭环：提交 1 条反例修复评分器，观察 Model B → Model A 的榜单排名翻转。",
    rewardPts: 70,
    rewardNote: "轻量 3 题演示",
    mode: "order",
    dataset: "mini",
    orderName: "MiniMath · 排名翻转",
  },
];

const state = {
  tab: "market",          // "market" | "bounties" | "verify"
  verifySub: "subnet",    // "subnet" | "arena" | "data" | "context"
  bootstrap: null,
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
  claimed: {},            // taskId -> { status: "claimed"|"done", earnedPts: number, order?, subnetRes? }
  activeTaskId: null,
  activeOrder: null,      // SQLite order when viewing an order workspace
  selectedCase: null,
  selectedMiner: 1,
  selectedAuditor: 3,
  // Verify tab
  arena: {
    left: "random",
    right: "round_robin",
    seed: 0,
    preview: null,
    lastOrder: null,
    expSource: "archive",
    expBudget: 12,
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
  },
  busy: false,
};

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
  if (!msg) {
    el.classList.add("hidden");
    return;
  }
  el.className = `toast ${ok ? "ok" : ""}`;
  el.innerHTML = `<span>${esc(msg)}</span><button class="btn btn-sm" id="toast-close" type="button">关闭</button>`;
  document.getElementById("toast-close").onclick = () => el.classList.add("hidden");
}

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
    throw new Error(data.error || `请求失败 (${resp.status})`);
  }
  return data;
}

function setUrlOrder(oid) {
  const u = new URL(window.location.href);
  if (oid) u.searchParams.set("order", oid);
  else u.searchParams.delete("order");
  window.history.replaceState({}, "", u.toString());
}

function switchTab(tab) {
  state.tab = tab;
  showToast("");
  document.querySelectorAll(".nav-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tab);
  });
  document.querySelectorAll(".view").forEach((v) => {
    v.classList.toggle("active", v.id === `view-${tab}`);
  });
  renderCurrentTab();
}

function renderCurrentTab() {
  if (!state.bootstrap) return;
  const openCount = BOUNTY_TASKS.filter((t) => state.claimed[t.id]?.status !== "done").length;
  const badge = document.getElementById("nav-bounty-badge");
  if (badge) badge.textContent = String(openCount);

  if (state.tab === "market") renderMarket();
  else if (state.tab === "bounties") renderBounties();
  else if (state.tab === "verify") renderVerify();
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
      const hay = `${bm.name} ${bm.subtitle} ${bm.catLabel} ${bm.summary}`.toLowerCase();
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
                  <span class="mono tiny" style="font-weight:700;letter-spacing:0.06em">${esc(bm.catLabel)}</span>
                  <span class="pill ${isCert ? "pill-live" : "pill-amber"}">${isCert ? "已认证 v2" : "待悬赏构建"}</span>
                </div>
                <h3 class="bench-title">${esc(bm.name)}</h3>
                <div class="tiny" style="margin-top:3px">${esc(bm.subtitle)}</div>
                <p class="bench-summary">${esc(bm.summary)}</p>
              </div>
              <div>
                <div class="bench-meta">
                  <span>${esc(bm.metric)}</span>
                </div>
                <div style="margin-top:12px">
                  ${
                    isCert
                      ? `<button class="btn btn-block" data-open-bm="${esc(bm.id)}" type="button">查看认证与对比 →</button>`
                      : `<button class="btn btn-block" data-gap-bm="${esc(bm.id)}" type="button">发起悬赏征集 →</button>`
                  }
                </div>
              </div>
            </article>`;
        })
        .join("")
    : `<div class="card"><div class="muted">当前筛选条件下没有匹配的评测，请切换分类或清空搜索词。</div></div>`;

  root.innerHTML = `
    <div class="page-head">
      <div>
        <span class="eyebrow">THE INTEGRITY SUBNET FOR THE BENCHMARK ECONOMY · BITTENSOR TRACK 1</span>
        <h1 class="page-title">Trusted Evaluation for <span class="accent">Everyone.</span></h1>
        <p class="page-desc">
          让每一种智能需求，都有值得信任的评测标准 — <strong>Anyone can build · challenge · prove · evaluate.</strong>
        </p>
      </div>
      <div class="row-wrap">
        <button class="btn btn-primary" id="mk-goto-bounties" type="button">去认领悬赏任务 →</button>
        <button class="btn" id="mk-goto-publish" type="button">+ 发布新评测悬赏</button>
      </div>
    </div>

    <div class="hero-kpi-grid">
      <div class="hero-kpi-card" style="--stagger:0">
        <div class="hero-kpi-val mono" data-count-to="65">65</div>
        <div class="hero-kpi-label">AI Infra 判定变化</div>
        <div class="hero-kpi-sub">A100 Qwen3-8B · 8/8 组胜负反转</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:1">
        <div class="hero-kpi-val mono" data-count-to="5709">5,709</div>
        <div class="hero-kpi-label">MATH-500 可核对回答</div>
        <div class="hero-kpi-sub">双人独立全量复核 · 公开档案</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:2">
        <div class="hero-kpi-val mono">84 → <span class="accent">0</span></div>
        <div class="hero-kpi-label">已知判定差异清零</div>
        <div class="hero-kpi-sub">限定数值范围内 70/30 模拟激励</div>
      </div>
      <div class="hero-kpi-card" style="--stagger:3">
        <div class="hero-kpi-val mono">4 + 1</div>
        <div class="hero-kpi-label">Miner + Validator</div>
        <div class="hero-kpi-sub">SR25519 验签 · 本地开发链 Yuma</div>
      </div>
    </div>

    <div class="filter-bar">
      <div class="cat-pills">
        ${CATEGORIES.map(
          (c) => `
          <button class="cat-pill ${state.category === c.key ? "active" : ""}" data-cat="${esc(c.key)}" type="button">
            ${esc(c.label)}
          </button>`
        ).join("")}
      </div>
      <div class="row-wrap">
        <div class="seg-control">
          <button class="seg-btn ${state.statusFilter === "all" ? "active" : ""}" data-st="all" type="button">全部</button>
          <button class="seg-btn ${state.statusFilter === "certified" ? "active" : ""}" data-st="certified" type="button">已认证 (3)</button>
          <button class="seg-btn ${state.statusFilter === "gap" ? "active" : ""}" data-st="gap" type="button">待覆盖 (3)</button>
        </div>
        <input id="mk-search" type="text" placeholder="搜索评测或能力…" value="${esc(state.marketQuery)}" style="width:190px;height:34px" />
      </div>
    </div>

    <div class="bench-grid">${cardsHtml}</div>
  `;

  document.getElementById("mk-goto-bounties").onclick = () => switchTab("bounties");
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
    renderMarket();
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
      state.publishPresetDomain = bm ? `${bm.catLabel} · ${bm.name}` : "";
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
            <div class="sec-title" style="margin:0">先开口，还是按时交付？（v1 vs v2 对比）</div>
            <div class="muted">同一张 A100、同一 Qwen3-8B、64 组完全相同 32-token 输出；合同要求 8.403 秒内交付完整前缀。</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!isV2 ? "active v1-on" : ""}" id="det-v1" type="button">v1 只看首 Token</button>
            <button class="seg-btn ${isV2 ? "active v2-on" : ""}" id="det-v2" type="button">v2 交满 32 Token</button>
          </div>
        </div>
        <div class="diff-pair">
          <div class="code-well ${!isV2 ? "alert" : ""}">
            <div class="code-label">
              <span>ROUND-ROBIN · 轮转调度</span>
              <span class="pill ${rrWin ? "pill-rose" : "pill-muted"}">${rrWin ? "v1 判定胜者" : "0 条按时交付"}</span>
            </div>
            <div class="kpi-num" style="color:${rrWin ? "var(--rose)" : "var(--text-3)"}">${rrVal} <span class="tiny">/ 64 达标</span></div>
            <div class="muted">先吐出第 1 个字，但 64 条全部错过 8.403 秒完整交付时限。</div>
          </div>
          <div class="code-well ${isV2 ? "pass" : ""}">
            <div class="code-label">
              <span>SERIAL · 串行调度</span>
              <span class="pill ${!rrWin ? "pill-live" : "pill-muted"}">${!rrWin ? "v2 真实胜者" : "v1 被判落后"}</span>
            </div>
            <div class="kpi-num" style="color:${!rrWin ? "var(--emerald)" : "var(--text-2)"}">${seVal} <span class="tiny">/ 64 达标</span></div>
            <div class="muted">完整交付 31 条，8/8 组负载胜负在修复评分口径后全部反转。</div>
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
            <div class="sec-title" style="margin:0">一字之差，16 次正确答案全判零分（M266）</div>
            <div class="muted">1–100 选 3 的倍数概率是 33/100。参考答案多了一个排版字母 d，导致字符串初筛给出 0/16。</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!isV2 ? "active v1-on" : ""}" id="det-v1" type="button">v1 字符串初筛 · 0/16</button>
            <button class="seg-btn ${isV2 ? "active v2-on" : ""}" id="det-v2" type="button">v2 精确有理数 · 16/16</button>
          </div>
        </div>
        <div class="diff-pair">
          <div class="code-well ${isV2 ? "pass" : ""}">
            <div class="code-label"><span>模型回答（16 次一致）</span><span class="pill pill-live">= 33/100</span></div>
            <div class="latex-expr">\\frac{33}{100}</div>
          </div>
          <div class="code-well ${isV2 ? "pass" : "alert"}">
            <div class="code-label"><span>题库参考答案</span><span class="pill ${isV2 ? "pill-live" : "pill-rose"}">${isV2 ? "精确相等 ✓" : "多 1 个字母 d"}</span></div>
            <div class="latex-expr">${isV2 ? "\\dfrac{33}{100}" : highlightDiffLatex("\\frac{33}{100}", "\\dfrac{33}{100}")}</div>
          </div>
        </div>
        <div class="flip-grid">${m266Cells}</div>
        <div class="muted" style="margin-top:12px">扩展至全部 5,709 条可核对回答（367 题）：给分率从 <strong>77.28%</strong> 升至 <strong>78.75%</strong>（+1.47 pp），共 84 条差异归并 1 个根因。</div>
      </div>`;
  } else if (bmId === "retrieval") {
    comparisonHtml = `
      <div class="card card-glow">
        <div class="sec-title" style="margin:0 0 6px">双根因检索缺陷：重复命中 + 截断越界</div>
        <p class="muted" style="margin:0 0 12px">旧评分器统计整个列表中的所有命中（含重复文档与 Top-2 之外的文档），而合同要求 Top-2 内包含 2 个不同相关文档。修复后 8 条记录中 4 条改判，拆分为两个独立根因平分赏金（35 / 35）。</p>
        <div class="diff-pair">
          <div class="code-well alert">
            <div class="code-label"><span>根因 1 · recall/duplicate-hit</span><span class="pill pill-amber">重复文档虚高</span></div>
            <div class="muted">例如 Top-2 为 [A, A]，旧规则误计 2 次命中，实际仅覆盖 1 个相关文档。</div>
          </div>
          <div class="code-well alert">
            <div class="code-label"><span>根因 2 · recall/off-cutoff</span><span class="pill pill-amber">越界截断漏判</span></div>
            <div class="muted">例如序列 [X, A, B]，第 3 位的 B 被旧规则计入 Top-2 命中。</div>
          </div>
        </div>
      </div>`;
  }

  const chain = caseData?.chain;
  const techDrawerHtml = caseData
    ? `
      <details class="tech-drawer">
        <summary>
          <span>查看密码学凭证与本地开发链 Yuma 读回（技术细节）</span>
          <span class="tiny">点击展开 ▾</span>
        </summary>
        <div class="grid-3" style="margin-bottom:10px">
          <div class="code-well" style="padding:10px 12px"><div class="tiny">本地开发链实例</div><div class="mono" style="font-weight:700">NetUID ${esc(chain.netuid)} · 链 ${esc(chain.instance)}</div></div>
          <div class="code-well" style="padding:10px 12px"><div class="tiny">设权 → 摘要 → Yuma</div><div class="mono" style="font-weight:700">#${chain.weights_block} → #${chain.commitment_block} → #${chain.yuma_block}</div></div>
          <div class="code-well" style="padding:10px 12px"><div class="tiny">矿工激励分配</div><div class="mono" style="font-weight:700;color:var(--emerald)">${caseData.nodes.map((n) => `${Math.round(n.incentive_share * 100)}%`).join(" / ")}</div></div>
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
          <button class="btn btn-sm" id="det-back" type="button">← 返回评测广场</button>
          <span class="pill pill-muted">${esc(bm.catLabel)}</span>
          <span class="pill pill-live">已认证 v2 · 限定范围</span>
        </div>
        <button class="btn btn-primary" id="det-claim" type="button">认领此评测的悬赏任务 →</button>
      </div>

      <div>
        <h2 class="page-title" style="margin-top:0">${esc(bm.name)}</h2>
        <div class="muted">${esc(bm.subtitle)} · ${esc(bm.metric)}</div>
      </div>

      ${comparisonHtml}

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
          <div>
            <div class="sec-title" style="margin:0">认证边界：可信度 (Integrity) ≠ 业务效用 (Utility)</div>
            <div class="muted">切换口径，查看当前认证实际能为您担保什么。</div>
          </div>
          <div class="seg-control">
            <button class="seg-btn ${!state.detailFieldUtility ? "active" : ""}" id="det-int" type="button">范围审计 (Integrity)</button>
            <button class="seg-btn ${state.detailFieldUtility ? "active" : ""}" id="det-util" type="button">业务实证 (Utility)</button>
          </div>
        </div>
        <div class="code-well ${!state.detailFieldUtility ? "pass" : ""}">
          <div class="code-label">
            <span>${!state.detailFieldUtility ? "范围审计通过 · 已完成双路独立全审" : "真实业务效用尚需客户侧实测"}</span>
            <span class="pill ${!state.detailFieldUtility ? "pill-live" : "pill-amber"}">${esc(discRes?.status || "audited_scope_only")}</span>
          </div>
          <div class="muted">
            ${
              !state.detailFieldUtility
                ? "此认证证明在约定数据快照与评分规则下无已知未解决缺陷（覆盖率 100%、双审一致、发现新问题可撤销）。"
                : "社区审计只能验证评分严谨性，无法自动证明该指标契合您的真实业务目标；上线前仍需在自身负载上做留出对照。"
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

async function claimBountyTask(taskId) {
  const task = BOUNTY_TASKS.find((t) => t.id === taskId);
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
        body: { name: task.orderName, budget: 100, version: "v1", dataset: task.dataset },
      });
      state.claimed[taskId].order = order;
      state.activeOrder = order;
      await refreshBootstrapOrders();
      showToast(`已认领「${task.title}」并锁定 100 模拟积分。请提交证据或一键体验闭环。`, true);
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
      showToast("已完成 v1 + v2 全量双版本复核，获得独立审计报酬 +15 模拟积分。", true);
    });
    return;
  }

  // mode === "subnet": enter focused subnet claim workspace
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

  const visibleTasks = BOUNTY_TASKS.filter((t) => {
    if (state.bountyFilter === "challenge") return t.kind === "challenge";
    if (state.bountyFilter === "audit") return t.kind === "audit";
    if (state.bountyFilter === "claimed") return Boolean(state.claimed[t.id]);
    return true;
  });

  const publishCardHtml = state.showPublishForm
    ? `
      <div class="card card-glow" style="margin-bottom:20px">
        <div class="row-between" style="margin-bottom:12px">
          <div>
            <div class="sec-title" style="margin:0">发布新的 Benchmark 审计悬赏</div>
            <div class="muted">锁定模拟积分预算后，任务会立即开放给社区矿工认领与复核。</div>
          </div>
          <button class="btn btn-sm" id="pub-cancel" type="button">收起</button>
        </div>
        <div class="grid-4" style="align-items:end">
          <div class="field">
            <label>任务名称</label>
            <input id="pub-name" type="text" maxlength="48" value="${esc(state.publishPresetDomain || "MATH-500 · 自定义悬赏")}" />
          </div>
          <div class="field">
            <label>选择评测快照</label>
            <select id="pub-dataset">
              <option value="vsr-math500-rational-v1">MATH-500 公开档案（5,709 条）</option>
              <option value="mini">MiniMath 排名翻转（3 题快速）</option>
            </select>
          </div>
          <div class="field">
            <label>锁定预算（模拟积分）</label>
            <input id="pub-budget" type="number" min="10" max="10000" step="10" value="100" />
          </div>
          <button class="btn btn-primary btn-block" id="pub-submit" type="button" ${state.busy ? "disabled" : ""}>发布并进入认领 →</button>
        </div>
      </div>`
    : "";

  const rowsHtml = visibleTasks.length
    ? visibleTasks
        .map((t) => {
          const c = state.claimed[t.id];
          const isDone = c?.status === "done";
          const isClaimed = Boolean(c) && !isDone;
          return `
            <div class="bounty-row ${isDone ? "is-done" : isClaimed ? "is-claimed" : ""}">
              <div>
                <div class="row-wrap" style="margin-bottom:6px">
                  <span class="pill pill-muted">${esc(t.catLabel)}</span>
                  <span class="pill ${t.kind === "audit" ? "pill-live" : "pill-blue"}">${esc(t.kindLabel)}</span>
                  ${isDone ? '<span class="pill pill-live">已完成结算</span>' : isClaimed ? '<span class="pill pill-blue">我已认领 · 进行中</span>' : '<span class="tiny">开放认领</span>'}
                </div>
                <div style="font-size:16px;font-weight:750;color:var(--text-1)">${esc(t.title)}</div>
                <div class="muted" style="margin-top:4px">${esc(t.desc)}</div>
              </div>

              <div class="bounty-reward">
                <div class="pts-big">${t.rewardPts} <span class="tiny">积分</span></div>
                <div class="tiny">${esc(t.rewardNote)}</div>
              </div>

              <div>
                <button class="btn ${isDone ? "" : "btn-primary"} btn-block" data-claim-id="${esc(t.id)}" type="button" ${state.busy ? "disabled" : ""}>
                  ${isDone ? "查看结算回执 →" : isClaimed ? "继续执行任务 →" : "认领此任务"}
                </button>
              </div>
            </div>`;
        })
        .join("")
    : `<div class="card"><div class="muted">暂无已认领任务，点击上方「全部任务」即可认领。</div></div>`;

  root.innerHTML = `
    <div class="page-head">
      <div>
        <span class="eyebrow">OPEN BOUNTY BOARD · 悬赏买审计，认证靠证据</span>
        <h1 class="page-title">认领审计任务，靠可复现证据赚取奖励</h1>
        <p class="page-desc">
          挑一个开放任务点击「认领」：找出有效评分缺陷按唯一根因领 70 积分；担任独立复核者两版全审拿 15 积分，查错与通过同价。
        </p>
      </div>
      <button class="btn btn-primary" id="btn-toggle-publish" type="button">+ 发布新悬赏</button>
    </div>

    <div class="grid-3" style="margin-bottom:18px">
      <div class="kpi-box">
        <div class="tiny">开放可认领任务</div>
        <div class="kpi-num">${BOUNTY_TASKS.length}</div>
        <div class="kpi-label">覆盖 AI Infra · 数学 · 检索三类评测</div>
      </div>
      <div class="kpi-box">
        <div class="tiny">我已认领任务</div>
        <div class="kpi-num">${claimedCount}</div>
        <div class="kpi-label">每项任务均由真实引擎签名验证</div>
      </div>
      <div class="kpi-box">
        <div class="tiny">本次会话已获模拟积分</div>
        <div class="kpi-num" style="color:var(--emerald)">+${earnedTotal} <span class="tiny">pts</span></div>
        <div class="kpi-label">本地模拟记账 · 不含真实 TAO</div>
      </div>
    </div>

    ${publishCardHtml}

    <div class="filter-bar">
      <div class="cat-pills">
        <button class="cat-pill ${state.bountyFilter === "all" ? "active" : ""}" data-bf="all" type="button">全部任务 (${BOUNTY_TASKS.length})</button>
        <button class="cat-pill ${state.bountyFilter === "challenge" ? "active" : ""}" data-bf="challenge" type="button">找错悬赏 (70 积分)</button>
        <button class="cat-pill ${state.bountyFilter === "audit" ? "active" : ""}" data-bf="audit" type="button">独立复核 (15 积分)</button>
        <button class="cat-pill ${state.bountyFilter === "claimed" ? "active" : ""}" data-bf="claimed" type="button">我已认领 (${claimedCount})</button>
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
      const name = document.getElementById("pub-name").value.trim() || "自定义审计悬赏";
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
        showToast(`新悬赏「${name}」已发布并锁定 ${budget} 模拟积分。`, true);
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
  const task = state.activeTaskId ? BOUNTY_TASKS.find((t) => t.id === state.activeTaskId) : null;

  // Case 1: 4-process real subnet bounty (AI Infra / Retrieval)
  if (task && task.mode === "subnet") {
    const claimed = state.claimed[task.id] || { status: "claimed", earnedPts: 0 };
    const res = claimed.subnetRes || null;
    const step = res ? 3 : 2;

    root.innerHTML = `
      <div class="stack">
        <div class="row-between" style="flex-wrap:wrap;gap:10px">
          <div class="row-wrap">
            <button class="btn btn-sm" id="ws-back" type="button">← 返回悬赏板</button>
            <span class="pill pill-blue">${esc(task.kindLabel)} · ${task.rewardPts} 积分</span>
            <span class="pill ${res ? "pill-live" : "pill-amber"}">${res ? "已完成结算" : "已认领 · 待执行"}</span>
          </div>
        </div>

        <div class="stepper" style="grid-template-columns:repeat(3,1fr)">
          <div class="step-item done"><span class="step-idx">01</span><span>已认领任务</span></div>
          <div class="step-item ${step > 2 ? "done" : "now"}"><span class="step-idx">02</span><span>4 进程提交证据与双路复核</span></div>
          <div class="step-item ${step === 3 ? "now" : ""}"><span class="step-idx">03</span><span>自动分账与签发限定凭证</span></div>
        </div>

        <div class="card card-glow">
          <h2 class="sec-title" style="margin-top:0">${esc(task.title)}</h2>
          <p class="muted" style="margin:4px 0 16px">${esc(task.desc)}</p>

          ${
            !res
              ? `
                <button class="btn btn-primary" id="ws-run-subnet" type="button" ${state.busy ? "disabled" : ""}>
                  ${state.busy ? '<span class="spinner"></span> 正在派生 4 个独立矿工进程并验签…' : "立即执行：派生 4 进程提交证据并结算 →"}
                </button>`
              : `
                <div class="code-well pass" style="margin-bottom:14px">
                  <div class="code-label">
                    <span>结算完成 · 耗时 ${res.elapsed_s}s · 8 次双向 SR25519 签名全过</span>
                    <span class="pill pill-live">凭证已签发</span>
                  </div>
                  <div style="font-size:16px;font-weight:750;margin-bottom:6px">
                    确认 ${res.benchmark.roots.length} 类根因（${res.benchmark.roots.map((r) => esc(r)).join(" / ")}），100 模拟积分已自动分账！
                  </div>
                  <div class="muted">
                    挑战矿工按规则分得赏金，两名独立复核者各得 15 积分；v2 修复后未解决根因清零，签发限定范围凭证。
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
                          <div class="tiny" style="margin-bottom:6px">${p.role === "audit" ? "独立复核者" : "挑战矿工"}</div>
                          <div class="mono" style="font-size:18px;font-weight:800;color:${paid ? "var(--emerald)" : "var(--text-3)"}">+${pts(paid)} pts</div>
                        </div>`;
                    })
                    .join("")}
                </div>

                <details class="tech-drawer">
                  <summary><span>查看 8 次双向签名 HTTP 通信明细与凭证哈希</span><span class="tiny">展开 ▾</span></summary>
                  <div class="sig-chip" style="margin-bottom:10px">CERT: ${esc(res.certificate.id)} · ATTESTATION: ${esc(res.attestation_sig)}</div>
                  <table class="data-table">
                    <thead><tr><th>端点</th><th>矿工</th><th>版本</th><th>负载摘要</th><th class="num">耗时</th></tr></thead>
                    <tbody>
                      ${res.transcript
                        .map(
                          (t) => `
                        <tr>
                          <td class="mono" style="color:var(--blue)">POST /${esc(t.op)}</td>
                          <td class="mono">${esc(t.actor)}</td>
                          <td class="mono">${esc(t.version)}</td>
                          <td class="mono tiny">${esc(t.detail)}</td>
                          <td class="num">${t.elapsed_ms.toFixed(1)} ms</td>
                        </tr>`
                        )
                        .join("")}
                    </tbody>
                  </table>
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
          showToast(`任务完成！4 个独立进程全部验签通过，获得挑战者分成 +35 模拟积分。`, true);
        });
      };
    }
    return;
  }

  // Case 2: Interactive SQLite Order Workspace (MATH-500 / MiniMath / User-Published)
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

  // Escrow split bar
  const budget = order.budget;
  const segs = [];
  order.ledger
    .filter((t) => t.kind === "bounty")
    .forEach((tx, i) => segs.push({ cls: i === 0 ? "seg-bounty" : "seg-bounty-2", w: (tx.amount / budget) * 100, label: `${tx.actor} ${pts(tx.amount)}` }));
  const auditByUid = {};
  order.ledger.filter((t) => t.kind === "audit").forEach((t) => { auditByUid[t.uid] = (auditByUid[t.uid] || 0) + t.amount; });
  Object.entries(auditByUid).forEach(([u, amt], i) => {
    segs.push({ cls: i === 0 ? "seg-audit-1" : "seg-audit-2", w: (amt / budget) * 100, label: `${state.bootstrap.actors[u] || u} ${pts(amt)}` });
  });
  if (order.refunded > 0) segs.push({ cls: "seg-refund", w: (order.refunded / budget) * 100, label: `退回 ${pts(order.refunded)}` });
  if (order.balance > 0) segs.push({ cls: "seg-pending", w: (order.balance / budget) * 100, label: `待结算 ${pts(order.balance)}` });
  const splitBarHtml = segs
    .filter((s) => s.w > 0)
    .map((s) => `<div class="split-seg ${s.cls}" style="width:${s.w.toFixed(2)}%">${s.w >= 12 ? esc(s.label) : ""}</div>`)
    .join("");

  // Focused Single Next-Step Card
  let mainStepHtml = "";
  if (cert) {
    const rev = cert.revoked;
    mainStepHtml = `
      <div class="card card-cert ${rev ? "revoked" : ""}">
        <div class="row-between" style="flex-wrap:wrap;gap:10px">
          <div>
            <span class="eyebrow ${rev ? "rose" : "emerald"}">${rev ? "限定认证已撤销" : "任务已完成 · 已签发限定凭证"}</span>
            <h2 class="sec-title">${rev ? "认证已撤销，历史结算账本完整保留" : `双轮审计通过，${pts(order.paid)} 模拟积分已结算入账`}</h2>
          </div>
          ${!rev ? `<button class="btn btn-danger btn-sm" id="btn-revoke" type="button">演练撤销认证</button>` : `<span class="pill pill-rose">已撤销</span>`}
        </div>
        <p class="muted" style="margin:6px 0 12px">
          ${rev ? `撤销原因：${esc(rev.reason)}` : `两名独立审计者各完成 ${total.toLocaleString()} 条 100% 全量复核，未解决根因为 0。`}
        </p>
        <div class="split-bar">${splitBarHtml}</div>
        <div class="row-wrap" style="margin-top:10px">
          <span class="sig-chip">CERT: ${esc(cert.id.slice(0, 22))}…</span>
          <a class="btn btn-sm" href="/api/orders/${esc(order.id)}/export">导出完整回执 JSON ↓</a>
        </div>
      </div>`;
    const m = order.market;
    if (m) {
      const buyer = m.buyers[0];
      mainStepHtml += `
        <div class="card" id="market" style="margin-top:14px">
          <span class="eyebrow emerald">同单评测服务 · 模拟积分</span>
          <h2 class="sec-title">${m.review ? "收入已资助双人复审" : "按认证版本重评固定答案"} · ${m.sales}/5 位买家</h2>
          <p class="muted">每单 10 分，作者得 8 分，复审池存入 2 分。五位买家各购买一次后，可发起本轮复审。</p>
          <div class="row-wrap" style="margin:12px 0">
            <span class="sig-chip">收入 ${pts(m.revenue)}</span>
            <span class="sig-chip">作者 ${pts(m.creator)}</span>
            <span class="sig-chip">复审支出 ${pts(m.paid)}</span>
            <span class="sig-chip">池内余额 ${pts(m.reserve)}</span>
          </div>
          ${m.result ? `<p>最近交付 · ${m.result.accepted} / ${m.result.total} 条判为正确 · ${esc(m.result.decisions_sha256.slice(0,12))}…</p>` : ""}
          ${m.review ? `<p>复审 ${esc(m.review.slice(0,12))}… · 交叉相乘与 Math-Verify 全量一致，两位复审员各获 0.75 分。签名见完整回执。</p>` : ""}
          ${rev ? "凭证已撤销，停止销售和复审。" : m.review ? "" : buyer
            ? `<button type="button" class="btn btn-primary" id="btn-buy" ${state.busy ? "disabled" : ""}>${esc(buyer)} · 支付 10 分并评测</button>`
            : `<button type="button" class="btn btn-primary" id="btn-reaudit" ${state.busy ? "disabled" : ""}>使用评测收入发起双人复审</button>`}
        </div>`;
    }
  } else if (vs.settled) {
    mainStepHtml = `
      <div class="card card-warn">
        <span class="eyebrow amber">V1 初审已结算 · 需修复重审</span>
        <h2 class="sec-title">初审确认评分缺陷（不可发证），请发布本地修复版 v2</h2>
        <p class="muted" style="margin:4px 0 14px">已结算首轮 85 积分（发现者 70 + 双审各 7.5）。发布 v2 后需从零重新复核全部 ${total.toLocaleString()} 条。</p>
        <button class="btn btn-primary" id="btn-repair" type="button" ${state.busy ? "disabled" : ""}>发布本地修复版 v2 并重审 →</button>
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
        <span class="eyebrow ${mc ? "amber" : "emerald"}">第 2 步 · 独立全量复核（${vs.audits.length} / 2）</span>
        <h2 class="sec-title">${mc ? `验证者已确认 ${mc} 条误拒（归并 1 个根因）` : `全部 ${total.toLocaleString()} 条复核一致，0 差异`}</h2>
        <p class="muted" style="margin:4px 0 14px">请由两名未参与本版挑战的独立审计者分别复核，达成一致后即可结算。</p>
        ${
          vs.audits.length < 2
            ? `
              <div class="row-wrap">
                <select id="auditor-select" style="max-width:280px">
                  ${allAuditors
                    .map((u) => `<option value="${u}" ${u === state.selectedAuditor ? "selected" : ""} ${usedUids.has(u) ? "disabled" : ""}>UID ${u} · ${esc(state.bootstrap.actors[u])}${usedUids.has(u) ? "（禁自审/已交）" : ""}</option>`)
                    .join("")}
                </select>
                <button class="btn btn-primary" id="btn-audit" type="button" ${state.busy ? "disabled" : ""}>提交第 ${vs.audits.length + 1} 份全量复核 →</button>
              </div>`
            : `<button class="btn btn-primary" id="btn-settle" type="button" ${state.busy ? "disabled" : ""}>结算本版奖励并检查发证条件 →</button>`
        }
      </div>`;
  } else if (v === "v2") {
    mainStepHtml = `
      <div class="card card-glow">
        <span class="eyebrow">V2 从零复审</span>
        <h2 class="sec-title">修复版 v2 已就绪，先由验证者重算全部 ${total.toLocaleString()} 条</h2>
        <p class="muted" style="margin:4px 0 14px">规则禁止继承 v1 审计结果，必须从零完成双人复核。</p>
        <button class="btn btn-primary" id="btn-verify" type="button" ${state.busy ? "disabled" : ""}>验证者复算 v2 全部记录 →</button>
      </div>`;
  } else {
    // v1 Challenge step with clean clickable cards!
    const presets = order.is_real
      ? order.presets
      : Object.values(order.mini.current_rows).slice(0, 3).map((r) => ({
          id: r.id,
          prompt: r.question,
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
            <span class="eyebrow">第 1 步 · 挑选可疑记录提交签名异议</span>
            <h2 class="sec-title">点选下方任意一条可疑判分记录并提交</h2>
          </div>
          ${order.is_real ? `<button class="btn btn-sm" id="btn-fast-replay" type="button" ${state.busy ? "disabled" : ""}>懒得一步步点？一键跑完双轮演示 →</button>` : ""}
        </div>

        <div class="choice-grid">
          ${presets
            .map(
              (p) => `
            <button class="choice-card ${p.id === state.selectedCase ? "selected" : ""}" data-pick-case="${esc(p.id)}" type="button">
              <div class="row-between" style="margin-bottom:6px">
                <strong class="mono">${esc(p.id)}</strong>
                <span class="pill ${p.accepted ? "pill-live" : "pill-rose"}">原判 ${p.accepted ? "给分" : "0分"}</span>
              </div>
              <div class="mono" style="font-size:12.5px;margin-bottom:6px">${esc(p.answer)} vs ${highlightDiffLatex(p.answer, p.reference)}</div>
              <div class="tiny">${esc((p.prompt || "").slice(0, 38))}…</div>
            </button>`
            )
            .join("")}
        </div>

        <div class="row-wrap" style="margin-top:8px">
          <button class="btn btn-primary" id="btn-challenge" type="button" ${state.busy ? "disabled" : ""}>提交选中记录（${esc(state.selectedCase)}）作为证据</button>
          <button class="btn" id="btn-verify" type="button" ${state.busy ? "disabled" : ""}>${vs.claims.length ? `已提交 ${vs.claims.length} 条，进入验证复算 →` : "跳过举证，直接复验 →"}</button>
        </div>
      </div>`;
  }

  // MiniMath flip summary if applicable
  let miniSummaryHtml = "";
  if (!order.is_real && order.mini) {
    const m = order.mini;
    const sc = v === "v2" ? m.v2_scores : m.v1_scores;
    miniSummaryHtml = `
      <div class="card">
        <div class="row-between" style="margin-bottom:8px">
          <span class="eyebrow">榜单排名对比 · ${v.toUpperCase()}</span>
          <span class="pill ${v === "v2" ? "pill-live" : "pill-amber"}">${v === "v2" ? "冠军已翻转：B → A" : "v1 原始排名：B 领先"}</span>
        </div>
        <div class="diff-pair" style="margin:0">
          <div class="code-well"><div class="code-label"><span>Model A</span><strong>${sc.A.correct} / 3</strong></div><div class="bar-track"><div class="bar-fill emerald" style="width:${sc.A.pct}%"></div></div></div>
          <div class="code-well"><div class="code-label"><span>Model B</span><strong>${sc.B.correct} / 3</strong></div><div class="bar-track"><div class="bar-fill muted" style="width:${sc.B.pct}%"></div></div></div>
        </div>
      </div>`;
  }

  // Collapsible technical receipts & ledger
  const allClaims = Object.entries(order.versions).flatMap(([vn, vd]) => vd.claims.map((c) => ({ ...c, version: vn })));
  const allAudits = Object.entries(order.versions).flatMap(([vn, vd]) => vd.audits.map((a) => ({ ...a, version: vn })));

  root.innerHTML = `
    <div class="stack">
      <div class="row-between" style="flex-wrap:wrap;gap:10px">
        <div class="row-wrap">
          <button class="btn btn-sm" id="ws-back" type="button">← 返回悬赏板</button>
          <strong style="font-size:16px">${esc(order.name)}</strong>
          <span class="pill pill-blue">${esc(v)}.0</span>
          <span class="tiny">预算 ${pts(budget)} · 已发 ${pts(order.paid)} · 余额 ${pts(order.balance)}</span>
        </div>
      </div>

      <div class="stepper" style="grid-template-columns:repeat(3,1fr)">
        <div class="step-item ${stepNum > 1 ? "done" : "now"}"><span class="step-idx">01</span><span>认领并提交缺陷证据</span></div>
        <div class="step-item ${stepNum > 2 ? "done" : stepNum === 2 ? "now" : ""}"><span class="step-idx">02</span><span>验证复算与双人全量复核</span></div>
        <div class="step-item ${stepNum === 3 ? "now" : ""}"><span class="step-idx">03</span><span>自动分账与签发限定凭证</span></div>
      </div>

      ${mainStepHtml}
      ${miniSummaryHtml}

      <details class="tech-drawer">
        <summary>
          <span>查看账本流水与 SR25519 签名回执（${order.ledger.length} 笔流水 · ${allClaims.length + allAudits.length} 份签名）</span>
          <span class="tiny">展开 ▾</span>
        </summary>
        <div class="split-bar">${splitBarHtml}</div>
        ${order.ledger
          .map((tx) => `<div class="kv-line"><span><span class="tiny">${esc(tx.version)}</span> <strong>${esc(tx.actor)}</strong></span><strong class="mono" style="color:var(--emerald)">+${pts(tx.amount)} pts</strong></div>`)
          .join("") || '<div class="muted">完成复核结算后生成流水。</div>'}
        ${allClaims
          .map((c) => {
            const b = CLAIM_BADGES[c.status] || CLAIM_BADGES.pending;
            return `<div class="kv-line"><span class="mono" style="font-size:12px">${esc(c.actor)} · ${esc(c.case)} ${c.proof ? `· SIG ${esc(c.proof.signature_short)}` : ""}</span><span class="pill ${b.cls}">${b.text}</span></div>`;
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
        showToast("已一键跑通完整双轮订单：7 份签名验证通过，签发限定凭证！", true);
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
  if (revBtn) revBtn.onclick = () => doOrderAction("revoke", { reason: "演练：一份审计失去独立性，触发限定凭证撤销。" });
}

/* =========================================================================
   TAB 3: DEEP VERIFICATION & ON-CHAIN EVIDENCE (SUB-TABBED FOR JUDGES)
   ========================================================================= */

async function ensureArenaPreview() {
  const a = state.arena;
  a.preview = await api(
    `/api/arena/preview?left=${encodeURIComponent(a.left)}&right=${encodeURIComponent(a.right)}&seed=${a.seed}`
  );
}

async function searchEvidenceRows() {
  const e = state.evidence;
  const data = await api(`/api/vsr/search?q=${encodeURIComponent(e.query)}&diff=${e.onlyDiff ? "1" : "0"}`);
  e.rows = data.rows;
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
  if (sub === "subnet") {
    bodyHtml = renderVerifySubnetBody(b);
  } else if (sub === "arena") {
    bodyHtml = renderVerifyArenaBody(b);
  } else if (sub === "data") {
    bodyHtml = renderVerifyDataBody(b);
  } else {
    bodyHtml = renderVerifyContextBody(b);
  }

  root.innerHTML = `
    <div class="page-head" style="margin-bottom:16px">
      <div>
        <span class="eyebrow">VERIFICATION &amp; ON-CHAIN PROOFS</span>
        <h1 class="page-title">评委与开发者深度核验区</h1>
        <p class="page-desc">实时派生 4 个独立 OS 进程、核验三任务本地开发链 Yuma 读回、体验双矿工策略对战或抽查全部原始数据。</p>
      </div>
    </div>

    <div class="subtabs">
      <button class="cat-pill ${sub === "subnet" ? "active" : ""}" data-vsub="subnet" type="button">多进程子网与 Yuma 读回</button>
      <button class="cat-pill ${sub === "arena" ? "active" : ""}" data-vsub="arena" type="button">双矿工策略对战</button>
      <button class="cat-pill ${sub === "data" ? "active" : ""}" data-vsub="data" type="button">原始数据账本（128 / 5,709）</button>
      <button class="cat-pill ${sub === "context" ? "active" : ""}" data-vsub="context" type="button">外部研究与透明边界</button>
    </div>

    <div id="verify-body">${bodyHtml}</div>
  `;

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
        <div class="sec-title" style="margin-top:0">三类跨领域任务本地开发链 Yuma 共识读回（均不含真实 TAO）</div>
        <div class="grid-3" style="margin-top:12px">
          ${orderKeys
            .map((k) => {
              const c = cases[k];
              const ch = c.chain;
              const splitText = c.nodes.map((n) => `${Math.round(n.incentive_share * 100)}%`).join(" / ");
              return `
                <div class="chain-card">
                  <div class="row-between" style="margin-bottom:6px">
                    <strong class="mono" style="font-size:12px">${esc(titles[k])}</strong>
                    <span class="pill pill-live">NetUID ${esc(ch.netuid)} · 链 ${esc(ch.instance)}</span>
                  </div>
                  <hr class="chain-divider" />
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">设权 → 摘要 → Yuma</span><span class="mono">#${ch.weights_block} → #${ch.commitment_block} → <strong>#${ch.yuma_block}</strong></span></div>
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">矿工激励分配</span><strong class="mono" style="color:var(--emerald)">${esc(splitText)}</strong></div>
                  <div class="kv-line" style="padding:5px 0;font-size:12px"><span class="tiny">RAW INCENTIVE</span><span class="mono tiny">[${ch.incentive.join(", ")}]</span></div>
                  <div class="tiny" style="margin-top:6px">收据：${esc(c.receipt)}</div>
                </div>`;
            })
            .join("")}
        </div>
        <div class="terminal-cmd" style="margin-top:14px">
          <span class="prompt">$</span>.venv/bin/python -m subnet --verify evidence/infra/localnet.json &amp;&amp; .venv/bin/python -m subnet --verify evidence/subnet/localnet.json
        </div>
      </div>

      <div class="card">
        <div class="sec-title" style="margin-top:0">本机实时派生 4 个独立 OS 进程重跑一轮</div>
        <div class="grid-3" style="align-items:end;margin-top:12px">
          <div class="field">
            <label>任务适配器</label>
            <select id="subnet-task">
              <option value="inference-deadline" ${s.task === "inference-deadline" ? "selected" : ""}>inference-deadline · AI Infra 128 行（35 / 35）</option>
              <option value="retrieval-at-2" ${s.task === "retrieval-at-2" ? "selected" : ""}>retrieval-at-2 · 检索双根因（35 / 35）</option>
              <option value="vsr-math500" ${s.task === "vsr-math500" ? "selected" : ""}>vsr-math500 · MATH-500 5,709 条（70 / 0）</option>
            </select>
          </div>
          <div class="field">
            <label>随机种子 (0–999)</label>
            <input id="subnet-seed" type="number" min="0" max="999" value="${s.seed}" />
          </div>
          <button class="btn btn-primary btn-block" id="btn-subnet-run" type="button" ${s.running ? "disabled" : ""}>
            ${s.running ? '<span class="spinner"></span> 正在派生 4 个独立 HTTP 进程…' : "启动 4 进程实时跑一轮 →"}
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
    b.miners.map((m) => `<option value="${esc(m)}" ${m === sel ? "selected" : ""}>${esc(STRATEGY_NAMES[m] || m)}</option>`).join("");
  const exp = b.experiments[a.expSource] || b.experiments.archive;
  const bud = exp.comparison.by_budget[String(a.expBudget)];
  const maxQ = Math.max(...Object.values(bud.means).map((m) => m.questions), 1);

  return `
    <div class="stack">
      <div class="card card-glow">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
          <div>
            <div class="sec-title" style="margin:0">双矿工策略对战（Nova vs Atlas）</div>
            <div class="muted">换一套选题策略或随机种子，首个命中唯一根因的赢家立刻易主。</div>
          </div>
          <div class="row-wrap">
            <button class="btn btn-sm ${a.seed === 0 ? "btn-primary" : ""}" id="seed-0" type="button">Seed 0 · Nova 先发</button>
            <button class="btn btn-sm ${a.seed === 1 ? "btn-primary" : ""}" id="seed-1" type="button">Seed 1 · Atlas 先发</button>
          </div>
        </div>
        <div class="grid-4" style="align-items:end">
          <div class="field"><label>Nova 策略</label><select id="arena-left">${minerOpts(a.left)}</select></div>
          <div class="field"><label>Atlas 策略</label><select id="arena-right">${minerOpts(a.right)}</select></div>
          <div class="field"><label>种子 (0–999)</label><input id="arena-seed" type="number" min="0" max="999" value="${a.seed}" /></div>
          <button class="btn btn-primary btn-block" id="btn-arena-run" type="button" ${state.busy ? "disabled" : ""}>运行这场对战 →</button>
        </div>
        <div class="turn-grid">
          ${(a.preview?.turns || [])
            .map(
              (t) => `
            <div class="turn-card u${t.uid}">
              <div class="row-between"><strong class="mono" style="font-size:11.5px">#0${t.turn} ${esc(t.actor)}</strong><span class="tiny">${esc(t.case)}</span></div>
              <div class="mono" style="font-size:12px;margin-top:4px">${esc(t.answer)} vs ${esc(t.reference)}</div>
            </div>`
            )
            .join("")}
        </div>
        ${
          a.lastOrder
            ? (() => {
                const bt = a.lastOrder.ledger.find((x) => x.kind === "bounty");
                return `<div class="code-well pass" style="margin-top:14px"><strong>对战已结算：</strong>${bt ? `${esc(bt.actor)} 抢先命中唯一根因，独得 +${pts(bt.amount)} 模拟积分。` : "无人命中，70 积分退回发布者。"}</div>`;
              })()
            : ""
        }
      </div>

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:12px">
          <div class="sec-title" style="margin:0">1,000 次排列对照（提交预算 K = ${bud.submitted}）</div>
          <div class="row-wrap">
            <div class="seg-control">
              <button class="seg-btn ${a.expSource === "archive" ? "active" : ""}" id="exp-archive" type="button">Qwen2.5 档案</button>
              ${b.experiments.holdout ? `<button class="seg-btn ${a.expSource === "holdout" ? "active" : ""}" id="exp-holdout" type="button">Qwen3-8B 新题</button>` : ""}
            </div>
            <div class="seg-control">
              ${[6, 12, 24].map((k) => `<button class="seg-btn ${a.expBudget === k ? "active" : ""}" data-bud="${k}" type="button">K=${k}</button>`).join("")}
            </div>
          </div>
        </div>
        <table class="data-table">
          <thead><tr><th>策略</th><th class="num">平均确认条数</th><th>平均覆盖题数</th><th class="num">根因发现率</th></tr></thead>
          <tbody>
            ${Object.entries(bud.means)
              .map(
                ([m, st]) => `
              <tr>
                <td><strong>${esc(STRATEGY_NAMES[m] || m)}</strong></td>
                <td class="num">${st.rows.toFixed(2)}</td>
                <td style="min-width:160px"><div class="row-between"><span class="mono">${st.questions.toFixed(2)} 题</span><span class="tiny">${st.forms.toFixed(2)} 类</span></div><div class="bar-track"><div class="bar-fill ${m === "round_robin" ? "emerald" : "muted"}" style="width:${(st.questions / maxQ) * 100}%"></div></div></td>
                <td class="num">${pct(st.root_found, 1)}</td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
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
  if (infra?.sensitivity?.["3x"]) sensRows.push(["3× 中位数（6.302s）", infra.sensitivity["3x"], false]);
  if (infra?.primary) sensRows.push(["4× 中位数（8.403s · 主合同）", infra.primary, true]);
  if (infra?.sensitivity?.["5x"]) sensRows.push(["5× 中位数（10.504s）", infra.sensitivity["5x"], false]);
  if (infra?.all_complete) sensRows.push(["最慢完成时刻（17.091s · 上界对照）", infra.all_complete, false]);
  const holdout = b.experiments.holdout;

  return `
    <div class="stack">
      ${
        infraAll.length
          ? `
        <div class="card card-glow">
          <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
            <div class="sec-title" style="margin:0">AI Infra · 4 档时限敏感性与 128 行微秒计时账本</div>
            <div class="seg-control">
              <button class="seg-btn ${e.infraFilter === "changed" ? "active" : ""}" data-ifilt="changed" type="button">仅看 65 改判</button>
              <button class="seg-btn ${e.infraFilter === "all" ? "active" : ""}" data-ifilt="all" type="button">全部 128</button>
              <button class="seg-btn ${e.infraFilter === "round_robin" ? "active" : ""}" data-ifilt="round_robin" type="button">轮转</button>
              <button class="seg-btn ${e.infraFilter === "serial" ? "active" : ""}" data-ifilt="serial" type="button">串行</button>
            </div>
          </div>
          <table class="data-table" style="margin-bottom:14px">
            <thead><tr><th>时限阈值</th><th class="num">v1 首 Token</th><th class="num">v2 完整 32 Token</th><th class="num">反转组数</th></tr></thead>
            <tbody>
              ${sensRows
                .map(([lbl, sv, main]) => `<tr style="${main ? "background:var(--surface-2);font-weight:700" : ""}"><td class="mono">${esc(lbl)}</td><td class="num">${sv.schedules.round_robin.started} vs ${sv.schedules.serial.started}</td><td class="num" style="color:var(--emerald)">${sv.schedules.round_robin.completed} vs ${sv.schedules.serial.completed}</td><td class="num" style="color:${sv.reversed_releases ? "var(--rose)" : "var(--text-3)"}">${sv.reversed_releases} / 8</td></tr>`)
                .join("")}
            </tbody>
          </table>
          <div style="max-height:280px;overflow-y:auto;border:1px solid var(--border);border-radius:var(--radius-sm)">
            <table class="data-table">
              <thead><tr><th>请求 ID</th><th>组</th><th>调度</th><th class="num">首 Token</th><th class="num">32 Token 交付</th><th>v1 → v2</th><th>Token SHA-256</th></tr></thead>
              <tbody>
                ${filteredInfra
                  .slice(0, 64)
                  .map((r) => `<tr><td class="mono" style="color:var(--blue)">${esc(r.id)}</td><td class="mono tiny">G${r.group}</td><td class="mono tiny">${esc(r.schedule)}</td><td class="num">${sec(r.first_us)}</td><td class="num" style="color:${r.end_us <= r.deadline_us ? "var(--emerald)" : "var(--rose)"}">${sec(r.end_us)}</td><td><span class="pill ${r.v1 !== r.v2 ? "pill-amber" : r.v2 ? "pill-live" : "pill-muted"}">${r.v1 ? "1" : "0"} → ${r.v2 ? "1" : "0"}</span></td><td class="mono tiny">${esc(r.token_sha256.slice(0, 12))}…</td></tr>`)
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
          <div class="sec-title" style="margin:0 0 10px">Qwen3-8B 独立新题留出验证（256 题 → 176 可核对 · 改判 +16）</div>
          <div class="grid-4">
            <div class="code-well"><div class="tiny">纳入可核对</div><div class="kpi-num">${holdout.denominator} <span class="tiny">/ 256</span></div></div>
            <div class="code-well"><div class="tiny">字符串匹配</div><div class="kpi-num">${holdout.score.lexical}</div></div>
            <div class="code-well"><div class="tiny">统一分数排版</div><div class="kpi-num" style="color:var(--blue)">${holdout.score.styled}</div></div>
            <div class="code-well pass"><div class="tiny">精确数值等价</div><div class="kpi-num" style="color:var(--emerald)">${holdout.score.exact}</div></div>
          </div>
        </div>`
          : ""
      }

      <div class="card">
        <div class="row-between" style="flex-wrap:wrap;gap:10px;margin-bottom:10px">
          <div class="sec-title" style="margin:0">MATH-500 5,709 条公开档案检索</div>
          <div class="row-wrap">
            <input id="ev-search" type="text" placeholder="搜题号如 M266 或 dfrac" value="${esc(e.query)}" style="width:220px;height:34px" />
            <button class="btn btn-sm ${e.onlyDiff ? "btn-primary" : ""}" id="ev-only-diff" type="button">仅看 84 差异</button>
            <a class="btn btn-sm" href="/api/vsr/differences.csv">导出 CSV ↓</a>
          </div>
        </div>
        <div style="max-height:300px;overflow-y:auto;border:1px solid var(--border);border-radius:var(--radius-sm)">
          <table class="data-table">
            <thead><tr><th>记录 ID</th><th>原答</th><th>参考值</th><th>原判 → 复核</th><th>SHA-256</th></tr></thead>
            <tbody>
              ${e.rows
                .slice(0, 60)
                .map((r) => `<tr><td class="mono" style="color:var(--blue)">${esc(r.id)}</td><td class="mono">${esc(r.answer)}</td><td class="mono">${highlightDiffLatex(r.answer, r.reference)}</td><td><span class="pill ${r.mismatch ? "pill-amber" : "pill-live"}">${r.accepted ? "1" : "0"} → ${r.expected ? "1" : "0"}</span></td><td class="mono tiny">${esc(r.sha256.slice(0, 14))}…</td></tr>`)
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
        <span class="eyebrow amber">HONEST BOUNDARIES · 透明边界</span>
        <div class="grid-2" style="margin-top:10px">
          <div class="muted"><strong>MVP 已实证（Integrity）：</strong>Bittensor v${esc(b.sdk_version)} SR25519 双向验签、4 独立 OS HTTP 进程、AI Infra 128 行 + MATH-500 5,709 行 + Qwen3-8B 176 行离线重算、本地开发链三任务 Yuma 读回与可撤销凭证。</div>
          <div class="muted"><strong>明确未宣称（Utility &amp; 主网）：</strong>无主网/测试网/真实 TAO；模拟积分与开发链排放分账；真实付费意愿、抗女巫与下游业务效用（Economic Value ∝ D × I × U）需由外部试点验证。</div>
        </div>
      </div>

      ${
        b.featured_order_id
          ? `
        <div class="card">
          <div class="row-between" style="flex-wrap:wrap;gap:10px">
            <div><strong>历史订单与短片回执核验</strong><div class="muted">可一键打开 SQLite 历史演示订单 #${esc(b.featured_order_id.slice(0, 8))} 检查全部签名。</div></div>
            <button class="btn btn-sm" id="ctx-open-featured" type="button">打开短片订单 #${esc(b.featured_order_id.slice(0, 8))} →</button>
          </div>
        </div>`
          : ""
      }

      <div class="card">
        <div class="sec-title" style="margin:0 0 12px">5 份外部公开研究背景（严格与自跑账本隔离）</div>
        <div class="grid-2">
          ${b.cases
            .map(
              (c) => `
            <div class="code-well">
              <div class="code-label"><span>${esc(c.kind.toUpperCase())}</span><a href="${esc(c.source)}" target="_blank" rel="noopener">原始来源 ↗</a></div>
              <div style="font-weight:700;margin-bottom:4px">${esc(c.title)}</div>
              <div class="muted" style="margin-bottom:6px">${esc(c.scope)}</div>
              <div class="tiny">边界：${esc(c.boundary)}</div>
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
        showToast(`4 独立进程运行完成（${data.elapsed_s}s）：8 次双向签名全部验真。`, true);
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
      await ensureArenaPreview();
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
        showToast(`对战完成！订单 #${a.lastOrder.id.slice(0, 8)} 已入账。`, true);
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
      state.evidence.query = ev.target.value;
      await searchEvidenceRows();
      renderVerify();
    };
    document.getElementById("ev-only-diff").onclick = async () => {
      state.evidence.onlyDiff = !state.evidence.onlyDiff;
      await searchEvidenceRows();
      renderVerify();
    };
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
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.onclick = () => {
      if (btn.dataset.tab === "market") state.selectedBenchmark = null;
      if (btn.dataset.tab === "bounties") { state.activeTaskId = null; state.activeOrder = null; }
      switchTab(btn.dataset.tab);
    };
  });
  document.getElementById("brand-home").onclick = () => {
    state.selectedBenchmark = null;
    switchTab("market");
  };

  try {
    state.bootstrap = await api("/api/bootstrap");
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
    showToast(`初始化失败：${e.message}`);
  }
}

init();
