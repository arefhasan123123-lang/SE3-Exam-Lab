// تحميل المحتوى. الواجهة لا تحتوي أي محتوى دراسي: كله في site/data.

let coursePromise = null;
const lectures = new Map();

async function getJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${response.status} عند تحميل ${url}`);
  return response.json();
}

export function loadCourse() {
  coursePromise ||= getJson('data/course.json', { cache: 'no-cache' }).catch((error) => { coursePromise = null; throw error; });
  return coursePromise;
}

export async function loadLecture(number) {
  const course = await loadCourse();
  const meta = course.lectures.find((lecture) => lecture.number === Number(number));
  if (!meta || !meta.available) return null;
  if (!lectures.has(meta.number)) {
    // رقم الإصدار في العنوان يضمن وصول المحتوى الجديد بعد النشر رغم التخزين المؤقت
    const promise = getJson(`data/${meta.file}?v=${meta.version}`).then(index)
      .catch((error) => { lectures.delete(meta.number); throw error; });
    lectures.set(meta.number, promise);
  }
  return lectures.get(meta.number);
}

export const TYPES = {
  output: { key: 'outputs', name: 'استنتاج الخرج', path: 'output', icon: 'terminal', short: 'خرج' },
  write: { key: 'writing', name: 'كتابة وتعديل الأكواد', path: 'write', icon: 'pencil', short: 'كتابة' },
  bug: { key: 'bugs', name: 'تصحيح الأخطاء', path: 'bugs', icon: 'bug', short: 'أخطاء' },
  mcq: { key: 'mcq', name: 'الأتمتة', path: 'mcq', icon: 'list', short: 'أتمتة' },
};

function index(lecture) {
  lecture.byId = {};
  for (const [type, info] of Object.entries(TYPES)) {
    lecture[info.key].forEach((question, position) => {
      lecture.byId[question.id] = question;
      question.type = type;
      question.position = position;
      question.title ||= `سؤال ${question.number}`;
    });
  }
  lecture.preludeOf = (question) => (question.prelude ? lecture.snippets[question.prelude].code : '');
  return lecture;
}

export const questionHref = (lecture, question) => `#/l/${lecture.number}/${TYPES[question.type].path}/${question.id}`;
