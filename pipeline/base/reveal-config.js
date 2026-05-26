/* ============================================================
   Shared Reveal.js Configuration
   ============================================================
   Usage: <script>initReveal();</script>
   Or with overrides: <script>initReveal({ transition: 'fade' });</script>
   ============================================================ */

function initReveal(options = {}) {
  const defaults = {
    width: 1200,
    height: 700,
    margin: 0.04,
    hash: true,
    transition: 'slide',
    transitionSpeed: 'default',
    backgroundTransition: 'fade',
    slideNumber: 'c/t',
    controls: true,
    progress: true,
    center: true,
    plugins: [RevealNotes]
  };

  Reveal.initialize(Object.assign({}, defaults, options)).then(() => {
    if (typeof initEditMode === 'function') {
      initEditMode();
    }
  });
}
