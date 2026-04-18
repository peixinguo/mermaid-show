const DEFAULT_CODE = `flowchart TD
    A[Input Mermaid] --> B{Syntax valid?}
    B -- Yes --> C[Render SVG]
    B -- No --> D[Show error]
    C --> E[Download or copy]`;

const input = document.getElementById("mermaid-input");
const preview = document.getElementById("preview");
const status = document.getElementById("status");
const renderBtn = document.getElementById("render-btn");
const resetBtn = document.getElementById("reset-btn");
const copyBtn = document.getElementById("copy-btn");
const downloadBtn = document.getElementById("download-btn");

let renderCount = 0;
let mermaidApi;

function setStatus(message, isError = false) {
  status.textContent = message;
  status.style.color = isError ? "#dc2626" : "#516079";
}

async function renderDiagram() {
  if (!mermaidApi) {
    setStatus("Mermaid runtime is still loading. Please retry.", true);
    return;
  }
  const code = input.value.trim();
  if (!code) {
    preview.innerHTML = "";
    setStatus("Please enter Mermaid code before rendering.", true);
    return;
  }

  try {
    renderCount += 1;
    const elementId = `diagram-${renderCount}`;
    const result = await mermaidApi.render(elementId, code);
    preview.innerHTML = result.svg;
    setStatus("Rendered successfully.");
  } catch (error) {
    setStatus(`Render failed: ${error.message}`, true);
  }
}

function resetEditor() {
  input.value = DEFAULT_CODE;
  void renderDiagram();
}

async function copySvg() {
  const svg = preview.querySelector("svg");
  if (!svg) {
    setStatus("No rendered SVG to copy.", true);
    return;
  }

  try {
    await navigator.clipboard.writeText(svg.outerHTML);
    setStatus("SVG copied to clipboard.");
  } catch (error) {
    setStatus(`Copy failed: ${error.message}`, true);
  }
}

function downloadSvg() {
  const svg = preview.querySelector("svg");
  if (!svg) {
    setStatus("No rendered SVG to download.", true);
    return;
  }

  const blob = new Blob([svg.outerHTML], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "diagram.svg";
  anchor.click();
  URL.revokeObjectURL(url);
  setStatus("SVG downloaded.");
}

renderBtn.addEventListener("click", () => {
  void renderDiagram();
});
resetBtn.addEventListener("click", resetEditor);
copyBtn.addEventListener("click", () => {
  void copySvg();
});
downloadBtn.addEventListener("click", downloadSvg);

input.value = DEFAULT_CODE;

async function bootstrapMermaid() {
  try {
    const response = await fetch("vendor/mermaid.bundle.txt");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const source = await response.text();
    const script = document.createElement("script");
    script.textContent = source;
    document.head.appendChild(script);
    if (!window.mermaid) {
      throw new Error("window.mermaid unavailable after script injection");
    }
    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: "default",
    });
    mermaidApi = window.mermaid;
    await renderDiagram();
  } catch (error) {
    setStatus(`Failed to load Mermaid runtime: ${error.message}`, true);
  }
}

void bootstrapMermaid();
