"""GitDiagram-style Web UI & in-memory GitHub repository analyzer (Cobalt & Electric Orange)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from flask import Flask


_GITHUB_UI_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CodeInArchitectureOut — GitHub Architecture Visualizer</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"></script>
  <style>
    :root {
      --bg: #060b19;
      --bg-2: #0a1226;
      --card: rgba(255, 255, 255, 0.04);
      --border: rgba(148, 163, 184, 0.16);
      --text: #e8edf5;
      --muted: #94a3b8;
      --cobalt: #3b82f6;
      --orange: #f97316;
      --grad: linear-gradient(135deg, #3b82f6 0%, #f97316 100%);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
      background: radial-gradient(circle at 15% 0%, rgba(59,130,246,0.14), transparent 45%),
                  radial-gradient(circle at 85% 10%, rgba(249,115,22,0.12), transparent 40%),
                  var(--bg);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }
    header {
      border-bottom: 1px solid var(--border);
      background: rgba(6, 11, 25, 0.85);
      backdrop-filter: blur(12px);
      padding: 14px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      position: sticky;
      top: 0;
      z-index: 20;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.05rem;
      letter-spacing: -0.02em;
    }
    .brand-dot {
      width: 12px;
      height: 12px;
      border-radius: 4px;
      background: var(--grad);
      box-shadow: 0 0 12px rgba(249, 115, 22, 0.6);
    }
    .nav-actions { display: flex; gap: 10px; align-items: center; }
    .btn {
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      transition: all 0.15s ease;
      text-decoration: none;
    }
    .btn:hover { border-color: var(--cobalt); background: rgba(59, 130, 246, 0.12); }
    .btn-primary {
      background: var(--grad);
      border: none;
      color: #fff;
      box-shadow: 0 4px 16px rgba(59, 130, 246, 0.28);
    }
    .btn-primary:hover { opacity: 0.92; transform: translateY(-1px); }
    main {
      max-width: 1240px;
      width: 100%;
      margin: 0 auto;
      padding: 36px 24px 60px;
      flex: 1;
    }
    .hero { text-align: center; margin-bottom: 28px; }
    .hero h1 {
      font-size: 2.2rem;
      font-weight: 800;
      letter-spacing: -0.03em;
      margin-bottom: 10px;
    }
    .hero h1 span {
      background: var(--grad);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .hero p { color: var(--muted); font-size: 0.98rem; max-width: 640px; margin: 0 auto; }
    .search-box {
      margin: 24px auto 0;
      max-width: 760px;
      display: flex;
      gap: 10px;
      background: var(--bg-2);
      border: 1px solid var(--border);
      padding: 8px;
      border-radius: 14px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .search-box input {
      flex: 1;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text);
      font-size: 0.95rem;
      padding: 8px 12px;
      font-family: "JetBrains Mono", monospace;
    }
    .examples {
      margin-top: 12px;
      display: flex;
      justify-content: center;
      gap: 8px;
      flex-wrap: wrap;
      font-size: 0.8rem;
      color: var(--muted);
    }
    .chip {
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      cursor: pointer;
      font-family: "JetBrains Mono", monospace;
    }
    .chip:hover { border-color: var(--orange); color: var(--orange); }
    .workspace {
      margin-top: 28px;
      background: var(--bg-2);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      display: none;
    }
    .toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 18px;
      border-bottom: 1px solid var(--border);
      flex-wrap: wrap;
      gap: 10px;
    }
    .tabs { display: flex; gap: 6px; }
    .tab {
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--muted);
      cursor: pointer;
      border: 1px solid transparent;
      background: transparent;
    }
    .tab.active {
      color: #fff;
      background: rgba(59, 130, 246, 0.18);
      border-color: var(--cobalt);
    }
    .toolbar-right { display: flex; gap: 8px; align-items: center; }
    select {
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      padding: 6px 10px;
      border-radius: 8px;
      font-size: 0.85rem;
    }
    .diagram-canvas {
      padding: 28px;
      min-height: 600px;
      display: flex;
      align-items: flex-start;
      justify-content: center;
      overflow: auto;
      background: #070d1d;
    }
    .diagram-canvas svg {
      width: 100%;
      max-width: 1150px;
      height: auto;
      min-height: 480px;
    }
    .status {
      text-align: center;
      padding: 20px;
      color: var(--muted);
      font-size: 0.92rem;
    }
    .error { color: #f87171; }
    /* Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.7);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 50;
      padding: 20px;
    }
    .modal {
      background: var(--bg-2);
      border: 1px solid var(--border);
      border-radius: 16px;
      max-width: 680px;
      width: 100%;
      max-height: 90vh;
      overflow-y: auto;
      padding: 24px;
    }
    .modal pre {
      max-height: 52vh;
      overflow: auto;
    }
    .modal h2 { font-size: 1.2rem; margin-bottom: 8px; }
    .modal p { color: var(--muted); font-size: 0.9rem; margin-bottom: 14px; }
    pre {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      overflow-x: auto;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.8rem;
      color: #cbd5e1;
      margin-bottom: 14px;
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <div class="brand-dot"></div>
      <span>CodeInArchitectureOut</span>
    </div>
    <div class="nav-actions">
      <button class="btn" onclick="openSyncModal()">GitHub Sync Setup</button>
    </div>
  </header>

  <main>
    <div class="hero">
      <h1>Turn any <span>GitHub Repo</span> into Architecture Diagrams</h1>
      <p>Paste a public GitHub URL or <code>owner/repo</code>. Analyzed in memory with zero local cloning.</p>
      <form class="search-box" onsubmit="event.preventDefault(); analyzeRepo();">
        <input id="repoInput" type="text" placeholder="https://github.com/176Anjali/CodeInArchitectureOut" value="{{ initial_repo }}" />
        <button class="btn btn-primary" type="submit" id="analyzeBtn">Generate Diagrams</button>
      </form>
      <div class="examples">
        <span>Try:</span>
        <span class="chip" onclick="quickRun('176Anjali/CodeInArchitectureOut')">176Anjali/CodeInArchitectureOut</span>
        <span class="chip" onclick="quickRun('pallets/flask')">pallets/flask</span>
        <span class="chip" onclick="quickRun('tiangolo/fastapi')">tiangolo/fastapi</span>
      </div>
    </div>

    <div id="statusMsg" class="status"></div>

    <div class="workspace" id="workspace">
      <div class="toolbar">
        <div class="tabs">
          <button class="tab active" data-level="l0" onclick="switchLevel('l0')">L0 · Overview</button>
          <button class="tab" data-level="l1" onclick="switchLevel('l1')">L1 · Modules</button>
          <button class="tab" data-level="l2" onclick="switchLevel('l2')">L2 · Components</button>
        </div>
        <div class="toolbar-right">
          <select id="moduleSelect" style="display:none;" onchange="renderCurrent()"></select>
          <button class="btn" onclick="zoomDiagram(0.85)">-</button>
          <button class="btn" onclick="zoomDiagram(1, true)">Fit</button>
          <button class="btn" onclick="zoomDiagram(1.15)">+</button>
          <button class="btn" onclick="copyMermaid()">Copy Mermaid</button>
          <button class="btn" onclick="downloadSvg()">Export SVG</button>
        </div>
      </div>
      <div class="diagram-canvas" id="diagramCanvas"></div>
    </div>
  </main>

  <div class="modal-backdrop" id="syncModal" onclick="if(event.target===this) closeSyncModal()">
    <div class="modal">
      <h2>GitHub Sync — Auto-Update on Commits</h2>
      <p>Add <code>.github/workflows/codeinarchitectureout-sync.yml</code> to your repository so every push automatically updates your architecture diagrams:</p>
      <pre id="syncYaml">name: CodeInArchitectureOut Sync
on:
  push:
    branches: [ main, master ]

permissions:
  contents: write

jobs:
  sync-architecture:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: 176Anjali/CodeInArchitectureOut@main
      - name: Commit updated diagrams
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add .archilens/
          git diff --staged --quiet || git commit -m "chore: sync architecture diagrams"
          git push</pre>
      <ol style="color:var(--muted); font-size:0.85rem; padding-left:20px; margin-bottom:16px; line-height:1.6;">
        <li>Create <code>.github/workflows/codeinarchitectureout-sync.yml</code> in your repository and paste the workflow above.</li>
        <li>In your GitHub repo, go to <strong>Settings → Actions → General → Workflow permissions</strong>, select <strong>Read and write permissions</strong>, and click <strong>Save</strong>.</li>
        <li>Commit and push the workflow to your <code>main</code> (or <code>master</code>) branch.</li>
        <li>Open your repository's <strong>Actions</strong> tab on GitHub to verify <strong>CodeInArchitectureOut Sync</strong> runs automatically on every push.</li>
      </ol>
      <div style="display:flex; justify-content:flex-end; gap:10px;">
        <button class="btn" onclick="copySyncYaml()">Copy Workflow</button>
        <button class="btn btn-primary" onclick="closeSyncModal()">Done</button>
      </div>
    </div>
  </div>

  <script>
    mermaid.initialize({ startOnLoad: false, theme: 'dark', securityLevel: 'loose' });

    let currentData = null;
    let currentLevel = 'l0';
    let currentZoom = 1;

    function zoomDiagram(factor, reset = false) {
      currentZoom = reset ? 1 : Math.min(2.5, Math.max(0.4, currentZoom * factor));
      const svg = document.querySelector('#diagramCanvas svg');
      if (svg) {
        svg.style.transform = `scale(${currentZoom})`;
        svg.style.transformOrigin = 'top center';
      }
    }

    function quickRun(repo) {
      document.getElementById('repoInput').value = repo;
      analyzeRepo();
    }

    async function analyzeRepo() {
      const repoUrl = document.getElementById('repoInput').value.trim();
      if (!repoUrl) return;
      const status = document.getElementById('statusMsg');
      const btn = document.getElementById('analyzeBtn');
      status.className = 'status';
      status.textContent = 'Fetching repository in memory and analyzing architecture...';
      btn.disabled = true;

      try {
        const res = await fetch('/api/analyze-github', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ repo_url: repoUrl })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Analysis failed');

        currentData = data;
        const select = document.getElementById('moduleSelect');
        select.innerHTML = '';
        (data.modules || []).forEach(m => {
          const opt = document.createElement('option');
          opt.value = m;
          opt.textContent = m;
          select.appendChild(opt);
        });

        document.getElementById('workspace').style.display = 'block';
        status.textContent = `${data.owner}/${data.repo} — ${data.stats.modules} modules, ${data.stats.files} files`;
        switchLevel('l0');
      } catch (err) {
        status.className = 'status error';
        status.textContent = err.message;
      } finally {
        btn.disabled = false;
      }
    }

    function switchLevel(level) {
      currentLevel = level;
      document.querySelectorAll('.tab').forEach(t => {
        t.classList.toggle('active', t.dataset.level === level);
      });
      document.getElementById('moduleSelect').style.display = (level === 'l2') ? 'inline-block' : 'none';
      renderCurrent();
    }

    function getActiveMermaid() {
      if (!currentData) return '';
      if (currentLevel === 'l0') return currentData.l0 || '';
      if (currentLevel === 'l1') return currentData.l1 || '';
      const mod = document.getElementById('moduleSelect').value;
      return (currentData.l2 && currentData.l2[mod]) || '';
    }

    async function renderCurrent() {
      const code = getActiveMermaid();
      const canvas = document.getElementById('diagramCanvas');
      if (!code) {
        canvas.innerHTML = '<div class="status">No diagram data for this level.</div>';
        return;
      }
      try {
        const { svg } = await mermaid.render('mermaid-' + Date.now(), code);
        canvas.innerHTML = svg;
      } catch (e) {
        canvas.innerHTML = `<pre>${code}</pre>`;
      }
    }

    function copyMermaid() {
      navigator.clipboard.writeText(getActiveMermaid());
    }

    function downloadSvg() {
      const svg = document.getElementById('diagramCanvas').innerHTML;
      const blob = new Blob([svg], { type: 'image/svg+xml' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `architecture-${currentLevel}.svg`;
      a.click();
    }

    function openSyncModal() { document.getElementById('syncModal').style.display = 'flex'; }
    function closeSyncModal() { document.getElementById('syncModal').style.display = 'none'; }
    function copySyncYaml() { navigator.clipboard.writeText(document.getElementById('syncYaml').textContent); }

    if (document.getElementById('repoInput').value.trim()) {
      analyzeRepo();
    }
  </script>
</body>
</html>
"""


def register_github_routes(app: Flask, use_ai: bool = False) -> None:
    """Register GitDiagram-style GitHub URL routes and in-memory analysis API."""
    from flask import jsonify, render_template_string, request

    from codeinarchitectureout.config import load_config
    from codeinarchitectureout.engine import analyze_repository
    from codeinarchitectureout.generators.mermaid import (
        generate_component_detail,
        generate_module_architecture,
        generate_system_context,
    )
    from codeinarchitectureout.utils.github_fetcher import GitHubMemoryFetcher

    @app.route("/github")
    @app.route("/<owner>/<repo>")
    def github_ui(owner: str | None = None, repo: str | None = None) -> str:
        initial = f"{owner}/{repo}" if owner and repo else ""
        return render_template_string(_GITHUB_UI_HTML, initial_repo=initial)

    @app.route("/api/analyze-github", methods=["POST"])
    def api_analyze_github() -> Any:
        payload = request.get_json(silent=True) or {}
        repo_url = (payload.get("repo_url") or "").strip()
        if not repo_url:
            return jsonify({"error": "Please provide a GitHub repository URL or owner/repo."}), 400

        fetcher = GitHubMemoryFetcher()
        try:
            with fetcher.open_in_memory(repo_url) as (repo_root, owner, repo):
                config = load_config(repo_root)
                if not getattr(config, "project_name", None) or config.project_name == "Unnamed Project":
                    config.project_name = f"{owner}/{repo}"
                snapshot = analyze_repository(repo_root, config=config, use_ai=use_ai)

                def _strip_fence(text: str | None) -> str:
                    if not text:
                        return ""
                    if "```mermaid" in text:
                        part = text.split("```mermaid", 1)[1]
                        return part.split("```", 1)[0].strip()
                    return text.strip()

                def _enhance_l1_edges(mermaid_text: str) -> str:
                    role_map = [
                        (("conf", "config", "settings", "env"), "configures", True),
                        (("cache", "redis", "memcache"), "caches", True),
                        (("util", "helper", "common", "shared"), "uses helpers", True),
                        (("lib", "core", "engine"), "calls core", False),
                        (("db", "model", "orm", "sql", "repo", "store", "r2"), "persists / queries", False),
                        (("view", "route", "url", "api", "endpoint", "controller", "server"), "routes to", False),
                        (("template", "ui", "html", "render", "component", "app", "page"), "renders", False),
                        (("form", "schema", "valid", "serializer"), "validates", False),
                        (("middleware", "auth", "guard", "filter"), "intercepts", False),
                        (("task", "job", "worker", "queue", "async", "dispatch"), "dispatches", False),
                        (("hook", "event", "signal"), "triggers", False),
                        (("script", "cli"), "executes", True),
                        (("test", "spec"), "verifies", True),
                    ]
                    layer_rules = [
                        ("UI_LAYER", "UI & PRESENTATION", ("ui", "view", "page", "component", "template", "app", "render", "hook", "diagram", "video")),
                        ("API_LAYER", "API & SERVER", ("server", "api", "route", "controller", "endpoint", "mcp", "middleware", "auth", "dispatch")),
                        ("CORE_LAYER", "CORE & DOMAIN", ("core", "engine", "lib", "feature", "service", "model", "schema", "form", "util", "script", "src", "root")),
                        ("INFRA_LAYER", "STORAGE & INFRA", ("db", "store", "cache", "redis", "r2", "cloudflare", "conf", "config", "env", "test")),
                    ]
                    nodes: dict[str, str] = {}
                    edges: list[str] = []
                    for line in mermaid_text.splitlines():
                        stripped = line.strip()
                        if not stripped or stripped.startswith(("flowchart", "graph", "%%", "classDef", "style", "subgraph", "end")):
                            continue
                        if " --> " in stripped:
                            left, right = stripped.split(" --> ", 1)
                            target_low = right.lower()
                            label, dashed = "depends on", False
                            for keys, lbl, is_dashed in role_map:
                                if any(k in target_low for k in keys):
                                    label, dashed = lbl, is_dashed
                                    break
                            arrow = "-.->" if dashed else "-->"
                            edges.append(f"    {left} {arrow}|{label}| {right}")
                        elif "[" in stripped and "]" in stripped:
                            nid = stripped.split("[", 1)[0].strip()
                            nodes[nid] = stripped

                    if not nodes:
                        return mermaid_text

                    def _shape_node(nid: str, decl: str, layer_id: str) -> str:
                        label = decl.split("[", 1)[1].rsplit("]", 1)[0].strip()
                        low = label.lower()
                        if any(k in low for k in ("db", "store", "cache", "redis", "r2", "sql", "model")):
                            return f"{nid}[({label})]:::{layer_id}"
                        if any(k in low for k in ("conf", "config", "env", "hook", "middleware")):
                            return f"{nid}{{{{{label}}}}}:::{layer_id}"
                        if layer_id in ("UI_LAYER", "API_LAYER") or any(k in low for k in ("root", "app", "server", "api")):
                            return f"{nid}([{label}]):::{layer_id}"
                        return f"{nid}({label}):::{layer_id}"

                    buckets: dict[str, list[str]] = {lid: [] for lid, _, _ in layer_rules}
                    for nid, decl in nodes.items():
                        low = decl.lower()
                        placed = False
                        for lid, _, keys in layer_rules:
                            if any(k in low for k in keys):
                                buckets[lid].append(_shape_node(nid, decl, lid))
                                placed = True
                                break
                        if not placed:
                            buckets["CORE_LAYER"].append(_shape_node(nid, decl, "CORE_LAYER"))

                    out = ["flowchart TD"]
                    for lid, title, _ in layer_rules:
                        if buckets[lid]:
                            out.append(f'    subgraph {lid}["{title}"]')
                            for decl in buckets[lid]:
                                out.append(f"        {decl}")
                            out.append("    end")
                    out.extend(edges)
                    out.extend([
                        "    classDef UI_LAYER fill:#1d4ed8,stroke:#60a5fa,color:#ffffff,stroke-width:1.5px",
                        "    classDef API_LAYER fill:#c2410c,stroke:#fb923c,color:#ffffff,stroke-width:1.5px",
                        "    classDef CORE_LAYER fill:#0369a1,stroke:#38bdf8,color:#ffffff,stroke-width:1.5px",
                        "    classDef INFRA_LAYER fill:#6d28d9,stroke:#c4b5fd,color:#ffffff,stroke-width:1.5px",
                        "    style UI_LAYER fill:#0f1d3a,stroke:#3b82f6,stroke-width:1.5px,color:#93c5fd",
                        "    style API_LAYER fill:#1e1429,stroke:#f97316,stroke-width:1.5px,color:#fdba74",
                        "    style CORE_LAYER fill:#0c1a2b,stroke:#38bdf8,stroke-width:1.5px,color:#7dd3fc",
                        "    style INFRA_LAYER fill:#141824,stroke:#a78bfa,stroke-width:1.5px,color:#c4b5fd",
                    ])
                    return "\n".join(out)

                l0 = _strip_fence(generate_system_context(snapshot, config))
                l1 = _enhance_l1_edges(_strip_fence(generate_module_architecture(snapshot)))
                l2 = {}
                modules = []
                module_nodes = snapshot.get_module_nodes()
                for node in module_nodes:
                    modules.append(node.name)
                    l2[node.name] = _strip_fence(generate_component_detail(snapshot, node.id))
                return jsonify(
                    {
                        "owner": owner,
                        "repo": repo,
                        "l0": l0,
                        "l1": l1,
                        "l2": l2,
                        "modules": modules,
                        "stats": {
                            "modules": len(module_nodes),
                            "files": getattr(snapshot, "total_files", None)
                            or sum(len(getattr(n, "files", [])) for n in module_nodes),
                        },
                    }
                )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Failed to analyze repository: {exc}"}), 500
