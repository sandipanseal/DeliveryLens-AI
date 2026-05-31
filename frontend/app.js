const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);

const escapeHtml = (value) =>
  String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

const formatNumber = (value) =>
  new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 }).format(Number(value || 0));

const formatCurrency = (value) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));

const metricDefinitions = [
  ["median_cycle_time_hours", "Median cycle time", "h", "01", "Ticket to production", "↗"],
  ["median_review_pickup_hours", "Review pickup", "h", "02", "MR to first review", "↘"],
  ["blocked_hours", "Blocked time", "h", "03", "Total escalation window", "↘"],
  ["wasted_ci_minutes", "CI retry waste", "m", "04", "Failed pipeline minutes", "↘"],
  ["pipeline_failure_rate", "Pipeline failures", "%", "05", "Across CI executions", "↘"],
  ["unlinked_ticket_percentage", "Unlinked Jira work", "%", "06", "Missing GitLab context", "↘"],
];

const queryState = {
  dashboard: null,
  tickets: [],
};

function metricValue(key, rawValue, suffix) {
  const value = key === "pipeline_failure_rate" ? Number(rawValue || 0) * 100 : rawValue;
  return `${formatNumber(value)}${suffix}`;
}

function severityClass(value) {
  return ["high", "medium", "low"].includes(value) ? value : "low";
}

function statusLabel(configured) {
  return configured ? "READY" : "DEMO MODE";
}

function renderMetrics(metrics) {
  $("#metrics").innerHTML = metricDefinitions
    .map(([key, label, suffix, index, caption, trend]) => {
      const isPositive = key === "median_cycle_time_hours";
      return `
        <article class="metric-card reveal">
          <div class="metric-top"><small>${index}</small><span class="${isPositive ? "trend up" : "trend down"}">${trend}</span></div>
          <strong>${metricValue(key, metrics[key], suffix)}</strong>
          <h3>${escapeHtml(label)}</h3>
          <p>${escapeHtml(caption)}</p>
          <div class="metric-edge"></div>
        </article>`;
    })
    .join("");
}

function renderDiagnoses(diagnoses) {
  $("#diagnoses").classList.remove("loading-block");
  $("#diagnoses").innerHTML = diagnoses
    .map((item, index) => {
      const severity = severityClass(item.severity);
      const evidence = item.evidence.slice(0, 2).map(escapeHtml).join("<span>·</span>");
      return `
        <article class="diagnosis-card ${severity}">
          <div class="diagnosis-rank">${String(index + 1).padStart(2, "0")}</div>
          <div class="diagnosis-content">
            <div class="diagnosis-meta">
              <span class="severity ${severity}">${escapeHtml(item.severity)} priority</span>
              <span>Watch: ${escapeHtml(item.metric_to_watch)}</span>
            </div>
            <h3>${escapeHtml(item.title)}</h3>
            <p class="evidence">${evidence}</p>
            <p class="diagnosis-action"><b>Recommended action</b>${escapeHtml(item.recommended_action)}</p>
          </div>
        </article>`;
    })
    .join("");
}

function comparisonRow(label, before, after, suffix) {
  const baseline = Number(before || 0);
  const current = Number(after || 0);
  const improvement = baseline ? Math.max(0, Math.round(((baseline - current) / baseline) * 100)) : 0;
  return `
    <div class="impact-row">
      <div><span>${escapeHtml(label)}</span><b>${formatNumber(baseline)}${suffix} <i>→</i> ${formatNumber(current)}${suffix}</b></div>
      <div class="impact-track"><span style="width:${Math.max(8, improvement)}%"></span></div>
      <small>${improvement}% recovered</small>
    </div>`;
}

function renderRoi(roi) {
  $("#roi").classList.remove("loading-block");
  $("#roi").innerHTML = `
    <div class="roi-amount">
      <span>ESTIMATED VALUE RECOVERED</span>
      <strong>${formatCurrency(roi.estimated_savings_usd)}</strong>
      <small>${formatNumber(roi.estimated_engineering_hours_saved)} engineering hours saved</small>
    </div>
    <div class="impact-list">
      ${comparisonRow("Review wait", roi.baseline.review_wait_hours, roi.current.review_wait_hours, "h")}
      ${comparisonRow("Blocked time", roi.baseline.blocked_hours, roi.current.blocked_hours, "h")}
      ${comparisonRow("CI retry waste", roi.baseline.wasted_ci_minutes, roi.current.wasted_ci_minutes, "m")}
    </div>
    <p class="fine-print">Estimate based on the configured hourly engineering cost. Review assumptions before publishing results.</p>`;
}

function serviceCard(name, caption, configured, extra = "") {
  return `
    <div class="service-card">
      <span class="service-icon">${escapeHtml(name.slice(0, 2).toUpperCase())}</span>
      <div><strong>${escapeHtml(name)}</strong><small>${escapeHtml(caption)}</small>${extra}</div>
      <span class="service-status ${configured ? "ready" : "demo"}"><i></i>${statusLabel(configured)}</span>
    </div>`;
}

function renderServices(aiServices, integrations) {
  $("#ai-services").classList.remove("loading-block");
  $("#integrations").classList.remove("loading-block");
  $("#ai-services").innerHTML = `
    <p class="stack-label">INTELLIGENCE SERVICES</p>
    ${serviceCard(aiServices.runtime.name, "Always-on · deterministic", aiServices.runtime.configured)}
    ${serviceCard(
      aiServices.dspy_optimizer.name,
      `${aiServices.dspy_optimizer.model} · offline`,
      aiServices.dspy_optimizer.configured
    )}`;
  $("#integrations").innerHTML = `
    <p class="stack-label">ENTERPRISE CONNECTORS</p>
    ${Object.entries(integrations)
      .map(([name, value]) => serviceCard(name, value.transport, value.configured))
      .join("")}
    <p class="fine-print">Bootstrap data remains active until connector credentials are added to <code>.env</code>.</p>`;
}

function renderRecommendations(recommendations) {
  $("#recommendations").classList.remove("loading-block");
  $("#recommendations").innerHTML = recommendations
    .map((item) => {
      const isPending = item.status === "pending";
      return `
        <article class="recommendation-card">
          <div class="recommendation-icon">✓</div>
          <div class="recommendation-copy">
            <div class="diagnosis-meta">
              <span class="approval-status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span>
              <span>Metric: ${escapeHtml(item.target_metric)}</span>
            </div>
            <h3>${escapeHtml(item.title)}</h3>
            <p>${escapeHtml(item.action)}</p>
          </div>
          <div class="recommendation-actions">
            ${
              isPending
                ? `<button type="button" data-id="${escapeHtml(item.id)}" data-decision="approved">Approve</button>
                   <button type="button" class="reject" data-id="${escapeHtml(item.id)}" data-decision="rejected">Reject</button>`
                : `<strong>${escapeHtml(item.status)}</strong>`
            }
          </div>
        </article>`;
    })
    .join("");

  $$(".recommendation-actions button").forEach((button) => {
    button.addEventListener("click", async () => {
      button.disabled = true;
      await reviewRecommendation(button.dataset.id, button.dataset.decision);
    });
  });
}

function linkedBadge(linked) {
  return `<span class="link-badge ${linked ? "linked" : "missing"}">${linked ? "LINKED" : "MISSING MR"}</span>`;
}

function renderTickets(tickets) {
  $("#tickets").classList.remove("loading-block");
  $("#tickets").innerHTML = `
    <table>
      <thead><tr><th>Ticket</th><th>Team</th><th>Sprint</th><th>Cycle</th><th>Review</th><th>Blocked</th><th>CI waste</th><th>Context</th></tr></thead>
      <tbody>
        ${tickets
          .map(
            (ticket) => `
            <tr>
              <td><b>${escapeHtml(ticket.ticket_key)}</b></td>
              <td>${escapeHtml(ticket.team)}</td>
              <td><span class="sprint-chip">${escapeHtml(ticket.sprint)}</span></td>
              <td>${formatNumber(ticket.cycle_time_hours)}h</td>
              <td>${formatNumber(ticket.review_pickup_hours)}h</td>
              <td>${formatNumber(ticket.blocked_hours)}h</td>
              <td>${formatNumber(ticket.wasted_ci_minutes)}m</td>
              <td>${linkedBadge(ticket.linked_merge_request)}</td>
            </tr>`
          )
          .join("")}
      </tbody>
    </table>`;
}

function renderQueryResult(result) {
  $("#sql").textContent = result.sql;
  $("#query-results").innerHTML = `
    <table>
      <thead><tr>${result.columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr></thead>
      <tbody>
        ${result.rows
          .map(
            (row) =>
              `<tr>${result.columns.map((column) => `<td>${escapeHtml(row[column])}</td>`).join("")}</tr>`
          )
          .join("")}
      </tbody>
    </table>
    <div class="guardrail-row">${result.guardrails
      .slice(0, 3)
      .map((guardrail) => `<span>✓ ${escapeHtml(guardrail)}</span>`)
      .join("")}</div>`;
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.detail || "The request could not be completed.");
  }
  return payload;
}

async function loadDashboard() {
  try {
    const [dashboard, tickets] = await Promise.all([api("/api/dashboard"), api("/api/tickets")]);
    queryState.dashboard = dashboard;
    queryState.tickets = tickets;
    renderMetrics(dashboard.metrics);
    renderDiagnoses(dashboard.diagnoses);
    renderRoi(dashboard.roi);
    renderServices(dashboard.ai_services, dashboard.integrations);
    renderRecommendations(dashboard.recommendations);
    renderTickets(tickets);
    $("#last-updated").textContent = `Workspace refreshed ${new Date().toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    })}`;
  } catch (error) {
    $("#last-updated").textContent = error.message;
  }
}

async function runQuery(question) {
  const submitButton = $("#query-form button[type='submit']");
  submitButton.disabled = true;
  submitButton.innerHTML = "Compiling query...";
  try {
    const result = await api("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    renderQueryResult(result);
  } catch (error) {
    $("#sql").textContent = error.message;
    $("#query-results").innerHTML = "";
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Run safe query <span aria-hidden="true">→</span>';
  }
}

async function reviewRecommendation(id, decision) {
  try {
    await api(`/api/recommendations/${encodeURIComponent(id)}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ decision }),
    });
    await loadDashboard();
  } catch (error) {
    window.alert(error.message);
  }
}

$("#query-form").addEventListener("submit", (event) => {
  event.preventDefault();
  runQuery($("#question").value);
});

$$(".query-presets button").forEach((button) => {
  button.addEventListener("click", () => {
    $("#question").value = button.dataset.question;
    runQuery(button.dataset.question);
  });
});

document.addEventListener("mousemove", (event) => {
  const x = (event.clientX / window.innerWidth - 0.5) * 12;
  const y = (event.clientY / window.innerHeight - 0.5) * -12;
  document.documentElement.style.setProperty("--tilt-x", `${y}deg`);
  document.documentElement.style.setProperty("--tilt-y", `${x}deg`);
});

loadDashboard();
runQuery($("#question").value);
