// The flow explorer: folder overview, files view, mind map. Inlined into flow.html by
// gnost/reporters/diagram_viewer.py after the page's data (SOURCE, META) and the libraries.
const RED = "#d32f2f", ORANGE = "#f57c00", GREEN = "#2da44e", BLUE = "#0969da", GREY = "#8b949e";

function parse(src) {
  const nodes = {}, edges = [], colors = {};
  for (const raw of src.split("\n")) {
    const line = raw.trim(); let m;
    if ((m = line.match(/^(\w+)\["(.*)"\]$/))) nodes[m[1]] = m[2].replace(/<br\/>.*$/, "");
    else if ((m = line.match(/^(\w+)\s+(-->|==>|-\.->)(?:\|[^|]*\|)?\s+(\w+)$/)))
      edges.push({ source: m[1], target: m[3], dashed: m[2] === "-.->", hard: m[2] === "==>" });
    else if ((m = line.match(/^linkStyle ([\d,]+) stroke:(#\w+)/)))
      m[1].split(",").forEach(i => colors[+i] = m[2]);
  }
  edges.forEach((e, i) => { e.cyc = colors[i] || (e.hard ? RED : null); });
  return { nodes, edges };
}

// mind-layout:start
// The mind map's model and radial layout, kept free of the page so a test can run it under
// Node and compare it with gnost/reporters/mindmap (the README image), which must match.
const MIND = Object.assign({ depth: 2, big: 40, gap: 15, ring: 150, topShare: 0.03, topMin: 5 }, META.mind || {});
const mindCmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);  // code-point order, like Python's sorted()

// nodes: id -> path; edges: [{source, target}]. Builds the folder tree and the highlights.
function mindModel(nodes, edges, meta) {
  const ids = Object.keys(nodes), idOf = {}, importers = {};
  ids.forEach(i => { idOf[nodes[i]] = i; importers[i] = new Set(); });
  edges.forEach(e => { if (importers[e.target] && nodes[e.source] !== undefined) importers[e.target].add(e.source); });
  const fanIn = {}; ids.forEach(i => { fanIn[i] = importers[i].size; });
  const entry = new Set((meta.entry || []).map(f => idOf[f]).filter(i => i !== undefined));
  const top = new Set(ids.filter(i => fanIn[i] > 1 && !entry.has(i))
    .sort((a, b) => fanIn[b] - fanIn[a] || mindCmp(nodes[a], nodes[b]))
    .slice(0, Math.max(MIND.topMin, Math.ceil(ids.length * MIND.topShare))));
  const root = { name: "", path: "", dirs: {}, files: [] };
  ids.forEach(id => {
    const parts = nodes[id].split("/"); let cur = root;
    for (let k = 0; k < parts.length - 1; k++)
      cur = cur.dirs[parts[k]] = cur.dirs[parts[k]] ||
        { name: parts[k], path: parts.slice(0, k + 1).join("/"), dirs: {}, files: [] };
    cur.files.push(id);
  });
  // a shared prefix (src/app/...) is one chain of single folders: start below it
  const prefix = []; let tree = root;
  while (!tree.files.length && Object.keys(tree.dirs).length === 1) { tree = Object.values(tree.dirs)[0]; prefix.push(tree.name); }
  const count = d => (d.n = d.files.length + Object.values(d.dirs).reduce((s, c) => s + count(c), 0));
  count(tree);
  const name = meta.project || "project", shared = prefix.join("/");
  tree.label = name + (shared && shared !== name ? "\n" + shared : "");  // no "flask / flask"
  return { nodes, tree, fanIn, entry, top };
}

// a folder with many files directly inside is drawn closed, so it does not take over the circle
const mindIsOpen = (open, d, depth) => d.path in open ? open[d.path] : depth <= MIND.depth && d.files.length <= MIND.big;
const mindFind = (tree, path) => path.slice(tree.path ? tree.path.length + 1 : 0).split("/")
  .reduce((d, part) => d.dirs[part], tree);

// Positions: the project in the middle, open folders on inner rings, every leaf (file or closed
// folder) on the outer ring, each child given an angle in proportion to its number of leaves.
// Returns the items to draw and, for every file, the id it is drawn as (itself or a closed folder).
function mindLayout(model, open) {
  const { nodes, tree, fanIn } = model;
  const isOpen = (d, depth) => depth === 0 || mindIsOpen(open, d, depth);
  const kids = d => [...Object.values(d.dirs).sort((a, b) => mindCmp(a.name, b.name)),
    ...d.files.slice().sort((a, b) => mindCmp(nodes[a], nodes[b]))];
  const leaves = (d, depth) => isOpen(d, depth)
    ? Math.max(1, kids(d).reduce((s, c) => s + (typeof c === "string" ? 1 : leaves(c, depth + 1)), 0)) : 1;
  const deepest = (d, depth) => !isOpen(d, depth) ? depth
    : Math.max(depth + (d.files.length ? 1 : 0), ...Object.values(d.dirs).map(c => deepest(c, depth + 1)));
  const total = leaves(tree, 0), rings = Math.max(1, deepest(tree, 0));
  const R = Math.max(MIND.ring, (total * MIND.gap) / (2 * Math.PI * rings));
  const items = [{ id: "m:", kind: "root", label: tree.label, x: 0, y: 0, angle: 0, size: 46, parent: null }];
  const at = {};
  const hold = (d, holder) => { d.files.forEach(f => { at[f] = holder; }); Object.values(d.dirs).forEach(c => hold(c, holder)); };
  const place = (d, depth, a0, a1) => {
    const list = kids(d), sizes = list.map(c => typeof c === "string" ? 1 : leaves(c, depth + 1));
    const sum = sizes.reduce((s, x) => s + x, 0) || 1, parent = depth === 0 ? "m:" : "m:" + d.path;
    let a = a0;
    list.forEach((c, k) => {
      const span = (a1 - a0) * sizes[k] / sum, mid = a + span / 2;
      if (typeof c === "string") {
        const r = rings * R;
        items.push({ id: c, kind: "file", label: nodes[c].split("/").pop(), x: r * Math.cos(mid), y: r * Math.sin(mid),
          angle: mid, size: model.entry.has(c) ? 16 : 6 + 3 * Math.log2(1 + fanIn[c]), parent });
        at[c] = c;
      } else {
        const opened = isOpen(c, depth + 1), r = (opened ? depth + 1 : rings) * R, id = "m:" + c.path;
        items.push({ id, kind: "dir", label: opened ? c.name : c.name + " (" + c.n + ")", dir: c.path, n: c.n,
          open: opened, x: r * Math.cos(mid), y: r * Math.sin(mid), angle: mid,
          size: Math.min(32, (opened ? 12 : 10) + 2 * Math.sqrt(c.n)), parent });
        if (opened) place(c, depth + 1, a, a + span); else hold(c, id);
      }
      a += span;
    });
  };
  place(tree, 0, -Math.PI, Math.PI);
  return { items, at };
}
// mind-layout:end

if (typeof cytoscape === "undefined") {
  document.getElementById("err").textContent =
    "The graph library is missing from this page.";
} else {
  const FCOSE = typeof cytoscapeFcose !== "undefined";
  if (FCOSE) cytoscape.use(cytoscapeFcose);
  const { nodes, edges } = parse(SOURCE);
  const ids = Object.keys(nodes);
  const dirOf = id => { const l = nodes[id]; return l.includes("/") ? l.slice(0, l.lastIndexOf("/")) : "."; };
  const base = id => nodes[id].split("/").pop();
  const outs = {}, ins = {}, byFolder = {};
  ids.forEach(i => { outs[i] = []; ins[i] = []; (byFolder[dirOf(i)] = byFolder[dirOf(i)] || []).push(i); });
  const E = edges.filter(e => outs[e.source] && ins[e.target]);
  E.forEach(e => { outs[e.source].push(e); ins[e.target].push(e); });
  const folders = Object.keys(byFolder).sort();
  const state = { mode: "folders", folder: null, file: null, all: false };
  const $ = id => document.getElementById(id);
  const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

  const cy = cytoscape({
    container: $("cy"), wheelSensitivity: 0.25, minZoom: 0.05, maxZoom: 6,
    style: [
      { selector: "node", style: { label: "data(label)", "font-size": 11, color: GREY,
        "text-valign": "bottom", "text-margin-y": 3, "text-wrap": "wrap", "text-max-width": 140,
        "background-color": "#4f7cff", width: "data(size)", height: "data(size)", "overlay-padding": 8 } },
      { selector: "node.folder", style: { shape: "round-rectangle", "background-color": "#4f7cff",
        "background-opacity": 0.1, "border-width": 1.5, "border-color": "#4f7cff", "font-size": 12,
        "text-valign": "center", "text-margin-y": 0, color: "#c9d1d9", "text-outline-width": 0,
        width: "data(w)", height: 38 } },
      { selector: "node.folder.hub", style: { "background-color": "#8b949e", "border-color": "#8b949e",
        "background-opacity": 0.08 } },
      { selector: "node.parent", style: { shape: "round-rectangle", "background-opacity": 0.06,
        "background-color": "#888", "border-width": 1, "border-color": GREY, "text-valign": "top",
        "text-margin-y": -4, "font-weight": "bold", padding: 14 } },
      { selector: "node.colL", style: { "text-halign": "left", "text-valign": "center", "text-margin-x": -8,
        "text-margin-y": 0, "font-size": 12, color: "#c9d1d9" } },
      { selector: "node.colR, node.colC", style: { "text-halign": "right", "text-valign": "center",
        "text-margin-x": 8, "text-margin-y": 0, "font-size": 12, color: "#c9d1d9" } },
      { selector: "node.focus", style: { "background-color": GREEN, "font-weight": "bold", "font-size": 13,
        color: GREEN } },
      { selector: "node.outside", style: { "background-color": "#a371f7" } },
      { selector: "edge", style: { width: "data(w)", "line-color": GREY, "target-arrow-color": GREY,
        "target-arrow-shape": "triangle", "arrow-scale": 0.7, "curve-style": "bezier", opacity: 0.22,
        label: "", "font-size": 11, color: "#fff", "text-background-color": "#4f5b68",
        "text-background-opacity": 0.9, "text-background-padding": 2 } },
      { selector: "edge.dashed", style: { "line-style": "dashed" } },
      { selector: "edge.out", style: { "line-color": GREEN, "target-arrow-color": GREEN, opacity: 0.5 } },
      { selector: "edge.in", style: { "line-color": BLUE, "target-arrow-color": BLUE, opacity: 0.5 } },
      { selector: "edge.red", style: { "line-color": RED, "target-arrow-color": RED, opacity: 0.6 } },
      { selector: "edge.orange", style: { "line-color": ORANGE, "target-arrow-color": ORANGE, opacity: 0.6 } },
      { selector: "node.faded", style: { opacity: 0.5 } },
      { selector: "edge.faded", style: { opacity: 0.05 } },
      { selector: "edge.detail", style: { display: "none" } },
      { selector: "edge.detail.hot", style: { display: "element" } },
      { selector: "edge.hot", style: { opacity: 1, label: "data(label)", "z-index": 9 } },
      // mind map
      { selector: "node.mroot", style: { shape: "ellipse", "background-color": "#4f7cff", width: 46, height: 46,
        "font-size": 15, "font-weight": "bold", "text-valign": "center", "text-halign": "center",
        "text-margin-y": 0, "text-outline-width": 3, "text-outline-color": "#0d1117", color: "#e6edf3" } },
      { selector: "node.mdir", style: { "background-color": "#4f7cff", "font-size": 12, "font-weight": "bold",
        "text-valign": "top", "text-margin-y": -4, color: "#c9d1d9", "text-outline-width": 2,
        "text-outline-color": "#0d1117" } },
      { selector: "node.mdir.mopen", style: { "text-background-color": "#0d1117", "text-background-opacity": 0.85,
        "text-background-padding": 2, "text-background-shape": "round-rectangle", "min-zoomed-font-size": 0 } },
      { selector: "node.mdir.mshut", style: { shape: "round-rectangle", "background-opacity": 0.35,
        "border-width": 1.5, "border-color": "#4f7cff" } },
      { selector: "node.mleaf", style: { "text-valign": "center", "text-rotation": "data(rot)",
        "font-weight": "normal", "text-margin-y": 0, "min-zoomed-font-size": 7, "text-outline-width": 0 } },
      { selector: "node.mleaf.mR", style: { "text-halign": "right", "text-margin-x": 6 } },
      { selector: "node.mleaf.mL", style: { "text-halign": "left", "text-margin-x": -6 } },
      { selector: "node.mdir.mleaf", style: { "font-weight": "bold", "text-outline-width": 2 } },
      { selector: "node.mfile", style: { "background-color": "#8b949e", "font-size": 10, color: "#8b949e" } },
      { selector: "node.mtop", style: { "background-color": "#d29922", color: "#d29922", "font-size": 12,
        "font-weight": "bold", "min-zoomed-font-size": 0 } },
      { selector: "node.mentry", style: { "background-color": GREEN, color: GREEN, "font-size": 13,
        "font-weight": "bold", "min-zoomed-font-size": 0, "border-width": 2, "border-color": GREEN } },
      { selector: "node.mpick", style: { "border-width": 3, "border-color": "#58a6ff" } },
      { selector: "edge.branch", style: { "target-arrow-shape": "none", "curve-style": "straight",
        "line-color": "#4f7cff", width: "data(w)", opacity: 0.35 } },
      { selector: "edge.entry", style: { "line-color": GREEN, "target-arrow-color": GREEN, opacity: 0.3,
        "curve-style": "unbundled-bezier", "control-point-distances": 40, "control-point-weights": 0.5 } },
      { selector: "edge.mlink", style: { "curve-style": "unbundled-bezier", "control-point-distances": 40,
        "control-point-weights": 0.5, opacity: 0.85, width: 1.6 } },
    ],
  });

  function fitLayout() {
    cy.layout(FCOSE ? { name: "fcose", quality: "proof", randomize: true, animate: false,
        nodeRepulsion: 60000, idealEdgeLength: 230, nodeSeparation: 190, packComponents: true,
        nodeDimensionsIncludeLabels: true }
      : { name: "cose", animate: false, nodeRepulsion: 60000, idealEdgeLength: 230 }).run();
    cy.fit(undefined, 40);
  }

  // Files that import the focus on the left, files it imports on the right, the
  // focus (a file, or the files of a folder) in the middle; names line up in rows.
  // Ring layout: the focus sits in the middle and the folders it touches are boxes
  // around it (left, top, bottom, then right), so arrows fan out without crossing
  // other boxes. Three boxes on a side form an arch (the middle one set back).
  const ROW = 24, BOX_W = 340, SIDE_GAP = 330, V_GAP = 160, ARCH = 90, PER_ROW = 3;
  function columnLayout(F, left, right) {
    const mid = [...F].sort((a, b) => nodes[a].localeCompare(nodes[b]));
    const cols = state.file ? 1 : Math.max(1, Math.ceil(Math.sqrt(mid.length / 1.5)));
    const rows = Math.ceil(mid.length / cols), colW = 260;
    const pos = {};
    mid.forEach((i, k) => { pos[i] = { x: (k % cols) * colW - ((cols - 1) * colW) / 2,
      y: Math.floor(k / cols) * (ROW + 6) - (rows * (ROW + 6)) / 2 }; });
    const cw = state.file ? 120 : (cols - 1) * colW + 220, ch = state.file ? 30 : rows * (ROW + 6) + 20;

    const groups = {};
    [...left, ...right].forEach(i => (groups[dirOf(i)] = groups[dirOf(i)] || []).push(i));
    const list = Object.keys(groups).map(d => ({ d, files: groups[d].sort((a, b) => nodes[a].localeCompare(nodes[b])) }))
      .sort((a, b) => b.files.length - a.files.length || a.d.localeCompare(b.d));
    const order = ["left", "top", "bottom", "right"];
    const sides = { left: [], top: [], bottom: [], right: [] }, load = { left: 0, top: 0, bottom: 0, right: 0 };
    list.forEach(g => {
      const side = order.reduce((best, c) => load[c] < load[best] ? c : best, order[0]);
      sides[side].push(g); load[side] += g.files.length + 2;
    });
    const height = g => g.files.length * ROW + 30;
    const place = (g, x, y) => g.files.forEach((i, k) => { pos[i] = { x, y: y + k * ROW }; });

    // top and bottom rows, in tiers of PER_ROW boxes
    const rowWidth = Math.min(PER_ROW, Math.max(sides.top.length, sides.bottom.length)) * (BOX_W + 60);
    const sideX = Math.max(cw / 2 + SIDE_GAP, rowWidth / 2 + BOX_W / 2);
    for (const side of ["top", "bottom"]) {
      const sign = side === "top" ? -1 : 1;
      let offset = ch / 2 + V_GAP;
      for (let t = 0; t * PER_ROW < sides[side].length; t++) {
        const tier = sides[side].slice(t * PER_ROW, (t + 1) * PER_ROW);
        const tierH = Math.max(...tier.map(height));
        tier.forEach((g, k) => {
          const u = tier.length > 1 ? (k / (tier.length - 1)) * 2 - 1 : 0;
          const x = (k - (tier.length - 1) / 2) * (BOX_W + 60);
          const away = offset + (tier.length === 3 ? ARCH * (1 - u * u) : 0);
          const h = height(g);
          place(g, x, sign < 0 ? -away - h + 14 : away + 14);
        });
        offset += tierH + 80 + (tier.length === 3 ? ARCH : 0);
      }
    }
    // left and right columns, stacked and centred
    for (const side of ["left", "right"]) {
      const sign = side === "left" ? -1 : 1;
      const total = sides[side].reduce((n, g) => n + height(g) + 70, -70);
      let y = -total / 2;
      sides[side].forEach(g => { place(g, sign * sideX, y + 14); y += height(g) + 70; });
    }
    cy.layout({ name: "preset", positions: n => pos[n.id()], fit: true, padding: 150 }).run();
    cy.nodes().removeClass("colL colR");
    sides.left.forEach(g => g.files.forEach(i => cy.getElementById(i).addClass("colL")));
    ["top", "bottom", "right"].forEach(sd => sides[sd].forEach(g =>
      g.files.forEach(i => cy.getElementById(i).addClass("colR"))));
  }

  function edgeClass(e, extra) {
    const c = [extra || ""];
    if (e.dashed) c.push("dashed");
    if (e.cyc === RED) c.push("red"); else if (e.cyc) c.push("orange");
    return c.join(" ");
  }

  // ---------- folder overview ----------
  function foldersView() {
    const agg = {};
    E.forEach(e => {
      const a = dirOf(e.source), b = dirOf(e.target); if (a === b) return;
      const k = a + "\u0000" + b;
      const x = agg[k] = agg[k] || { a, b, n: 0, red: false, orange: false, deferred: true };
      x.n++; x.red = x.red || e.cyc === RED; x.orange = x.orange || (e.cyc && e.cyc !== RED);
      x.deferred = x.deferred && e.dashed;
    });
    const importers = {};
    Object.values(agg).forEach(x => (importers[x.b] = importers[x.b] || new Set()).add(x.a));
    const limit = Math.max(5, Math.round(folders.length * 0.4));
    const hubs = new Set(folders.filter(f => importers[f] && importers[f].size >= limit));
    const hide = $("hubs").checked;
    const els = folders.map(f => ({ data: { id: "d:" + f, label: f + "\n" + byFolder[f].length + " files",
        w: Math.max(90, f.length * 7.5), size: 10 }, classes: "folder" + (hide && hubs.has(f) ? " hub" : "") }));
    Object.values(agg).forEach(x => {
      if (hide && hubs.has(x.b) && !x.red && !x.orange) return;
      els.push({ data: { id: "x:" + x.a + ">" + x.b, source: "d:" + x.a, target: "d:" + x.b,
          w: 1 + Math.log2(x.n) * 0.8, label: x.n > 1 ? String(x.n) : "" },
        classes: (x.deferred ? "dashed " : "") + (x.red ? "red" : x.orange ? "orange" : "") });
    });
    cy.elements().remove(); cy.add(els); fitLayout();
    const names = [...hubs].sort();
    $("info").innerHTML = "<b>Folders</b> and how many imports go between them (thicker arrow = more; hover a folder to see the numbers). " +
      "<b>Click a folder</b> to open its files." +
      (hide && names.length ? '<p class="muted">Arrows into these shared folders are hidden (grey boxes): ' +
        names.map(n => '<span class="lnk" data-folder="' + esc(n) + '">' + esc(n) + "</span>").join(", ") + ".</p>" : "") +
      "";
    $("crumb").innerHTML = "<b>All folders</b>";
  }

  // ---------- files view ----------
  function filesView() {
    let F = new Set(), picked, label;
    if (state.all) { picked = E; ids.forEach(i => F.add(i)); label = "Everything"; }
    else if (state.file) {
      const f = state.file; F.add(f); picked = outs[f].concat(ins[f]); label = nodes[f];
    } else {
      byFolder[state.folder].forEach(i => F.add(i));
      picked = E.filter(e => F.has(e.source) || F.has(e.target)); label = state.folder;
    }
    const inc = new Set(F);
    picked.forEach(e => { inc.add(e.source); inc.add(e.target); });
    const right = new Set(), left = new Set();
    if (!state.all) {
      picked.forEach(e => {
        const s = F.has(e.source), t = F.has(e.target);
        if (s && !t) right.add(e.target); else if (t && !s) left.add(e.source);
      });
      left.forEach(i => { if (right.has(i)) left.delete(i); });
    }
    const els = [], parents = new Map();
    const focusDir = state.file ? dirOf(state.file) : state.folder;
    const pidOf = i => "p:" + dirOf(i) + (!state.all && !F.has(i) && dirOf(i) === focusDir ? "\u2022near" : "");
    inc.forEach(i => {
      const d = dirOf(i), pid = pidOf(i);
      parents.set(pid, d);
      els.push({ data: { id: i, label: base(i), parent: pid, size: F.has(i) && !state.all ? 16 : 12 },
        classes: (state.all ? "" : left.has(i) ? "colL " : right.has(i) ? "colR " : "colC ") +
          (state.file === i ? "focus" : (!state.all && !F.has(i) && dirOf(i) !== (state.file ? dirOf(state.file) : state.folder) ? "outside" : ""))  });
    });
    parents.forEach((d, pid) => els.push({ data: { id: pid, label: d, dir: d, size: 1 }, classes: "parent" }));
    if (state.all) {
      picked.forEach((e, k) => els.push({ data: { id: "e" + k, source: e.source, target: e.target, w: 1, label: "" },
        classes: edgeClass(e, "") }));
    } else {
      // One arrow per box, ending at the box border; the file-level arrows are kept
      // hidden and appear when a file is hovered.
      const end = i => F.has(i) ? (state.file ? i : "p:" + focusDir) : pidOf(i);
      const agg = {};
      picked.forEach((e, k) => {
        const out = F.has(e.source), dir = out ? "out" : "in";
        els.push({ data: { id: "d" + k, source: e.source, target: e.target, w: 1.5, label: "" },
          classes: edgeClass(e, dir) + " detail" });
        const a = end(e.source), b = end(e.target); if (a === b) return;
        const x = agg[a + "\u0000" + b] = agg[a + "\u0000" + b] ||
          { a, b, n: 0, dir, red: false, orange: false, deferred: true };
        x.n++; x.red = x.red || e.cyc === RED; x.orange = x.orange || (e.cyc && e.cyc !== RED);
        x.deferred = x.deferred && e.dashed;
      });
      Object.values(agg).forEach((x, k) => els.push({
        data: { id: "a" + k, source: x.a, target: x.b, w: 1.5 + Math.log2(x.n) * 0.8, label: x.n > 1 ? String(x.n) : "" },
        classes: x.dir + (x.deferred ? " dashed" : "") + (x.red ? " red" : x.orange ? " orange" : "") }));
    }
    cy.elements().remove(); cy.add(els);
    if (state.all) fitLayout(); else columnLayout(F, left, right);

    const crumb = state.file
      ? '<span class="lnk" data-folder="' + esc(dirOf(state.file)) + '">' + esc(dirOf(state.file)) + "</span> / <b>" + esc(base(state.file)) + "</b>"
      : "<b>" + esc(label) + "</b>";
    $("crumb").innerHTML = crumb;
    let html;
    if (state.file) {
      const f = state.file;
      html = "<b>" + esc(nodes[f]) + "</b>" + list("Imports", outs[f].map(e => e.target), GREEN) +
        list("Imported by", ins[f].map(e => e.source), BLUE);
    } else if (state.all) {
      html = "<b>Everything</b><p class=\"muted\">" + ids.length + " files, " + E.length +
        " imports. Click a file or folder box to focus on it.</p>";
    } else {
      const outside = [...inc].filter(i => !F.has(i));
      html = "<b>" + esc(state.folder) + "</b> <span class=\"muted\">" + F.size + " files</span>" +
        '<p class="muted">Green: imports going out of the folder. Blue: coming in. Purple dots are files from other folders. Click a file to focus on it.</p>' +
        list("Other files it touches", outside, "#a371f7");
    }
    $("info").innerHTML = html;
  }

  // Pinned at the top of the right panel, above the part that scrolls.
  const legend = () => '<h4>Legend</h4>' +
    '<div><span class="k" style="border-color:' + GREY + '"></span> import &nbsp;<span class="k" style="border-color:' + GREY + ';border-top-style:dashed"></span> deferred</div>' +
    '<div><span class="k" style="border-color:' + ORANGE + '"></span> circular, closes via a deferred import</div>' +
    '<div><span class="k" style="border-color:' + RED + '"></span> circular import at load time</div>';
  const list = (title, arr, color) => {
    const u = [...new Set(arr)].sort();
    return u.length ? '<h4 style="color:' + color + '">' + title + " (" + u.length + ")</h4><ul>" +
      u.map(i => '<li class="lnk" data-file="' + i + '">' + esc(nodes[i]) + "</li>").join("") + "</ul>" : "";
  };

  // ---------- mind map ----------
  // The layout is mindModel/mindLayout above; this draws it and adds the import lines:
  // those of the entry points, and those of the clicked file.
  const mind = { open: {}, pick: null, model: null };
  function mindView() {
    const model = mind.model = mind.model || mindModel(nodes, E, META);
    const { items, at } = mindLayout(model, mind.open);
    const els = [], pos = {};
    items.forEach(it => {
      pos[it.id] = { x: it.x, y: it.y };
      const left = Math.cos(it.angle) < 0, side = left ? " mL" : " mR", rot = left ? it.angle + Math.PI : it.angle;
      if (it.kind === "root") els.push({ data: { id: it.id, label: it.label, size: it.size }, classes: "mroot" });
      else if (it.kind === "file") els.push({ data: { id: it.id, label: it.label, size: it.size, rot },
        classes: "mfile mleaf" + side + (model.entry.has(it.id) ? " mentry" : model.top.has(it.id) ? " mtop" : "") });
      else els.push({ data: { id: it.id, label: it.label, dir: it.dir, n: it.n, size: it.size, rot },
        classes: "mdir mleaf" + side + (it.open ? " mopen" : " mshut") });
      if (it.parent !== null) els.push({ data: { id: "b:" + it.id, source: it.parent, target: it.id,
        w: it.parent === "m:" ? 3 : 1.5 }, classes: "branch" });
    });
    const links = (f, cls) => {
      const seen = new Set();
      outs[f].forEach(e => { const t = at[e.target]; if (t && t !== at[f] && !seen.has(t)) { seen.add(t);
        els.push({ data: { id: "l:" + cls + f + ">" + t, source: at[f], target: t, w: 1.2 }, classes: cls + " out" }); } });
      if (cls === "mlink") ins[f].forEach(e => { const s = at[e.source]; if (s && s !== at[f] && !seen.has("<" + s)) {
        seen.add("<" + s);
        els.push({ data: { id: "l:in" + s + ">" + f, source: s, target: at[f], w: 1.2 }, classes: "mlink in" }); } });
    };
    model.entry.forEach(f => { if (at[f]) links(f, "entry"); });
    if (mind.pick && at[mind.pick]) links(mind.pick, "mlink");
    cy.elements().remove(); cy.add(els);
    if (mind.pick && cy.getElementById(mind.pick).length) cy.getElementById(mind.pick).addClass("mpick");
    cy.layout({ name: "preset", positions: n => pos[n.id()], fit: !mind.keep, padding: 40 }).run();
    mind.keep = false;
    $("crumb").innerHTML = "<b>Mind map</b>";
    const f = mind.pick;
    $("info").innerHTML = f
      ? "<b>" + esc(nodes[f]) + "</b>" + (model.entry.has(f) ? ' <span style="color:' + GREEN + '">entry point</span>' : "") +
        list("Imports", outs[f].map(e => e.target), GREEN) + list("Imported by", ins[f].map(e => e.source), BLUE) +
        '<p class="muted">Click a name to open it in the files view.</p>'
      : "<b>Mind map</b> of " + plural(ids.length, "file") + ". Folders are branches and files are leaves. " +
        '<p class="muted">Bigger dots are imported by more files. <span style="color:' + GREEN + '">Green</span>: entry points, with their imports. ' +
        '<span style="color:#d29922">Amber</span>: the most imported files. Folders deeper than ' + MIND.depth +
        " levels or with more than " + MIND.big + " files of their own start closed; click one to open or close it. Click a file to see its imports.</p>";
  }
  function mindTap(n) {
    if (n.hasClass("mdir")) {
      const d = n.data("dir"), depth = d.split("/").length - (mind.model.tree.path ? mind.model.tree.path.split("/").length : 0);
      mind.open[d] = !mindIsOpen(mind.open, mindFind(mind.model.tree, d), depth);
    } else if (n.hasClass("mfile")) mind.pick = mind.pick === n.id() ? null : n.id();
    else mind.pick = null;
    mind.keep = n.hasClass("mfile") || n.hasClass("mroot");
    mindView();
  }

  function render() { state.mode === "mind" ? mindView() : state.mode === "folders" ? foldersView() : filesView(); }
  const openFolder = f => { Object.assign(state, { mode: "files", folder: f, file: null, all: false }); render(); };
  const openFile = f => { Object.assign(state, { mode: "files", file: f, folder: dirOf(f), all: false }); render(); };

  // ---------- hover hint (bottom line) ----------
  const plural = (n, w) => n + " " + w + (n === 1 ? "" : "s");
  const DEFAULT_HINT = "Hover over any file or folder to see its connections. Click to open it, scroll to zoom, drag to pan.";
  const hint = $("hint"); hint.textContent = DEFAULT_HINT;
  function describe(n) {
    if (n.hasClass("mroot")) return "<b>" + esc(META.project || "project") + "</b>: " + plural(ids.length, "file");
    if (n.hasClass("mdir")) return "<b>" + esc(n.data("dir")) + "</b>: " + plural(n.data("n"), "file") +
      (n.hasClass("mshut") ? " &middot; click to open" : " &middot; click to close");
    if (n.isEdge()) {
      const a = n.source(), b = n.target(), c = +n.data("label") || 1;
      return "<b>" + esc(a.data("full") || a.data("dir") || a.data("label")) + "</b> imports <b>" +
        esc(b.data("full") || b.data("dir") || b.data("label")) + "</b>" + (c > 1 ? " (" + plural(c, "import") + ")" : "");
    }
    if (n.hasClass("folder") || n.hasClass("parent")) {
      const d = n.hasClass("folder") ? n.id().slice(2) : n.data("dir");
      const files = (byFolder[d] || []).length;
      const outF = new Set(), inF = new Set();
      (byFolder[d] || []).forEach(f => { outs[f].forEach(e => dirOf(e.target) !== d && outF.add(dirOf(e.target)));
        ins[f].forEach(e => dirOf(e.source) !== d && inF.add(dirOf(e.source))); });
      return "<b>" + esc(d) + "</b>: " + plural(files, "file") + ' &middot; <span class="o">imports from ' +
        plural(outF.size, "other folder") + '</span> &middot; <span class="i">imported by ' + plural(inF.size, "other folder") + "</span>";
    }
    const id = n.id();
    return "<b>" + esc(nodes[id]) + '</b>: <span class="o">imports ' + plural(new Set(outs[id].map(e => e.target)).size, "file") +
      '</span> &middot; <span class="i">imported by ' + plural(new Set(ins[id].map(e => e.source)).size, "file") + "</span>";
  }
  // Hovering something fades everything that is not connected to it.
  function focusOn(t) {
    let keep = t;
    if (t.isNode()) {
      const edges = t.connectedEdges();
      edges.addClass("hot");
      keep = t.union(t.descendants()).union(edges).union(edges.connectedNodes());
      keep = keep.union(t.descendants().connectedEdges().addClass("hot"));
    } else keep = t.union(t.connectedNodes());
    keep = keep.union(keep.nodes().ancestors());
    cy.elements().not(keep).addClass("faded");
  }
  function unfocus() { cy.elements().removeClass("faded hot"); }
  cy.on("mouseover", "node, edge", e => { unfocus(); focusOn(e.target); hint.innerHTML = describe(e.target); });
  cy.on("mouseout", "node, edge", () => { unfocus(); hint.textContent = DEFAULT_HINT; });
  cy.on("tap", "node.folder", e => openFolder(e.target.id().slice(2)));
  cy.on("tap", "node.parent", e => openFolder(e.target.data("dir")));
  cy.on("tap", "node", e => {
    if (state.mode === "mind") return mindTap(e.target);
    if (!e.target.hasClass("folder") && !e.target.hasClass("parent")) openFile(e.target.id());
  });
  $("info").addEventListener("click", e => {
    const t = e.target.closest("[data-file],[data-folder]"); if (!t) return;
    t.dataset.file ? openFile(t.dataset.file) : openFolder(t.dataset.folder);
  });
  $("home").onclick = () => { state.mode = "folders"; render(); };
  if (META.has3d) { $("to3d").hidden = false; $("to3d").onclick = () => { location.href = "flow-3d.html"; }; }
  $("mind").onclick = () => { Object.assign(state, { mode: "mind", file: null, all: false }); render(); };
  $("all").onclick = () => { Object.assign(state, { mode: "files", all: true, file: null }); render(); };
  $("fit").onclick = () => cy.fit(undefined, 40);
  const zoomBy = f => cy.zoom({ level: Math.min(cy.maxZoom(), Math.max(cy.minZoom(), cy.zoom() * f)),
    renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } });
  $("zin").onclick = () => zoomBy(1.3);
  $("zout").onclick = () => zoomBy(1 / 1.3);
  $("hubs").onchange = () => { if (state.mode === "folders") render(); };

  // ---------- file picker ----------
  function tree(filter) {
    const q = filter.trim().toLowerCase();
    $("tree").innerHTML = folders.map(f => {
      const files = byFolder[f].filter(i => !q || nodes[i].toLowerCase().includes(q)).sort();
      if (!files.length) return "";
      return "<details" + (q ? " open" : "") + '><summary><span class="lnk" data-folder="' + esc(f) + '">' +
        esc(f) + '</span> <span class="muted">' + files.length + "</span></summary><ul>" +
        files.map(i => '<li class="f" data-file="' + i + '">' + esc(base(i)) + "</li>").join("") + "</ul></details>";
    }).join("");
  }
  $("q").addEventListener("input", e => tree(e.target.value));
  $("tree").addEventListener("click", e => {
    const t = e.target.closest("[data-file],[data-folder]"); if (!t) return;
    if (t.dataset.folder !== undefined) { e.preventDefault(); openFolder(t.dataset.folder); }
    else openFile(t.dataset.file);
  });
  tree("");
  // dark by default; the choice is remembered when storage is available
  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    $("theme").textContent = t === "dark" ? "Light" : "Dark";
    const outline = t === "dark" ? "#0d1117" : "#ffffff";
    cy.style().selector("node.mroot, node.mdir").style({ "text-outline-color": outline, color: t === "dark" ? "#e6edf3" : "#1f2328" })
      .selector("node.mdir.mopen").style("text-background-color", outline)
      .selector("node.colL, node.colR, node.colC, node.folder").style("color", t === "dark" ? "#c9d1d9" : "#24292f")
      .selector("node.focus").style("color", t === "dark" ? GREEN : "#1a7f37").update();
  }
  let theme = "dark";
  try { theme = localStorage.getItem("gnost-theme") || "dark"; } catch (e) {}
  applyTheme(theme);
  $("theme").onclick = () => {
    theme = theme === "dark" ? "light" : "dark"; applyTheme(theme);
    try { localStorage.setItem("gnost-theme", theme); } catch (e) {}
  };
  $("legend").innerHTML = legend();
  // Saves everything currently drawn (not just the zoomed part), with the theme's background
  // and some margin around it.
  $("png").onclick = () => {
    const bg = document.documentElement.dataset.theme === "light" ? "#ffffff" : "#0d1117";
    const pad = 48;
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas");
      c.width = img.width + 2 * pad; c.height = img.height + 2 * pad;
      const g = c.getContext("2d");
      g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(img, pad, pad);
      const a = document.createElement("a");
      a.href = c.toDataURL("image/png"); a.download = "gnost-flow.png";
      document.body.appendChild(a); a.click(); a.remove();
    };
    img.src = cy.png({ full: true, scale: 2, maxWidth: 8000, maxHeight: 8000, bg, output: "base64uri" });
  };
  render();
}
