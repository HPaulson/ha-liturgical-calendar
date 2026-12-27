const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

function setup() {
  let now = 50000, nextId = 0, Card;
  const timers = new Map(), windowEvents = new Map(), documentEvents = new Map();
  class TestDate extends Date { static now() { return now; } }
  const window = {
    setTimeout(fn, delay) { const id = ++nextId; timers.set(id, {fn, delay}); return id; },
    clearTimeout(id) { timers.delete(id); },
    addEventListener(name, fn) { windowEvents.set(name, fn); },
    removeEventListener(name) { windowEvents.delete(name); },
    requestAnimationFrame() { return 1; },
    cancelAnimationFrame() {}
  };
  const document = {
    visibilityState: "visible",
    addEventListener(name, fn) { documentEvents.set(name, fn); },
    removeEventListener(name) { documentEvents.delete(name); }
  };
  const context = { Date:TestDate, HTMLElement:class {}, window, document,
    ResizeObserver:class { observe() {} disconnect() {} },
    customElements:{ get() {}, define(name, cls) { if (name === "liturgical-calendar-card") Card = cls; } }
  };
  vm.runInNewContext(fs.readFileSync(
    "custom_components/liturgical_calendar/www/liturgical-calendar-card.js", "utf8"), context);
  const card = Object.create(Card.prototype);
  let updates = 0;
  card.updateClock = () => updates++;
  return {Card, card, timers, document, documentEvents, windowEvents,
    setNow(value) { now = value; }, updates() { return updates; }};
}

test("clock schedules just after the next wall-clock minute", () => {
  const s = setup();
  assert.equal(s.Card.delayToNextMinute(50000), 10025);
  assert.equal(s.Card.delayToNextMinute(60000), 60025);
  s.card.connectedCallback();
  assert.equal(s.updates(), 1);
  const timer = [...s.timers.values()][0];
  assert.equal(timer.delay, 10025);
  // A throttled callback runs late. The next one still aligns to the wall clock.
  s.setNow(71000);
  timer.fn();
  assert.equal(s.updates(), 2);
  assert.equal([...s.timers.values()][0].delay, 49025);
  assert.equal(s.timers.size, 1);
  s.card.disconnectedCallback();
  assert.equal(s.timers.size, 0);
});

test("visibility and page resume immediately resync and clean up", () => {
  const s = setup();
  s.card.connectedCallback();
  s.document.visibilityState = "hidden";
  s.documentEvents.get("visibilitychange")();
  assert.equal(s.updates(), 1);
  s.setNow(125000);
  s.document.visibilityState = "visible";
  s.documentEvents.get("visibilitychange")();
  assert.equal(s.updates(), 2);
  assert.equal([...s.timers.values()][0].delay, 55025);
  s.windowEvents.get("pageshow")();
  assert.equal(s.updates(), 3);
  s.card.disconnectedCallback();
  assert.equal(s.documentEvents.size, 0);
  assert.equal(s.windowEvents.size, 0);
});
