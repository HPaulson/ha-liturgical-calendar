const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
let Card;
const context = { HTMLElement:class {}, window:{}, customElements:{
  get:() => undefined, define:(name, cls) => { if (name === "liturgical-calendar-card") Card = cls; }
}};
vm.runInNewContext(fs.readFileSync("custom_components/liturgical_calendar/www/liturgical-calendar-card.js","utf8"), context);

test("preview dates validate real civil dates", () => {
  for (const d of ["2028-02-29", "2026-12-25", "0001-01-01"]) assert.equal(Card.validPreviewDate(d), true);
  for (const d of ["2026-02-29", "2026-13-01", "2026-2-01", "9999-01-01", "", null])
    assert.equal(Card.validPreviewDate(d), false);
});

test("preview requests the selected calendar and ignores obsolete replies", async () => {
  let resolve;
  let request;
  const card = Object.create(Card.prototype);
  card.config = { entity:"sensor.calendar", preview_date:"2028-04-16" };
  card._previewSequence = 0;
  card._hass = { callWS: message => { request = message; return new Promise(r => { resolve = r; }); } };
  let updates = 0;
  card.update = () => updates++;
  card.ensurePreview();
  assert.equal(request.service, "get_day");
  assert.equal(request.service_data.entity_id, "sensor.calendar");
  assert.equal(request.service_data.date, "2028-04-16");
  card._previewSequence++;
  resolve({ response:{ day:{ date:"2028-04-16" } } });
  await Promise.resolve();
  assert.equal(updates, 0);
  assert.equal(card._previewData, null);
});
