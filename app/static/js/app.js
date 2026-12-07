document.addEventListener("DOMContentLoaded", function () {
  initMenuToggle("nav-toggle", "nav-menu");
  initMenuToggle("dash-toggle", "dash-nav");
  initEstimasiKalkulator();
  initLiveSearch();
  initAvailabilityPolling();
});

function initMenuToggle(triggerId, menuId) {
  const trigger = document.getElementById(triggerId);
  const menu = document.getElementById(menuId);
  if (!trigger || !menu) return;

  trigger.addEventListener("click", function () {
    const expanded = trigger.getAttribute("aria-expanded") === "true";
    trigger.setAttribute("aria-expanded", String(!expanded));
    menu.classList.toggle("is-open", !expanded);
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && menu.classList.contains("is-open")) {
      menu.classList.remove("is-open");
      trigger.setAttribute("aria-expanded", "false");
      trigger.focus();
    }
  });
}

function formatRupiah(angka) {
  const num = Number(angka) || 0;
  return "Rp " + num.toLocaleString("id-ID");
}

function initEstimasiKalkulator() {
  const calc = document.getElementById("estimasi-kalkulator");
  if (!calc) return;

  const satuanSelect = document.getElementById("calc-satuan");
  const jumlahInput = document.getElementById("calc-jumlah");
  const addonChecks = calc.querySelectorAll(".calc-addon");
  const totalOut = document.getElementById("calc-total");
  const dpOut = document.getElementById("calc-dp");
  const errorBox = document.getElementById("calc-error");

  const tarifJam = Number(calc.dataset.tarifJam || 0);
  const tarifHari = Number(calc.dataset.tarifHari || 0);

  function hitung() {
    const jumlah = Number(jumlahInput.value);
    if (!Number.isFinite(jumlah) || jumlah < 1) {
      errorBox.textContent = "Jumlah durasi minimal 1.";
      errorBox.hidden = false;
      totalOut.textContent = formatRupiah(0);
      dpOut.textContent = formatRupiah(0);
      return;
    }
    errorBox.hidden = true;

    const tarifDasar = satuanSelect.value === "hari" ? tarifHari : tarifJam;
    let total = tarifDasar * jumlah;
    addonChecks.forEach(function (chk) {
      if (chk.checked) {
        total += Number(chk.dataset.harga || 0);
      }
    });

    totalOut.textContent = formatRupiah(total);
    dpOut.textContent = formatRupiah(Math.floor(total / 2));
  }

  satuanSelect.addEventListener("change", hitung);
  jumlahInput.addEventListener("input", hitung);
  addonChecks.forEach(function (chk) {
    chk.addEventListener("change", hitung);
  });
  hitung();
}

function initLiveSearch() {
  const form = document.getElementById("cari-form");
  const grid = document.getElementById("cari-hasil");
  const loading = document.getElementById("cari-loading");
  const errorEl = document.getElementById("cari-error");
  if (!form || !grid) return;

  const qInput = form.querySelector("input[name='q']");
  const katSelect = form.querySelector("select[name='kategori']");
  const urutSelect = form.querySelector("select[name='urut']");
  let timer = null;

  function renderCards(items) {
    if (!items.length) {
      grid.innerHTML =
        '<div class="empty-state" style="grid-column: 1 / -1;">' +
        "<p><strong>Tidak ada paket yang cocok.</strong></p>" +
        '<p class="muted">Coba kata kunci lain atau pilih semua kategori.</p>' +
        "</div>";
      return;
    }

    grid.innerHTML = items
      .map(function (item) {
        const verifiedBadge = item.worker_terverifikasi
          ? '<span class="badge badge-verified">Terverifikasi</span>'
          : "";
        const statusClass =
          item.worker_status === "tersedia"
            ? "badge-ok"
            : item.worker_status === "sibuk"
            ? "badge-warn"
            : "badge-neutral";
        return (
          '<article class="card stack-sm">' +
          '<div class="justify-between">' +
          '<span class="badge badge-neutral">' + escapeHtml(item.kategori) + "</span>" +
          verifiedBadge +
          "</div>" +
          '<h3 style="margin:4px 0 0;"><a href="/paket/' + item.id + '">' + escapeHtml(item.judul) + "</a></h3>" +
          '<p class="muted" style="margin:0;">' + escapeHtml(item.deskripsi.slice(0, 110)) + "</p>" +
          '<div class="row-wrap">' +
          '<span class="price-num">' + formatRupiah(item.tarif_per_jam) + "/jam</span>" +
          '<span class="muted">atau ' + formatRupiah(item.tarif_per_hari) + "/hari</span>" +
          "</div>" +
          '<div class="justify-between" style="margin-top:auto;padding-top:10px;border-top:1px solid var(--border);">' +
          '<a href="/w/' + encodeURIComponent(item.worker_username) + '">' + escapeHtml(item.worker_nama) + "</a>" +
          '<span class="badge ' + statusClass + '" data-worker-status="' + escapeHtml(item.worker_username) + '">' +
          '<span class="status-dot"></span>' + escapeHtml(item.worker_status) +
          "</span>" +
          "</div>" +
          "</article>"
        );
      })
      .join("");
  }

  function fetchResults() {
    const params = new URLSearchParams({
      q: qInput.value.trim(),
      kategori: katSelect.value,
      urut: urutSelect.value,
    });
    if (loading) loading.hidden = false;
    if (errorEl) errorEl.hidden = true;

    fetch("/api/cari?" + params.toString())
      .then(function (res) {
        if (!res.ok) throw new Error("Gagal memuat katalog.");
        return res.json();
      })
      .then(function (data) {
        renderCards(data.hasil || []);
      })
      .catch(function () {
        if (errorEl) errorEl.hidden = false;
      })
      .finally(function () {
        if (loading) loading.hidden = true;
      });
  }

  qInput.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(fetchResults, 250);
  });
  katSelect.addEventListener("change", fetchResults);
  urutSelect.addEventListener("change", fetchResults);
}

function initAvailabilityPolling() {
  const badges = document.querySelectorAll("[data-worker-status]");
  if (!badges.length) return;

  setInterval(function () {
    fetch("/api/ketersediaan")
      .then(function (res) {
        return res.ok ? res.json() : null;
      })
      .then(function (data) {
        if (!data) return;
        document.querySelectorAll("[data-worker-status]").forEach(function (el) {
          const uname = el.getAttribute("data-worker-status");
          if (!data[uname]) return;
          const st = data[uname].status;
          el.className =
            "badge " +
            (st === "tersedia" ? "badge-ok" : st === "sibuk" ? "badge-warn" : "badge-neutral");
          el.innerHTML = '<span class="status-dot"></span>' + escapeHtml(st);
        });
      })
      .catch(function () {
        // Ignore transient polling failures so the page stays usable.
      });
  }, 20000);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

