const $ = (id) => document.getElementById(id);
let rows = [];

const esc = (s) => 
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

async function getJSON(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong");
    return data;
}

function render() {
    const term = $("search").value.toLowerCase();
    const key = $("sort").value;
    const list = rows
        .filter((r) => `${r.city} ${r.advice}`.toLowerCase().includes(term))
        .filter((r) => !$("alerts-only").checked || r.alert)
        .sort((a, b) => (["date", "city"].includes(key) ? a[key].localeCompare(b[key]) : b[key] - a[key]));

        $("body").innerHTML = list
          .map (
            (r) => `<tr class="${r.alert ? "alert" : ""}">
            <td>${esc(r.city)}</td><td>${esc(r.date)}</td><td>${r.rain_chance}%</td><td>${r.rain_mm}</td>
            <td>${r.min} to ${r.max}</td><td>${r.wind}</td><td>${esc(r.advice)}</td></tr>`
          )
          .join("");
          
        $("msg").textContent = !rows.length ? "Add a location to begin." : list.length ? "" : "No days match.";
}

$("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    $("msg").textContent = "Loading...";
    try {
        const data = await getJSON(`/api/forecast?city=${encodeURIComponent($("city").value)}`);
        rows = rows.filter((r) => r.city !== data.city).concat(data.days.map((d) => ({ ...d, city: data.city })));
        $("city").value = "";
        render();    
    } catch (err) {
        $("msg").textContent = err.message;
    }
});

$("clear").addEventListener("click", () => {
    rows = [];
    render();
});

["search", "sort", "alerts-only"].forEach((id) => $(id).addEventListener("input", render));
render();