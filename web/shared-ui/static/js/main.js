(function () {
  // Mobile navigation toggle
  var toggleBtn = document.getElementById("mobile-menu-toggle");
  var mobileMenu = document.getElementById("mobile-menu");

  if (toggleBtn && mobileMenu) {
    var iconOpen = document.getElementById("menu-icon-open");
    var iconClose = document.getElementById("menu-icon-close");

    toggleBtn.addEventListener("click", function () {
      var isHidden = mobileMenu.classList.contains("hidden");
      mobileMenu.classList.toggle("hidden", !isHidden);
      toggleBtn.setAttribute("aria-expanded", String(isHidden));

      if (iconOpen && iconClose) {
        iconOpen.classList.toggle("hidden", isHidden);
        iconClose.classList.toggle("hidden", !isHidden);
      }
    });
  }

  // Password visibility toggles (progressive enhancement)
  var EYE_OPEN =
    '<svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true">' +
    '<path stroke-linecap="round" stroke-linejoin="round" d="M2.25 12s3.75-7.5 9.75-7.5S21.75 12 21.75 12s-3.75 7.5-9.75 7.5S2.25 12 2.25 12z" />' +
    '<circle cx="12" cy="12" r="3" /></svg>';
  var EYE_CLOSED =
    '<svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" aria-hidden="true">' +
    '<path stroke-linecap="round" stroke-linejoin="round" d="M3 3l18 18M10.584 10.587a2 2 0 002.828 2.828M9.363 5.365A9.466 9.466 0 0112 4.5c6 0 9.75 7.5 9.75 7.5a17.44 17.44 0 01-3.162 4.243M6.228 6.228A17.45 17.45 0 002.25 12s3.75 7.5 9.75 7.5a9.5 9.5 0 004.272-.99" /></svg>';

  document.querySelectorAll('input[type="password"][data-password-toggle="true"]').forEach(function (input) {
    if (input.parentElement && input.parentElement.classList.contains("password-wrapper")) {
      return;
    }
    var wrapper = document.createElement("div");
    wrapper.className = "password-wrapper";
    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "password-toggle-btn";
    btn.setAttribute("aria-label", "Show password");
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML = EYE_OPEN;

    btn.addEventListener("click", function () {
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
      btn.setAttribute("aria-pressed", String(show));
      btn.innerHTML = show ? EYE_CLOSED : EYE_OPEN;
      input.focus();
    });

    wrapper.appendChild(btn);
  });

  // Dismissible flash messages
  document.querySelectorAll("[data-dismiss-alert]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var alertEl = btn.closest("[role='alert']");
      if (alertEl) {
        alertEl.remove();
      }
    });
  });

  // Confirmation dialogs for destructive actions
  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (form && form.dataset && form.dataset.confirm) {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    }
  });
})();
