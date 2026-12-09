const menuToggle = document.querySelector(".menu-toggle");
const primaryNavigation = document.querySelector("#primary-navigation");

const projectRail = document.querySelector("#portfolio-projects");
const projectTrack = projectRail?.querySelector(".project-rail__track");
const sourceProjectGroup = projectTrack?.querySelector("[data-marquee-source]");

if (projectRail && projectTrack && sourceProjectGroup) {
  const sourceCards = Array.from(sourceProjectGroup.querySelectorAll(":scope > .project-card"));
  let resizeFrame = 0;

  const rebuildProjectLoop = () => {
    if (!sourceCards.length || !projectRail.clientWidth) return;

    sourceProjectGroup.replaceChildren(...sourceCards);
    projectTrack.replaceChildren(sourceProjectGroup);

    let cardIndex = 0;
    const requiredWidth = projectRail.clientWidth + (sourceCards[0].getBoundingClientRect().width || 0);
    while (sourceProjectGroup.scrollWidth < requiredWidth) {
      const extraCard = sourceCards[cardIndex % sourceCards.length].cloneNode(true);
      extraCard.removeAttribute("data-reveal");
      sourceProjectGroup.append(extraCard);
      cardIndex += 1;
    }

    const repeatedGroup = sourceProjectGroup.cloneNode(true);
    repeatedGroup.removeAttribute("data-marquee-source");
    repeatedGroup.setAttribute("aria-hidden", "true");
    repeatedGroup.querySelectorAll("a, button, input, select, textarea, [tabindex]").forEach((element) => {
      element.setAttribute("tabindex", "-1");
    });
    repeatedGroup.querySelectorAll("[data-reveal]").forEach((element) => element.removeAttribute("data-reveal"));
    projectTrack.append(repeatedGroup);
    projectTrack.style.setProperty("--marquee-offset", `${-sourceProjectGroup.getBoundingClientRect().width}px`);
    projectTrack.classList.add("is-marquee-ready");
    projectRail.classList.add("is-marquee-ready");
  };

  rebuildProjectLoop();
  window.addEventListener("resize", () => {
    window.cancelAnimationFrame(resizeFrame);
    resizeFrame = window.requestAnimationFrame(rebuildProjectLoop);
  }, { passive: true });
}

if (menuToggle && primaryNavigation) {
  const closeNavigation = () => {
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open navigation");
    primaryNavigation.classList.remove("is-open");
  };

  menuToggle.addEventListener("click", () => {
    const isExpanded = menuToggle.getAttribute("aria-expanded") === "true";
    if (isExpanded) {
      closeNavigation();
    } else {
      menuToggle.setAttribute("aria-expanded", "true");
      menuToggle.setAttribute("aria-label", "Close navigation");
      primaryNavigation.classList.add("is-open");
    }
  });

  primaryNavigation.addEventListener("click", (event) => {
    if (event.target.closest("a")) {
      closeNavigation();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
      closeNavigation();
      menuToggle.focus();
    }
  });

  document.addEventListener("click", (event) => {
    if (menuToggle.getAttribute("aria-expanded") === "true"
      && !primaryNavigation.contains(event.target)
      && !menuToggle.contains(event.target)) {
      closeNavigation();
    }
  });
}

document.querySelectorAll("[data-marquee-toggle]").forEach((button) => {
  button.addEventListener("click", () => {
    const viewport = document.querySelector(button.dataset.marqueeToggle);
    const track = viewport?.querySelector("[data-marquee-track]");
    if (!track) return;

    const paused = track.classList.toggle("is-paused");
    button.setAttribute("aria-pressed", String(paused));
    button.setAttribute("aria-label", `${paused ? "Resume" : "Pause"} ${button.dataset.marqueeName}`);
    button.querySelector("use")?.setAttribute("href", paused ? "#icon-play" : "#icon-pause");
  });
});

if (document.body.classList.contains("home-page")) {
  const revealItems = document.querySelectorAll("[data-reveal]");
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (!prefersReducedMotion && "IntersectionObserver" in window) {
    document.documentElement.classList.add("has-scroll-motion");

    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, {
      root: null,
      rootMargin: "0px 0px -8% 0px",
      threshold: 0.08,
    });

    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }
}

const scrollProgressButton = document.querySelector("[data-scroll-progress]");

if (scrollProgressButton) {
  const percentage = scrollProgressButton.querySelector("[data-scroll-progress-value]");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let progressTicking = false;

  const updateScrollProgress = () => {
    const scrollableHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progress = scrollableHeight > 0
      ? Math.min(100, Math.max(0, Math.round((window.scrollY / scrollableHeight) * 100)))
      : 0;

    scrollProgressButton.style.setProperty("--scroll-progress", `${progress}%`);
    percentage.textContent = `${progress}%`;
    scrollProgressButton.setAttribute("aria-label", `Scroll to top; page ${progress}% scrolled`);
    const visible = window.scrollY > 120 && scrollableHeight > 0;
    scrollProgressButton.classList.toggle("is-visible", visible);
    scrollProgressButton.setAttribute("aria-hidden", String(!visible));
    scrollProgressButton.tabIndex = visible ? 0 : -1;
    progressTicking = false;
  };

  window.addEventListener("scroll", () => {
    if (progressTicking) return;
    progressTicking = true;
    window.requestAnimationFrame(updateScrollProgress);
  }, { passive: true });
  window.addEventListener("resize", updateScrollProgress, { passive: true });
  updateScrollProgress();

  scrollProgressButton.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: reducedMotion ? "auto" : "smooth" });
  });
}
