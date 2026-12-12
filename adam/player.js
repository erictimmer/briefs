/* Adam Curry Brief: sticky audio player.
   Streams each episode straight from its public RSS MP3 enclosure (podcast CDN).
   Nothing is loaded until the listener presses Play (preload="none"). */
(function () {
  var bar = document.getElementById("player-bar");
  if (!bar) return;
  var audio = document.getElementById("player-audio");
  var label = document.getElementById("player-label");
  var sub = document.getElementById("player-sub");
  var mp3 = document.getElementById("player-mp3");
  var closeBtn = document.getElementById("player-close");
  var currentSrc = "";
  var activeBtn = null;
  var token = 0;

  function fmt(s) {
    s = Math.max(0, Math.floor(s || 0));
    var h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    var mm = h ? String(m).padStart(2, "0") : String(m);
    return (h ? h + ":" : "") + mm + ":" + String(x).padStart(2, "0");
  }

  function setActive(btn) {
    if (activeBtn) { activeBtn.classList.remove("is-playing"); activeBtn.removeAttribute("aria-pressed"); }
    activeBtn = btn || null;
    if (activeBtn) { activeBtn.classList.add("is-playing"); activeBtn.setAttribute("aria-pressed", "true"); }
  }

  function safePlay() {
    var p = audio.play();
    if (p && p.catch) p.catch(function () { /* interrupted or blocked: native controls stay usable */ });
  }

  function seekAndPlay(start) {
    try { if (start > 0 || audio.currentTime > 0) audio.currentTime = start; } catch (e) {}
    safePlay();
  }

  function playFrom(btn) {
    var src = btn.getAttribute("data-audio");
    var start = parseFloat(btn.getAttribute("data-start") || "0") || 0;
    if (!src) return;
    label.textContent = btn.getAttribute("data-label") || "";
    sub.textContent = start > 0 ? "From " + fmt(start) : "From the start";
    mp3.href = src;
    bar.hidden = false;
    document.body.classList.add("player-open");
    setActive(btn);

    if (currentSrc === src && audio.readyState >= 1) {
      token++;
      seekAndPlay(start);
      return;
    }
    var my = ++token;
    var done = false;
    function go() {
      if (done || my !== token) return;
      done = true;
      audio.removeEventListener("loadedmetadata", go);
      audio.removeEventListener("canplay", go);
      seekAndPlay(start);
    }
    audio.addEventListener("loadedmetadata", go);
    audio.addEventListener("canplay", go);
    currentSrc = src;
    audio.src = src;
    audio.load();
  }

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest ? ev.target.closest("[data-audio]") : null;
    if (btn) { ev.preventDefault(); playFrom(btn); }
  });

  audio.addEventListener("pause", function () { if (activeBtn && !audio.ended) activeBtn.classList.remove("is-playing"); });
  audio.addEventListener("play", function () { if (activeBtn) activeBtn.classList.add("is-playing"); });
  audio.addEventListener("ended", function () { setActive(null); });
  audio.addEventListener("error", function () {
    if (currentSrc) sub.textContent = "Couldn't load the audio. Use the direct MP3 link.";
  });

  closeBtn.addEventListener("click", function () {
    token++;
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
    currentSrc = "";
    setActive(null);
    bar.hidden = true;
    document.body.classList.remove("player-open");
  });
})();
