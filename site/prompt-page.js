/* Interactive controls for static /prompts/<slug>/ SEO pages. */
(() => {
  const root = document.getElementById("prompt-app");
  if (!root) return;

  const slug = root.dataset.slug;
  if (!slug) return;

  const PLATFORMS = [
    {
      key: "markdown",
      label: "Plain Prompt",
      filename: "prompt.md",
      tip: "Paste the System Prompt into any voice AI platform or LLM (GPT, Gemini, Claude).",
    },
    {
      key: "dograh",
      label: "Dograh",
      filename: "dograh.json",
      tip: "Download and upload in Dograh → Your Agents → Upload Agent Definition.",
    },
    {
      key: "vapi",
      label: "Vapi",
      filename: "vapi.json",
      tip: "Replace REPLACE_WITH_VOICE_ID and create your assistant via Vapi API or dashboard.",
    },
    {
      key: "retell",
      label: "Retell",
      filename: "retell.json",
      tip: "Create the Retell LLM from retell_llm first, then attach its llm_id to agent.",
    },
    {
      key: "retell_evals",
      label: "Retell Evals",
      filename: "retell-evals.json",
      tip: "Upload directly in Retell AI → Simulation / Test Cases.",
    },
    {
      key: "livekit",
      label: "LiveKit",
      filename: "livekit.py",
      tip: "Drop into your LiveKit Agents project and wire tool stubs.",
    },
    {
      key: "pipecat",
      label: "Pipecat",
      filename: "pipecat.py",
      tip: "Import SYSTEM_PROMPT, OPENING_LINE & TOOLS into your Pipecat pipeline.",
    },
  ];

  const tabsEl = document.getElementById("pp-tabs");
  const tipEl = document.getElementById("pp-tip");
  const fileEl = document.getElementById("pp-filename");
  const codeEl = document.getElementById("pp-code");
  const copyBtn = document.getElementById("pp-copy");
  const downloadBtn = document.getElementById("pp-download");
  const shareBtn = document.getElementById("pp-share");
  const fillToggle = document.getElementById("pp-fill-vars");
  const varInputs = [...document.querySelectorAll(".pp-var-input")];
  const toastEl = document.getElementById("pp-toast");

  if (!tabsEl || !codeEl || !copyBtn || !downloadBtn) return;

  const cache = { markdown: codeEl.textContent || "" };
  let activeKey = "markdown";
  let toastTimer = null;

  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1800);
  }

  function substituteVars(text) {
    if (!fillToggle || !fillToggle.checked || varInputs.length === 0) return text;
    const map = {};
    for (const input of varInputs) {
      map[input.dataset.var] = input.value;
    }
    return text.replace(/\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}/g, (m, name) =>
      Object.prototype.hasOwnProperty.call(map, name) && map[name] !== "" ? map[name] : m,
    );
  }

  function renderCode() {
    const raw = cache[activeKey] ?? "";
    codeEl.textContent = substituteVars(raw);
  }

  async function selectPlatform(key) {
    const plat = PLATFORMS.find((p) => p.key === key);
    if (!plat) return;
    activeKey = key;
    for (const btn of tabsEl.querySelectorAll(".pp-tab")) {
      const isAct = btn.dataset.key === key;
      btn.classList.toggle("active", isAct);
      btn.setAttribute("aria-selected", String(isAct));
    }
    if (tipEl) tipEl.textContent = plat.tip;
    if (fileEl) fileEl.textContent = `${slug}/${plat.filename}`;

    if (Object.prototype.hasOwnProperty.call(cache, key)) {
      renderCode();
      return;
    }
    codeEl.textContent = "Loading…";
    try {
      const res = await fetch(`/dist/${encodeURIComponent(slug)}/${plat.filename}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      cache[key] = await res.text();
      if (activeKey === key) renderCode();
    } catch {
      if (activeKey === key) codeEl.textContent = `Could not load ${plat.filename}.`;
    }
  }

  tabsEl.innerHTML = "";
  for (const plat of PLATFORMS) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `pp-tab${plat.key === activeKey ? " active" : ""}`;
    btn.dataset.key = plat.key;
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(plat.key === activeKey));
    btn.textContent = plat.label;
    btn.addEventListener("click", () => selectPlatform(plat.key));
    tabsEl.appendChild(btn);
  }

  if (fillToggle) {
    fillToggle.addEventListener("change", renderCode);
  }
  for (const input of varInputs) {
    input.addEventListener("input", renderCode);
  }

  copyBtn.addEventListener("click", async () => {
    const text = codeEl.textContent || "";
    try {
      await navigator.clipboard.writeText(text);
      showToast("Copied to clipboard");
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast("Copied to clipboard");
    }
  });

  downloadBtn.addEventListener("click", () => {
    const plat = PLATFORMS.find((p) => p.key === activeKey) || PLATFORMS[0];
    const blob = new Blob([codeEl.textContent || ""], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${slug}-${plat.filename}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast(`Downloaded ${plat.filename}`);
  });

  if (shareBtn) {
    shareBtn.addEventListener("click", async () => {
      const shareUrl = `${location.origin}/prompts/${encodeURIComponent(slug)}/`;
      try {
        await navigator.clipboard.writeText(shareUrl);
      } catch {
        // ignore fallback
      }
      showToast("Share link copied");
    });
  }
})();
