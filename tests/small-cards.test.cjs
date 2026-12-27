const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const cards = new Map();
const context = {HTMLElement:class {}, window:{}, customElements:{
  get:name => cards.get(name), define:(name,cls) => cards.set(name,cls)
}};
vm.runInNewContext(fs.readFileSync("custom_components/liturgical_calendar/www/liturgical-calendar-card.js","utf8"), context);
test("all public cards are registered", () => {
  for (const name of ["liturgical-calendar-card","liturgical-day-card","liturgical-calendar-preview-card","liturgical-readings-card","liturgical-dynamic-card"])
    assert.equal(typeof cards.get(name), "function");
});
test("small cards validate layout and sensor IDs", () => {
  const card = Object.create(cards.get("liturgical-day-card").prototype);
  card.render = () => {};
  assert.doesNotThrow(() => card.setConfig({}));
  assert.throws(() => card.setConfig({entity:"light.kitchen"}), /sensor/);
  assert.throws(() => card.setConfig({entity:"sensor.today", layout:"invalid"}), /Layout/);
  for (const layout of ["compact","season","artwork"])
    assert.doesNotThrow(() => card.setConfig({entity:"sensor.today", layout}));
});

test("readings card accepts the picker example and validates sensor IDs", () => {
  const card = Object.create(cards.get("liturgical-readings-card").prototype);
  card.render = () => {};
  assert.doesNotThrow(() => card.setConfig({}));
  assert.throws(() => card.setConfig({entity:"light.kitchen"}), /sensor/);
  assert.doesNotThrow(() => card.setConfig({entity:"sensor.today"}));
});

test("dynamic card validates its sensor and layout", () => {
  const card = Object.create(cards.get("liturgical-dynamic-card").prototype);
  card.render = () => {};
  context.customElements.whenDefined = () => ({then:() => {}});
  assert.throws(() => card.setConfig({entity:"sensor.bad'"}), /sensor/);
  assert.throws(() => card.setConfig({entity:"sensor.today", layout:"other"}), /Layout/);
  assert.doesNotThrow(() => card.setConfig({entity:"sensor.today", layout:"hero"}));
});
test("dynamic layout uses the optional resource or the built-in fallback", () => {
  const card = Object.create(cards.get("liturgical-dynamic-card").prototype);
  card.config = {entity:"sensor.today", layout:"hero"};
  card.shadowRoot = {replaceChildren: child => { card.visibleChild = child; }};
  context.document = {createElement: tag => ({tag, setConfig(config) { this.config = config; }})};
  card.render();
  assert.equal(card.visibleChild.tag, "liturgical-day-card");
  assert.equal(card.visibleChild.config.layout, "artwork");
  cards.set("dynamic-entity-card", class {});
  try {
    card.render();
    assert.equal(card.visibleChild.tag, "dynamic-entity-card");
    assert.equal(card.visibleChild.config.entity, "sensor.today");
    assert.match(card.visibleChild.config.picture.template, /sensor.today/);
  } finally { cards.delete("dynamic-entity-card"); }
});

test("all cards opt into picker previews and support an empty state registry", () => {
  for (const entry of context.window.customCards) {
    assert.equal(entry.preview, true);
    const stub = cards.get(entry.type).getStubConfig({states:{}});
    assert.ok(stub && !stub.entity);
  }
  const stub = cards.get("liturgical-calendar-card").getStubConfig({states:{"sensor.today":{attributes:{calendar_kind:"nation"}}}});
  assert.equal(stub.entity, "sensor.today");
});
