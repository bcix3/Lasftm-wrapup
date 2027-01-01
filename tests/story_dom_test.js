/* Behavioral test for story mode: runs the real scripts from report.html
   in a simulated DOM and verifies autoplay, auto-advance, pause/resume, close.
   Usage: node tests/story_dom_test.js /path/to/report.html */
"use strict";
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

const html = fs.readFileSync(process.argv[2], "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
assert(scripts.length >= 2, "expected at least two inline scripts");

function makeEl(tag) {
  const classes = new Set();
  const el = {
    tagName: tag,
    style: {},
    attributes: {},
    listeners: {},
    textContent: "",
    classList: {
      add: (...cs) => cs.forEach((c) => classes.add(c)),
      remove: (...cs) => cs.forEach((c) => classes.delete(c)),
      toggle: (c, force) => {
        if (force === undefined) {
          classes.has(c) ? classes.delete(c) : classes.add(c);
        } else if (force) {
          classes.add(c);
        } else {
          classes.delete(c);
        }
      },
      contains: (c) => classes.has(c),
    },
    setAttribute: (k, v) => { el.attributes[k] = String(v); },
    getAttribute: (k) => (k in el.attributes ? el.attributes[k] : null),
    addEventListener: (type, fn) => {
      (el.listeners[type] = el.listeners[type] || []).push(fn);
    },
    click: () => (el.listeners.click || []).forEach((fn) => fn({ preventDefault() {} })),
  };
  return el;
}

const slides = [0, 1, 2].map(() => {
  const el = makeEl("section");
  el.setAttribute("data-duration", "60");
  return el;
});
const segFills = [0, 1, 2].map(() => makeEl("span"));
const segments = [0, 1, 2].map((i) => {
  const el = makeEl("span");
  el.querySelector = (sel) => (sel === ".seg-fill" ? segFills[i] : null);
  return el;
});
const allSpanDescendants = [];
segments.forEach((seg, i) => { allSpanDescendants.push(seg, segFills[i]); });

const counter = makeEl("span");
const nextBtn = makeEl("button");
const prevBtn = makeEl("button");
const toggleBtn = makeEl("button");
const closeBtn = makeEl("button");
const openBtn = makeEl("button");
const progressEl = makeEl("div");

const overlay = makeEl("div");
overlay.querySelectorAll = (sel) => {
  if (sel === ".slide") return slides;
  if (sel === ".segments span") return allSpanDescendants;
  if (sel === ".segments > span") return segments;
  return [];
};
overlay.querySelector = (sel) => {
  if (sel === ".story-counter") return counter;
  if (sel === ".nav.next") return nextBtn;
  if (sel === ".nav.prev") return prevBtn;
  return null;
};

const docListeners = {};
const documentEl = makeEl("html");
documentEl.scrollTop = 0;
documentEl.scrollHeight = 1000;
documentEl.clientHeight = 500;

const byId = {
  story: overlay,
  "story-toggle": toggleBtn,
  "story-close": closeBtn,
  progress: progressEl,
};
const documentFake = {
  hidden: false,
  body: makeEl("body"),
  documentElement: documentEl,
  getElementById: (id) => byId[id] || null,
  querySelectorAll: (sel) => {
    if (sel === ".story-open") return [openBtn];
    return [];
  },
  addEventListener: (type, fn) => {
    (docListeners[type] = docListeners[type] || []).push(fn);
  },
};

let rafQueue = [];
let rafId = 0;
let now = 0;
function requestAnimationFrame(fn) {
  rafId += 1;
  rafQueue.push({ id: rafId, fn });
  return rafId;
}
function cancelAnimationFrame(id) {
  rafQueue = rafQueue.filter((r) => r.id !== id);
}
function step(ms) {
  now += ms;
  const queue = rafQueue;
  rafQueue = [];
  queue.forEach((r) => r.fn(now));
}
function stepUntil(condition, maxMs) {
  let waited = 0;
  while (!condition() && waited < maxMs) {
    step(16);
    waited += 16;
  }
  assert(condition(), "condition not met within " + maxMs + "ms");
}
function advance(ms) {
  let waited = 0;
  while (waited < ms) {
    step(16);
    waited += 16;
  }
}

const sandbox = {
  window: { matchMedia: () => ({ matches: false }), addEventListener: () => {} },
  document: documentFake,
  requestAnimationFrame,
  cancelAnimationFrame,
  IntersectionObserver: class { observe() {} unobserve() {} disconnect() {} },
  console,
};
vm.createContext(sandbox);
scripts.forEach((code) => vm.runInContext(code, sandbox));

// 1. Opening the story must start the timer without any further clicks.
openBtn.click();
assert(overlay.classList.contains("open"), "story did not open");
assert(rafQueue.length > 0, "autoplay did not start on open");
assert.strictEqual(toggleBtn.textContent, "❚❚", "toggle should show pause while playing");

// 2. It must auto-advance when the slide duration elapses.
stepUntil(() => slides[1].classList.contains("active"), 2000);
assert.strictEqual(segFills[0].style.width, "100%", "first segment should be full");
assert.strictEqual(counter.textContent, "2 / 3");

// 3. Pause must stop advancement; resume must continue it.
toggleBtn.click();
assert.strictEqual(toggleBtn.textContent, "▶", "toggle should show play while paused");
advance(500);
assert(slides[1].classList.contains("active"), "advanced while paused");
assert.strictEqual(rafQueue.length, 0, "timer still running while paused");
toggleBtn.click();
stepUntil(() => slides[2].classList.contains("active"), 2000);

// 4. Last slide must not auto-close; close button stops everything.
advance(500);
assert(overlay.classList.contains("open"), "last slide auto-closed");
assert.strictEqual(rafQueue.length, 0, "timer should stop on the last slide");
closeBtn.click();
assert(!overlay.classList.contains("open"), "story did not close");
assert.strictEqual(rafQueue.length, 0, "timer running after close");

// 5. Reopening must autoplay again from slide 1.
openBtn.click();
assert(slides[0].classList.contains("active"), "reopen did not return to slide 1");
assert(rafQueue.length > 0, "reopen did not autoplay");

console.log("story DOM behavioral test: PASS");
