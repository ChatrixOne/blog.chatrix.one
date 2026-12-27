/* =====================================================================
   CHATRIX BLOG — Mermaid diagrams in the colours of the site theme
   Load after blog.js (it sets data-theme) and mermaid.min.js.
   Light theme: Mermaid's own colours. Dark theme: the colours of
   styles.css, so there is one place to change them.
===================================================================== */
(function () {
  'use strict';

  var ROOT = document.documentElement;

  /* Slices of a pie chart in the dark theme; --ink is written on them
     (tools/test_contrast.py checks that it is readable). */
  var PIE_DARK = ['#1f6f5c', '#3a5688', '#8a5230', '#6d4a8a', '#8a3f55', '#4f6228'];

  function darkColors() {
    var css = getComputedStyle(ROOT);
    function v(name) { return css.getPropertyValue(name).trim(); }

    var ink = v('--ink'), soft = v('--ink-soft'), accent = v('--accent');
    var bg = v('--bg'), elev = v('--bg-elev'), card = v('--bg-card');
    var vars = {
      darkMode: true,
      background: bg,
      textColor: ink,
      lineColor: soft,
      /* boxes */
      primaryColor: card, primaryTextColor: ink, primaryBorderColor: accent,
      /* groups of boxes */
      tertiaryColor: elev, tertiaryTextColor: ink, tertiaryBorderColor: soft,
      clusterBkg: elev, clusterBorder: soft, titleColor: ink,
      edgeLabelBackground: bg,
      /* sequence diagrams */
      signalColor: soft, signalTextColor: ink,
      noteBkgColor: elev, noteTextColor: ink, noteBorderColor: soft,
      /* pie charts */
      pieOpacity: '1', pieStrokeColor: bg, pieOuterStrokeColor: bg,
      pieTitleTextColor: ink, pieSectionTextColor: ink, pieLegendTextColor: ink
    };
    PIE_DARK.forEach(function (color, i) { vars['pie' + (i + 1)] = color; });
    return vars;
  }

  /* The vertical lines of sequence diagrams pass behind the labels: grey, not
     green. Mermaid 10.9.6 ignores actorLineColor (the lines miss its class). */
  var CSS_DARK = 'line[id^="actor"] { stroke: var(--ink-mute); }';

  function init() {
    var nodes = Array.prototype.slice.call(document.querySelectorAll('.mermaid'));
    if (!nodes.length || !window.mermaid) return;

    /* Mermaid replaces the text with a picture: keep the text to draw again. */
    var sources = nodes.map(function (el) { return el.innerHTML; });
    var drawn = null;               /* theme of the pictures on the page */
    var queue = Promise.resolve();  /* one drawing at a time */

    function draw() {
      var theme = ROOT.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
      if (theme === drawn) return;
      drawn = theme;
      mermaid.initialize(theme === 'dark'
        ? { startOnLoad: false, theme: 'base', themeVariables: darkColors(), themeCSS: CSS_DARK }
        : { startOnLoad: false, theme: 'default' });
      nodes.forEach(function (el, i) {
        /* Keep the height while it is empty, so the page does not jump. */
        el.style.minHeight = el.offsetHeight + 'px';
        el.innerHTML = sources[i];
        el.removeAttribute('data-processed');
      });
      function release() { nodes.forEach(function (el) { el.style.minHeight = ''; }); }
      return mermaid.run({ nodes: nodes }).then(release, function (err) {
        release();
        console.error('Mermaid:', err);
      });
    }
    function update() { queue = queue.then(draw); }

    new MutationObserver(update).observe(ROOT, { attributes: true, attributeFilter: ['data-theme'] });
    update();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
