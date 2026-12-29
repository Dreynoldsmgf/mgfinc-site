(function () {
  var header = document.querySelector("header.site");
  if (!header) return;

  var toggle = header.querySelector(".nav-toggle");
  var ribbon = header.querySelector(".ribbon");
  var drops = Array.prototype.slice.call(header.querySelectorAll(".nav-drop"));
  var fineHover = window.matchMedia("(hover: hover) and (pointer: fine)");
  var mobileMenu = window.matchMedia("(max-width: 800px)");

  function setMenuOpen(open) {
    header.classList.toggle("is-menu-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }

  function setDropOpen(drop, open) {
    drop.classList.toggle("is-open", open);
    var button = drop.querySelector(".nav-drop-btn");
    if (button) button.setAttribute("aria-expanded", open ? "true" : "false");
    if (!open) drop.openedByHover = false;
  }

  function closeAllDrops(except) {
    drops.forEach(function (drop) {
      if (drop !== except) setDropOpen(drop, false);
    });
  }

  if (toggle && ribbon) {
    toggle.addEventListener("click", function () {
      var open = !header.classList.contains("is-menu-open");
      setMenuOpen(open);
      if (!open) closeAllDrops();
    });
  }

  drops.forEach(function (drop) {
    var button = drop.querySelector(".nav-drop-btn");
    var menu = drop.querySelector(".nav-drop-menu");
    var labelLink = drop.querySelector(".nav-drop-label a");
    drop.openedByHover = false;

    function focusFirstItem() {
      var first = menu.querySelector("a");
      if (first) first.focus();
    }

    button.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (drop.openedByHover && drop.classList.contains("is-open")) {
        drop.openedByHover = false;
        return;
      }
      var open = !drop.classList.contains("is-open");
      closeAllDrops(drop);
      setDropOpen(drop, open);
    });

    drop.addEventListener("mouseenter", function () {
      if (fineHover.matches && !mobileMenu.matches) {
        drop.openedByHover = true;
        closeAllDrops(drop);
        setDropOpen(drop, true);
      }
    });
    drop.addEventListener("mouseleave", function () {
      if (fineHover.matches && !mobileMenu.matches) setDropOpen(drop, false);
    });

    drop.addEventListener("focusout", function (e) {
      if (!drop.contains(e.relatedTarget)) setDropOpen(drop, false);
    });

    function onArrowDown(e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        closeAllDrops(drop);
        setDropOpen(drop, true);
        focusFirstItem();
      }
    }
    labelLink.addEventListener("keydown", onArrowDown);
    button.addEventListener("keydown", onArrowDown);
  });

  document.addEventListener("click", function (e) {
    if (!header.contains(e.target)) {
      closeAllDrops();
      setMenuOpen(false);
    }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openDrop = drops.filter(function (drop) {
      return drop.classList.contains("is-open");
    })[0];
    if (openDrop) {
      setDropOpen(openDrop, false);
      openDrop.querySelector(".nav-drop-btn").focus();
      return;
    }
    if (header.classList.contains("is-menu-open")) {
      setMenuOpen(false);
      if (toggle) toggle.focus();
    }
  });

  mobileMenu.addEventListener("change", function () {
    if (!mobileMenu.matches) setMenuOpen(false);
  });
})();
