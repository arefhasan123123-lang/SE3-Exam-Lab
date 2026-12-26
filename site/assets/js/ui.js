// قطع واجهة مشتركة بين الصفحات.

import { h, icon } from './dom.js';

const ORDINALS = ['', 'الأولى', 'الثانية', 'الثالثة', 'الرابعة', 'الخامسة', 'السادسة', 'السابعة', 'الثامنة'];
export const lectureName = (number) => `المحاضرة ${ORDINALS[number] || number}`;

export const formatDate = (time) => new Intl.DateTimeFormat('ar-SY-u-nu-latn', { day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' }).format(time);

export function meter(percent, label, tone = '') {
  return h('div', { class: `meter ${tone}`, role: 'img', 'aria-label': label }, h('span', { style: `inline-size:${percent}%` }));
}

export function crumbs(...parts) {
  return h('p', { class: 'crumbs' }, parts.map((part, i) => [i > 0 && h('span', { 'aria-hidden': 'true' }, '/'), Array.isArray(part) ? h('a', { href: part[1] }, part[0]) : h('span', null, part)]));
}
export const lectureCrumb = (lecture) => [lectureName(lecture.number), `#/l/${lecture.number}`];

// أزرار أرقام المحاضرات. selected: مجموعة أرقام. onPick: يستقبل الرقم.
export function lecturePicker(course, { selected, onPick, label = 'المحاضرات', multi = false }) {
  const chosen = selected;
  const buttons = course.open.map((lecture) => h('button', {
    type: 'button', class: 'lecture-pick', title: `${lectureName(lecture.number)}: ${lecture.title}`, 'aria-label': `${lectureName(lecture.number)}: ${lecture.title}`,
    onclick: () => { onPick(lecture.number); paint(); },
  }, String(lecture.number)));
  const paint = () => buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(chosen().includes(course.open[i].number))));
  paint();
  const el = h('div', { class: 'lecture-picker', role: 'group', 'aria-label': multi ? `${label}، يمكن اختيار أكثر من واحدة` : label }, buttons);
  el.refresh = paint;
  return el;
}

// صف قابل للنقر: أيقونة، عنوان، وصف، قيمة. يُستخدم في القوائم كلها كي يبقى شكلها واحداً.
export function linkRow({ href, name, title, note, value, percent, tone = '', onclick }) {
  const body = [
    h('span', { class: `row-icon ${tone}` }, icon(name)),
    h('span', { class: 'row-text' }, h('strong', null, title), note && h('small', null, note), percent !== undefined && meter(percent, `${title} ${percent}%`)),
    value && h('span', { class: 'row-value' }, value),
    h('span', { class: 'row-go' }, icon('next')),
  ];
  return href ? h('a', { class: 'link-row', href }, body) : h('button', { class: 'link-row', type: 'button', onclick }, body);
}

// الشريط السفلي في وضع التركيز (الامتحان وتدريب الأتمتة): السابق، قائمة الأسئلة، التالي.
export function dock({ onBack, onForward, onList }) {
  const back = h('button', { class: 'dock-btn', type: 'button', onclick: onBack }, icon('prev'), h('span', null, 'السابق'));
  const list = h('button', { class: 'dock-list', type: 'button', onclick: onList, 'aria-haspopup': 'dialog' }, icon('grid'), h('span'));
  const forward = h('button', { class: 'dock-btn forward', type: 'button', onclick: onForward }, h('span', null, 'التالي'), icon('next'));
  const el = h('nav', { class: 'dock', 'aria-label': 'التنقل بين الأسئلة' }, back, list, forward);
  return {
    el,
    paint({ position, count, forwardLabel = 'التالي', strong = false, first = position === 0 }) {
      back.disabled = first;
      list.lastChild.textContent = `${position + 1} من ${count}`;
      list.setAttribute('aria-label', `السؤال ${position + 1} من ${count}، افتح قائمة الأسئلة`);
      forward.firstChild.textContent = forwardLabel;
      forward.classList.toggle('strong', strong);
    },
  };
}
