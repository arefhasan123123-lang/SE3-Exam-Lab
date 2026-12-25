// مصادر Pyodide بالترتيب. إذا فشل الأول يُجرَّب التالي في عامل جديد.
// انتبه عند تغيير الإصدار: 0.26 و 0.27 تفشل في Chrome الحديث، ولذلك اختُبر 0.29.0 فعلياً.
// الإصدار الأخير في القائمة للمتصفحات القديمة التي لا تدعم 0.29.
// للعمل دون إنترنت: ضع ملفات Pyodide في site/vendor/pyodide واجعل './vendor/pyodide/' أول القائمة (التفاصيل في README).
export const PYODIDE_SOURCES = [
  'https://cdn.jsdelivr.net/pyodide/v0.29.0/full/',
  'https://unpkg.com/pyodide@0.29.0/',
  'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/',
];

// أقصى زمن لتنفيذ كود الطالب. لا يشمل زمن تحميل Python في المرة الأولى.
export const RUN_LIMIT_MS = 6000;
