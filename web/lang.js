// 화면의 말. 코드에는 한국어로 적고, 영어는 en.js에서 찾는다. 없는 말은 한국어 그대로 나온다.
// 작품 이름, 노트, 대본처럼 사용자가 쓴 글에는 tr을 쓰지 않는다.
import { EN, MESSAGES, NAMES } from './en.js';

const page = globalThis.document?.documentElement, stored = () => { try { return localStorage.getItem('lang'); } catch { return null; } };
/** 'ko' 또는 'en'. 서버가 알려 준 값, 체험 페이지에서 고른 값, 브라우저 언어 순서로 정한다. */
export const LANG = (page ? page.dataset.lang || stored() || (/^ko/i.test(navigator.language) ? 'ko' : 'en') : 'ko');
/** Windows에서 켰으면 Mac의 말을 Windows의 말로 바꾼다. 서버가 <html data-os="win">으로 알려 준다. */
const PC = page?.dataset.os === 'win' && [['./setup --voice 필요', 'Windows에서는 아직 안 됨'], ['Needs ./setup --voice', 'Not on Windows yet'], ['받아쓰기 도구가 없습니다. ./setup --voice 를 실행하세요', '받아쓰기 도구가 없습니다. 글로 써 주세요'], ['There is no dictation tool. Run ./setup --voice', 'There is no dictation tool. Please type'],
  ['키는 이 Mac의 키체인에만 저장됩니다.', '키 저장은 Windows에서 아직 안 됩니다.'], ["The key is stored only in this Mac's Keychain.", 'Saving a key does not work on Windows yet.'], ['Mac의 키체인을 쓸 수 없습니다', 'Windows에서는 아직 키를 저장할 수 없습니다'], ["This Mac's Keychain isn't available", 'Keys cannot be saved on Windows yet'],
  ['터미널에서 brew install ffmpeg 를', 'PowerShell에서 winget install Gyan.FFmpeg 를'], ['brew install ffmpeg in Terminal', 'winget install Gyan.FFmpeg in PowerShell'], ['Start.command', 'Start-Windows.bat'], ['./setup', 'setup.cmd'], ['Finder에서', '파일 탐색기에서'], ['in Finder', 'in File Explorer'], ['⇧⌘Z', 'Ctrl+Shift+Z'], ['⌘Z', 'Ctrl+Z'], ['Mac', 'PC']];
const here = s => PC ? PC.reduce((s, [a, b]) => s.replaceAll(a, b), s) : s;
const fill = (s, v) => s.replace(/(^|[^\w.{])?\{(\d+)\}( (?:main )?(?:shot|scene|note|line|file|thing|item|day|year)s\b)?/g, (_, a = '', i, noun = '') => a + (v[i] ?? '') + (String(v[i]) === '1' ? noun.replace(/s$/, '') : noun));
/** tr('글') 또는 tr`글 ${값}`. */
export function tr(s, ...v) {
  if (Array.isArray(s)) { const key = s.map((x, i) => x + (i < s.length - 1 ? `{${i}}` : '')).join(''); return LANG === 'en' && key in EN ? fill(here(EN[key]), v) : s.map((x, i) => here(x) + (i < v.length ? v[i] : '')).join(''); }
  return here(LANG === 'en' ? EN[s] ?? s : s);
}
/** 처음부터 보관함에 들어 있는 인물, 소품, 세트, 동작의 이름. */
export const called = s => LANG === 'en' ? NAMES[s] ?? s : s;

let rules;
const one = s => {
  if (s in MESSAGES) return MESSAGES[s]; const path = s.match(/^[\w/#.+-]+: /)?.[0]; if (path) return path + one(s.slice(path.length)); // 어디가 잘못됐는지
  rules ??= Object.entries(MESSAGES).filter(([k]) => k.includes('{0}')).sort((a, b) => b[0].length - a[0].length).map(([k, to]) => [new RegExp(`^${k.replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\{(?!\d\})|(?<!\{\d)\}/g, '\\$&').replace(/\{\d\}/g, '([^]*?)')}$`), to]);
  for (const [re, to] of rules) { const m = s.match(re); if (m) return fill(to, m.slice(1).map(one)); }
  return s;
};
/** 서버가 한국어로 보낸 알림과 오류. */
const told = s => LANG === 'en' && typeof s === 'string' && /[가-힣]/.test(s) ? s in MESSAGES ? MESSAGES[s] : s.split('\n').map(one).join('\n') : s;
export const relay = s => { const t = told(s); return typeof t === 'string' ? here(t) : t; };

/** index.html에 적힌 글을 바꾼다. */
export function dress() {
  if (PC) for (const e of document.querySelectorAll('[title*="⌘"]')) e.title = here(e.title);
  if (!page || LANG !== 'en') return; page.lang = 'en'; page.style.setProperty('--locked', `"${tr('확정')}"`); document.title = tr(document.title);
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
  for (let n = w.currentNode; n; n = w.nextNode()) if (n.nodeType === 3) { const s = n.data.trim(); if (s in EN) n.data = n.data.replace(s, EN[s]); } else for (const a of ['title', 'aria-label', 'placeholder', 'data-name']) { const v = n.getAttribute(a); if (v in EN) n.setAttribute(a, here(EN[v])); }
}
