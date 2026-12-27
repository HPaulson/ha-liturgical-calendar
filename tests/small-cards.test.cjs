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
test("small cards validate layout and accept an unconfigured picker stub", () => {
  const card = Object.create(cards.get("liturgical-day-card").prototype);
  card.render = () => {};
  assert.doesNotThrow(() => card.setConfig({}));
  assert.throws(() => card.setConfig({entity:"light.room"}), /sensor/);
  assert.throws(() => card.setConfig({entity:"sensor.today", layout:"invalid"}), /Layout/);
  for (const layout of ["compact","season","artwork"])
    assert.doesNotThrow(() => card.setConfig({entity:"sensor.today", layout}));
});

test("readings card supports picker previews and validates sensors", () => {
  const card = Object.create(cards.get("liturgical-readings-card").prototype);
  card.render = () => {};
  assert.doesNotThrow(() => card.setConfig({}));
  assert.throws(() => card.setConfig({entity:"light.room"}), /sensor/);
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
  card.shadowRoot = {replaceChildren: (...children) => { card.visibleChild = children.at(-1); }};
  context.document = {createElement: tag => ({tag, children:[],
    setConfig(config) { this.config = config; },
    append(...children) { this.children.push(...children); },
    getAttribute() { return null; }
  })};
  card.render();
  assert.equal(card.visibleChild.tag, "liturgical-day-card");
  assert.equal(card.visibleChild.config.layout, "artwork");
  cards.set("dynamic-entity-card", class {});
  try {
    card.render();
    const shell = card.visibleChild;
    assert.equal(shell.tag, "ha-card");
    assert.equal(shell.children[1].tag, "dynamic-entity-card");
    assert.equal(shell.children[1].config.entity, "sensor.today");
    assert.equal(shell.children[1].config.layout, "compact");
    assert.equal(shell.children[1].config.picture, undefined);
    assert.equal(shell.children[0].children[0].tag, "img");
  } finally { cards.delete("dynamic-entity-card"); }
});

test("picker entries opt into real previews and expose stub configurations", () => {
  for (const entry of context.window.customCards) {
    assert.equal(entry.preview, true, entry.type);
    const Card = cards.get(entry.type);
    assert.equal(typeof Card.getStubConfig, "function");
    assert.ok(Card.getStubConfig({states:{}}));
    assert.equal(Card.getStubConfig({states:{"sensor.today":{attributes:{calendar_kind:"nation",readings:{gospel:"Luke 2:22-40"}}}}}).entity,
      "sensor.today", entry.type);
  }
});

test("readings picker uses an example when a calendar has no references", () => {
  const Card = cards.get("liturgical-readings-card");
  assert.equal(Card.getStubConfig({states:{"sensor.today":{attributes:{calendar_kind:"nation"}}}}).entity, undefined);
});
