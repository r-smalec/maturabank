"use strict";
(() => {
  const base = document.body.dataset.base;
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const store = {
    get(key) { try { return localStorage.getItem(key); } catch { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch { /* storage blocked */ } },
  };
  const el = (tag, props = {}, ...children) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...children);
    return node;
  };
  const plural = (n, one, few, many) => {
    const form = n === 1 ? one : [2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100) ? few : many;
    return `${n} ${form}`;
  };
  const tasksLabel = (n) => plural(n, "zadanie", "zadania", "zadań");
  const pointsLabel = (n) => plural(n, "punkt", "punkty", "punktów");

  // Theme
  const toggle = $("[data-theme-toggle]");
  const paint = () => {
    toggle.textContent = document.documentElement.dataset.theme === "dark" ? "Jasny motyw" : "Ciemny motyw";
  };
  toggle.hidden = false;
  paint();
  toggle.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    store.set("theme", next);
    paint();
  });

  // Task set kept in this browser
  const readSet = () => {
    try {
      const ids = JSON.parse(store.get("set") || "[]");
      return Array.isArray(ids) ? ids.filter((id) => typeof id === "string") : [];
    } catch { return []; }
  };
  let chosen = readSet();
  const saveSet = (ids) => {
    chosen = ids;
    store.set("set", JSON.stringify(ids));
    showCount();
  };
  const showCount = () => {
    const badge = $("[data-set-count]");
    badge.textContent = chosen.length;
    badge.hidden = chosen.length === 0;
  };
  showCount();
  const picker = (id) => {
    const box = el("input", { type: "checkbox", checked: chosen.includes(id) });
    box.dataset.pick = id;
    box.addEventListener("change", () => {
      saveSet(box.checked ? [...chosen.filter((x) => x !== id), id] : chosen.filter((x) => x !== id));
      $$("[data-pick]").forEach((other) => { if (other.dataset.pick === id) other.checked = box.checked; });
    });
    return box;
  };
  $$("tr[data-task]").forEach((row) => {
    const box = picker(row.dataset.task);
    box.setAttribute("aria-label", `Dodaj do zestawu: ${$("th a", row).textContent} (${$("th small", row)?.textContent ?? "ten arkusz"})`);
    $(".pick", row).append(box);
  });
  const taskPage = $("[data-task-page]");
  if (taskPage) $(".actions .pick", taskPage).append(el("label", {}, picker(taskPage.dataset.taskPage), "Dodaj do zestawu"));

  // Filters
  const fold = (s) => s.toLowerCase().replace(/ł/g, "l").normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  // Light stemming: compare word beginnings, so "soczewka" finds "soczewki".
  const stem = (w) => (w.length > 5 ? w.slice(0, Math.max(5, w.length - 3)) : w.length > 4 ? w.slice(0, 4) : w);
  const form = $("[data-filters]");
  const list = $("[data-list]");
  if (form && list) {
    const body = $("tbody", list);
    const rows = $$("tr", body).map((node, order) => ({
      node, order, year: +node.dataset.year, points: +node.dataset.points, formula: node.dataset.formula, level: node.dataset.level, subject: node.dataset.subject,
      topics: node.dataset.topics.split(" "),
      words: fold(`${node.dataset.text} ${$(".topics", node).textContent}`).split(/[^\p{L}\p{N}.]+/u),
    }));
    const sorts = {
      old: (a, b) => a.year - b.year || a.order - b.order,
      points: (a, b) => b.points - a.points || a.order - b.order,
      "points-asc": (a, b) => a.points - b.points || a.order - b.order,
    };
    const params = new URLSearchParams(location.search);
    params.forEach((value, name) => { if (form.elements[name]) form.elements[name].value = value; });
    let shownSort = "";
    const apply = () => {
      const f = Object.fromEntries(new FormData(form));
      const query = fold(f.q || "").split(/\s+/).filter(Boolean).map(stem);
      let count = 0;
      rows.forEach((r) => {
        const ok = (!f.from || r.year >= +f.from) && (!f.to || r.year <= +f.to)
          && (!f.formula || r.formula === f.formula) && (!f.level || r.level === f.level) && (!f.subject || r.subject === f.subject) && (!f.points || r.points === +f.points)
          && (!f.topic || r.topics.includes(f.topic))
          && query.every((q) => r.words.some((w) => w.startsWith(q)));
        if (r.node.hidden === ok) r.node.hidden = !ok;
        count += ok;
      });
      if (f.sort !== shownSort) { // moving rows is slow, so only when the order changes
        const ordered = [...rows].sort(sorts[f.sort] || ((a, b) => a.order - b.order));
        body.append(...ordered.map((r) => r.node));
        shownSort = f.sort;
      }
      const found = $("[data-found]");
      found.hidden = false;
      found.textContent = count ? `Znaleziono: ${tasksLabel(count)}`
        : "Nic nie pasuje do tych filtrów. Usuń jeden z nich albo wpisz inne słowo.";
      const kept = new URLSearchParams(Object.entries(f).filter(([, v]) => v));
      history.replaceState(null, "", kept.size ? `?${kept}` : location.pathname);
    };
    form.hidden = false;
    form.addEventListener("input", apply);
    form.addEventListener("submit", (e) => e.preventDefault());
    form.addEventListener("reset", () => setTimeout(apply));
    apply();
  }

  // Set page
  const page = $("[data-set-page]");
  if (!page) return;
  const shared = new URLSearchParams(location.search).get("z");
  const name = (t) => `${t.subject_name}, matura ${t.year}, formuła ${t.formula}, ${t.level === "basic" ? "poziom podstawowy" : "poziom rozszerzony"}, zadanie ${t.number}`;
  const answers = (t) => t.answers_kind === "solutions" ? "Rozwiązania" : "Zasady oceniania";
  const markdown = (tasks, total) => [
    "# Zestaw zadań – MaturaBank", "", `Zadań: ${tasks.length}. Razem: ${total} pkt.`, "",
    ...tasks.map((t, i) => `${i + 1}. **${name(t)}** (${t.points} pkt) – ${t.topic_names.join(", ")}. [Arkusz](${t.paper_url}), [${answers(t)}](${t.scoring_guide_url})`),
    "", "Treść zadań znajduje się w oficjalnych arkuszach CKE.", "",
  ].join("\n");
  const download = (file, type, text) => {
    const href = URL.createObjectURL(new Blob([text], { type }));
    el("a", { href, download: file }).click();
    setTimeout(() => URL.revokeObjectURL(href), 1000);
  };
  const copy = async (button, text) => {
    const label = button.textContent;
    try { await navigator.clipboard.writeText(text); button.textContent = "Skopiowano"; }
    catch { button.textContent = "Nie udało się skopiować"; }
    setTimeout(() => { button.textContent = label; }, 2000);
  };
  const button = (text, onclick, label) => {
    const b = el("button", { type: "button", className: "plain", textContent: text });
    if (label) b.setAttribute("aria-label", label);
    b.addEventListener("click", () => onclick(b));
    return b;
  };
  const render = (byId, foreign) => {
    const ids = (foreign || chosen).filter((id) => byId.has(id));
    const tasks = ids.map((id) => byId.get(id));
    if (!tasks.length) {
      page.replaceChildren(el("p", {}, "Zestaw jest pusty. Zaznacz zadania w ", el("a", { href: `${base}/wyszukiwarka/`, textContent: "wyszukiwarce" }), "."));
      return;
    }
    const total = tasks.reduce((sum, t) => sum + t.points, 0);
    const move = (i, step) => {
      const next = [...ids];
      [next[i], next[i + step]] = [next[i + step], next[i]];
      saveSet(next);
      render(byId);
      const row = $$(".set li", page)[i + step];
      const target = $(step < 0 ? "[data-up]" : "[data-down]", row);
      (target.disabled ? $("button:not(:disabled)", row) : target).focus();
    };
    const items = tasks.map((t, i) => {
      const li = el("li", {}, el("div", {},
        el("b", {}, `${i + 1}. `, el("a", { href: `${base}/zadania/${t.id}/`, textContent: name(t) })), ` (0–${t.points})`,
        el("br"), el("small", { textContent: t.topic_names.join(", ") }),
        el("div", { className: "src" }, el("a", { href: t.paper_url, textContent: "Arkusz" }), el("a", { href: t.scoring_guide_url, textContent: answers(t) }))));
      if (!foreign) {
        const up = button("↑", () => move(i, -1), `Przesuń wyżej: ${name(t)}`);
        const down = button("↓", () => move(i, 1), `Przesuń niżej: ${name(t)}`);
        up.disabled = i === 0; down.disabled = i === tasks.length - 1;
        up.dataset.up = ""; down.dataset.down = "";
        li.append(up, down, button("Usuń", () => { saveSet(ids.filter((x) => x !== t.id)); render(byId); }, `Usuń: ${name(t)}`));
      }
      return li;
    });
    const link = `${location.origin}${location.pathname}?z=${ids.join(",")}`;
    const actions = el("p", { className: "actions" },
      button("Drukuj", () => window.print()),
      button("Kopiuj listę", (b) => copy(b, markdown(tasks, total))),
      button("Kopiuj odnośnik", (b) => copy(b, link)),
      button("Pobierz Markdown", () => download("zestaw.md", "text/markdown", markdown(tasks, total))),
      button("Pobierz JSON", () => download("zestaw.json", "application/json", JSON.stringify({ total_points: total, tasks }, null, 2))));
    if (foreign) {
      actions.prepend(button("Zapisz jako mój zestaw", () => {
        if (chosen.length && !confirm("To zastąpi Twój obecny zestaw. Kontynuować?")) return;
        saveSet(ids);
        history.replaceState(null, "", location.pathname);
        render(byId);
      }));
    } else {
      actions.append(button("Wyczyść zestaw", () => { if (confirm("Usunąć wszystkie zadania z zestawu?")) { saveSet([]); render(byId); } }));
    }
    page.replaceChildren(
      el("p", { className: "lead", textContent: `${foreign ? "Udostępniony zestaw: " : ""}${tasksLabel(tasks.length)}, razem ${pointsLabel(total)}` }),
      actions, el("ol", { className: "set" }, ...items));
  };
  fetch(`${base}/api/v1/tasks.json`)
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(({ tasks }) => render(new Map(tasks.map((t) => [t.id, t])), shared ? [...new Set(shared.split(","))] : null))
    .catch(() => page.replaceChildren(el("p", { textContent: "Nie udało się wczytać zadań. Sprawdź połączenie i odśwież stronę." })));
})();
