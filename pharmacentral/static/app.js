function qs(sel) {
  return document.querySelector(sel);
}

function esc(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function badge(text, kind) {
  return `<span class="badge pc-badge text-bg-${kind}">${esc(text)}</span>`;
}

async function apiGet(path) {
  const res = await fetch(path, { headers: { Accept: "application/json" } });
  const contentType = res.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  const body = isJson ? await res.json() : await res.text();
  if (!res.ok) {
    throw new Error(
      `Request failed (${res.status}). ${
        isJson ? JSON.stringify(body) : String(body).slice(0, 200)
      }`
    );
  }
  return body;
}

function setTbodyLoading(tbody, colSpan, text) {
  tbody.innerHTML = `<tr><td colspan="${colSpan}" class="text-secondary">${esc(
    text
  )}</td></tr>`;
}

function formatMoney(v) {
  const n = Number(v);
  if (Number.isNaN(n)) return esc(v);
  return n.toFixed(2);
}

function drugStatusRow(d) {
  const statuses = [];
  if (d.is_expired) statuses.push(badge("Expired", "danger"));
  if (d.is_low_stock) statuses.push(badge("Low stock", "warning"));
  if (!d.is_expired && !d.is_low_stock) statuses.push(badge("OK", "success"));
  return statuses.join(" ");
}

async function loadDrugs() {
  const tbody = qs("#drugsTbody");
  const search = (qs("#drugSearch").value || "").trim();
  const ordering = qs("#drugOrder").value;

  setTbodyLoading(tbody, 7, "Loading drugs…");

  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (ordering) params.set("ordering", ordering);

  // DRF pagination may be enabled later; support both shapes.
  const data = await apiGet(`/api/inventory/drugs/?${params.toString()}`);
  const results = Array.isArray(data) ? data : data.results || [];

  if (!results.length) {
    setTbodyLoading(tbody, 7, "No drugs found.");
    return;
  }

  tbody.innerHTML = results
    .map(
      (d) => `<tr>
    <td>${esc(d.code)}</td>
    <td class="fw-semibold">${esc(d.name)}</td>
    <td class="text-end">${esc(d.quantity_on_hand)}</td>
    <td class="text-end">${esc(d.min_quantity)}</td>
    <td>${esc(d.expiration_date || "-")}</td>
    <td class="text-end">${formatMoney(d.unit_price)}</td>
    <td>${drugStatusRow(d)}</td>
  </tr>`
    )
    .join("");
}

function fillAlertList(el, items, emptyText, kind) {
  if (!items.length) {
    el.innerHTML = `<li class="list-group-item text-secondary">${esc(emptyText)}</li>`;
    return;
  }
  el.innerHTML = items
    .map((d) => {
      const right =
        kind === "low"
          ? `${esc(d.quantity_on_hand)} / min ${esc(d.min_quantity)}`
          : esc(d.expiration_date || "-");
      return `<li class="list-group-item d-flex justify-content-between align-items-center">
        <div>
          <div class="fw-semibold">${esc(d.name)}</div>
          <div class="small text-secondary">${esc(d.code)}</div>
        </div>
        <div class="text-end small">${esc(right)}</div>
      </li>`;
    })
    .join("");
}

async function loadAlerts() {
  const days = Number(qs("#expiringDays").value || 30);
  const lowEl = qs("#lowStockList");
  const expEl = qs("#expiredList");
  const soonEl = qs("#expiringList");

  lowEl.innerHTML = `<li class="list-group-item text-secondary">Loading…</li>`;
  expEl.innerHTML = `<li class="list-group-item text-secondary">Loading…</li>`;
  soonEl.innerHTML = `<li class="list-group-item text-secondary">Loading…</li>`;

  const data = await apiGet(`/api/inventory/alerts/?expiring_days=${encodeURIComponent(days)}`);

  fillAlertList(lowEl, data.low_stock || [], "No low-stock items.", "low");
  fillAlertList(expEl, data.expired || [], "No expired items.", "expired");
  fillAlertList(soonEl, data.expiring_soon || [], "No items expiring soon.", "soon");
}

async function loadCustomers() {
  const tbody = qs("#customersTbody");
  setTbodyLoading(tbody, 4, "Loading customers…");

  const data = await apiGet("/api/customers/");
  const results = Array.isArray(data) ? data : data.results || [];

  if (!results.length) {
    setTbodyLoading(tbody, 4, "No customers found.");
    return;
  }

  tbody.innerHTML = results
    .map(
      (c) => `<tr>
    <td class="fw-semibold">${esc(c.full_name)}</td>
    <td>${esc(c.phone || "-")}</td>
    <td>${esc(c.email || "-")}</td>
    <td>${esc((c.updated_at || "").replace("Z", ""))}</td>
  </tr>`
    )
    .join("");
}

async function loadSales() {
  const tbody = qs("#salesTbody");
  setTbodyLoading(tbody, 6, "Loading sales…");

  const data = await apiGet("/api/sales/");
  const results = Array.isArray(data) ? data : data.results || [];

  if (!results.length) {
    setTbodyLoading(tbody, 6, "No sales found.");
    return;
  }

  tbody.innerHTML = results
    .map((s) => {
      const type = s.is_credit ? badge("Credit", "warning") : badge("Cash", "success");
      return `<tr>
        <td>${esc(s.id)}</td>
        <td>${esc(s.customer ?? "-")}</td>
        <td>${esc((s.created_at || "").replace("Z", ""))}</td>
        <td class="text-end">${formatMoney(s.total_amount)}</td>
        <td class="text-end">${formatMoney(s.paid_amount)}</td>
        <td>${type}</td>
      </tr>`;
    })
    .join("");
}

function wire() {
  const safe = (fn) => async () => {
    try {
      await fn();
    } catch (e) {
      alert(e?.message || String(e));
      // eslint-disable-next-line no-console
      console.error(e);
    }
  };

  qs("#loadDrugsBtn").addEventListener("click", safe(loadDrugs));
  qs("#loadAlertsBtn").addEventListener("click", safe(loadAlerts));
  qs("#loadCustomersBtn").addEventListener("click", safe(loadCustomers));
  qs("#loadSalesBtn").addEventListener("click", safe(loadSales));
  qs("#refreshAllBtn").addEventListener(
    "click",
    safe(async () => {
      await Promise.allSettled([loadDrugs(), loadAlerts(), loadCustomers(), loadSales()]);
    })
  );

  let t = null;
  qs("#drugSearch").addEventListener("input", () => {
    clearTimeout(t);
    t = setTimeout(() => loadDrugs().catch(() => {}), 350);
  });
  qs("#drugOrder").addEventListener("change", safe(loadDrugs));
}

document.addEventListener("DOMContentLoaded", () => {
  wire();
});

