/* Step through the process boundaries in the order used by the figure. */
document.querySelectorAll(".acquisition-flow").forEach((figure) => {
  const steps = [...figure.querySelectorAll(".acquisition-sequence li")];
  const controls = figure.querySelector(".acquisition-controls");
  const play = controls.querySelector("[data-play]");
  const next = controls.querySelector("[data-next]");
  const position = controls.querySelector("[data-position]");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let current = 0;
  let timer;
  let started = false;

  function select(index) {
    steps[current].removeAttribute("aria-current");
    current = index;
    steps[current].setAttribute("aria-current", "step");
    position.textContent = `${current + 1} / ${steps.length} · ${steps[current].querySelector("span").textContent}`;
  }

  function pause() {
    window.clearInterval(timer);
    timer = undefined;
    figure.classList.remove("is-playing");
    play.textContent = current === steps.length - 1 ? "Replay" : "Play";
  }

  function start() {
    started = true;
    if (current === steps.length - 1) select(0);
    figure.classList.add("is-playing");
    play.textContent = "Pause";
    timer = window.setInterval(() => {
      if (current === steps.length - 1) pause();
      else select(current + 1);
    }, 1800);
  }

  play.addEventListener("click", () => timer === undefined ? start() : pause());
  next.addEventListener("click", () => {
    started = true;
    select((current + 1) % steps.length);
    pause();
  });
  reducedMotion.addEventListener("change", () => {
    if (reducedMotion.matches) pause();
  });
  select(0);
  controls.hidden = false;
  const visibility = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting && !started && !reducedMotion.matches) start();
    if (!entry.isIntersecting && timer !== undefined) pause();
  }, { threshold: 0.25 });
  visibility.observe(figure);
});
