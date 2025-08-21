/*
 * Mega Utils JS — Uma biblioteca utilitária extensa em JavaScript moderno (ESM)
 * Autor: Você ;)
 * Licença: MIT
 *
 * Conteúdo (resumo):
 * 1) Helpers assíncronos: sleep, retry, pTimeout, Limiter/Queue, memoizeAsync
 * 2) Funções funcionais: curry, compose, pipe, debounce, throttle
 * 3) Estruturas: PriorityQueue, LRUCache
 * 4) Eventos: Emitter
 * 5) Validação: validate(schema, data)
 * 6) Strings: slugify, camelCase, snakeCase, titleCase, truncate
 * 7) Números/Estatística: clamp, lerp, sum, mean, median, variance, stddev
 * 8) Arrays/Objetos: chunk, groupBy, deepClone, mergeDeep, get/set, pick/omit
 * 9) Datas: formatDate, addDays, diffIn, toISODate
 * 10) Browser/DOM: qs, qsa, on, once, createEl, class helpers, setStyles, copyToClipboard, scrollToEl
 * 11) Rede: fetchJSON (timeout + abort), cachedFetch
 * 12) Storage: createStorage (TTL), safeLocalStorage
 * 13) Log/Medidas: createLogger, timeit
 * 14) Cores: hex<->rgb, lighten, darken
 * 15) Geometria: rectIntersect, pointInPolygon, distance
 * 16) Crypto leve: hashStringFNV1a, uid
 * 17) URL: parseQuery, stringifyQuery, updateQuery
 * 18) i18n: pluralize (pt/en), formatCurrency
 * 19) Ambiente: isMobile, isTouchDevice, getBrowserInfo
 * 20) Scheduler: IdleScheduler
 */

// =========================================
// 1) Helpers assíncronos
// =========================================

/** Espera N ms */
export const sleep = (ms) => new Promise((res) => setTimeout(res, ms));

/**
 * Executa uma função assíncrona com retentativas e backoff exponencial.
 * @template T
 * @param {() => Promise<T>} fn
 * @param {{retries?:number, factor?:number, minDelay?:number, maxDelay?:number, onRetry?:(err:any, attempt:number)=>void}} [opts]
 */
export async function retry(fn, opts = {}) {
  const { retries = 3, factor = 2, minDelay = 200, maxDelay = 4000, onRetry } = opts;
  let attempt = 0;
  let delay = minDelay;
  // Tenta retries + 1 no total
  // eslint-disable-next-line no-constant-condition
  while (true) {
    try {
      return await fn();
    } catch (err) {
      if (attempt >= retries) throw err;
      if (onRetry) onRetry(err, attempt + 1);
      await sleep(Math.min(delay, maxDelay));
      delay *= factor;
      attempt++;
    }
  }
}

/**
 * Impõe um timeout a uma Promise.
 * @template T
 * @param {Promise<T>} promise
 * @param {number} ms
 * @param {string} [message]
 * @returns {Promise<T>}
 */
export function pTimeout(promise, ms, message = 'Timeout') {
  const controller = new AbortController();
  const t = setTimeout(() => controller.abort(message), ms);
  return Promise.race([
    promise.finally(() => clearTimeout(t)),
    new Promise((_, reject) => {
      controller.signal.addEventListener('abort', () => reject(new Error(message)));
    }),
  ]);
}

/** Limita concorrência de Promises */
export class AsyncLimiter {
  constructor(concurrency = 5) {
    this.concurrency = Math.max(1, concurrency);
    this.queue = [];
    this.active = 0;
  }
  /** @template T @param {() => Promise<T>} task */
  add(task) {
    return new Promise((resolve, reject) => {
      const run = async () => {
        this.active++;
        try {
          const val = await task();
          resolve(val);
        } catch (e) {
          reject(e);
        } finally {
          this.active--;
          this._next();
        }
      };
      this.queue.push(run);
      this._next();
    });
  }
  _next() {
    while (this.active < this.concurrency && this.queue.length) {
      const fn = this.queue.shift();
      fn && fn();
    }
  }
}

/** Memoize assíncrono com TTL */
export function memoizeAsync(fn, ttlMs = 30_000, keyFn = (...a) => JSON.stringify(a)) {
  const cache = new Map();
  return async (...args) => {
    const key = keyFn(...args);
    const now = Date.now();
    const hit = cache.get(key);
    if (hit && now - hit.t < ttlMs) return hit.v;
    const v = await fn(...args);
    cache.set(key, { v, t: now });
    return v;
  };
}

// =========================================
// 2) Funções funcionais
// =========================================

export const curry = (fn) =>
  function curried(...args) {
    return args.length >= fn.length
      ? fn.apply(this, args)
      : (...rest) => curried.apply(this, args.concat(rest));
  };

export const compose = (...fns) => (x) => fns.reduceRight((v, f) => f(v), x);
export const pipe = (...fns) => (x) => fns.reduce((v, f) => f(v), x);

export function debounce(fn, wait = 200, immediate = false) {
  let timeout;
  return function (...args) {
    const later = () => {
      timeout = null;
      if (!immediate) fn.apply(this, args);
    };
    const callNow = immediate && !timeout;
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
    if (callNow) fn.apply(this, args);
  };
}

export function throttle(fn, wait = 200) {
  let last = 0;
  let timeout;
  let pendingArgs;
  const invoke = (ctx, a) => {
    last = Date.now();
    fn.apply(ctx, a);
  };
  return function (...args) {
    const now = Date.now();
    const remaining = wait - (now - last);
    if (remaining <= 0) {
      if (timeout) {
        clearTimeout(timeout);
        timeout = null;
      }
      invoke(this, args);
    } else {
      pendingArgs = args;
      if (!timeout) {
        timeout = setTimeout(() => {
          timeout = null;
          invoke(this, pendingArgs);
          pendingArgs = null;
        }, remaining);
      }
    }
  };
}

// =========================================
// 3) Estruturas de dados
// =========================================

export class PriorityQueue {
  constructor(compare = (a, b) => a - b) {
    this._heap = [];
    this._compare = compare;
  }
  size() { return this._heap.length; }
  peek() { return this._heap[0]; }
  push(value) { this._heap.push(value); this._siftUp(); }
  pop() {
    const top = this.peek();
    const bottom = this._heap.pop();
    if (this._heap.length && bottom !== undefined) {
      this._heap[0] = bottom;
      this._siftDown();
    }
    return top;
  }
  _parent(i){return ((i - 1) >> 1);}
  _left(i){return (i << 1) + 1;}
  _right(i){return (i << 1) + 2;}
  _swap(i, j){[this._heap[i], this._heap[j]] = [this._heap[j], this._heap[i]];}
  _siftUp(){
    let i = this._heap.length - 1;
    while (i > 0) {
      const p = this._parent(i);
      if (this._compare(this._heap[i], this._heap[p]) < 0) {
        this._swap(i, p); i = p;
      } else break;
    }
  }
  _siftDown(){
    let i = 0;
    while (this._left(i) < this._heap.length) {
      let j = this._left(i);
      const r = this._right(i);
      if (r < this._heap.length && this._compare(this._heap[r], this._heap[j]) < 0) j = r;
      if (this._compare(this._heap[j], this._heap[i]) < 0) { this._swap(i, j); i = j; }
      else break;
    }
  }
}

export class LRUCache {
  constructor(limit = 100) {
    this.limit = limit;
    this.map = new Map();
  }
  get(key) {
    if (!this.map.has(key)) return undefined;
    const val = this.map.get(key);
    this.map.delete(key);
    this.map.set(key, val);
    return val;
  }
  set(key, val) {
    if (this.map.has(key)) this.map.delete(key);
    this.map.set(key, val);
    if (this.map.size > this.limit) {
      const oldest = this.map.keys().next().value;
      this.map.delete(oldest);
    }
    return this;
  }
  has(key) { return this.map.has(key); }
  delete(key) { return this.map.delete(key); }
  clear() { this.map.clear(); }
  keys(){ return [...this.map.keys()]; }
}

// =========================================
// 4) Eventos
// =========================================

export class Emitter {
  constructor() { this._events = new Map(); }
  on(type, handler) {
    const list = this._events.get(type) || [];
    list.push(handler);
    this._events.set(type, list);
    return () => this.off(type, handler);
  }
  once(type, handler) {
    const off = this.on(type, (...a) => { off(); handler(...a); });
    return off;
  }
  off(type, handler) {
    const list = this._events.get(type);
    if (!list) return;
    const i = list.indexOf(handler);
    if (i >= 0) list.splice(i, 1);
  }
  emit(type, ...args) {
    const list = this._events.get(type) || [];
    for (const h of [...list]) h(...args);
  }
}

// =========================================
// 5) Validação simples
// =========================================

/**
 * Valida um objeto contra um esquema simples.
 * Exemplo de schema:
 * const schema = {
 *   nome: { type: 'string', required: true, min: 2 },
 *   idade: { type: 'number', min: 0 },
 *   email: { type: 'string', pattern: /@/ },
 *   role: { enum: ['admin','user'] },
 * };
 */
export function validate(schema, data) {
  /** @type {string[]} */
  const errors = [];
  for (const [key, rules] of Object.entries(schema)) {
    const val = data[key];
    const { required, type, min, max, enum: en, pattern } = rules || {};
    if (required && (val === undefined || val === null || val === '')) {
      errors.push(`${key}: obrigatório`);
      continue;
    }
    if (val === undefined || val === null) continue;
    if (type && typeof val !== type) errors.push(`${key}: esperado ${type}, obtido ${typeof val}`);
    if (typeof val === 'number') {
      if (min != null && val < min) errors.push(`${key}: mínimo ${min}`);
      if (max != null && val > max) errors.push(`${key}: máximo ${max}`);
    }
    if (typeof val === 'string') {
      if (min != null && val.length < min) errors.push(`${key}: tamanho mínimo ${min}`);
      if (max != null && val.length > max) errors.push(`${key}: tamanho máximo ${max}`);
      if (pattern && !pattern.test(val)) errors.push(`${key}: formato inválido`);
    }
    if (en && !en.includes(val)) errors.push(`${key}: deve ser um de ${en.join(', ')}`);
  }
  return { ok: errors.length === 0, errors };
}

// =========================================
// 6) Strings
// =========================================

const _nonWord = /[^\p{L}\p{N}]+/gu;
export const slugify = (s) => s
  .normalize('NFKD')
  .replace(/\p{Diacritic}/gu, '')
  .toLowerCase()
  .trim()
  .replace(_nonWord, '-')
  .replace(/^-+|-+$/g, '');

export const capitalize = (s) => (s ? s.charAt(0).toUpperCase() + s.slice(1) : s);
export const titleCase = (s) => s.replace(/\w\S*/g, (w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase());

export const camelCase = (s) => slugify(s).replace(/-([a-z0-9])/g, (_, c) => c.toUpperCase());
export const snakeCase = (s) => slugify(s).replace(/-/g, '_');
export const kebabCase = (s) => slugify(s);
export const truncate = (s, n = 100, ellipsis = '…') => (s.length > n ? s.slice(0, n - ellipsis.length) + ellipsis : s);

// =========================================
// 7) Números/Estatística
// =========================================

export const clamp = (v, min, max) => Math.min(max, Math.max(min, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const randomInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;
export const roundTo = (n, decimals = 0) => Number(Math.round(Number(n + 'e' + decimals)) + 'e-' + decimals);

export const sum = (arr) => arr.reduce((a, b) => a + b, 0);
export const mean = (arr) => (arr.length ? sum(arr) / arr.length : 0);
export const median = (arr) => {
  if (!arr.length) return 0;
  const a = [...arr].sort((x, y) => x - y);
  const m = Math.floor(a.length / 2);
  return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2;
};
export const variance = (arr) => {
  if (arr.length <= 1) return 0;
  const m = mean(arr);
  return mean(arr.map((x) => (x - m) ** 2));
};
export const stddev = (arr) => Math.sqrt(variance(arr));

// =========================================
// 8) Arrays/Objetos
// =========================================

export const chunk = (arr, size = 2) => {
  const out = [];
  for (let i = 0; i < arr.length; i += size) out.push(arr.slice(i, i + size));
  return out;
};
export const uniqBy = (arr, keyFn = (x) => x) => {
  const seen = new Set();
  const out = [];
  for (const item of arr) {
    const k = keyFn(item);
    if (!seen.has(k)) { seen.add(k); out.push(item); }
  }
  return out;
};
export const flatten = (arr) => arr.reduce((acc, v) => acc.concat(v), []);

export const deepClone = (obj) => {
  if (typeof structuredClone === 'function') return structuredClone(obj);
  return JSON.parse(JSON.stringify(obj));
};

export const mergeDeep = (target, source) => {
  if (typeof target !== 'object' || target === null) return source;
  if (typeof source !== 'object' || source === null) return source;
  for (const key of Object.keys(source)) {
    const sVal = source[key];
    const tVal = target[key];
    if (Array.isArray(sVal) && Array.isArray(tVal)) {
      target[key] = [...tVal, ...sVal];
    } else if (typeof sVal === 'object' && sVal) {
      target[key] = mergeDeep(tVal && typeof tVal === 'object' ? tVal : {}, sVal);
    } else {
      target[key] = sVal;
    }
  }
  return target;
};

export const groupBy = (arr, key) => arr.reduce((acc, item) => {
  const k = typeof key === 'function' ? key(item) : item[key];
  (acc[k] = acc[k] || []).push(item); return acc;
}, {});

export const indexBy = (arr, key) => arr.reduce((acc, item) => {
  const k = typeof key === 'function' ? key(item) : item[key];
  acc[k] = item; return acc;
}, {});

export const get = (obj, path, defaultValue) => {
  const parts = Array.isArray(path) ? path : String(path).split('.');
  let cur = obj;
  for (const p of parts) {
    if (cur == null) return defaultValue;
    cur = cur[p];
  }
  return cur === undefined ? defaultValue : cur;
};

export const set = (obj, path, value) => {
  const parts = Array.isArray(path) ? path : String(path).split('.');
  let cur = obj;
  for (let i = 0; i < parts.length - 1; i++) {
    const p = parts[i];
    if (typeof cur[p] !== 'object' || cur[p] === null) cur[p] = {};
    cur = cur[p];
  }
  cur[parts[parts.length - 1]] = value;
  return obj;
};

export const pick = (obj, keys) => keys.reduce((o, k) => (k in obj ? (o[k] = obj[k], o) : o), {});
export const omit = (obj, keys) => Object.keys(obj).reduce((o, k) => (!keys.includes(k) ? (o[k] = obj[k], o) : o), {});

// =========================================
// 9) Datas
// =========================================

export const toDate = (d) => (d instanceof Date ? d : new Date(d));
export const formatDate = (d, locale = 'pt-BR', options) => new Intl.DateTimeFormat(locale, options).format(toDate(d));
export const toISODate = (d) => toDate(d).toISOString();
export const addDays = (d, days) => { const dt = toDate(d); dt.setDate(dt.getDate() + days); return dt; };
export const add = (d, { years=0, months=0, days=0, hours=0, minutes=0, seconds=0 } = {}) => {
  const dt = toDate(d);
  if (years) dt.setFullYear(dt.getFullYear() + years);
  if (months) dt.setMonth(dt.getMonth() + months);
  if (days) dt.setDate(dt.getDate() + days);
  if (hours) dt.setHours(dt.getHours() + hours);
  if (minutes) dt.setMinutes(dt.getMinutes() + minutes);
  if (seconds) dt.setSeconds(dt.getSeconds() + seconds);
  return dt;
};
export const diffIn = (a, b, unit = 'ms') => {
  const ms = toDate(b) - toDate(a);
  const map = { ms: 1, s: 1000, m: 60000, h: 3600000, d: 86400000 };
  return ms / (map[unit] || 1);
};

// =========================================
// 10) Browser/DOM
// =========================================

export const qs = (sel, el = document) => el.querySelector(sel);
export const qsa = (sel, el = document) => Array.from(el.querySelectorAll(sel));
export const on = (el, ev, fn, opts) => { el.addEventListener(ev, fn, opts); return () => el.removeEventListener(ev, fn, opts); };
export const onceEvent = (el, ev, opts) => new Promise((res) => el.addEventListener(ev, res, { ...opts, once: true }));
export const createEl = (tag, attrs = {}, ...children) => {
  const el = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
    else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v);
    else if (k in el) el[k] = v; else el.setAttribute(k, v);
  });
  for (const c of children.flat()) {
    if (c == null) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
};
export const addClass = (el, ...cls) => el.classList.add(...cls);
export const removeClass = (el, ...cls) => el.classList.remove(...cls);
export const toggleClass = (el, cls, force) => el.classList.toggle(cls, force);
export const setStyles = (el, styles) => Object.assign(el.style, styles);
export const scrollToEl = (el, behavior = 'smooth') => el.scrollIntoView({ behavior });

export async function copyToClipboard(text) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    await navigator.clipboard.writeText(text);
    return true;
  }
  // Fallback
  const ta = createEl('textarea', { value: text });
  document.body.appendChild(ta);
  ta.select();
  try { document.execCommand('copy'); return true; }
  catch { return false; }
  finally { document.body.removeChild(ta); }
}

// =========================================
// 11) Rede
// =========================================

export async function fetchJSON(url, { method = 'GET', headers = {}, body, timeout = 15_000, signal } = {}) {
  const controller = new AbortController();
  const id = setTimeout(() => controller.abort('Timeout'), timeout);
  const mergedSignal = signal ? new AbortSignalAny([signal, controller.signal]) : controller.signal;
  const res = await fetch(url, {
    method,
    headers: { 'Accept': 'application/json', 'Content-Type': 'application/json', ...headers },
    body: body != null ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
    signal: mergedSignal,
  }).finally(() => clearTimeout(id));
  if (!res.ok) {
    const msg = await res.text().catch(() => res.statusText);
    throw new Error(`HTTP ${res.status} ${res.statusText}: ${msg}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

// Pequeno helper para combinar múltiplos AbortSignals
class AbortSignalAny {
  constructor(signals) {
    const ctrl = new AbortController();
    this.signal = ctrl.signal;
    const onAbort = (ev) => ctrl.abort(ev?.target?.reason || 'Aborted');
    for (const s of signals) {
      if (!s) continue;
      if (s.aborted) { ctrl.abort(s.reason); break; }
      s.addEventListener('abort', onAbort, { once: true });
    }
  }
}

export function cachedFetch(ttlMs = 30_000) {
  const cache = new LRUCache(200);
  return async (url, opts = {}) => {
    const key = JSON.stringify({ url, opts });
    const hit = cache.get(key);
    const now = Date.now();
    if (hit && now - hit.t < ttlMs) return deepClone(hit.v);
    const v = await fetchJSON(url, opts);
    cache.set(key, { v, t: now });
    return deepClone(v);
  };
}

// =========================================
// 12) Storage
// =========================================

export function isStorageAvailable(storage) {
  try {
    const k = '__test__';
    storage.setItem(k, '1');
    storage.removeItem(k);
    return true;
  } catch { return false; }
}

export const safeLocalStorage = () => (typeof localStorage !== 'undefined' && isStorageAvailable(localStorage) ? localStorage : null);
export const safeSessionStorage = () => (typeof sessionStorage !== 'undefined' && isStorageAvailable(sessionStorage) ? sessionStorage : null);

export function createStorage(storage, namespace = 'app') {
  const s = storage;
  const ns = (k) => `${namespace}:${k}`;
  return {
    set(k, v) { if (!s) return; s.setItem(ns(k), JSON.stringify({ v })); },
    get(k, d) {
      if (!s) return d;
      const raw = s.getItem(ns(k));
      if (!raw) return d;
      try { const { v } = JSON.parse(raw); return v; } catch { return d; }
    },
    setWithTTL(k, v, ttlMs) {
      if (!s) return; s.setItem(ns(k), JSON.stringify({ v, e: Date.now() + ttlMs }));
    },
    getWithTTL(k, d) {
      if (!s) return d;
      const raw = s.getItem(ns(k));
      if (!raw) return d;
      try {
        const { v, e } = JSON.parse(raw);
        if (e && Date.now() > e) { s.removeItem(ns(k)); return d; }
        return v;
      } catch { return d; }
    },
    remove(k) { if (!s) return; s.removeItem(ns(k)); },
    clear() {
      if (!s) return;
      const keys = Object.keys(s);
      for (const k of keys) if (k.startsWith(`${namespace}:`)) s.removeItem(k);
    },
  };
}

// =========================================
// 13) Log/Medidas
// =========================================

export function createLogger({ level = 'info', prefix = '' } = {}) {
  const levels = ['trace', 'debug', 'info', 'warn', 'error'];
  const idx = levels.indexOf(level);
  const fmt = (args) => (prefix ? [prefix, ...args] : args);
  const logger = {};
  for (const [i, lvl] of levels.entries()) {
    logger[lvl] = (...args) => {
      if (i < idx) return;
      // eslint-disable-next-line no-console
      console[lvl === 'trace' ? 'debug' : lvl](...fmt(args));
    };
  }
  return logger;
}

export function timeit(fn, label = fn.name || 'fn') {
  return async (...args) => {
    const t0 = performance.now();
    try { return await fn(...args); }
    finally {
      const t1 = performance.now();
      // eslint-disable-next-line no-console
      console.info(`[timeit] ${label}: ${(t1 - t0).toFixed(2)}ms`);
    }
  };
}

// =========================================
// 14) Cores
// =========================================

export function hexToRgb(hex) {
  const h = hex.replace('#', '');
  const bigint = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return { r: (bigint >> 16) & 255, g: (bigint >> 8) & 255, b: bigint & 255 };
}
export function rgbToHex({ r, g, b }) {
  const toHex = (n) => n.toString(16).padStart(2, '0');
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`;
}
export function lighten(hex, percent = 10) {
  const { r, g, b } = hexToRgb(hex);
  const f = (v) => clamp(Math.round(v + (255 - v) * (percent / 100)), 0, 255);
  return rgbToHex({ r: f(r), g: f(g), b: f(b) });
}
export function darken(hex, percent = 10) {
  const { r, g, b } = hexToRgb(hex);
  const f = (v) => clamp(Math.round(v * (1 - percent / 100)), 0, 255);
  return rgbToHex({ r: f(r), g: f(g), b: f(b) });
}

// =========================================
// 15) Geometria
// =========================================

export const rectIntersect = (a, b) => !(a.x + a.w < b.x || b.x + b.w < a.x || a.y + a.h < b.y || b.y + b.h < a.y);
export const distance = (p1, p2) => Math.hypot(p2.x - p1.x, p2.y - p1.y);
export function pointInPolygon(point, polygon) {
  // ray casting algorithm
  let inside = false; const { x, y } = point; const pts = polygon;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i].x, yi = pts[i].y;
    const xj = pts[j].x, yj = pts[j].y;
    const intersect = yi > y !== yj > y && x < (xj - xi) * (y - yi) / (yj - yi + 0.0) + xi;
    if (intersect) inside = !inside;
  }
  return inside;
}

// =========================================
// 16) Crypto leve
// =========================================

export function hashStringFNV1a(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h += (h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24);
  }
  return (h >>> 0).toString(16);
}
export function uid(len = 8) {
  const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  let out = '';
  const cryptoObj = (typeof crypto !== 'undefined' && crypto.getRandomValues) ? crypto : null;
  for (let i = 0; i < len; i++) {
    if (cryptoObj) {
      const arr = new Uint32Array(1); cryptoObj.getRandomValues(arr);
      out += chars[arr[0] % chars.length];
    } else {
      out += chars[Math.floor(Math.random() * chars.length)];
    }
  }
  return out;
}

// =========================================
// 17) URL helpers
// =========================================

export function parseQuery(qs) {
  const q = qs.startsWith('?') ? qs.slice(1) : qs;
  const params = new URLSearchParams(q);
  const obj = {};
  for (const [k, v] of params) {
    if (obj[k] !== undefined) obj[k] = [].concat(obj[k], v);
    else obj[k] = v;
  }
  return obj;
}

export function stringifyQuery(obj) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(obj)) {
    if (Array.isArray(v)) v.forEach((x) => p.append(k, x));
    else if (v != null) p.set(k, String(v));
  }
  const s = p.toString();
  return s ? `?${s}` : '';
}

export function updateQuery(url, params) {
  const u = new URL(url, typeof window !== 'undefined' ? window.location.origin : 'http://localhost');
  for (const [k, v] of Object.entries(params)) {
    if (v == null) u.searchParams.delete(k);
    else u.searchParams.set(k, String(v));
  }
  return u.toString();
}

// =========================================
// 18) i18n
// =========================================

export function pluralize(n, { pt = ['item', 'itens'], en = ['item', 'items'] } = {}, locale = 'pt') {
  const map = { pt, en };
  const forms = map[locale] || pt;
  return `${n} ${n === 1 ? forms[0] : forms[1]}`;
}

export function formatCurrency(amount, currency = 'BRL', locale = 'pt-BR') {
  return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(amount);
}

// =========================================
// 19) Ambiente
// =========================================

export const isTouchDevice = () => (typeof window !== 'undefined') && ('ontouchstart' in window || navigator.maxTouchPoints > 0);
export const isMobile = () => /Mobi|Android|iPhone|iPad/i.test(typeof navigator !== 'undefined' ? navigator.userAgent : '');
export function getBrowserInfo() {
  const ua = (typeof navigator !== 'undefined' ? navigator.userAgent : '').toLowerCase();
  const info = { ua, name: 'unknown', version: '0' };
  const match = (
    /(edge|edg)\/([\d.]+)/.exec(ua) ||
    /(chrome)\/([\d.]+)/.exec(ua) ||
    /(firefox)\/([\d.]+)/.exec(ua) ||
    /(safari)\/([\d.]+)/.exec(ua) ||
    /(opr)\/([\d.]+)/.exec(ua)
  );
  if (match) { info.name = match[1]; info.version = match[2]; }
  return info;
}

// =========================================
// 20) Scheduler (idle)
// =========================================

export class IdleScheduler {
  constructor() { this.queue = []; this.scheduled = false; }
  schedule(fn) {
    this.queue.push(fn);
    if (!this.scheduled) { this.scheduled = true; this._tick(); }
  }
  _tick() {
    const cb = (deadline) => {
      while (this.queue.length && (deadline?.timeRemaining?.() > 0 || !deadline)) {
        const fn = this.queue.shift();
        try { fn?.(); } catch (e) { /* eslint-disable no-console */ console.error(e); }
      }
      if (this.queue.length) this._tick(); else this.scheduled = false;
    };
    if (typeof requestIdleCallback !== 'undefined') requestIdleCallback(cb);
    else setTimeout(() => cb(null), 16);
  }
  flush() { while (this.queue.length) { const fn = this.queue.shift(); try { fn?.(); } catch (e) { console.error(e); } } }
}

// =========================================
// Export default agrupando tudo
// =========================================

const MegaUtils = {
  // 1
  sleep, retry, pTimeout, AsyncLimiter, memoizeAsync,
  // 2
  curry, compose, pipe, debounce, throttle,
  // 3
  PriorityQueue, LRUCache,
  // 4
  Emitter,
  // 5
  validate,
  // 6
  slugify, capitalize, titleCase, camelCase, snakeCase, kebabCase, truncate,
  // 7
  clamp, lerp, randomInt, roundTo, sum, mean, median, variance, stddev,
  // 8
  chunk, uniqBy, flatten, deepClone, mergeDeep, groupBy, indexBy, get, set, pick, omit,
  // 9
  toDate, formatDate, toISODate, addDays, add, diffIn,
  // 10
  qs, qsa, on, onceEvent, createEl, addClass, removeClass, toggleClass, setStyles, scrollToEl, copyToClipboard,
  // 11
  fetchJSON, cachedFetch,
  // 12
  isStorageAvailable, safeLocalStorage, safeSessionStorage, createStorage,
  // 13
  createLogger, timeit,
  // 14
  hexToRgb, rgbToHex, lighten, darken,
  // 15
  rectIntersect, distance, pointInPolygon,
  // 16
  hashStringFNV1a, uid,
  // 17
  parseQuery, stringifyQuery, updateQuery,
  // 18
  pluralize, formatCurrency,
  // 19
  isTouchDevice, isMobile, getBrowserInfo,
  // 20
  IdleScheduler,
};

export default MegaUtils;

/*
Uso rápido:
import MU, { debounce, createStorage } from './mega-utils.js';

const log = MU.createLogger({ level: 'debug', prefix: '[APP]' });
const storage = createStorage(safeLocalStorage(), 'minhaApp');

window.addEventListener('resize', debounce(() => log.info('resize!'), 250));

(async () => {
  const data = await MU.retry(() => MU.fetchJSON('https://httpbin.org/json'), { retries: 2 });
  console.log('ok', data);
})();
*/
