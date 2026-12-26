// قائمة مراجعة مؤقتة: عندما يفتح الطالب سؤالاً من صفحة الأخطاء، ينتقل «التالي» إلى الخطأ التالي وليس إلى السؤال المجاور.
// تُحفظ في الذاكرة فقط. بعد إعادة تحميل الصفحة يعود التنقل العادي.

let queue = [];

export const startReview = (questions) => { queue = questions.map(({ id }) => id); };
export const endReview = () => { queue = []; };

export function reviewStep(id) {
  const position = queue.indexOf(id);
  return position < 0 ? null : { position, count: queue.length, previous: queue[position - 1], next: queue[position + 1] };
}
