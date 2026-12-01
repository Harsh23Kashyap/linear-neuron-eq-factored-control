import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Model = "D" | "T" | "F" | "I";
interface Cell {
  id: string; lr: string; bs: string; mean_claims: string[];
  mean: Record<Model, string>;
  gaps: { a: Model; b: Model; claim: string; value: string }[];
  paper: { claim: string; D: string; T: string; I: string } | null;
}
interface Prefs { setting: string; a: Model; b: Model }

const MODELS: Model[] = ["D", "T", "F", "I"];
const NAMES: Record<Model, string> = { D: "D, compiled eq join", T: "T, type-preserving join", F: "F, learned head (our control)", I: "I, one network on both images" };
const PREFS_KEY = "study-compiled-parity-prefs";
const DEFAULTS: Prefs = { setting: "primary", a: "D", b: "F" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

const SVG_NS = "http://www.w3.org/2000/svg";
function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function settingLabel(c: Cell): string { return `lr ${c.lr}, batch ${c.bs}`; }

function render(data: StudyData): void {
  const cells = data.cells as Cell[];
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const saved = readPrefs<Prefs>(PREFS_KEY, DEFAULTS);
  const prefs: Prefs = {
    setting: cells.some((c) => c.id === saved.setting) ? saved.setting : DEFAULTS.setting,
    a: MODELS.includes(saved.a) ? saved.a : DEFAULTS.a,
    b: MODELS.includes(saved.b) && saved.b !== saved.a ? saved.b : (saved.a === "F" ? "D" : "F"),
  };

  app.replaceChildren();
  const controls = el("div", { class: "controls" });
  const fs = el("fieldset", { class: "settings" });
  fs.append(el("legend", {}, "Setting"));
  for (const c of cells) {
    const label = el("label", { class: "radio-card" });
    const input = el("input", { type: "radio", name: "setting", value: c.id, "data-setting": c.id });
    if (c.id === prefs.setting) input.checked = true;
    label.append(input, el("span", {}, settingLabel(c)));
    fs.append(label);
  }
  const pickers = el("div", { class: "pickers" });
  const makeSelect = (id: string, labelText: string, value: Model) => {
    const wrap = el("label", { class: "picker", for: id });
    wrap.append(el("span", {}, labelText));
    const select = el("select", { id });
    for (const m of MODELS) { const o = el("option", { value: m }, NAMES[m]); if (m === value) o.selected = true; select.append(o); }
    wrap.append(select);
    pickers.append(wrap);
    return select;
  };
  const selA = makeSelect("model-a", "First model", prefs.a);
  const selB = makeSelect("model-b", "Second model", prefs.b);
  controls.append(fs, pickers);

  const result = el("div", { class: "result" });
  const chartWrap = el("div", { class: "scroll-region chart", role: "region", "aria-label": "Mean test accuracy chart", tabindex: "0" });
  const readout = el("div", { class: "readout" });
  const readHead = el("p", { id: "result", class: "readout-head", "aria-live": "polite" });
  const evidence = el("ul", { class: "evidence", id: "evidence" });
  const exportBtn = el("button", { type: "button", id: "export", class: "button primary" }, "Export this comparison");
  const note = el("p", { id: "pair-note", class: "muted" });
  readout.append(readHead, note, el("h3", {}, "Evidence for these values"), evidence, exportBtn);
  result.append(chartWrap, readout);
  app.append(controls, result);

  const current = (): Cell => cells.find((c) => c.id === prefs.setting)!;
  const gapFor = (c: Cell) => c.gaps.find((g) => (g.a === prefs.a && g.b === prefs.b) || (g.a === prefs.b && g.b === prefs.a)) ?? null;

  function drawChart(c: Cell): void {
    const W = 520, rowH = 44, top = 28, left = 210, right = 24, H = top + rowH * MODELS.length + 34;
    const x = (v: number) => left + v * (W - left - right);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title", class: "dotplot" });
    s.append(svg("title", { id: "chart-title" }, `Mean test accuracy over 5 seeds, ${settingLabel(c)}: ` + MODELS.map((m) => `${m} ${c.mean[m]}`).join(", ")));
    s.append(svg("line", { x1: x(0), x2: x(1), y1: H - 26, y2: H - 26, class: "axis" }));
    for (const t of [0, 1]) {
      s.append(svg("line", { x1: x(t), x2: x(t), y1: top - 8, y2: H - 26, class: "grid" }));
      s.append(svg("text", { x: x(t), y: H - 8, "text-anchor": "middle", class: "tick" }, String(t)));
    }
    s.append(svg("text", { x: left - 12, y: H - 8, "text-anchor": "end", class: "tick" }, "test accuracy"));
    MODELS.forEach((m, i) => {
      const y = top + i * rowH + rowH / 2;
      const chosen = m === prefs.a || m === prefs.b;
      s.append(svg("text", { x: 8, y: y + 5, class: chosen ? "row chosen" : "row" }, NAMES[m].split(",")[0] + (m === "F" ? " (ours)" : "")));
      s.append(svg("line", { x1: x(0), x2: x(1), y1: y, y2: y, class: "track" }));
      const paperVal = c.paper && m !== "F" ? c.paper[m as "D" | "T" | "I"] : null;
      if (paperVal) s.append(svg("line", { x1: x(+paperVal), x2: x(+paperVal), y1: y - 12, y2: y + 12, class: "paper" }));
      s.append(svg("circle", { cx: x(+c.mean[m]), cy: y, r: chosen ? 7 : 5, class: chosen ? "dot chosen" : "dot" }));
      s.append(svg("text", { x: x(+c.mean[m]) - 12, y: y - 12, "text-anchor": "end", class: "val" }, c.mean[m]));
    });
    chartWrap.replaceChildren(s);
    if (c.paper) {
      const legend = el("p", { class: "muted legend" }, `Dashed ticks: the paper's plotted levels for this setting (about ${c.paper.D} for D and T, about ${c.paper.I} for I), claim ${c.paper.claim}.`);
      chartWrap.append(legend);
    }
  }

  function update(): void {
    if (prefs.a === prefs.b) { prefs.b = prefs.a === "F" ? "D" : "F"; selB.value = prefs.b; }
    const c = current();
    drawChart(c);
    const gap = gapFor(c);
    readHead.textContent = `${settingLabel(c)}: ${NAMES[prefs.a].split(",")[0]} ${c.mean[prefs.a]} and ${NAMES[prefs.b].split(",")[0]} ${c.mean[prefs.b]}` + (gap ? `; claimed gap ${gap.a} minus ${gap.b} ${gap.value}` : "");
    note.textContent = gap ? "The gap is the one stated in the claim below, computed from unrounded per-seed accuracies." : "No claim states a gap for this pair in this setting, so none is computed here.";
    const ids = [...new Set([...c.mean_claims, ...(gap ? [gap.claim] : []), ...(c.paper ? [c.paper.claim] : [])])];
    evidence.replaceChildren(...ids.map((id) => {
      const cl = claims.get(id)!;
      const li = el("li");
      li.append(el("span", { class: "cid" }, id), el("span", { class: "clabel" }, (cl as { label?: string }).label ?? ""), el("span", { class: "ctext" }, cl.text));
      return li;
    }));
    writePrefs(PREFS_KEY, prefs);
  }

  fs.addEventListener("change", (e) => { const t = e.target as HTMLInputElement; if (t.name === "setting") { prefs.setting = t.value; update(); } });
  selA.addEventListener("change", () => { prefs.a = selA.value as Model; if (prefs.a === prefs.b) { prefs.b = prefs.a === "F" ? "D" : "F"; selB.value = prefs.b; } update(); });
  selB.addEventListener("change", () => { prefs.b = selB.value as Model; if (prefs.a === prefs.b) { prefs.a = prefs.b === "D" ? "F" : "D"; selA.value = prefs.a; } update(); });
  exportBtn.addEventListener("click", () => {
    const c = current();
    const gap = gapFor(c);
    const ids = [...new Set([...c.mean_claims, ...(gap ? [gap.claim] : [])])];
    downloadJson(`comparison-${c.id}-${prefs.a}-${prefs.b}.json`, {
      kind: "model-comparison", setting: { id: c.id, lr: c.lr, bs: c.bs }, model_a: prefs.a, model_b: prefs.b,
      mean_accuracy: { [prefs.a]: c.mean[prefs.a], [prefs.b]: c.mean[prefs.b] }, claimed_gap: gap,
    }, data, ids);
  });
  update();
}

const STEPS = [
  "Two test images enter, one per digit network.",
  "Each digit network turns its image into two output values.",
  "The join combines both outputs into the answer.",
  "The answer: same parity or not, checked against the label.",
];

function setupCircuit(): void {
  const stepText = document.querySelector<HTMLElement>("#step-text")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const nodes = [...document.querySelectorAll<SVGGElement>("#circuit-svg .node")];
  const pb = new Playback(STEPS.length, 1200, (i) => {
    stepText.textContent = STEPS[i];
    nodes.forEach((n) => n.classList.toggle("lit", Number(n.dataset.stage) <= i));
  }, (s) => { playstate.textContent = s; });
  const syncMotion = () => { play.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => pb.play());
  document.querySelector("#pause")!.addEventListener("click", () => pb.pause());
  document.querySelector("#reset")!.addEventListener("click", () => pb.reset());
  const swap = document.querySelector<HTMLButtonElement>("#swap")!;
  swap.addEventListener("click", () => {
    const toF = swap.getAttribute("aria-pressed") !== "true";
    swap.setAttribute("aria-pressed", String(toF));
    swap.textContent = toF ? "Show D's join" : "Show F's join";
    document.querySelector("#join-label")!.textContent = toF ? "learned head" : "compiled eq";
    document.querySelector("#join-sub")!.textContent = toF ? "model F, ours" : "model D";
    document.querySelector("#circuit-svg .join")!.classList.toggle("learned", toF);
  });
  pb.jump(0);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cells)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

setupCircuit();
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
