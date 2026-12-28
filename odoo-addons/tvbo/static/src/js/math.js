/** The set-up of MathJax for every page that shows math, loaded before MathJax itself. The text may be a user's, so MathJax's `ui/safe` drops from it what could run or restyle the page: links to anything but web addresses, styles, classes and ids. */
window.MathJax = {
    loader: { load: ['ui/safe'] },
    tex: { inlineMath: [['$', '$'], ['\\(', '\\)']], displayMath: [['$$', '$$'], ['\\[', '\\]']], processEscapes: true, processEnvironments: true },
    svg: { fontCache: 'global' },
    options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'], safeOptions: { allow: { URLs: 'safe', classes: 'none', cssIDs: 'none', styles: 'none' } } },
};
