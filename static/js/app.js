(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Theme toggle (remembered)
  $$("[data-theme-toggle]").forEach((b) =>
    b.addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
    })
  );

  // Mobile sidebar
  const side = $(".side");
  $("#menu-btn")?.addEventListener("click", () => side?.classList.toggle("open"));
  document.addEventListener("click", (e) => {
    if (side?.classList.contains("open") && !side.contains(e.target) && !e.target.closest("#menu-btn")) side.classList.remove("open");
  });

  // Toasts: auto-dismiss + manual close
  $$(".toast").forEach((t) => {
    const close = () => { t.classList.add("out"); setTimeout(() => t.remove(), 250); };
    $(".icon-btn", t)?.addEventListener("click", close);
    setTimeout(close, 5500);
  });

  // Count-up numbers
  $$("[data-count]").forEach((el) => {
    const end = parseInt(el.dataset.count, 10) || 0;
    if (end === 0 || matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = end; return; }
    const start = performance.now(), dur = 700;
    const tick = (now) => {
      const p = Math.min((now - start) / dur, 1);
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });

  // Live filter: <input data-filter="#target"> hides items whose data-search lacks the query
  $$("[data-filter]").forEach((input) => {
    const target = $(input.dataset.filter);
    const empty = $("[data-filter-empty]");
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      let shown = 0;
      $$("[data-search]", target).forEach((item) => {
        const hit = item.dataset.search.includes(q);
        item.hidden = !hit;
        if (hit) shown++;
      });
      if (empty) empty.hidden = shown !== 0;
    });
  });

  // Password show/hide
  $$("[data-toggle-password]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const input = btn.parentElement.querySelector("input");
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
    })
  );

  // Password strength meter
  const pw = $("#id_password1"), bar = $("#meter i"), label = $("#meter-label");
  if (pw && bar) {
    pw.addEventListener("input", () => {
      const v = pw.value;
      let s = 0;
      if (v.length >= 8) s++;
      if (v.length >= 12) s++;
      if (/[A-Z]/.test(v) && /[a-z]/.test(v)) s++;
      if (/\d/.test(v)) s++;
      if (/[^A-Za-z0-9]/.test(v)) s++;
      const colors = ["#b3261e", "#b3261e", "#a8680a", "#a8680a", "#1e7b4f", "#1e7b4f"];
      const names = ["Too short", "Weak", "Fair", "Okay", "Strong", "Very strong"];
      bar.style.width = (v ? Math.max(s, 1) * 20 : 0) + "%";
      bar.style.background = colors[s];
      if (label) label.textContent = v ? names[s] : "";
    });
  }

  // Confirm dialog for forms with data-confirm
  const dlg = $("#confirm-dialog");
  if (dlg) {
    let pending = null, submitter = null;
    $$("form[data-confirm]").forEach((form) => {
      $$("button[type=submit]", form).forEach((b) => b.addEventListener("click", () => (submitter = b)));
      form.addEventListener("submit", (e) => {
        if (form.dataset.confirmed) return;
        e.preventDefault();
        pending = form;
        $("#confirm-title").textContent = form.dataset.confirmTitle || "Are you sure?";
        $("#confirm-text").textContent = form.dataset.confirm;
        $("#confirm-ok").className = "btn " + (form.dataset.confirmTone || "primary");
        dlg.showModal();
      });
    });
    $("#confirm-ok").addEventListener("click", () => {
      if (!pending) return;
      pending.dataset.confirmed = "1";
      dlg.close();
      pending.requestSubmit(submitter && submitter.form === pending ? submitter : undefined);
    });
    $("#confirm-cancel").addEventListener("click", () => dlg.close());
  }

  // Loading state on submit
  $$("form:not([data-confirm])").forEach((f) =>
    f.addEventListener("submit", () => {
      const b = $("button.primary[type=submit]", f);
      if (b) setTimeout(() => b.classList.add("loading"), 0);
    })
  );
})();
