/* A página do mapa: um player só, filtros de granada, scrollspy e o radar.
   Sem dependência nenhuma. Tudo degrada para links e listas se o JS não rodar. */
(function () {
  "use strict";

  /* ---------------------------------------------------------------- o teatro */

  var palco = document.getElementById("palco");
  var creditos = document.getElementById("creditos");
  var frame = null;        // o iframe, criado só no primeiro clique
  var fonteAtual = null;   // "guia" ou "smokes"

  function idDe(src) { return palco.dataset[src]; }
  function tituloDe(src) { return palco.dataset[src + "Titulo"]; }

  function abrir(src, seg) {
    if (!palco) return;
    if (!frame || fonteAtual !== src) {
      fonteAtual = src;
      palco.innerHTML = "";
      frame = document.createElement("iframe");
      frame.src = "https://www.youtube-nocookie.com/embed/" + idDe(src) +
        "?start=" + seg + "&autoplay=1&rel=0&enablejsapi=1";
      frame.title = tituloDe(src);
      frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; picture-in-picture";
      frame.allowFullscreen = true;
      frame.loading = "lazy";
      palco.appendChild(frame);
    } else {
      // mesmo vídeo: só pula para o segundo pedido
      frame.contentWindow.postMessage(JSON.stringify({
        event: "command", func: "seekTo", args: [seg, true]
      }), "*");
      frame.contentWindow.postMessage(JSON.stringify({
        event: "command", func: "playVideo", args: []
      }), "*");
    }
    palco.classList.add("frame--on");
    if (creditos) {
      creditos.classList.toggle("creditos--guia", src === "guia");
    }
    mostraAba(src);
  }

  function mostraAba(src) {
    var alvo = document.getElementById("tab-" + src);
    if (alvo && alvo.getAttribute("aria-selected") !== "true") alvo.click();
  }

  function noCampo(el) {
    // O player fica preso no topo enquanto você rola; se a seção dele estiver
    // fora da tela, traga a pessoa até lá em vez de tocar escondido.
    var sec = document.getElementById("video");
    if (!sec) return;
    var r = sec.getBoundingClientRect();
    var visivel = r.top < window.innerHeight * 0.6 && r.bottom > 120;
    if (!visivel && !document.body.classList.contains("preso")) {
      sec.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest(".seek");
    if (!b) return;
    e.preventDefault();
    var seg = parseInt(b.dataset.seg, 10) || 0;
    var src = b.dataset.src || "guia";
    abrir(src, seg);
    document.querySelectorAll(".seek.seek--on").forEach(function (x) {
      x.classList.remove("seek--on");
    });
    b.classList.add("seek--on");
    noCampo(b);
  });

  /* -------------------------------------------- abas do índice do vídeo */

  var abas = document.querySelectorAll('.tabs [role="tab"]');
  abas.forEach(function (t) {
    t.addEventListener("click", function () {
      abas.forEach(function (o) {
        var on = o === t;
        o.setAttribute("aria-selected", on ? "true" : "false");
        document.getElementById(o.getAttribute("aria-controls")).hidden = !on;
      });
    });
  });

  /* ---------------------------------------------------------- os filtros */

  var lista = document.querySelector("#granadas .nades");
  if (lista) {
    var estado = { lado: "", tipo: "", busca: "" };
    var conta = document.getElementById("conta");
    var vazio = document.getElementById("vazio");
    var itens = Array.prototype.slice.call(lista.children);

    function semAcento(s) {
      return s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    }

    function aplica() {
      var n = 0;
      itens.forEach(function (li) {
        var ok =
          (!estado.lado || li.dataset.lado === estado.lado) &&
          (!estado.tipo || li.dataset.tipo === estado.tipo) &&
          (!estado.busca || li.dataset.busca.indexOf(estado.busca) > -1);
        li.hidden = !ok;
        if (ok) n++;
      });
      if (conta) conta.textContent = n + (n === 1 ? " granada" : " granadas");
      if (vazio) vazio.hidden = n > 0;
    }

    document.querySelectorAll(".pills").forEach(function (grupo) {
      var chave = grupo.dataset.filtro;
      grupo.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        estado[chave] = b.dataset.v;
        grupo.querySelectorAll("button").forEach(function (o) {
          o.setAttribute("aria-pressed", o === b ? "true" : "false");
        });
        aplica();
      });
    });

    var busca = document.getElementById("f-busca");
    if (busca) {
      busca.addEventListener("input", function () {
        estado.busca = semAcento(busca.value.trim());
        aplica();
      });
    }
    aplica();
  }

  /* --------------------------------------------------------- o scrollspy */

  var jump = document.getElementById("jump");
  if (jump && "IntersectionObserver" in window) {
    var links = {};
    jump.querySelectorAll("a").forEach(function (a) {
      links[a.getAttribute("href").slice(1)] = a;
    });
    var alvos = Object.keys(links)
      .map(function (id) { return document.getElementById(id); })
      .filter(Boolean);
    var vistos = new Set();

    var obs = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (en.isIntersecting) vistos.add(en.target.id);
        else vistos.delete(en.target.id);
      });
      var ordem = alvos.map(function (s) { return s.id; }).filter(function (id) {
        return vistos.has(id);
      });
      Object.keys(links).forEach(function (id) {
        links[id].classList.toggle("aqui", id === ordem[0]);
      });
    }, { rootMargin: "-25% 0px -60% 0px" });

    alvos.forEach(function (s) { obs.observe(s); });

    // a barra gruda no topo assim que o herói sai
    var sentinela = document.querySelector(".mhero");
    if (sentinela) {
      new IntersectionObserver(function (e) {
        jump.classList.toggle("jump--presa", !e[0].isIntersecting);
      }, { rootMargin: "-64px 0px 0px 0px" }).observe(sentinela);
    }
  }

  /* ------------------------------------------------------ andares da nuke */

  var andares = document.querySelector(".andares");
  if (andares) {
    andares.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      var n = b.dataset.andar;
      document.querySelectorAll(".radar[data-andar]").forEach(function (r) {
        r.hidden = r.dataset.andar !== n;
      });
      andares.querySelectorAll("button").forEach(function (o) {
        o.setAttribute("aria-pressed", o === b ? "true" : "false");
      });
    });
    document.querySelectorAll('.radar[data-andar="1"]').forEach(function (r) {
      r.hidden = true;
    });
  }
})();
