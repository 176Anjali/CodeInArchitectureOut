"""Independent Cobalt & Electric Orange Flask Web UI for CodeInArchitectureOut."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template_string, request

from codeinarchitectureout.analyzers import analyze_directory, analyze_github_repo
from codeinarchitectureout.generators import (
    generate_l0_mermaid,
    generate_l1_mermaid,
    generate_l2_mermaid,
    generate_markdown_docs,
)

_UI_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CodeInArchitectureOut — Architecture Visualizer</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"></script>
  <style>
    :root {
      --bg: #060b19; --bg-2: #0a1226; --card: rgba(255,255,255,.04);
      --border: rgba(148,163,184,.16); --text: #e8edf5; --muted: #94a3b8;
      --cobalt: #3b82f6; --orange: #f97316;
      --grad: linear-gradient(135deg, #3b82f6 0%, #f97316 100%);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Inter", sans-serif; color: var(--text); min-height: 100vh;
      background: radial-gradient(circle at 15% 0%, rgba(59,130,246,.14), transparent 45%),
                  radial-gradient(circle at 85% 10%, rgba(249,115,22,.12), transparent 40%), var(--bg);
    }
    header {
      border-bottom: 1px solid var(--border); background: rgba(6,11,25,.85);
      backdrop-filter: blur(12px); padding: 14px 28px; display: flex;
      align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 20;
    }
    .brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 1.05rem; }
    .brand-dot { width: 12px; height: 12px; border-radius: 4px; background: var(--grad); }
    .btn {
      padding: 8px 14px; border-radius: 10px; font-size: .85rem; font-weight: 600;
      cursor: pointer; border: 1px solid var(--border); background: var(--card); color: var(--text);
    }
    .btn:hover { border-color: var(--cobalt); background: rgba(59,130,246,.12); }
    .btn-primary { background: var(--grad); border: none; color: #fff; }
    main { max-width: 1240px; margin: 0 auto; padding: 32px 24px 60px; }
    .hero { text-align: center; margin-bottom: 24px; }
    .hero h1 { font-size: 2.1rem; font-weight: 800; margin-bottom: 8px; }
    .hero h1 span { background: var(--grad); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .hero p { color: var(--muted); font-size: .95rem; }
    .search-box {
      margin: 20px auto 0; max-width: 780px; display: flex; gap: 10px;
      background: var(--bg-2); border: 1px solid var(--border); padding: 8px; border-radius: 14px;
    }
    .search-box input {
      flex: 1; background: transparent; border: none; outline: none; color: var(--text);
      font-size: .92rem; padding: 8px 12px; font-family: "JetBrains Mono", monospace;
    }
    .workspace {
      margin-top: 24px; background: var(--bg-2); border: 1px solid var(--border);
      border-radius: 16px; overflow: hidden; display: none;
    }
    .toolbar {
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 18px; border-bottom: 1px solid var(--border); flex-wrap: wrap; gap: 10px;
    }
    .tabs { display: flex; gap: 6px; }
    .tab {
      padding: 7px 14px; border-radius: 8px; font-size: .85rem; font-weight: 600;
      color: var(--muted); cursor: pointer; border: 1px solid transparent; background: transparent;
    }
    .tab.active { color: #fff; background: rgba(59,130,246,.18); border-color: var(--cobalt); }
    .toolbar-right { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    select { background: var(--bg); color: var(--text); border: 1px solid var(--border); padding: 6px 10px; border-radius: 8px; }
    .diagram-canvas {
      padding: 28px; min-height: 580px; display: flex; align-items: flex-start;
      justify-content: center; overflow: auto; background: #070d1d; cursor: grab;
    }
    .diagram-canvas svg { width: 100%; max-width: 1150px; height: auto; min-height: 460px; }
    .docs-panel { padding: 28px; background: #070d1d; display: none; white-space: pre-wrap; font-family: "JetBrains Mono", monospace; font-size: .85rem; line-height: 1.6; }
    .status { text-align: center; padding: 16px; color: var(--muted); font-size: .9rem; }
    .error { color: #f87171; }
    .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,.7); display: none; align-items: center; justify-content: center; z-index: 50; padding: 20px; }
    .modal { background: var(--bg-2); border: 1px solid var(--border); border-radius: 16px; max-width: 680px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 24px; }
    .modal pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px; overflow: auto; max-height: 48vh; font-family: "JetBrains Mono", monospace; font-size: .8rem; margin: 12px 0; }
  </style>
</head>
<body>
  <header>
    <div class="brand"><div class="brand-dot"></div><span>CodeInArchitectureOut</span></div>
    <button class="btn" onclick="document.getElementById('syncModal').style.display='flex'">GitHub Sync Setup</button>
  </header>
  <main>
    <div class="hero">
      <h1>Turn any <span>GitHub Repo or Local Folder</span> into Architecture Diagrams</h1>
      <p>Independent static analysis. Zero local cloning for GitHub URLs. No LLM required.</p>
      <form class="search-box" onsubmit="event.preventDefault(); runAnalyze();">
        <input id="targetInput" type="text" placeholder="https://github.com/176Anjali/CodeInArchitectureOut  or  D:\my-project" />
        <button class="btn btn-primary" type="submit" id="analyzeBtn">Generate Diagrams</button>
      </form>
    </div>
    <div id="statusMsg" class="status"></div>
    <div class="workspace" id="workspace">
      <div class="toolbar">
        <div class="tabs">
          <button class="tab active" data-tab="l0" onclick="switchTab('l0')">L0 · Context</button>
          <button class="tab" data-tab="l1" onclick="switchTab('l1')">L1 · Architecture</button>
          <button class="tab" data-tab="l2" onclick="switchTab('l2')">L2 · Components</button>
          <button class="tab" data-tab="docs" onclick="switchTab('docs')">Documentation</button>
        </div>
        <div class="toolbar-right">
          <select id="moduleSelect" style="display:none;" onchange="renderCurrent()"></select>
          <button class="btn" onclick="zoomDiagram(0.85)">-</button>
          <button class="btn" onclick="zoomDiagram(1, true)">Fit</button>
          <button class="btn" onclick="zoomDiagram(1.15)">+</button>
          <button class="btn" onclick="downloadText(getActiveMermaid(), `diagram-${currentTab}.mmd`, 'text/plain')">.mmd</button>
          <button class="btn" onclick="downloadSvg()">.svg</button>
          <button class="btn" onclick="downloadPng()">.png</button>
          <button class="btn" onclick="downloadText(currentData?.docs || '', 'ARCHITECTURE.md', 'text/markdown')">.md</button>
        </div>
      </div>
      <div class="diagram-canvas" id="diagramCanvas"></div>
      <div class="docs-panel" id="docsPanel"></div>
    </div>
  </main>
  <div class="modal-backdrop" id="syncModal" onclick="if(event.target===this) this.style.display='none'">
    <div class="modal">
      <h2>GitHub Sync — Auto-Update on Commits</h2>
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
      - name: Commit updated documentation
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add ARCHITECTURE.md
          git diff --staged --quiet || git commit -m "chore: sync architecture documentation"
          git push</pre>
      <div style="display:flex; justify-content:flex-end; gap:10px;">
        <button class="btn" onclick="navigator.clipboard.writeText(document.getElementById('syncYaml').textContent)">Copy Workflow</button>
        <button class="btn btn-primary" onclick="document.getElementById('syncModal').style.display='none'">Done</button>
      </div>
    </div>
  </div>
  <script>
    mermaid.initialize({ startOnLoad: false, theme: 'dark', securityLevel: 'loose' });
    let currentData = null, currentTab = 'l0', currentZoom = 1;

    function zoomDiagram(factor, reset = false) {
      currentZoom = reset ? 1 : Math.min(2.5, Math.max(0.4, currentZoom * factor));
      const svg = document.querySelector('#diagramCanvas svg');
      if (svg) { svg.style.transform = `scale(${currentZoom})`; svg.style.transformOrigin = 'top center'; }
    }

    async function runAnalyze() {
      const target = document.getElementById('targetInput').value.trim();
      if (!target) return;
      const status = document.getElementById('statusMsg'), btn = document.getElementById('analyzeBtn');
      status.className = 'status'; status.textContent = 'Analyzing architecture...'; btn.disabled = true;
      try {
        const res = await fetch('/api/analyze', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ target })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Analysis failed');
        currentData = data;
        const sel = document.getElementById('moduleSelect');
        sel.innerHTML = '';
        (data.modules || []).forEach(m => {
          const o = document.createElement('option'); o.value = m; o.textContent = m; sel.appendChild(o);
        });
        document.getElementById('workspace').style.display = 'block';
        status.textContent = `${data.project_name} — ${data.stats.modules} modules, ${data.stats.files} files`;
        switchTab('l0');
      } catch (e) {
        status.className = 'status error'; status.textContent = e.message;
      } finally { btn.disabled = false; }
    }

    function switchTab(tab) {
      currentTab = tab;
      document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === tab));
      document.getElementById('moduleSelect').style.display = (tab === 'l2') ? 'inline-block' : 'none';
      const isDocs = (tab === 'docs');
      document.getElementById('diagramCanvas').style.display = isDocs ? 'none' : 'flex';
      document.getElementById('docsPanel').style.display = isDocs ? 'block' : 'none';
      if (isDocs) document.getElementById('docsPanel').textContent = currentData?.docs || '';
      else renderCurrent();
    }

    function getActiveMermaid() {
      if (!currentData) return '';
      if (currentTab === 'l0') return currentData.l0 || '';
      if (currentTab === 'l1') return currentData.l1 || '';
      return (currentData.l2 && currentData.l2[document.getElementById('moduleSelect').value]) || '';
    }

    async function renderCurrent() {
      const code = getActiveMermaid(), canvas = document.getElementById('diagramCanvas');
      if (!code) { canvas.innerHTML = '<div class="status">No diagram data.</div>'; return; }
      const { svg } = await mermaid.render('m-' + Date.now(), code);
      canvas.innerHTML = svg;
    }

    function downloadText(content, filename, mime) {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([content], { type: mime }));
      a.download = filename; a.click();
    }
    function downloadSvg() {
      downloadText(document.getElementById('diagramCanvas').innerHTML, `diagram-${currentTab}.svg`, 'image/svg+xml');
    }
    function downloadPng() {
      const svgEl = document.querySelector('#diagramCanvas svg');
      if (!svgEl) return;
      const xml = new XMLSerializer().serializeToString(svgEl);
      const img = new Image();
      img.onload = () => {
        const c = document.createElement('canvas');
        c.width = img.width || 1200; c.height = img.height || 800;
        const ctx = c.getContext('2d');
        ctx.fillStyle = '#070d1d'; ctx.fillRect(0, 0, c.width, c.height);
        ctx.drawImage(img, 0, 0);
        c.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `diagram-${currentTab}.png`; a.click(); });
      };
      img.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(xml)));
    }
  </script>
</body>
</html>
"""


def create_app() -> Flask:
    """Create the independent CodeInArchitectureOut Flask application."""
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        return render_template_string(_UI_HTML)

    @app.route("/api/analyze", methods=["POST"])
    def api_analyze() -> Any:
        payload = request.get_json(silent=True) or {}
        target = (payload.get("target") or payload.get("repo_url") or payload.get("local_path") or "").strip()
        if not target:
            return jsonify({"error": "Provide a GitHub URL, owner/repo, or local folder path."}), 400

        try:
            local_candidate = Path(target)
            if local_candidate.exists() and local_candidate.is_dir():
                model = analyze_directory(local_candidate)
            else:
                model = analyze_github_repo(target)

            return jsonify(
                {
                    "project_name": model.project_name,
                    "source_type": model.source_type,
                    "l0": generate_l0_mermaid(model),
                    "l1": generate_l1_mermaid(model),
                    "l2": {m.name: generate_l2_mermaid(model, m.name) for m in model.modules},
                    "modules": [m.name for m in model.modules],
                    "docs": generate_markdown_docs(model),
                    "stats": {
                        "modules": len(model.modules),
                        "files": model.total_files,
                    },
                }
            )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Analysis failed: {exc}"}), 500

    return app
