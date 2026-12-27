const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
let Card;
const context = {
  HTMLElement: class {},
  customElements: { get: () => undefined, define: (name, cls) => { if (name === "liturgical-calendar-card") Card = cls; } },
  window: {},
};
vm.runInNewContext(fs.readFileSync("custom_components/liturgical_calendar/www/liturgical-calendar-card.js", "utf8"), context);
test("faded artwork covers close aspect ratios", () => {
  assert.equal(Card.shouldContainArtwork(1200, 863, 653, 480), false);
});
test("portraits, square and panoramic works preserve the composition", () => {
  for (const [w,h] of [[400,700],[600,600],[1600,500]]) {
    assert.equal(Card.shouldContainArtwork(w,h,653,480), true);
  }
});
test("missing dimensions safely use contain", () => {
  assert.equal(Card.shouldContainArtwork(0,0,653,480), true);
  assert.equal(Card.shouldContainArtwork(1200,863,0,0), true);
});

test("focused crops keep the subject and preserve faces", () => {
  const crop = Card.artworkPlacement(1200, 900, 600, 480, {x:0.7,y:0.5});
  assert.equal(crop.contain, false);
  assert.match(crop.position, /%/);
  assert.equal(Card.artworkPlacement(1200,900,600,480,{x:0.5,y:0.5,left:0,right:1,top:0,bottom:1}).contain,true);
});
test("extreme proportions and missing dimensions preserve the composition", () => {
  assert.equal(Card.artworkPlacement(100,900,600,480).contain,true);
  assert.equal(Card.artworkPlacement(0,0,600,480).contain,true);
});

test("narrow panels frame a selected face in a landscape painting", () => {
  const crop = Card.artworkPlacement(1000,900,900,900,{x:.75,y:.4,left:.68,right:.82,top:.3,bottom:.5});
  assert.equal(crop.contain,false);
  assert.match(crop.position,/%/);
});

test("screensaver crops wide paintings around the selected subject", () => {
  assert.equal(Card.artworkPlacement(1200,800,384,480,{x:.75,y:.4,left:.68,right:.82,top:.3,bottom:.5}).contain, false);
});
