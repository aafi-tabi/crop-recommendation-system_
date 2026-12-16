/* Presentation layer: talks to the FastAPI backend. Role checks here only decide what to SHOW;
   the server enforces the real permissions. */
const app = document.getElementById("app");
const state = { token: localStorage.getItem("token"), user: null };

const FIELDS = [
  { key: "N", label: "Nitrogen (N)", unit: "kg/ha", min: 0, max: 200 },
  { key: "P", label: "Phosphorus (P)", unit: "kg/ha", min: 0, max: 200 },
  { key: "K", label: "Potassium (K)", unit: "kg/ha", min: 0, max: 250 },
  { key: "ph", label: "Soil pH", unit: "pH", min: 0, max: 14 },
  { key: "temperature", label: "Temperature", unit: "°C", min: 0, max: 50 },
  { key: "humidity", label: "Humidity", unit: "%", min: 0, max: 100 },
  { key: "rainfall", label: "Rainfall", unit: "mm", min: 0, max: 400 },
];

/* ---------- helpers ---------- */
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.classList.remove("hidden");
  setTimeout(() => t.classList.add("hidden"), 2500);
}

async function api(path, method = "GET", body) {
  const headers = { "Content-Type": "application/json" };
  if (state.token) headers.Authorization = "Bearer " + state.token;
  let res;
  try {
    res = await fetch("/api" + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  } catch (e) {
    throw { errors: ["Cannot reach the server. Check your connection."] };
  }
  let data = {};
  try { data = await res.json(); } catch (e) { /* empty body */ }
  if (!res.ok) {
    if (res.status === 401 && state.token) { logout(true); }
    throw { errors: data.errors || ["Something went wrong."], status: res.status };
  }
  return data;
}

const errorsHtml = (errs) => `<div class="errors"><ul>${errs.map((e) => `<li>${esc(e)}</li>`).join("")}</ul></div>`;

function setUser(user, token) {
  state.user = user;
  if (token) { state.token = token; localStorage.setItem("token", token); }
  document.getElementById("userbox").classList.toggle("hidden", !user);
  if (user) {
    document.getElementById("userName").textContent = user.name;
    document.getElementById("userRole").textContent = user.role;
  }
}

function logout(expired) {
  state.token = null; localStorage.removeItem("token"); setUser(null);
  renderAuth("login", expired ? ["Session expired. Please log in again."] : null);
}
document.getElementById("logoutBtn").onclick = () => logout(false);

/* ---------- login / register ---------- */
function renderAuth(mode = "login", errors = null, message = null) {
  const reg = mode === "register";
  app.innerHTML = `
    <div class="card auth-card">
      <h2>${reg ? "Create farmer account" : "Log in"}</h2>
      ${message ? `<div class="success">${esc(message)}</div>` : ""}
      ${errors ? errorsHtml(errors) : ""}
      <form id="authForm" novalidate>
        ${reg ? `<div class="field"><label>Full name</label><input name="name" autocomplete="name"></div>` : ""}
        <div class="field"><label>Email</label><input name="email" type="email" autocomplete="email"></div>
        <div class="field"><label>Password</label><input name="password" type="password"
          autocomplete="${reg ? "new-password" : "current-password"}"><div class="hint">${reg ? "At least 6 characters." : ""}</div></div>
        <button class="btn" style="width:100%">${reg ? "Register" : "Log in"}</button>
      </form>
      <p class="muted" style="text-align:center;margin-bottom:0">
        ${reg ? "Already have an account?" : "New farmer?"}
        <a href="#" id="switch">${reg ? "Log in" : "Register here"}</a></p>
    </div>`;
  document.getElementById("switch").onclick = (e) => { e.preventDefault(); renderAuth(reg ? "login" : "register"); };
  document.getElementById("authForm").onsubmit = async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.target));
    try {
      if (reg) {
        const r = await api("/auth/register", "POST", f);
        renderAuth("login", null, r.message);
      } else {
        const r = await api("/auth/login", "POST", f);
        setUser(r.user, r.token);
        route();
      }
    } catch (err) { renderAuth(mode, err.errors); }
  };
}

/* ---------- routing by role ---------- */
function route() {
  const role = state.user.role;
  if (role === "farmer") renderFarmer("recommend");
  else if (role === "expert") renderExpert();
  else renderAdmin("users");
}

function tabs(items, active, handler) {
  const el = document.createElement("div");
  el.className = "tabs";
  items.forEach(([key, label]) => {
    const b = document.createElement("button");
    b.className = "tab" + (key === active ? " active" : "");
    b.textContent = label;
    b.onclick = () => handler(key);
    el.appendChild(b);
  });
  return el;
}

/* ---------- shared recommendation view ---------- */
function recommendationHtml(rec, opts = {}) {
  const s = rec.soil;
  return `
    <div class="rec-head"><strong>${opts.farmer ? esc(rec.farmer) + " · " : ""}Recommendation #${rec.recommendation_id}</strong>
      <span class="muted">${esc(rec.created_at)} (UTC)</span></div>
    <div class="chips">
      <span class="chip">N ${s.N}</span><span class="chip">P ${s.P}</span><span class="chip">K ${s.K}</span>
      <span class="chip">pH ${s.ph}</span><span class="chip">${s.temperature} °C</span>
      <span class="chip">${s.humidity} % humidity</span><span class="chip">${s.rainfall} mm</span></div>
    ${rec.crops.map((c, i) => `
      <div class="crop ${i === 0 ? "first" : ""}">
        <div class="crop-head"><span class="crop-name">${i + 1}. ${esc(c.name)}</span>
          <strong>${(c.score * 100).toFixed(1)}%</strong></div>
        <div class="bar"><span style="width:${Math.max(c.score * 100, 1)}%"></span></div>
        <div class="muted">${esc(c.description)}</div>
      </div>`).join("")}
    ${rec.advice.map((a) => `<div class="advice">${esc(a.text)}<small>Expert advice by ${esc(a.expert)} · ${esc(a.created_at)}</small></div>`).join("")}`;
}

/* ---------- farmer ---------- */
function renderFarmer(tab) {
  app.innerHTML = "";
  app.appendChild(tabs([["recommend", "Get recommendation"], ["history", "My history"]], tab, renderFarmer));
  const box = document.createElement("div");
  app.appendChild(box);
  if (tab === "history") return farmerHistory(box);

  box.innerHTML = `
    <div class="card"><h2>Enter soil and weather values</h2>
      <p class="muted">All fields are required. The system suggests the three most suitable crops.</p>
      <div id="formErrors"></div>
      <form id="recForm" novalidate>
        <div class="grid">${FIELDS.map((f) => `
          <div class="field"><label>${f.label} (${f.unit})</label>
            <input name="${f.key}" type="number" step="any" inputmode="decimal">
            <div class="hint">Allowed: ${f.min} – ${f.max}</div></div>`).join("")}</div>
        <button class="btn" id="recBtn">Recommend crops</button>
      </form></div>
    <div id="result"></div>`;

  document.getElementById("recForm").onsubmit = async (e) => {
    e.preventDefault();
    const btn = document.getElementById("recBtn");
    document.getElementById("formErrors").innerHTML = "";
    btn.disabled = true; btn.textContent = "Analysing…";
    try {
      const rec = await api("/recommend", "POST", Object.fromEntries(new FormData(e.target)));
      document.getElementById("result").innerHTML =
        `<div class="card"><h2>Recommended crops</h2>${recommendationHtml(rec)}</div>`;
      document.getElementById("result").scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      document.getElementById("formErrors").innerHTML = errorsHtml(err.errors);
      document.getElementById("result").innerHTML = "";
    }
    btn.disabled = false; btn.textContent = "Recommend crops";
  };
}

async function farmerHistory(box) {
  box.innerHTML = `<div class="card muted">Loading…</div>`;
  try {
    const recs = await api("/history");
    box.innerHTML = recs.length
      ? recs.map((r) => `<div class="card">${recommendationHtml(r)}</div>`).join("")
      : `<div class="card">No recommendations yet. Use “Get recommendation” to create your first one.</div>`;
  } catch (err) { box.innerHTML = errorsHtml(err.errors); }
}

/* ---------- expert ---------- */
async function renderExpert() {
  app.innerHTML = `<h2>Farmer recommendations</h2><div id="list"><div class="card muted">Loading…</div></div>`;
  const list = document.getElementById("list");
  try {
    const recs = await api("/expert/recommendations");
    if (!recs.length) { list.innerHTML = `<div class="card">No recommendations have been made yet.</div>`; return; }
    list.innerHTML = "";
    recs.forEach((r) => {
      const card = document.createElement("div");
      card.className = "card";
      const draw = (rec) => {
        card.innerHTML = recommendationHtml(rec, { farmer: true }) + `
          <div class="field" style="margin-top:12px"><label>Add advice</label>
            <textarea rows="2" placeholder="Write advice for the farmer…"></textarea></div>
          <div class="msg"></div><button class="btn small">Save advice</button>`;
        const ta = card.querySelector("textarea"), msg = card.querySelector(".msg");
        card.querySelector("button").onclick = async () => {
          try {
            const updated = await api("/expert/advice", "POST", { recommendation_id: rec.recommendation_id, text: ta.value });
            draw(updated); toast("Advice saved");
          } catch (err) { msg.innerHTML = errorsHtml(err.errors); }
        };
      };
      draw(r);
      list.appendChild(card);
    });
  } catch (err) { list.innerHTML = errorsHtml(err.errors); }
}

/* ---------- admin ---------- */
function renderAdmin(tab) {
  app.innerHTML = "";
  app.appendChild(tabs([["users", "Users"], ["crops", "Crops"]], tab, renderAdmin));
  const box = document.createElement("div");
  app.appendChild(box);
  tab === "users" ? adminUsers(box) : adminCrops(box);
}

async function adminUsers(box) {
  box.innerHTML = `<div class="card muted">Loading…</div>`;
  try {
    const users = await api("/admin/users");
    box.innerHTML = `<div class="card"><h2>Manage users</h2><div id="msg"></div><div class="table-wrap"><table>
      <tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th></th></tr>
      ${users.map((u) => `<tr><td>${u.user_id}</td><td>${esc(u.name)}</td><td>${esc(u.email)}</td>
        <td><select data-role="${u.user_id}" ${u.user_id === state.user.user_id ? "disabled" : ""}>
          ${["farmer", "expert", "admin"].map((r) => `<option ${r === u.role ? "selected" : ""}>${r}</option>`).join("")}</select></td>
        <td>${u.user_id === state.user.user_id ? '<span class="muted">you</span>' : `<button class="btn small danger" data-del="${u.user_id}">Delete</button>`}</td></tr>`).join("")}
      </table></div></div>`;
    const msg = document.getElementById("msg");
    box.querySelectorAll("[data-role]").forEach((sel) => sel.onchange = async () => {
      try { await api(`/admin/users/${sel.dataset.role}/role`, "PUT", { role: sel.value }); toast("Role updated"); }
      catch (err) { msg.innerHTML = errorsHtml(err.errors); }
    });
    box.querySelectorAll("[data-del]").forEach((b) => b.onclick = async () => {
      if (!confirm("Delete this user and all their recommendations?")) return;
      try { await api(`/admin/users/${b.dataset.del}`, "DELETE"); toast("User deleted"); adminUsers(box); }
      catch (err) { msg.innerHTML = errorsHtml(err.errors); }
    });
  } catch (err) { box.innerHTML = errorsHtml(err.errors); }
}

async function adminCrops(box) {
  box.innerHTML = `<div class="card muted">Loading…</div>`;
  try {
    const crops = await api("/admin/crops");
    box.innerHTML = `
      <div class="card"><h3 id="formTitle">Add crop</h3><div id="msg"></div>
        <div class="row"><div class="field"><label>Name</label><input id="cName"></div>
          <div class="field" style="flex:3"><label>Description</label><input id="cDesc"></div>
          <button class="btn" id="cSave">Add</button><button class="btn outline hidden" id="cCancel">Cancel</button></div></div>
      <div class="card"><h2>Crop information (${crops.length})</h2><div class="table-wrap"><table>
        <tr><th>Name</th><th>Description</th><th>Used</th><th></th></tr>
        ${crops.map((c) => `<tr><td style="text-transform:capitalize"><strong>${esc(c.name)}</strong></td>
          <td>${esc(c.description)}</td><td>${c.times_recommended}</td>
          <td style="white-space:nowrap"><button class="btn small outline" data-edit="${c.crop_id}">Edit</button>
            <button class="btn small danger" data-del="${c.crop_id}">Delete</button></td></tr>`).join("")}
      </table></div></div>`;
    let editing = null;
    const msg = document.getElementById("msg"), name = document.getElementById("cName"), desc = document.getElementById("cDesc");
    const reset = () => { editing = null; name.value = desc.value = ""; document.getElementById("formTitle").textContent = "Add crop";
      document.getElementById("cSave").textContent = "Add"; document.getElementById("cCancel").classList.add("hidden"); };
    document.getElementById("cCancel").onclick = reset;
    document.getElementById("cSave").onclick = async () => {
      try {
        const body = { name: name.value, description: desc.value };
        editing ? await api(`/admin/crops/${editing}`, "PUT", body) : await api("/admin/crops", "POST", body);
        toast(editing ? "Crop updated" : "Crop added"); adminCrops(box);
      } catch (err) { msg.innerHTML = errorsHtml(err.errors); }
    };
    box.querySelectorAll("[data-edit]").forEach((b) => b.onclick = () => {
      const c = crops.find((x) => x.crop_id == b.dataset.edit);
      editing = c.crop_id; name.value = c.name; desc.value = c.description;
      document.getElementById("formTitle").textContent = "Edit crop"; document.getElementById("cSave").textContent = "Save";
      document.getElementById("cCancel").classList.remove("hidden"); window.scrollTo({ top: 0, behavior: "smooth" });
    });
    box.querySelectorAll("[data-del]").forEach((b) => b.onclick = async () => {
      if (!confirm("Delete this crop?")) return;
      try { await api(`/admin/crops/${b.dataset.del}`, "DELETE"); toast("Crop deleted"); adminCrops(box); }
      catch (err) { msg.innerHTML = errorsHtml(err.errors); }
    });
  } catch (err) { box.innerHTML = errorsHtml(err.errors); }
}

/* ---------- start ---------- */
(async function init() {
  if (state.token) {
    try { setUser(await api("/auth/me")); return route(); } catch (e) { /* fall through to login */ }
  }
  renderAuth("login");
})();
