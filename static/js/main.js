document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".snowflake[data-x]").forEach((el) => {
    el.style.setProperty("--x", `${el.dataset.x}%`);
    el.style.setProperty("--delay", `${el.dataset.delay}s`);
    el.style.setProperty("--duration", `${el.dataset.duration}s`);
    el.style.setProperty("--size", `${el.dataset.size}px`);
    el.style.setProperty("--drift", el.dataset.drift);
  });

  document.querySelectorAll(".raindrop[data-x]").forEach((el) => {
    el.style.setProperty("--x", `${el.dataset.x}%`);
    el.style.setProperty("--delay", `${el.dataset.delay}s`);
    el.style.setProperty("--duration", `${el.dataset.duration}s`);
    el.style.setProperty("--length", `${el.dataset.length}px`);
  });

  document.querySelectorAll("[data-accent]").forEach((el) => {
    el.style.setProperty("--accent", el.dataset.accent);
  });

  document.querySelectorAll("[data-bg]").forEach((el) => {
    el.style.backgroundImage = `url('${el.dataset.bg}')`;
  });

  const root = document.documentElement;
  const toggle = document.getElementById("theme-toggle");
  if (toggle) {
    const syncIcon = () => {
      toggle.textContent = root.getAttribute("data-theme") === "dark" ? "☀️" : "🌙";
    };
    syncIcon();
    toggle.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("theme", next);
      } catch (e) {}
      syncIcon();
    });
  }

  const nyOverlay = document.getElementById("ny-modal-overlay");
  if (nyOverlay) {
    const closeModal = () => {
      nyOverlay.hidden = true;
    };
    nyOverlay.hidden = false;
    document.getElementById("ny-modal-close")?.addEventListener("click", closeModal);
    document.getElementById("ny-modal-cta")?.addEventListener("click", closeModal);
  }

  const checkoutValidators = {
    full_name: (v) => v.trim().length > 0 && v.trim().length <= 80,
    phone_code: (v) => /^\+\d{1,4}$/.test(v.trim()),
    phone_number: (v) => {
      const digits = v.replace(/\D/g, "");
      return digits.length >= 6 && digits.length <= 14;
    },
    address: (v) => v.trim().length > 0,
  };

  Object.keys(checkoutValidators).forEach((fieldId) => {
    const field = document.getElementById(fieldId);
    const errorEl = document.getElementById(`err-${fieldId}`);
    if (!field || !errorEl) return;

    const revalidate = () => {
      const valid = checkoutValidators[fieldId](field.value);
      field.classList.toggle("has-error", !valid);
      errorEl.hidden = valid;
    };
    field.addEventListener("input", revalidate);
  });

  const heroVideos = document.querySelectorAll(".hero-video");
  if (heroVideos.length > 1) {
    let activeIndex = Array.from(heroVideos).findIndex((v) => v.classList.contains("active"));
    if (activeIndex < 0) activeIndex = 0;
    setInterval(() => {
      heroVideos[activeIndex].classList.remove("active");
      activeIndex = (activeIndex + 1) % heroVideos.length;
      heroVideos[activeIndex].classList.add("active");
    }, 6000);
  }

  const clockEl = document.getElementById("live-clock");
  if (clockEl) {
    const update = () => {
      const now = new Date();
      const dateStr = now.toLocaleDateString(undefined, { weekday: "short", year: "numeric", month: "short", day: "numeric" });
      const timeStr = now.toLocaleTimeString();
      clockEl.textContent = `📅 ${dateStr}  ⏰ ${timeStr}`;
    };
    update();
    setInterval(update, 1000);
  }
});

function postJSON(url, body) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((res) => res.json());
}

function updateCartBadge(count) {
  const link = document.querySelector(".cart-link");
  let badge = document.getElementById("cart-badge");
  if (!count) {
    if (badge) badge.remove();
    return;
  }
  if (!badge) {
    badge = document.createElement("span");
    badge.id = "cart-badge";
    badge.className = "cart-badge";
    link.appendChild(badge);
  }
  badge.textContent = count;
}

function updateFloatingBar(count) {
  const bar = document.getElementById("floating-cart-bar");
  if (!bar) return;
  if (count > 0) {
    bar.hidden = false;
    document.getElementById("floating-cart-text").textContent = `${count} item${count > 1 ? "s" : ""} added`;
  } else {
    bar.hidden = true;
  }
}

document.addEventListener("click", (event) => {
  const btn = event.target.closest(".qty-btn");
  if (!btn) return;

  const itemId = btn.dataset.itemId;
  const isIncrease = btn.classList.contains("increase");
  const endpoint = isIncrease ? "/cart/add" : "/cart/decrease";

  postJSON(endpoint, { item_id: itemId }).then((data) => {
    const controls = document.querySelectorAll(`[data-qty-for="${itemId}"]`);
    controls.forEach((control) => {
      const valueEl = control.querySelector(".qty-value");
      if (valueEl) valueEl.textContent = data.qty;
    });

    updateCartBadge(data.cart_count);
    updateFloatingBar(data.cart_count);

    if (document.body.dataset.page === "cart" && data.qty === 0) {
      const row = document.querySelector(`.cart-item[data-item-id="${itemId}"]`);
      if (row) row.remove();
      if (!data.cart_count) {
        window.location.reload();
      } else {
        recalcCartTotals();
      }
    } else if (document.body.dataset.page === "cart") {
      recalcCartTotals();
    }
  });
});

function recalcCartTotals() {
  window.location.reload();
}
