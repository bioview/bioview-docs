document.querySelectorAll(".launch-lifetime").forEach((figure) => {
  const player = figure.querySelector(".launch-player");
  const sequences = figure.querySelector(".launch-sequences");
  const scenario = player.querySelector("[data-scenario]");
  const stage = player.querySelector(".launch-stage");
  const play = player.querySelector("[data-play]");
  const previous = player.querySelector("[data-previous]");
  const next = player.querySelector("[data-next]");
  const position = player.querySelector("[data-position]");
  const app = player.querySelector("[data-app]");
  const server = player.querySelector("[data-server]");
  const message = player.querySelector("[data-message]");
  const detail = player.querySelector("[data-detail]");
  let steps = [];
  let current = 0;
  let timer;

  function show(index) {
    current = index;
    const step = steps[current];
    stage.dataset.direction = step.dataset.direction;
    app.textContent = step.dataset.app;
    server.textContent = step.dataset.server;
    message.textContent = step.querySelector("strong").textContent;
    detail.replaceChildren(...Array.from(step.childNodes, (node) => node.cloneNode(true)));
    position.textContent = `${current + 1} / ${steps.length}`;
    previous.disabled = current === 0;
    next.disabled = current === steps.length - 1;
    if (stage.animate && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const signal = stage.querySelector(".launch-wire span");
      signal.getAnimations().forEach((animation) => animation.cancel());
      if (step.dataset.direction !== "none") {
        const offsets = step.dataset.direction === "out" ? ["0%", "100%"] : ["100%", "0%"];
        signal.animate(
          [{ left: offsets[0], opacity: 1 }, { left: offsets[1], opacity: 1, offset: 0.85 },
           { left: offsets[1], opacity: 0 }],
          { duration: 850, easing: "ease-in-out" },
        );
      }
    }
  }

  function pause() {
    window.clearInterval(timer);
    timer = undefined;
    play.textContent = current === steps.length - 1 ? "Replay" : "Play";
  }

  function selectScenario() {
    steps = Array.from(sequences.querySelector(`[data-sequence="${scenario.value}"] ol`).children);
    show(0);
    pause();
  }

  scenario.addEventListener("change", selectScenario);
  previous.addEventListener("click", () => { show(current - 1); pause(); });
  next.addEventListener("click", () => { show(current + 1); pause(); });
  play.addEventListener("click", () => {
    if (timer !== undefined) {
      pause();
      return;
    }
    if (current === steps.length - 1) show(0);
    play.textContent = "Pause";
    timer = window.setInterval(() => {
      show(current + 1);
      if (current === steps.length - 1) pause();
    }, 4000);
  });
  selectScenario();
  sequences.hidden = true;
  player.hidden = false;
});
