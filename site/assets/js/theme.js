// يعمل قبل رسم الصفحة كي لا يومض اللون الخطأ. ملف مستقل لأن سياسة CSP تمنع السكربت المضمّن.
(function () {
  var theme = null;
  try { theme = localStorage.getItem('se3lab.theme'); } catch (e) { /* التخزين محجوب */ }
  if (theme !== 'light' && theme !== 'dark') {
    theme = window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  document.documentElement.dataset.theme = theme;
  // ملفات ES modules لا تعمل من file:// ، فنوضح السبب بدل صفحة فارغة.
  if (location.protocol === 'file:') {
    document.addEventListener('DOMContentLoaded', function () {
      document.getElementById('boot').innerHTML = '<h1>شغّل الموقع عبر الخادم المحلي</h1><p>لا يعمل الموقع بفتح الملف مباشرة. انقر نقراً مزدوجاً على <code>start.bat</code> في مجلد المشروع.</p>';
    });
  }
})();
