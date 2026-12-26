// تحميل المحتوى. الواجهة لا تحتوي أي محتوى دراسي: كله في site/data.
//
// course.json فهرس خفيف: عناوين ومعرّفات ومواضيع لكل المحاضرات، ويكفي للقوائم والتقدم وتوليد الامتحان.
// الشرح وبنك الأسئلة في ملفين لكل محاضرة، ولا يُحمَّل أي منهما إلا عند فتحه.

export const TYPES = {
  output: { key: 'outputs', name: 'استنتاج الخرج', path: 'output', icon: 'terminal', short: 'الخرج', about: 'اقرأ الكود واكتب ما يطبعه' },
  write: { key: 'writing', name: 'كتابة وتعديل الأكواد', path: 'write', icon: 'pencil', short: 'الكتابة', about: 'اكتب الحل، والاختبارات تحكم' },
  bug: { key: 'bugs', name: 'تصحيح الأخطاء', path: 'bugs', icon: 'bug', short: 'الأخطاء', about: 'حدد السطر الخاطئ ثم أصلحه' },
  mcq: { key: 'mcq', name: 'الأتمتة', path: 'mcq', icon: 'list', short: 'الأتمتة', about: 'أسئلة اختيار من متعدد' },
};
export const TYPE_ORDER = Object.keys(TYPES);

let coursePromise = null;
const files = new Map();

async function getJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${response.status} عند تحميل ${url}`);
  return response.json();
}

export function loadCourse() {
  coursePromise ||= getJson('data/course.json', { cache: 'no-cache' }).then(indexCourse)
    .catch((error) => { coursePromise = null; throw error; });
  return coursePromise;
}

function indexCourse(course) {
  course.byId = new Map();
  course.open = course.lectures.filter((lecture) => lecture.available);
  course.lecture = (number) => course.open.find((lecture) => lecture.number === Number(number));
  for (const lecture of course.open) {
    for (const type of TYPE_ORDER) {
      lecture[TYPES[type].key].forEach((question, position) => {
        question.type = type;
        question.lecture = lecture.number;
        question.position = position;
        question.title ||= question.official ? `السؤال ${question.number} في البنك` : `سؤال تدريبي ${position + 1}`;
        course.byId.set(question.id, question);
      });
    }
  }
  course.official = course.open.flatMap((lecture) => lecture.mcq.filter((question) => question.official));
  return course;
}

// رقم الإصدار موجود في اسم الملف داخل الفهرس، فيصل المحتوى الجديد بعد النشر رغم التخزين المؤقت
function loadFile(name, prepare) {
  if (!files.has(name)) {
    files.set(name, getJson(`data/${name}`).then(prepare).catch((error) => { files.delete(name); throw error; }));
  }
  return files.get(name);
}

export async function loadStudy(number) {
  const course = await loadCourse();
  return loadFile(course.lecture(number).studyFile, (study) => study);
}

export async function loadBank(number) {
  const course = await loadCourse();
  return loadFile(course.lecture(number).bankFile, (bank) => {
    const questions = new Map();
    for (const type of TYPE_ORDER) {
      for (const question of bank[TYPES[type].key]) {
        const { lecture, position, title } = course.byId.get(question.id);
        Object.assign(question, { type, lecture, position, title, snippet: question.prelude ? bank.snippets[question.prelude] : null });
        questions.set(question.id, question);
      }
    }
    return questions;
  });
}

// يعيد Map من المعرّف إلى السؤال الكامل، ويحمّل بنوك المحاضرات اللازمة فقط.
export async function loadQuestions(ids) {
  const course = await loadCourse();
  const known = ids.filter((id) => course.byId.has(id));
  const numbers = [...new Set(known.map((id) => course.byId.get(id).lecture))];
  const banks = new Map(await Promise.all(numbers.map(async (number) => [number, await loadBank(number)])));
  return new Map(known.map((id) => [id, banks.get(course.byId.get(id).lecture).get(id)]));
}

export const preludeCode = (question) => question.snippet?.code || '';

export function questionHref(question) {
  const base = `#/l/${question.lecture}/${TYPES[question.type].path}`;
  return question.type === 'mcq' ? `${base}/train/${question.id}` : `${base}/${question.id}`;
}
