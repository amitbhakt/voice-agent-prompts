const REPO_URL = "https://github.com/amitbhakt/voice-agent-prompts";
// Optional: set a Formspree/Web3Forms endpoint here to receive private email submissions
// directly without opening a public GitHub issue.
const SUBMISSION_ENDPOINT = "";

const PLATFORMS = [
  {
    key: "markdown",
    label: "Plain Prompt",
    filename: "prompt.md",
    tip: "Paste the System Prompt section directly into any voice AI platform or LLM (GPT, Gemini, Claude).",
  },
  {
    key: "dograh",
    label: "Dograh",
    filename: "dograh.json",
    tip: "In Dograh: open Your Agents → Upload Agent Definition → upload this file. Attach any listed tools separately.",
  },
  {
    key: "vapi",
    label: "Vapi",
    filename: "vapi.json",
    tip: "POST to https://api.vapi.ai/assistant with your private API key. Replace voiceId with your chosen voice.",
  },
  {
    key: "retell",
    label: "Retell",
    filename: "retell.json",
    tip: "Create a Retell LLM with retell_llm, then link its llm_id inside the agent config.",
  },
  {
    key: "retell_evals",
    label: "Retell Evals",
    filename: "retell-evals.json",
    tip: "Upload directly into Retell AI → Simulation / Test Cases to verify prompt quality before going live.",
  },
  {
    key: "livekit",
    label: "LiveKit",
    filename: "livekit.py",
    tip: "Drop into your LiveKit Agents Python project, implement the @function_tool stubs, and run the worker.",
  },
  {
    key: "pipecat",
    label: "Pipecat",
    filename: "pipecat.py",
    tip: "Import SYSTEM_PROMPT, OPENING_LINE, and TOOLS. build_initial_messages() keeps placeholders separate for prefix caching.",
  },
];

const state = {
  catalog: { agents: [], building_blocks: [] },
  search: "",
  category: "all",
  direction: "all",
  language: "all",
  activeAgent: null,
  activePlatform: "markdown",
  fillVars: true,
  varValues: {},
  rawCache: new Map(),
};

const el = (id) => document.getElementById(id);

function showToast(msg) {
  const toast = el("toast");
  toast.textContent = msg;
  toast.classList.remove("hidden");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toast.classList.add("hidden"), 1900);
}

async function copyText(text, label = "Copied to clipboard") {
  try {
    await navigator.clipboard.writeText(text);
    showToast(label);
  } catch {
    const area = document.createElement("textarea");
    area.value = text;
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
    showToast(label);
  }
}

function downloadFile(filename, content) {
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  showToast(`Downloaded ${filename}`);
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  el("theme-icon").textContent = theme === "light" ? "☾" : "☀";
  localStorage.setItem("vap-theme", theme);
}

function initTheme() {
  const saved = localStorage.getItem("vap-theme");
  const preferred = window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  applyTheme(saved || preferred);
  el("theme-toggle").addEventListener("click", () => {
    applyTheme(document.documentElement.dataset.theme === "light" ? "dark" : "light");
  });
}

function populateFilters() {
  const categories = ["all", ...new Set(state.catalog.agents.map((a) => a.category)).values()].sort(
    (a, b) => (a === "all" ? -1 : b === "all" ? 1 : a.localeCompare(b))
  );
  const catRow = el("category-filters");
  catRow.innerHTML = "";
  for (const cat of categories) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `pill ${state.category === cat ? "active" : ""}`;
    btn.textContent = cat === "all" ? "All" : cat;
    btn.addEventListener("click", () => {
      state.category = cat;
      populateFilters();
      renderAgents();
    });
    catRow.appendChild(btn);
  }

  const langs = [...new Set(state.catalog.agents.flatMap((a) => a.languages))].sort();
  const langSelect = el("language-filter");
  if (langSelect.options.length <= 1) {
    for (const lang of langs) {
      const opt = document.createElement("option");
      opt.value = lang;
      opt.textContent = lang;
      langSelect.appendChild(opt);
    }
  }
}

function getFilteredAgents() {
  const q = state.search.trim().toLowerCase();
  return state.catalog.agents.filter((a) => {
    if (state.category !== "all" && a.category !== state.category) return false;
    if (state.direction !== "all" && a.direction !== state.direction) return false;
    if (state.language !== "all" && !a.languages.includes(state.language)) return false;
    if (!q) return true;
    const haystack = [
      a.id,
      a.title,
      a.summary,
      a.category,
      a.direction,
      ...(a.tags || []),
      ...(a.languages || []),
      ...(a.tools || []).map((t) => t.name),
    ]
      .join(" ")
      .toLowerCase();
    return haystack.includes(q);
  });
}

function renderAgents() {
  const filtered = getFilteredAgents();
  el("results-count").textContent = `${filtered.length} of ${state.catalog.agents.length} blueprint${
    state.catalog.agents.length === 1 ? "" : "s"
  }`;

  const grid = el("agents-grid");
  const empty = el("empty-state");
  grid.innerHTML = "";
  if (filtered.length === 0) {
    empty.classList.remove("hidden");
    return;
  }
  empty.classList.add("hidden");

  for (const agent of filtered) {
    const card = document.createElement("article");
    card.className = "agent-card";
    card.tabIndex = 0;
    card.setAttribute("role", "button");
    card.setAttribute("aria-label", `Open ${agent.title}`);

    const badges = [
      `<span class="chip chip-accent">${agent.category}</span>`,
      `<span class="chip">${agent.direction}</span>`,
      ...agent.languages.map((l) => `<span class="chip chip-soft">${l}</span>`),
    ].join("");

    const toolsLabel = agent.tools?.length ? `${agent.tools.length} tool${agent.tools.length > 1 ? "s" : ""}` : "No tools";
    const evalsLabel = agent.evals?.length ? `${agent.evals.length} eval${agent.evals.length > 1 ? "s" : ""}` : "";

    card.innerHTML = `
      <div class="badge-row">${badges}</div>
      <h3>${escapeHtml(agent.title)}</h3>
      <p>${escapeHtml(agent.summary)}</p>
      <div class="card-foot">
        <span>${toolsLabel}${evalsLabel ? ` · ${evalsLabel}` : ""}</span>
        <span class="card-cta">Copy / Export →</span>
      </div>
    `;
    const open = () => openAgentModal(agent);
    card.addEventListener("click", open);
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        open();
      }
    });
    grid.appendChild(card);
  }
}

function renderBuildingBlocks() {
  const grid = el("blocks-grid");
  grid.innerHTML = "";
  for (const block of state.catalog.building_blocks || []) {
    const card = document.createElement("article");
    card.className = "block-card";
    card.innerHTML = `
      <div class="block-head">
        <div>
          <h3>${escapeHtml(block.title)}</h3>
          <p>${escapeHtml(block.summary)}</p>
        </div>
        <button class="btn btn-outline btn-sm" type="button">Copy</button>
      </div>
      <pre class="block-pre">${escapeHtml(block.snippet)}</pre>
    `;
    card.querySelector("button").addEventListener("click", () =>
      copyText(block.snippet, `Copied "${block.title}"`)
    );
    grid.appendChild(card);
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function substituteVars(text) {
  if (!state.fillVars || !state.activeAgent) return text;
  return text.replace(/\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}/g, (match, name) => {
    const val = state.varValues[name];
    return val !== undefined && val !== "" ? val : match;
  });
}

async function fetchExport(agent, platformKey) {
  const url = agent.exports[platformKey];
  if (state.rawCache.has(url)) return state.rawCache.get(url);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to fetch ${url}`);
  const text = await res.text();
  state.rawCache.set(url, text);
  return text;
}

function renderTabs() {
  const tabs = el("platform-tabs");
  tabs.innerHTML = "";
  for (const p of PLATFORMS) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.role = "tab";
    btn.ariaSelected = state.activePlatform === p.key ? "true" : "false";
    btn.className = `tab-btn ${state.activePlatform === p.key ? "active" : ""}`;
    btn.textContent = p.label;
    btn.addEventListener("click", () => {
      state.activePlatform = p.key;
      renderTabs();
      renderCode();
    });
    tabs.appendChild(btn);
  }
}

async function renderCode() {
  const agent = state.activeAgent;
  if (!agent) return;
  const plat = PLATFORMS.find((p) => p.key === state.activePlatform);
  el("import-tip").textContent = plat.tip;
  el("code-filename").textContent = `${agent.id}/${plat.filename}`;
  el("code-mode-label").textContent = state.fillVars
    ? "Previewing with sample values"
    : "Keeping {{placeholders}} (cache-friendly)";
  const codeEl = el("code-output").querySelector("code");
  codeEl.textContent = "Loading…";
  try {
    const raw = await fetchExport(agent, plat.key);
    codeEl.textContent = substituteVars(raw);
  } catch (err) {
    codeEl.textContent = `Could not load export file: ${err.message}`;
  }
}

function renderSidebar(agent) {
  const varsBox = el("vars-container");
  varsBox.innerHTML = "";
  if (!agent.variables?.length) {
    varsBox.innerHTML = `<p class="muted" style="font-size:0.8rem;margin:0">No variables declared.</p>`;
  } else {
    for (const v of agent.variables) {
      const wrap = document.createElement("div");
      wrap.className = "var-field";
      const inputId = `var-${v.name}`;
      wrap.innerHTML = `<label for="${inputId}">{{${escapeHtml(v.name)}}}</label>`;
      const input = document.createElement("input");
      input.id = inputId;
      input.type = "text";
      input.value = state.varValues[v.name] ?? v.example ?? "";
      input.placeholder = v.example || "";
      input.addEventListener("input", () => {
        state.varValues[v.name] = input.value;
        renderCode();
      });
      wrap.appendChild(input);
      varsBox.appendChild(wrap);
    }
  }

  const toolsCard = el("tools-card");
  const toolsList = el("tools-list");
  toolsList.innerHTML = "";
  if (agent.tools?.length) {
    toolsCard.classList.remove("hidden");
    for (const t of agent.tools) {
      const li = document.createElement("li");
      li.innerHTML = `<strong>${escapeHtml(t.name)}</strong> — ${escapeHtml(t.description)}`;
      toolsList.appendChild(li);
    }
  } else {
    toolsCard.classList.add("hidden");
  }

  const evalsCard = el("evals-card");
  const evalsList = el("evals-list");
  evalsList.innerHTML = "";
  if (agent.evals?.length) {
    evalsCard.classList.remove("hidden");
    for (const ev of agent.evals) {
      const div = document.createElement("div");
      div.className = "eval-item";
      div.innerHTML = `<strong>${escapeHtml(ev.name)}</strong><p>“${escapeHtml(ev.caller)}”</p>`;
      evalsList.appendChild(div);
    }
  } else {
    evalsCard.classList.add("hidden");
  }

  el("modal-author").textContent = agent.author?.github
    ? `By ${agent.author.name} (@${agent.author.github}) · ${agent.license}`
    : `License: ${agent.license}`;
  el("modal-source-link").href = agent.source_url;
}

function openAgentModal(agent) {
  state.activeAgent = agent;
  state.varValues = Object.fromEntries((agent.variables || []).map((v) => [v.name, v.example || ""]));
  el("modal-badges").innerHTML = [
    `<span class="chip chip-accent">${agent.category}</span>`,
    `<span class="chip">${agent.direction}</span>`,
    ...agent.languages.map((l) => `<span class="chip chip-soft">${l}</span>`),
    `<span class="chip chip-soft">v${agent.version}</span>`,
  ].join("");
  el("modal-title").textContent = agent.title;
  el("modal-summary").textContent = agent.summary;
  el("fill-vars-toggle").checked = state.fillVars;

  renderTabs();
  renderSidebar(agent);
  renderCode();

  el("modal-backdrop").classList.remove("hidden");
  document.body.style.overflow = "hidden";
  history.replaceState(null, "", `#agent/${agent.id}`);
}

function closeModal() {
  el("modal-backdrop").classList.add("hidden");
  document.body.style.overflow = "";
  state.activeAgent = null;
  if (location.hash.startsWith("#agent/")) {
    history.replaceState(null, "", location.pathname + location.search);
  }
}

function wireEvents() {
  const searchInput = el("search-input");
  const clearBtn = el("search-clear");

  searchInput.addEventListener("input", () => {
    state.search = searchInput.value;
    clearBtn.classList.toggle("hidden", !state.search);
    renderAgents();
  });

  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    state.search = "";
    clearBtn.classList.add("hidden");
    renderAgents();
    searchInput.focus();
  });

  el("direction-filter").addEventListener("change", (e) => {
    state.direction = e.target.value;
    renderAgents();
  });

  el("language-filter").addEventListener("change", (e) => {
    state.language = e.target.value;
    renderAgents();
  });

  el("reset-filters").addEventListener("click", () => {
    state.search = "";
    state.category = "all";
    state.direction = "all";
    state.language = "all";
    searchInput.value = "";
    clearBtn.classList.add("hidden");
    el("direction-filter").value = "all";
    el("language-filter").value = "all";
    populateFilters();
    renderAgents();
  });

  el("modal-close").addEventListener("click", closeModal);
  el("modal-backdrop").addEventListener("click", (e) => {
    if (e.target === el("modal-backdrop")) closeModal();
  });

  el("fill-vars-toggle").addEventListener("change", (e) => {
    state.fillVars = e.target.checked;
    renderCode();
  });

  el("copy-code-btn").addEventListener("click", () => {
    const code = el("code-output").querySelector("code").textContent;
    const plat = PLATFORMS.find((p) => p.key === state.activePlatform);
    copyText(code, `Copied ${plat.label} (${plat.filename})`);
  });

  el("download-code-btn").addEventListener("click", () => {
    if (!state.activeAgent) return;
    const code = el("code-output").querySelector("code").textContent;
    const plat = PLATFORMS.find((p) => p.key === state.activePlatform);
    downloadFile(`${state.activeAgent.id}-${plat.filename}`, code);
  });

  el("copy-share-link").addEventListener("click", () => {
    copyText(location.href, "Share link copied");
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (!el("submit-modal-backdrop").classList.contains("hidden")) {
        closeSubmitModal();
      } else if (state.activeAgent) {
        closeModal();
      }
    } else if (e.key === "/" && document.activeElement !== searchInput && !state.activeAgent) {
      e.preventDefault();
      searchInput.focus();
    }
  });

  el("open-submit-btn").addEventListener("click", openSubmitModal);
  el("submit-modal-close").addEventListener("click", closeSubmitModal);
  el("submit-modal-backdrop").addEventListener("click", (e) => {
    if (e.target === el("submit-modal-backdrop")) closeSubmitModal();
  });
  el("sub-copy-btn").addEventListener("click", () => {
    copyText(formatSubmissionBody(readSubmitForm()), "Formatted submission copied");
  });
  el("submit-form").addEventListener("submit", handlePromptSubmit);
}

function readSubmitForm() {
  return {
    name: el("sub-name").value.trim(),
    contact: el("sub-email").value.trim(),
    title: el("sub-title").value.trim(),
    kind: el("sub-kind").value,
    category: el("sub-category").value,
    direction: el("sub-direction").value,
    languages: el("sub-languages").value.trim() || "en",
    opening: el("sub-opening").value.trim(),
    prompt: el("sub-prompt").value.trim(),
    notes: el("sub-notes").value.trim(),
  };
}

function formatSubmissionBody(data) {
  return [
    `### Submitter`,
    `- **Name:** ${data.name || "(not provided)"}`,
    `- **Contact:** ${data.contact || "(not provided)"}`,
    ``,
    `### Metadata`,
    `- **Title:** ${data.title}`,
    `- **Type:** ${data.kind}`,
    `- **Category:** \`${data.category}\``,
    `- **Direction:** \`${data.direction}\``,
    `- **Languages:** \`${data.languages}\``,
    data.opening ? `\n### Opening Line\n${data.opening}` : "",
    `\n### Prompt Content\n\`\`\`text\n${data.prompt}\n\`\`\``,
    data.notes ? `\n### Tools, Variables, or Test Scenarios\n${data.notes}` : "",
    `\n### License\n- [x] Confirmed no secrets/PII; may be published under CC-BY-4.0.`,
  ]
    .filter(Boolean)
    .join("\n");
}

function openSubmitModal() {
  el("submit-modal-backdrop").classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

function closeSubmitModal() {
  el("submit-modal-backdrop").classList.add("hidden");
  document.body.style.overflow = "";
}

async function handlePromptSubmit(e) {
  e.preventDefault();
  const data = readSubmitForm();
  const body = formatSubmissionBody(data);

  if (SUBMISSION_ENDPOINT) {
    try {
      const res = await fetch(SUBMISSION_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ ...data, formatted: body }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      showToast("Submitted for review! Thank you.");
      el("submit-form").reset();
      closeSubmitModal();
      return;
    } catch {
      showToast("Submission failed — opening GitHub fallback");
    }
  }

  const params = new URLSearchParams({
    template: "submit-prompt.yml",
    labels: "prompt-submission",
    title: `[Prompt Submission]: ${data.title}`,
    submitter_name: data.name,
    submitter_contact: data.contact,
    kind: data.kind,
    category: data.category,
    direction: data.direction,
    languages: data.languages,
    opening_line: data.opening,
    prompt: data.prompt,
    notes: data.notes,
  });
  window.open(`${REPO_URL}/issues/new?${params.toString()}`, "_blank", "noopener,noreferrer");
  showToast("Opened pre-filled GitHub submission");
  closeSubmitModal();
}

async function init() {
  initTheme();
  wireEvents();
  const res = await fetch("dist/catalog.json");
  state.catalog = await res.json();
  populateFilters();
  renderAgents();
  renderBuildingBlocks();

  if (location.hash.startsWith("#agent/")) {
    const id = location.hash.slice("#agent/".length);
    const match = state.catalog.agents.find((a) => a.id === id);
    if (match) openAgentModal(match);
  }
}

init();
