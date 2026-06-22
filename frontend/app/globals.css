@import "tailwindcss";

:root {
  --pitch-black: #0b130f;
  --turf-panel: #131f17;
  --turf-panel-2: #1b2b20;
  --turf-line: #25372a;
  --chalk: #edefe6;
  --grass-muted: #7c8b7e;
  --score-amber: #e8b33d;
  --away-blue: #5b8def;
  --danger: #e0615c;
}

@theme inline {
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", monospace;
}

html {
  color-scheme: dark;
}

body {
  background: var(--pitch-black);
  color: var(--chalk);
}

/* Skorbord/stadyum tabelası hissi veren başlık fontu (Teko). Tailwind'in
   font-* tema isimlendirmesine bel bağlamak yerine bilinçli olarak düz CSS
   sınıfı kullanıyoruz; bu şekilde davranış net ve garanti. */
.font-display {
  font-family: "Teko", var(--font-sans), ui-sans-serif, system-ui, sans-serif;
}

:focus-visible {
  outline: 2px solid var(--score-amber);
  outline-offset: 2px;
  border-radius: 2px;
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
