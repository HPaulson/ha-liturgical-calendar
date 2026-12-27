const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("custom_components/liturgical_calendar/www/swipe-navigation.js", "utf8");

function setup() {
  const listeners = new Map();
  const pushes = [];
  const events = [];
  let Element;
  const context = {
    HTMLElement: class { constructor() { this.style = {}; } },
    customElements: { get: () => undefined, define: (_, cls) => { Element = cls; } },
    document: {
      addEventListener: (type, fn) => listeners.set(type, fn),
      removeEventListener: (type) => listeners.delete(type),
    },
    location: { pathname: "/lovelace/home" },
    history: { pushState: (_, __, path) => pushes.push(path) },
    window: { dispatchEvent: (event) => events.push(event) },
    Event: class { constructor(type) { this.type = type; } },
  };
  vm.runInNewContext(source, context);
  return { Element, context, listeners, pushes, events };
}
function swipe(env, dx, dy, interactive = false) {
  env.listeners.get("touchstart")({
    touches: [{ clientX: 200, clientY: 100 }],
    composedPath: () => interactive ? [{ matches: () => true }] : [],
  });
  env.listeners.get("touchend")({
    touches: [], changedTouches: [{ clientX: 200 + dx, clientY: 100 + dy }],
  });
}
test("only deliberate horizontal gestures navigate configured views", () => {
  const env = setup(), card = new env.Element();
  card.setConfig({ path: "/lovelace/home", left: "/lovelace/lights" });
  card.connectedCallback();
  swipe(env, -100, 80);
  swipe(env, -100, 0, true);
  swipe(env, 100, 0);
  assert.deepEqual(env.pushes, []);
  swipe(env, -110, 10);
  assert.deepEqual(env.pushes, ["/lovelace/lights"]);
  assert.equal(env.events[0].type, "location-changed");
  env.context.location.pathname = "/lovelace/other";
  swipe(env, -110, 0);
  assert.equal(env.pushes.length, 1);
  card.disconnectedCallback();
  assert.equal(env.listeners.size, 0);
});
test("reject external and malformed paths", () => {
  const card = new (setup().Element)();
  assert.throws(() => card.setConfig({ path: "/lovelace/home", left: "//evil.example" }));
  assert.throws(() => card.setConfig({ path: "/lovelace/home" }));
});
