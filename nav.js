(function () {
  var drop = document.querySelector(".nav-drop");
  if (!drop) return;
  var button = drop.querySelector(".nav-drop-btn");
  var menu = drop.querySelector(".nav-drop-menu");
  var divisionsLink = drop.querySelector(".nav-drop-label a");
  var fineHover = window.matchMedia("(hover: hover) and (pointer: fine)");
  var openedByHover = false;

  function setOpen(open) {
    drop.classList.toggle("is-open", open);
    button.setAttribute("aria-expanded", open ? "true" : "false");
    if (!open) openedByHover = false;
  }

  function focusFirstItem() {
    var first = menu.querySelector("a");
    if (first) first.focus();
  }

  button.addEventListener("click", function (e) {
    e.preventDefault();
    e.stopPropagation();
    if (openedByHover && drop.classList.contains("is-open")) {
      openedByHover = false;
      return;
    }
    setOpen(!drop.classList.contains("is-open"));
  });

  drop.addEventListener("mouseenter", function () {
    if (fineHover.matches) {
      openedByHover = true;
      setOpen(true);
    }
  });
  drop.addEventListener("mouseleave", function () {
    if (fineHover.matches) setOpen(false);
  });

  drop.addEventListener("focusout", function (e) {
    if (!drop.contains(e.relatedTarget)) setOpen(false);
  });

  divisionsLink.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setOpen(true);
      focusFirstItem();
    }
  });
  button.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setOpen(true);
      focusFirstItem();
    }
  });

  document.addEventListener("click", function (e) {
    if (!drop.contains(e.target)) setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && drop.classList.contains("is-open")) {
      setOpen(false);
      button.focus();
    }
  });
})();
