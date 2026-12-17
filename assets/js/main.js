/* Abracaixilhos — interações do site (sem dependências externas) */
(function () {
  "use strict";

  var doc = document.documentElement;
  doc.classList.remove("no-js");

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $all(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }

  var store = {
    get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) { /* ignorar */ } }
  };

  /* ---------- Ano no rodapé ---------- */
  $all("[data-year]").forEach(function (el) { el.textContent = String(new Date().getFullYear()); });

  /* ---------- Header ao fazer scroll + botão topo ---------- */
  var header = $(".header");
  var toTop = $(".to-top");
  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle("is-scrolled", y > 10);
    if (toTop) toTop.classList.toggle("is-visible", y > 700);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }); });

  /* ---------- Menu mobile ---------- */
  var nav = $(".nav");
  var toggle = $(".menu-toggle");
  function setMobileMenu(open) {
    if (!nav || !toggle) return;
    if (open && header) nav.style.top = Math.max(0, header.getBoundingClientRect().bottom) + "px";
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
    $("[data-icon-open]", toggle).hidden = open;
    $("[data-icon-close]", toggle).hidden = !open;
    document.body.classList.toggle("menu-open", open);
  }
  if (nav && toggle) {
    toggle.addEventListener("click", function () { setMobileMenu(!nav.classList.contains("is-open")); });
  }

  // Fechar menus ao escolher um link (importante para links na mesma página, ex.: servicos.html#pvc)
  function closeDropdowns(suppressHover) {
    $all(".has-dropdown").forEach(function (li) {
      li.classList.remove("is-open");
      $(".nav__link", li).setAttribute("aria-expanded", "false");
      if (suppressHover) li.classList.add("no-hover");
    });
  }
  $all(".nav a").forEach(function (a) {
    a.addEventListener("click", function () {
      closeDropdowns(true);
      setMobileMenu(false);
      if (document.activeElement) document.activeElement.blur();
    });
  });
  $all(".has-dropdown").forEach(function (li) {
    // Só volta a abrir com o rato quando o utilizador volta a apontar para "Serviços"
    $(".nav__link", li).addEventListener("mouseenter", function () { li.classList.remove("no-hover"); });
    li.addEventListener("mouseleave", function () {
      setTimeout(function () { if (!li.matches(":hover")) li.classList.remove("no-hover"); }, 400);
    });
  });
  $all(".has-dropdown > .nav__link").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      var li = btn.parentElement;
      li.classList.remove("no-hover");
      var open = li.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      e.stopPropagation();
    });
  });
  document.addEventListener("click", function (e) {
    $all(".has-dropdown.is-open").forEach(function (li) {
      if (!li.contains(e.target)) { li.classList.remove("is-open"); $(".nav__link", li).setAttribute("aria-expanded", "false"); }
    });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      $all(".has-dropdown.is-open").forEach(function (li) { li.classList.remove("is-open"); });
    }
  });

  /* ---------- Saudação dinâmica ---------- */
  var greet = $("[data-greeting]");
  if (greet) {
    var h = new Date().getHours();
    greet.textContent = h < 6 ? "Boa noite" : h < 13 ? "Bom dia" : h < 20 ? "Boa tarde" : "Boa noite";
  }

  /* ---------- Palavras rotativas ---------- */
  $all(".rotator").forEach(function (rot) {
    var words = $all("span", rot);
    if (words.length < 2 || reduceMotion) return;
    var i = 0;
    setInterval(function () {
      var cur = words[i];
      cur.classList.remove("is-active");
      cur.classList.add("is-leaving");
      i = (i + 1) % words.length;
      words[i].classList.remove("is-leaving");
      words[i].classList.add("is-active");
      setTimeout(function () { cur.classList.remove("is-leaving"); }, 650);
    }, 2600);
  });

  /* ---------- Reveal + contadores ---------- */
  function animateCount(el) {
    var target = parseInt(el.getAttribute("data-count"), 10) || 0;
    if (reduceMotion) { el.textContent = String(target); return; }
    var start = null, dur = 1600;
    function tick(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      el.textContent = String(Math.round(target * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
  var revealEls = $all(".reveal, [data-count], .compare");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var t = en.target;
        t.classList.add("is-visible");
        if (t.hasAttribute("data-count")) animateCount(t);
        io.unobserve(t);
      });
    }, { threshold: 0.15, rootMargin: "0px 0px -40px 0px" });
    revealEls.forEach(function (el) { io.observe(el); });
    // Rede de segurança: saltos rápidos (âncoras, scroll brusco) podem não cruzar o observador
    var pending = true, ticking = false;
    function sweep() {
      ticking = false;
      if (!pending) return;
      var vh = window.innerHeight, left = 0;
      revealEls.forEach(function (el) {
        if (el.classList.contains("is-visible")) return;
        left++;
        if (el.getBoundingClientRect().top < vh) {
          el.classList.add("is-visible");
          if (el.hasAttribute("data-count")) animateCount(el);
          io.unobserve(el);
        }
      });
      pending = left > 0;
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(sweep); } }, { passive: true });
    window.addEventListener("load", sweep);
  } else {
    revealEls.forEach(function (el) {
      el.classList.add("is-visible");
      if (el.hasAttribute("data-count")) el.textContent = el.getAttribute("data-count");
    });
  }

  /* ---------- Scroller horizontal ---------- */
  $all("[data-scroller]").forEach(function (wrap) {
    var sc = $(".scroller", wrap);
    $all("[data-dir]", wrap).forEach(function (b) {
      b.addEventListener("click", function () {
        var dir = b.getAttribute("data-dir") === "next" ? 1 : -1;
        sc.scrollBy({ left: dir * (sc.clientWidth * 0.8), behavior: reduceMotion ? "auto" : "smooth" });
      });
    });
  });

  /* ---------- Galeria: filtros ---------- */
  var gallery = $(".gallery");
  if (gallery) {
    var gItems = $all(".gallery__item", gallery);
    $all(".filter-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-filter");
        $all(".filter-btn").forEach(function (b) { b.classList.toggle("is-active", b === btn); b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        gItems.forEach(function (it) {
          var show = f === "todos" || it.getAttribute("data-cat") === f;
          it.classList.toggle("is-hidden", !show);
        });
      });
    });
  }

  /* ---------- Visualizador de fotos (galeria e miniaturas dos serviços) ---------- */
  var lb = $(".lightbox");
  var lbTriggers = $all("[data-lightbox]");
  if (lb && lbTriggers.length) {
    var lbImg = $("img", lb);
    var lbCap = $(".lightbox__caption", lb);
    var group = [], idx = 0, lastFocus = null;
    function groupOf(el) {
      var g = el.getAttribute("data-lightbox");
      return lbTriggers.filter(function (it) { return it.getAttribute("data-lightbox") === g && !it.classList.contains("is-hidden"); });
    }
    function show(i) {
      if (!group.length) return;
      idx = (i + group.length) % group.length;
      var it = group[idx];
      var alt = $("img", it) ? $("img", it).alt : "";
      lbImg.src = it.getAttribute("data-full");
      lbImg.alt = alt;
      lbCap.textContent = alt + (group.length > 1 ? "  (" + (idx + 1) + "/" + group.length + ")" : "");
    }
    function open(it) {
      lastFocus = it;
      group = groupOf(it);
      lb.classList.add("is-open");
      lb.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      show(group.indexOf(it));
      $(".lightbox__close", lb).focus();
    }
    function close() {
      lb.classList.remove("is-open");
      lb.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      if (lastFocus) lastFocus.focus();
    }
    lbTriggers.forEach(function (it) { it.addEventListener("click", function () { open(it); }); });
    $(".lightbox__close", lb).addEventListener("click", close);
    $(".lightbox__prev", lb).addEventListener("click", function () { show(idx - 1); });
    $(".lightbox__next", lb).addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    // Deslizar no telemóvel
    var tx = null;
    lb.addEventListener("touchstart", function (e) { tx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (tx === null) return;
      var dx = e.changedTouches[0].clientX - tx; tx = null;
      if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
    });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
    });
  }

  /* ---------- Carrosséis de fotos (serviços) ---------- */
  $all("[data-carousel]").forEach(function (car) {
    var track = $(".car__track", car);
    var dots = $all(".car__dot", car);
    var countI = $("[data-car-i]", car);
    var n = $all(".car__slide", car).length;
    function index() { return Math.round(track.scrollLeft / Math.max(1, track.clientWidth)); }
    function goTo(i) {
      i = (i + n) % n;
      track.scrollTo({ left: i * track.clientWidth, behavior: reduceMotion ? "auto" : "smooth" });
    }
    function sync() {
      var i = Math.min(n - 1, Math.max(0, index()));
      dots.forEach(function (d, k) { d.classList.toggle("is-active", k === i); d.setAttribute("aria-current", k === i ? "true" : "false"); });
      if (countI) countI.textContent = String(i + 1);
    }
    var raf = null;
    track.addEventListener("scroll", function () { if (raf) cancelAnimationFrame(raf); raf = requestAnimationFrame(sync); }, { passive: true });
    $("[data-car=prev]", car).addEventListener("click", function () { goTo(index() - 1); });
    $("[data-car=next]", car).addEventListener("click", function () { goTo(index() + 1); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { goTo(k); }); });
    track.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); goTo(index() + 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); goTo(index() - 1); }
    });
  });

  /* ---------- Aberto agora? (2ª-6ª 8:30-12:30 / 13:30-17:30) ---------- */
  $all("[data-open-now]").forEach(function (el) {
    var d = new Date();
    var day = d.getDay();
    var m = d.getHours() * 60 + d.getMinutes();
    var open = day >= 1 && day <= 5 && ((m >= 510 && m < 750) || (m >= 810 && m < 1050));
    el.classList.toggle("is-open", open);
    el.textContent = open ? "Aberto agora" : "Fechado neste momento — deixe mensagem";
  });

  /* ---------- Mapa só com consentimento ---------- */
  function loadMap(box) {
    var src = box.getAttribute("data-map-src");
    if (!src || box.querySelector("iframe")) return;
    var f = document.createElement("iframe");
    f.src = src;
    f.title = "Mapa — localização da Abracaixilhos";
    f.loading = "lazy";
    f.referrerPolicy = "no-referrer-when-downgrade";
    var c = $(".map__consent", box);
    if (c) c.hidden = true;
    box.appendChild(f);
  }
  $all("[data-map-src]").forEach(function (box) {
    if (store.get("abx-map") === "1") { loadMap(box); return; }
    var b = $("[data-map-load]", box);
    if (b) b.addEventListener("click", function () { store.set("abx-map", "1"); loadMap(box); });
  });

  /* ---------- Assistente de orçamento ---------- */
  var form = $("#quote-form");
  if (!form) return;

  var steps = $all(".wizard__step", form);
  var progress = $all(".wizard__progress li");
  var btnPrev = $("[data-prev]", form);
  var btnNext = $("[data-next]", form);
  var btnSend = $("[data-send]", form);
  var status = $("[data-form-status]", form);
  var current = 0;

  // Pré-seleção de serviço via ?servico=
  try {
    var params = new URLSearchParams(window.location.search);
    var pre = params.get("servico");
    if (pre) {
      var clean = pre.replace(/[^a-z0-9-]/gi, "");
      if (clean === "corte-termico") clean = "janelas-aluminio"; // links antigos
      var box = form.querySelector('input.sv-box[value="' + clean + '"]');
      if (box) box.checked = true;
    }
  } catch (e) { /* ignorar */ }

  function setError(field, msg) {
    var wrap = field.closest(".field");
    if (!wrap) return;
    wrap.classList.toggle("has-error", !!msg);
    var er = $(".error", wrap);
    if (er) er.textContent = msg || "";
    field.setAttribute("aria-invalid", msg ? "true" : "false");
  }

  function validateStep(i) {
    var ok = true;
    var step = steps[i];
    if (i === 0) {
      var chosen = form.querySelector('input.sv-box:checked');
      var err = $(".step-error", step);
      err.hidden = !!chosen;
      if (!chosen) ok = false;
    }
    $all("input, select, textarea", step).forEach(function (f) {
      if (f.type === "radio" || f.type === "hidden" || f.type === "checkbox" && f.id !== "rgpd" || f.type === "file" || f.classList.contains("hp-input")) return;
      var v = (f.value || "").trim();
      var msg = "";
      if (f.required && !v) msg = "Campo obrigatório.";
      else if (v && f.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = "Indique um email válido.";
      else if (v && f.id === "telefone" && !/^[+()\d\s-]{9,20}$/.test(v)) msg = "Indique um telefone válido.";
      else if (f.type === "checkbox" && f.required && !f.checked) msg = "Necessário para podermos responder.";
      if (f.type === "checkbox") {
        var cw = f.closest(".field");
        if (cw) { cw.classList.toggle("has-error", !!msg); $(".error", cw).textContent = msg; }
      } else {
        setError(f, msg);
      }
      if (msg) ok = false;
    });
    if (i === 1) {
      var file = form.querySelector('input[type="file"]');
      if (file && file.files && file.files.length) {
        var fl = file.files[0];
        var okType = /^image\/(jpeg|png|webp)$/.test(fl.type);
        var msg2 = !okType ? "Formato inválido (JPG, PNG ou WEBP)." : fl.size > 5 * 1024 * 1024 ? "Imagem demasiado grande (máx. 5 MB)." : "";
        setError(file, msg2);
        if (msg2) ok = false;
      }
    }
    if (!ok) {
      var firstBad = step.querySelector('[aria-invalid="true"]');
      if (firstBad) firstBad.focus();
    }
    return ok;
  }

  function fillSummary() {
    var dl = $(".summary dl", form);
    if (!dl) return;
    while (dl.firstChild) dl.removeChild(dl.firstChild);
    var chosen = $all("input.sv-box:checked", form).map(function (c) { return c.getAttribute("data-label"); });
    var rows = [
      [chosen.length > 1 ? "Serviços" : "Serviço", chosen.length ? chosen.join(" + ") : "—"],
      ["Local", ($("#localidade", form).value || "—")],
      ["Prazo", $("#prazo", form).options[$("#prazo", form).selectedIndex].text],
      ["Fotografia", $("#foto", form).files && $("#foto", form).files.length ? $("#foto", form).files[0].name : "Sem fotografia"]
    ];
    rows.forEach(function (r) {
      var dt = document.createElement("dt"); dt.textContent = r[0];
      var dd = document.createElement("dd"); dd.textContent = r[1];
      dl.appendChild(dt); dl.appendChild(dd);
    });
  }

  function go(i, focus) {
    current = Math.max(0, Math.min(i, steps.length - 1));
    steps.forEach(function (s, k) { s.classList.toggle("is-active", k === current); });
    progress.forEach(function (p, k) {
      p.classList.toggle("is-done", k < current);
      p.classList.toggle("is-current", k === current);
    });
    btnPrev.hidden = current === 0;
    btnNext.hidden = current === steps.length - 1;
    btnSend.hidden = current !== steps.length - 1;
    if (current === steps.length - 1) fillSummary();
    var legend = $("legend", steps[current]);
    if (focus && legend) { legend.setAttribute("tabindex", "-1"); legend.focus({ preventScroll: true }); }
  }

  btnNext.addEventListener("click", function () { if (validateStep(current)) go(current + 1, true); });
  btnPrev.addEventListener("click", function () { go(current - 1, true); });

  // Escolha de serviços (sem limite)
  var servBoxes = $all("input.sv-box", form);
  var countEl = $("[data-choice-count]", form);
  function syncChoices() {
    var n = servBoxes.filter(function (c) { return c.checked; }).length;
    if (countEl) countEl.textContent = n === 0 ? "Nenhum serviço selecionado" : n === 1 ? "1 serviço selecionado" : n + " serviços selecionados";
    if (n) $(".step-error", steps[0]).hidden = true;
  }
  servBoxes.forEach(function (c) { c.addEventListener("change", syncChoices); });
  syncChoices();

  // Zona de upload
  var dz = $(".dropzone", form);
  if (dz) {
    var fileInput = $("input[type=file]", dz);
    var fileName = $("[data-file-name]", dz);
    fileInput.addEventListener("change", function () {
      fileName.textContent = fileInput.files.length ? fileInput.files[0].name : "JPG, PNG ou WEBP até 5 MB";
    });
    ["dragenter", "dragover"].forEach(function (ev) { dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.add("is-drag"); }); });
    ["dragleave", "drop"].forEach(function (ev) { dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.remove("is-drag"); }); });
    dz.addEventListener("drop", function (e) {
      if (e.dataTransfer && e.dataTransfer.files.length) {
        fileInput.files = e.dataTransfer.files;
        fileInput.dispatchEvent(new Event("change"));
      }
    });
  }

  function showStatus(ok, msg) {
    status.className = "form-status " + (ok ? "is-ok" : "is-err");
    status.textContent = msg;
    status.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "center" });
  }

  // Envio: validação no site e depois envio normal (com anexo) para o FormSubmit,
  // que reencaminha para o email e devolve o visitante para obrigado.html
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!validateStep(current)) {
      showStatus(false, "Verifique os campos assinalados a vermelho.");
      return;
    }
    form.elements["Serviços"].value = $all("input.sv-box:checked", form)
      .map(function (c) { return c.getAttribute("data-label"); }).join(", ");
    if (/^https?:$/.test(window.location.protocol)) {
      form.elements._next.value = new URL("obrigado.html", window.location.href).href;
    }
    btnSend.disabled = true;
    btnSend.textContent = "A enviar…";
    HTMLFormElement.prototype.submit.call(form);
  });

  // Se o visitante voltar atrás depois de enviar, reativar o botão
  window.addEventListener("pageshow", function () {
    btnSend.disabled = false;
    btnSend.textContent = "Enviar pedido";
  });

  go(0);
})();
