function initChips(field) {
  const key = field.dataset.key;
  const accent = field.dataset.accent;
  const max = parseInt(field.dataset.max || "99", 10);
  const list = field.querySelector("[data-chip-list]");
  const hidden = field.querySelector("[data-chip-hidden]");
  const textInput = field.querySelector(".chip-text-input");

  let items = [];
  try {
    items = JSON.parse(hidden.dataset.initial || "[]");
  } catch (e) {
    items = [];
  }

  function render() {
    list.innerHTML = "";
    items.forEach((item, idx) => {
      const chip = document.createElement("span");
      chip.className = "chip " + accent + "-sel";
      chip.innerHTML = escapeHtml(item) + ' <span class="x">×</span>';
      chip.addEventListener("click", () => {
        items.splice(idx, 1);
        render();
      });
      list.appendChild(chip);
    });
    hidden.value = JSON.stringify(items);
    if (textInput) {
      textInput.disabled = items.length >= max;
      textInput.placeholder = items.length >= max
        ? "Max " + max + " reached"
        : textInput.dataset.placeholder;
    }
  }

  if (textInput) {
    textInput.dataset.placeholder = textInput.placeholder;
    textInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        const val = textInput.value.trim();
        if (val && items.length < max) {
          items.push(val);
          textInput.value = "";
          render();
        }
      }
    });
  }

  render();
}

function initScale(field) {
  const key = field.dataset.key;
  const accent = field.dataset.accent;
  const max = parseInt(field.dataset.max || "5", 10);
  const list = field.querySelector("[data-scale-list]");
  const hidden = field.querySelector("[data-scale-hidden]");
  let current = hidden.dataset.initial ? parseInt(hidden.dataset.initial, 10) : 0;

  function render() {
    list.innerHTML = "";
    for (let i = 1; i <= max; i++) {
      const dot = document.createElement("div");
      dot.className = "scale-dot" + (i <= current ? " filled " + accent : "");
      dot.textContent = i;
      dot.addEventListener("click", () => {
        current = i;
        hidden.value = current;
        render();
      });
      list.appendChild(dot);
    }
    hidden.value = current || "";
  }

  render();
}

function initChoice(field) {
  const accent = field.dataset.accent;
  const hidden = field.querySelector("[data-choice-hidden]");
  const opts = field.querySelectorAll(".choice-opt");
  const autosubmit = field.hasAttribute("data-autosubmit");
  let current = hidden.dataset.initial || "";

  function render() {
    opts.forEach((opt) => {
      opt.classList.toggle(accent + "-sel", opt.dataset.value === current);
    });
    hidden.value = current;
  }

  opts.forEach((opt) => {
    opt.addEventListener("click", () => {
      current = opt.dataset.value;
      render();
      if (autosubmit) {
        const form = field.closest("form");
        if (form) form.submit();
      }
    });
  });

  render();
}

function initMultiChoice(field) {
  const accent = field.dataset.accent;
  const max = parseInt(field.dataset.max || "99", 10);
  const hidden = field.querySelector("[data-multi-hidden]");
  const opts = field.querySelectorAll(".choice-opt");

  let items = [];
  try {
    items = JSON.parse(hidden.dataset.initial || "[]");
  } catch (e) {
    items = [];
  }

  function render() {
    opts.forEach((opt) => {
      opt.classList.toggle(accent + "-sel", items.includes(opt.dataset.value));
    });
    hidden.value = JSON.stringify(items);
  }

  opts.forEach((opt) => {
    opt.addEventListener("click", () => {
      const val = opt.dataset.value;
      const idx = items.indexOf(val);
      if (idx >= 0) {
        items.splice(idx, 1);
      } else if (items.length < max) {
        items.push(val);
      }
      render();
    });
  });

  render();
}

function initVirtueScale(field) {
  const max = parseInt(field.dataset.max || "5", 10);
  const list = field.querySelector("[data-virtue-scale-list]");
  const hidden = field.querySelector("[data-virtue-scale-hidden]");

  let virtues = [];
  let current = {};
  try {
    virtues = JSON.parse(hidden.dataset.virtues || "[]");
  } catch (e) {
    virtues = [];
  }
  try {
    current = JSON.parse(hidden.dataset.initial || "{}");
  } catch (e) {
    current = {};
  }

  function render() {
    list.innerHTML = "";
    virtues.forEach((name) => {
      const row = document.createElement("div");
      row.className = "virtue-scale-row";

      const label = document.createElement("span");
      label.className = "vname";
      label.textContent = name;
      row.appendChild(label);

      const dots = document.createElement("div");
      dots.className = "scale-row mini";
      for (let i = 1; i <= max; i++) {
        const dot = document.createElement("div");
        dot.className = "scale-dot" + (i <= (current[name] || 0) ? " filled pm" : "");
        dot.textContent = i;
        dot.addEventListener("click", () => {
          current[name] = i;
          hidden.value = JSON.stringify(current);
          render();
        });
        dots.appendChild(dot);
      }
      row.appendChild(dots);

      list.appendChild(row);
    });
    hidden.value = JSON.stringify(current);
  }

  render();
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function initDial() {
  const wrap = document.getElementById("dialWrap");
  const panel = document.getElementById("dialPanel");
  if (!wrap || !panel) return;

  const defaultSide = panel.dataset.default === "pm" ? "pm" : "am";
  const panels = panel.querySelectorAll(".panel-content");
  const halves = wrap.querySelectorAll(".dial-half");

  function setActive(side) {
    panels.forEach((p) => p.classList.toggle("active", p.dataset.panel === side));
    wrap.classList.toggle("glow-am", side === "am");
    wrap.classList.toggle("glow-pm", side === "pm");
  }

  halves.forEach((half) => {
    const side = half.classList.contains("am") ? "am" : "pm";
    half.addEventListener("mouseenter", () => setActive(side));
    half.addEventListener("focus", () => setActive(side));
    half.addEventListener("mouseleave", () => setActive(defaultSide));
    half.addEventListener("blur", () => setActive(defaultSide));
  });

  setActive(defaultSide);
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('[data-field="chips"]').forEach(initChips);
  document.querySelectorAll('[data-field="scale"]').forEach(initScale);
  document.querySelectorAll('[data-field="choice"]').forEach(initChoice);
  document.querySelectorAll('[data-field="multi_choice"]').forEach(initMultiChoice);
  document.querySelectorAll('[data-field="virtue_scale"]').forEach(initVirtueScale);
  initDial();
});
