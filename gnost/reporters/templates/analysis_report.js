// The analysis report page: theme, tabs, filters and the findings table. Inlined into
// analysis.html by gnost/reporters/analysis_html.py after the page's data (REPORT_DATA).
(function () {
  const btn = document.getElementById("themeBtn");
  const apply = (t) => {
    document.documentElement.dataset.theme = t;
    btn.textContent = t === "dark" ? "Light" : "Dark";
  };
  let theme = "dark";
  try { theme = localStorage.getItem("gnost-theme") || "dark"; } catch (e) {}
  apply(theme);
  btn.onclick = () => {
    theme = theme === "dark" ? "light" : "dark";
    apply(theme);
    try { localStorage.setItem("gnost-theme", theme); } catch (e) {}
  };
})();
const findings = Array.isArray(REPORT_DATA.findings) ? REPORT_DATA.findings : [];

const severityOrder = {
  critical: 4,
  high: 3,
  medium: 2,
  low: 1,
  info: 0,
};

const severityFilter = document.getElementById("severityFilter");
const analyzerFilter = document.getElementById("analyzerFilter");
const titleFilter = document.getElementById("titleFilter");
const searchInput = document.getElementById("searchInput");
const tableBody = document.getElementById("findingsBody");
const pageSizeEl = document.getElementById("pageSize");
const pagerInfo = document.getElementById("pagerInfo");
const prevBtn = document.getElementById("prevPage");
const nextBtn = document.getElementById("nextPage");
const scoreBar = document.getElementById("scoreBar");
const tabButtons = document.querySelectorAll(".tab-btn[data-main-tab='true']");
const glossaryTabButtons = document.querySelectorAll(".glossary-tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");
const glossaryTabPanels = document.querySelectorAll(".analyzer-guide-panel");

let currentPage = 1;
let filtered = [...findings];
let sortState = { key: "severity", direction: "desc" };

if (scoreBar) {
  const scoreValue = parseFloat(REPORT_SCORE);
  scoreBar.style.width = `${Math.max(0, Math.min(100, scoreValue * 10)).toFixed(0)}%`;
}

function badgeClass(value) {
  const severity = String(value || "info").toLowerCase();
  if (severity === "critical") return "badge-critical";
  if (severity === "high") return "badge-high";
  if (severity === "medium") return "badge-medium";
  return "badge-low";
}

function getText(value) {
  return (value === null || value === undefined) ? "" : String(value);
}

function createTextCell(value, className) {
  const td = document.createElement("td");
  if (className) {
    td.className = className;
  }
  td.textContent = value;
  return td;
}

function createTableSpacer(columns = 7, message = "No findings found for the selected filters.") {
  const row = document.createElement("tr");
  const cell = document.createElement("td");
  cell.colSpan = columns;
  cell.className = "muted small";
  cell.textContent = message;
  row.appendChild(cell);
  return row;
}

function formatClubbedValue(value) {
  if (value === null || value === undefined) {
    return "";
  }
  if (Array.isArray(value)) {
    return value
      .map((item) => String(item))
      .filter((item) => item.length > 0)
      .join(", ");
  }
  if (typeof value === "object") {
    try {
      return JSON.stringify(value);
    } catch (_) {
      return "";
    }
  }
  return String(value);
}

function isClubbedFinding(clubbed) {
  return Boolean(clubbed) && typeof clubbed === "object" && !Array.isArray(clubbed);
}

function extractClubbedLines(clubbed) {
  if (!isClubbedFinding(clubbed)) {
    return [];
  }
  const lines = [];
  const rawLines = clubbed.lines;
  if (Array.isArray(rawLines)) {
    rawLines.forEach((line) => {
      if (line === 0 || Number.isInteger(line)) {
        lines.push(line);
      } else {
        const parsed = parseInt(line, 10);
        if (!Number.isNaN(parsed)) {
          lines.push(parsed);
        }
      }
    });
  }
  return lines;
}

function buildClubbedList(clubbed) {
  if (!isClubbedFinding(clubbed)) {
    return [];
  }
  const details = [];
  const lines = extractClubbedLines(clubbed);
  const messages = Array.isArray(clubbed.messages) ? clubbed.messages : [];
  if (Array.isArray(clubbed.lines) && lines.length > 0 && Array.isArray(clubbed.messages) && messages.length > 0) {
    const maxLen = Math.max(lines.length, messages.length);
    for (let i = 0; i < maxLen; i += 1) {
      const line = i < lines.length && lines[i] !== 0 ? String(lines[i]) : "-";
      const message = messages[i] || "";
      if (message) {
        details.push(`Line ${line}: ${message}`);
      } else {
        details.push(`Line ${line}`.trim());
      }
    }
    return details;
  }

  const entries = Object.entries(clubbed);
  const arrayEntries = entries.filter((entry) => Array.isArray(entry[1]));
  if (arrayEntries.length >= 2 && arrayEntries.every((entry) => Array.isArray(entry[1]) && entry[1].length === arrayEntries[0][1].length)) {
    const length = arrayEntries[0][1].length;
    for (let i = 0; i < length; i += 1) {
      const row = arrayEntries
        .map(([key, values]) => `${key}: ${formatClubbedValue(values[i])}`)
        .join(" | ");
      details.push(row);
    }
    return details;
  }

  entries.forEach(([key, value]) => {
    const formatted = formatClubbedValue(value);
    if (formatted) {
      details.push(`${key}: ${formatted}`);
    }
  });
  return details;
}

function createDescriptionCell(description, f) {
  const td = document.createElement("td");
  td.className = "details";
  td.textContent = description;

  const clubbed = f.clubbed;
  if (isClubbedFinding(clubbed)) {
    const clubbedItems = buildClubbedList(clubbed);
    if (clubbedItems.length > 0) {
      const details = document.createElement("details");
      details.className = "finding-details";
      const summary = document.createElement("summary");
      summary.textContent = `Grouped: ${clubbedItems.length} item(s)`;
      const list = document.createElement("ul");
      clubbedItems.forEach((entry) => {
        const li = document.createElement("li");
        li.textContent = entry;
        list.appendChild(li);
      });
      details.appendChild(summary);
      details.appendChild(list);
      td.appendChild(details);
    }
  }
  return td;
}

function clubbedLineText(clubbed) {
  const lines = extractClubbedLines(clubbed);
  if (lines.length === 0) {
    return "";
  }
  const sortedLines = [...new Set(lines)].sort((a, b) => a - b);
  if (lines.length === 1) {
    return String(sortedLines[0]);
  }
  if (sortedLines.length <= 5) {
    return sortedLines.join(", ");
  }
  return `${sortedLines[0]}...${sortedLines[sortedLines.length - 1]}`;
}

function clubbedSearchText(clubbed) {
  if (!isClubbedFinding(clubbed)) {
    return "";
  }
  return Object.entries(clubbed)
    .map(([key, value]) => `${key}:${formatClubbedValue(value)}`)
    .join(" ")
    .toLowerCase();
}

function cellForFinding(f) {
  const filePath = getText(f.location && f.location.file_path);
  const clubbed = f.clubbed;
  const line = f.location ? (f.location.line_number || clubbedLineText(clubbed)) : clubbedLineText(clubbed);
  const rule = getText(f.rule_id);
  const analyzer = getText(f.source_analyzer || "unknown");
  const severity = getText(f.severity || "info").toLowerCase();
  const title = getText(f.title);
  const desc = getText(f.description);
  const remediation = getText(f.remediation_guidance);

  const row = document.createElement("tr");

  const severityCell = document.createElement("td");
  const severityBadge = document.createElement("span");
  severityBadge.className = `badge ${badgeClass(severity)}`;
  severityBadge.textContent = severity;
  severityCell.appendChild(severityBadge);
  row.appendChild(severityCell);

  row.appendChild(createTextCell(analyzer));
  row.appendChild(createTextCell(filePath));
  const lineCell = createTextCell(line);
  if (f.location && !f.location.line_number && isClubbedFinding(clubbed) && extractClubbedLines(clubbed).length > 1) {
    const indicator = document.createElement("span");
    indicator.className = "clubbed-line-indicator";
    indicator.textContent = "multiple";
    lineCell.appendChild(indicator);
  }
  row.appendChild(lineCell);
  row.appendChild(createTextCell(title, "details"));
  row.appendChild(createDescriptionCell(desc, f));
  row.appendChild(createTextCell(remediation, "details"));

  row.dataset.severity = severity;
  row.dataset.analyzer = analyzer.toLowerCase();
  row.dataset.search = `${severity} ${analyzer} ${rule} ${filePath} ${line} ${title} ${desc} ${remediation} ${clubbedSearchText(clubbed)}`.toLowerCase();
  return row;
}

function normalizeCell(value) {
  return getText(value).toLowerCase().trim();
}

function switchTab(activeTabId) {
  tabButtons.forEach((button) => {
    const isActive = button.dataset.tab === activeTabId;
    button.classList.toggle("active", isActive);
    button.setAttribute("aria-selected", isActive ? "true" : "false");
  });
  tabPanels.forEach((panel) => {
    panel.classList.toggle("active", panel.id === activeTabId);
  });
}

function switchGuideTab(activeTabId) {
  glossaryTabButtons.forEach((button) => {
    const isActive = button.dataset.guideTab === activeTabId;
    button.classList.toggle("active", isActive);
    button.setAttribute("aria-selected", isActive ? "true" : "false");
  });
  glossaryTabPanels.forEach((panel) => {
    panel.classList.toggle("active", panel.id === activeTabId);
  });
}

function applyFilters() {
  const text = (searchInput.value || "").toLowerCase().trim();
  const severity = (severityFilter.value || "").toLowerCase();
  const analyzer = (analyzerFilter.value || "").toLowerCase();
  const title = (titleFilter.value || "").toLowerCase();

  filtered = findings.filter((f) => {
    const loc = f.location || {};
    const matchesText = !text || ((f.title || "") + (f.description || "") + (loc.file_path || "") + (f.rule_id || "") + (f.source_analyzer || "") + (f.category || "") + clubbedSearchText(f.clubbed)).toLowerCase().includes(text);
    const s = (f.severity || "info").toLowerCase();
    const a = (f.source_analyzer || "unknown").toLowerCase();
    const t = (f.title || "").toLowerCase();
    const passesSeverity = !severity || s === severity;
    const passesAnalyzer = !analyzer || a === analyzer;
    const passesTitle = !title || t === title;
    return matchesText && passesSeverity && passesAnalyzer && passesTitle;
  });

  currentPage = 1;
  applySort();
  renderTable();
}

function getComparable(f, key) {
  const loc = f.location || {};
  const sev = (f.severity || "info").toLowerCase();
  const analyzer = getText(f.source_analyzer || "unknown");
  const title = getText(f.title);
  const line = loc.line_number || 0;
  const clubbedLine = clubbedLineText(f.clubbed);
  const parsedLine = parseInt(line || clubbedLine, 10);
  const rule = getText(f.rule_id);
  const desc = getText(f.description);
  const filePath = getText(loc.file_path);
  const remediation = getText(f.remediation_guidance);
  switch (key) {
    case "severity":
      return severityOrder[sev] || 0;
    case "source_analyzer":
      return analyzer.toLowerCase();
    case "rule_id":
      return rule.toLowerCase();
    case "file":
      return filePath.toLowerCase();
    case "title":
      return title.toLowerCase();
    case "description":
      return desc.toLowerCase();
    case "line":
      return Number.isFinite(parsedLine) ? parsedLine : 0;
    case "remediation":
      return remediation.toLowerCase();
    default:
      return "";
  }
}

function applySort() {
  const direction = sortState.direction === "asc" ? 1 : -1;
  const key = sortState.key;
  filtered.sort((a, b) => {
    const aVal = getComparable(a, key);
    const bVal = getComparable(b, key);
    if (aVal === bVal) return 0;
    return aVal > bVal ? direction : -direction;
  });
}

function renderTable() {
  tableBody.innerHTML = "";
  const pageSize = parseInt(pageSizeEl.value || "50", 10);
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(Math.max(1, currentPage), totalPages);
  currentPage = safePage;
  const start = (currentPage - 1) * pageSize;
  const end = Math.min(start + pageSize, filtered.length);

  if (filtered.length === 0) {
    tableBody.appendChild(createTableSpacer());
  } else {
    for (let i = start; i < end; i += 1) {
      tableBody.appendChild(cellForFinding(filtered[i]));
    }
  }

  if (filtered.length === 0) {
    pagerInfo.textContent = "No findings match your filters.";
  } else {
    pagerInfo.textContent = `Showing ${start + 1}-${end} of ${filtered.length} findings`;
  }
  prevBtn.disabled = currentPage === 1;
  nextBtn.disabled = currentPage === totalPages;
}

document.querySelectorAll("th[data-sort]").forEach((header) => {
  header.addEventListener("click", () => {
    const key = header.dataset.sort;
    if (sortState.key === key) {
      sortState.direction = sortState.direction === "asc" ? "desc" : "asc";
    } else {
      sortState.key = key;
      sortState.direction = "asc";
    }
    applySort();
    currentPage = 1;
    renderTable();
  });
});

searchInput.addEventListener("input", applyFilters);
severityFilter.addEventListener("change", applyFilters);
analyzerFilter.addEventListener("change", applyFilters);
titleFilter.addEventListener("change", applyFilters);
pageSizeEl.addEventListener("change", () => {
  currentPage = 1;
  renderTable();
});
prevBtn.addEventListener("click", () => {
  if (currentPage > 1) {
    currentPage -= 1;
    renderTable();
  }
});
nextBtn.addEventListener("click", () => {
  currentPage += 1;
  renderTable();
});

tabButtons.forEach((button) => {
  button.addEventListener("click", () => {
    switchTab(button.dataset.tab);
  });
});

glossaryTabButtons.forEach((button) => {
  button.addEventListener("click", () => {
    switchGuideTab(button.dataset.guideTab);
  });
});

applyFilters();
