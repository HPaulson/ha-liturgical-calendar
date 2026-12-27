/* Liturgical Calendar card. Artwork is served by Home Assistant. */
// The picker has no selected sensor in an unconfigured installation.
const liturgicalPickerDay = {
  state:"The Holy Family",
  attributes:{
    display_title:"The Holy Family", rank_label:"Feast · Example", grade:4,
    season:"CHRISTMAS", season_label:"Christmas", colors:["white"],
    readings:{first_reading:"Sirach 3:2–6, 12–14", responsorial_psalm:"Psalm 128:1–5",
      second_reading:"Colossians 3:12–21", gospel_acclamation:"Colossians 3:15a, 16a",
      gospel:"Matthew 2:13–15, 19–23"},
    readings_source:"https://bible.usccb.org/bible/readings/122825.cfm",
    date:"2025-12-28", calendar_kind:"nation", calendar_id:"US",
    artwork:{url:"/liturgical_calendar_static/art/commons-review-holyfamily.webp",
      title:"The Holy Family", artist:"Jean Bourdichon", width:734, height:1200,
      source:"https://commons.wikimedia.org/wiki/File:Fol._159v_-_Joseph_Marie_et_l%27Enfant.jpg"}
  }
};
function liturgicalCardState(card) {
  return card.config?.entity
    ? card._hass?.states?.[card.config.entity] || null
    : liturgicalPickerDay;
}
class LiturgicalCalendarCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  setConfig(config) {
    if (config.entity && !/^sensor\.[a-z0-9_]+$/.test(config.entity)) throw new Error("Select a Liturgical Calendar sensor");
    if (config.preview_date && !LiturgicalCalendarCard.validPreviewDate(config.preview_date))
      throw new Error("Preview date must be a valid YYYY-MM-DD before year 9999");
    this._previewSequence = (this._previewSequence || 0) + 1;
    this._previewKey = null;
    this._previewData = null;
    this._previewError = false;
    this._selection = null;
    this._selectionDay = null;
    this._pickerSignature = null;
    this.config = { ...config };
    if (config.height && typeof config.height === "string" && CSS.supports("height", config.height)) {
      this.style.setProperty("--liturgical-card-height", config.height);
    } else {
      this.style.removeProperty("--liturgical-card-height");
    }
    this.render();
  }

  // Preserve the whole composition when filling the artwork area would crop it heavily.
  static shouldContainArtwork(width, height, boxWidth, boxHeight) {
    if (![width, height, boxWidth, boxHeight].every(n => Number.isFinite(n) && n > 0)) return true;
    const ratio = (width / height) / (boxWidth / boxHeight);
    return ratio < 0.82 || ratio > 1.22;
  }

  static weatherIcon(state) {
    const sun = '<g stroke="#F6C45C" stroke-width="2.4" stroke-linecap="round"><path d="M16 2v3m0 22v3M2 16h3m22 0h3M6 6l2 2m16 16 2 2M26 6l-2 2M8 24l-2 2"/><circle cx="16" cy="16" r="7" fill="#F6C45C"/></g>';
    const cloud = '<path d="M8 25a6 6 0 0 1-1-12 9 9 0 0 1 17-1 6.5 6.5 0 1 1 1 13Z" fill="#B8CAD8" stroke="#E4EDF4" stroke-width="1.4"/>';
    const rain = '<path d="m11 26-2 4m9-4-2 4m9-4-2 4" stroke="#72B9EF" stroke-width="2.5" stroke-linecap="round"/>';
    const snow = '<g fill="#E5F5FF"><circle cx="10" cy="29" r="1.8"/><circle cx="18" cy="28" r="1.8"/><circle cx="25" cy="30" r="1.8"/></g>';
    const moon = '<path d="M23 4a12 12 0 1 0 5 20A12 12 0 0 1 23 4Z" fill="#E5D598"/>';
    let shape;
    if (["sunny","clear"].includes(state)) shape = sun;
    else if (state === "clear-night") shape = moon;
    else if (state === "partlycloudy") shape = '<g transform="translate(11 -2) scale(.65)">' + sun + '</g>' + cloud;
    else if (["rainy","pouring","lightning-rainy"].includes(state)) shape = cloud + rain;
    else if (["snowy","snowy-rainy","hail"].includes(state)) shape = cloud + snow;
    else if (state === "lightning") shape = cloud + '<path d="m18 19-5 8h5l-3 5 9-10h-6l3-3Z" fill="#F6C45C"/>';
    else if (state === "fog") shape = cloud + '<path d="M6 28h20M10 31h13" stroke="#B8CAD8" stroke-width="2" stroke-linecap="round"/>';
    else shape = cloud;
    return '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' + shape + '</svg>';
  }

  static validPreviewDate(value) {
    if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value) ||
        value.startsWith("0000") || value.startsWith("9999")) return false;
    const date = new Date(value + "T12:00:00Z");
    return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value;
  }

  static getConfigElement() {
    return document.createElement("liturgical-calendar-card-editor");
  }

  static getStubConfig(hass) {
    const entity = Object.keys(hass?.states || {}).find(id =>
      id.startsWith("sensor.") && hass.states[id].attributes?.calendar_kind !== undefined);
    return { ...(entity ? {entity} : {}), artwork_layout: "faded", height:"320px" };
  }

  // The action returns exactly the same attributes as the Today sensor.
  ensurePreview() {
    const date = this.config?.preview_date;
    if (!date || !this._hass?.callWS) return;
    const key = this.config.entity + ":" + date;
    if (this._previewKey === key) return;
    this._previewKey = key;
    this._previewData = null;
    this._previewError = false;
    const sequence = ++this._previewSequence;
    this._hass.callWS({ type:"call_service", domain:"liturgical_calendar", service:"get_day",
      service_data:{ entity_id:this.config.entity, date }, return_response:true
    }).then(result => {
      if (sequence !== this._previewSequence) return;
      if (!result?.response?.day || result.response.day.date !== date) throw new Error("Invalid response");
      this._previewData = result.response.day;
      this.update();
    }).catch(() => {
      if (sequence !== this._previewSequence) return;
      this._previewError = true;
      this.update();
    });
  }

  getCardSize() { return 6; }

  // Schedule from the wall clock each time so delayed timers never accumulate drift.
  static delayToNextMinute(now = Date.now()) {
    return 60000 - (now % 60000) + 25;
  }

  syncClock() {
    window.clearTimeout(this._clockTimer);
    this.updateClock();
    this._clockTimer = window.setTimeout(() => this.syncClock(),
      LiturgicalCalendarCard.delayToNextMinute());
  }

  connectedCallback() {
    this._resumeClock = () => {
      if (document.visibilityState !== "hidden") this.syncClock();
    };
    document.addEventListener("visibilitychange", this._resumeClock);
    window.addEventListener("pageshow", this._resumeClock);
    window.addEventListener("focus", this._resumeClock);
    this.syncClock();
    this.fitViewport = () => {
      const top = this.getBoundingClientRect().top;
      this.style.setProperty("--liturgical-top", (top > 0 && top < 160 ? top : 0) + "px");
      this.updateArtworkFit();
      this.fitFeastTitle();
      this.scheduleTextAlignment();
    };
    window.addEventListener("resize", this.fitViewport);
    window.requestAnimationFrame(this.fitViewport);
    this._resizeObserver = new ResizeObserver(this.fitViewport);
    this._resizeObserver.observe(this);
  }

  disconnectedCallback() {
    window.clearTimeout(this._clockTimer);
    document.removeEventListener("visibilitychange", this._resumeClock);
    window.removeEventListener("pageshow", this._resumeClock);
    window.removeEventListener("focus", this._resumeClock);
    if (this._alignmentFrame) window.cancelAnimationFrame(this._alignmentFrame);
    this._alignmentFrame = null;
    window.removeEventListener("resize", this.fitViewport);
    this._resizeObserver?.disconnect();
  }

  set hass(hass) {
    this._hass = hass;
    this.update();
  }

  render() {
    this.shadowRoot.innerHTML = `
      <style>
        :host { display:block; min-width:0; container-type:inline-size; }
        .frame {
          box-sizing:border-box; position:relative; overflow:hidden;
          height:min(var(--liturgical-card-height, 100vh), calc(100dvh - var(--liturgical-top, 0px))); min-height:240px;
          border:2px solid var(--accent); color:#fff6e5; background:var(--surface);
          background-image:radial-gradient(ellipse at 50% 20%, #ffffff0d, transparent 70%);
          font-family:Georgia, "Times New Roman", serif;
          display:grid; grid-template-columns:34% 32% 34%;
          grid-template-rows:minmax(0, 1fr) min-content; align-items:center;
          text-shadow:0 1px 4px #101018;
        }
        .art, .art.wide {
          grid-column:3; grid-row:1; position:relative; width:94%; height:88%;
          min-height:0; justify-self:center; margin:0; display:flex; flex-direction:column;
          align-items:center; justify-content:center; gap:4px;
        }
        .art img, .art.wide img { display:block; width:100%; flex:1 1 0; min-height:0; object-fit:contain; object-position:center; }
        .art-trigger {
          display:flex; width:100%; flex:1 1 0; min-height:0; padding:0;
          border:0; background:transparent; cursor:pointer;
        }
        .art-trigger:focus-visible { outline:2px solid var(--accent); outline-offset:3px; }
        .art .credit { position:absolute; bottom:0; background:#24232c; padding:6px 9px; border-radius:6px; z-index:1; }
        .shade { display:none; }
        .preview-status {
          position:absolute; top:8px; right:8px; z-index:4;
          background:#24232c; color:#fff6e5; border:1px solid #ffffff40;
          border-radius:6px; padding:4px 8px; font:500 12px/1.3 system-ui,sans-serif;
        }
        .preview-status button { color:inherit; background:transparent; border:0;
          text-decoration:underline; cursor:pointer; font:inherit; }
        .center {
          grid-column:2; grid-row:1; text-align:center; display:flex; flex-direction:column;
          align-items:center; justify-content:center; gap:clamp(4px, 1vh, 12px);
        }
        .clock {
          display:flex; align-items:baseline; justify-content:center; gap:.10em;
          font:600 clamp(34px, min(9.4cqw, 20vh), 140px)/1 system-ui, -apple-system, "Segoe UI", sans-serif;
          font-variant-numeric:tabular-nums lining-nums; letter-spacing:-.055em; white-space:nowrap;
        }
        .period { font-size:.27em; font-weight:650; letter-spacing:0; }
        .date { font:500 clamp(16px, min(3.1cqw, 7vh), 44px)/1.15 system-ui,sans-serif; }
        .details { grid-column:1 / -1; grid-row:2; text-align:center; padding:0 3% 3%; }
        .season { color:var(--accent); font:650 clamp(15px, min(2.5cqw, 5.5vh), 32px)/1.2 system-ui,sans-serif; letter-spacing:.06em; }
        .feast { font-size:clamp(26px, min(6.3cqw, 13vh), 90px); line-height:1.08; overflow-wrap:anywhere; }
        .feast.long { font-size:clamp(24px, min(4.8cqw, 10vh), 70px); }
        .feast.extra-long { font-size:clamp(22px, min(3.8cqw, 8vh), 56px); }
        .weather {
          position:absolute; top:5%; left:3%; display:flex; align-items:center; gap:.3em;
          font:600 clamp(24px, min(5cqw, 11vh), 70px)/1 system-ui,sans-serif;
        }
        .condition { font:500 clamp(14px, min(2.1cqw, 4.7vh), 28px)/1.2 system-ui,sans-serif; }
        .weather ha-icon { --mdc-icon-size:1.15em; }
        .credit {
          display:block; max-width:100%; flex:0 0 auto;
          color:#fff6e5; font:400 clamp(8px, 1cqw, 13px)/1.15 system-ui,sans-serif;
          text-align:center; text-decoration:none; opacity:.85;
        }
        .tomorrow {
          position:absolute; left:3%; top:35%; width:27%;
          color:#fff6e5; text-align:left; overflow:hidden;
        }
        .tomorrow-label { color:var(--accent); font:650 clamp(12px, min(1.7cqw, 4vh), 22px)/1.2 system-ui,sans-serif; }
        .tomorrow-title {
          display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:3;
          overflow:hidden; font:500 clamp(17px, min(2.5cqw, 5.5vh), 36px)/1.15 Georgia, "Times New Roman", serif;
          overflow-wrap:anywhere;
        }
        .picker { position:absolute; left:3%; bottom:3%; z-index:2; font:500 14px/1.3 system-ui,sans-serif; }
        .picker button { color:#fff6e5; background:#24232c; border:1px solid var(--accent); border-radius:8px; padding:6px 10px; cursor:pointer; font:inherit; }
        .picker button:focus-visible { outline:2px solid #fff; outline-offset:2px; }
        .choices { position:absolute; bottom:calc(100% + 6px); left:0; width:min(72cqw, 300px); max-height:55vh; overflow:auto; background:#24232c; border:1px solid var(--accent); border-radius:8px; padding:6px; }
        .choices button { display:block; width:100%; text-align:left; margin:3px 0; border-color:transparent; }
        .choices button[aria-pressed="true"] { border-color:var(--accent); }

        /* Full-height artwork with a clean, subject-aware crop. */
        .frame.faded {
          --content-inset:4%;
          display:block; margin:3px; width:calc(100% - 6px);
          height:min(var(--liturgical-card-height,100vh),calc(100dvh - var(--liturgical-top,0px) - 6px));
          border:3px solid var(--accent); background:var(--surface);
          font-family:system-ui,-apple-system,"Segoe UI",sans-serif; text-shadow:none;
        }
        .faded .art, .faded .art.wide {
          position:absolute; right:0; top:0; width:40%; height:100%;
          margin:0; overflow:hidden; z-index:0; display:block;
        }
        .faded .art-trigger { position:absolute; inset:0; width:100%; height:100%; }
        .faded .art img, .faded .art.wide img {
          width:100%; height:100%; object-fit:cover; object-position:var(--art-position,center);
        }
        .faded .art.contain img { object-fit:contain; object-position:right center; }
        .faded .art .credit { right:2%; bottom:2%; max-width:96%; z-index:4; }
        .faded .weather, .faded .center, .faded .details { z-index:2; pointer-events:none; }
        .weather-icon { display:inline-flex; width:1.12em; height:1.12em; }
        .weather-icon svg { width:100%; height:100%; }
        .condition { display:none; }
        .faded .weather {
          top:5%; left:var(--content-inset); gap:.22em;
          flex-direction:row-reverse;
          font:600 clamp(20px,min(4.4cqw,8.8vh),54px)/1 system-ui,sans-serif;
        }
        .faded .center {
          position:absolute; top:17%; left:var(--content-inset); width:52%; text-align:left; align-items:flex-start;
          gap:clamp(4px,1.2vh,12px);
        }
        .faded .clock {
          font:650 clamp(36px,min(14cqw,29vh),180px)/1 system-ui,-apple-system,"Segoe UI",sans-serif;
          letter-spacing:-.055em;
        }
        .faded .date { width:100%; white-space:nowrap;
          font:550 clamp(17px,min(4.5cqw,9.5vh),60px)/1.15 system-ui,sans-serif; }
        .faded .season {
          color:var(--season-color);
          font:650 clamp(16px,min(3.8cqw,8vh),50px)/1.15 system-ui,sans-serif;
          letter-spacing:0;
        }
        .faded .details {
          position:absolute; left:var(--content-inset); bottom:5%; width:52%; padding:0;
          display:flex; flex-direction:column; align-items:flex-start; gap:.2em; text-align:left;
        }
        .faded .feast {
          width:100%; white-space:nowrap; overflow-wrap:normal;
          font:600 clamp(24px,min(6.2cqw,12.5vh),84px)/1.12 system-ui,-apple-system,"Segoe UI",sans-serif;
          letter-spacing:-.025em; text-shadow:0 2px 5px #101018;
        }
        .faded .rank {
          color:var(--accent); margin:0; padding:0; text-align:left;
          font:650 clamp(13px,min(2.6cqw,5.3vh),34px)/1.15 system-ui,sans-serif;
        }
        .faded.no-art .center, .faded.no-art .details { width:92%; }
        .faded .picker { left:auto; right:3%; top:3%; bottom:auto; z-index:3; }
        .faded .choices { top:calc(100% + 6px); bottom:auto; left:auto; right:0; }
        .faded .tomorrow { left:auto; right:3%; top:35%; z-index:2; }
        @container (max-width:540px) {
          .frame { height:var(--liturgical-card-height, auto); min-height:180px; aspect-ratio:16 / 10; }
          .faded .clock { font-size:clamp(24px,12cqw,64px); }
          .faded .date { font-size:clamp(14px,4.3cqw,26px); }
          .faded .season { font-size:clamp(14px,3.8cqw,23px); }
          .faded .feast { font-size:clamp(17px,6.2cqw,34px); }
        }
        [hidden] { display:none !important; }
      </style>
      <div class="frame">
        <figure class="art" hidden><button class="art-trigger" type="button" aria-label="Artwork details" aria-expanded="false"><img alt="" decoding="async"></button><a class="credit" target="_blank" rel="noopener noreferrer" hidden></a></figure>
        <div class="shade" hidden></div>
        <div class="preview-status" role="status" hidden><span></span> <button type="button" hidden>Retry</button></div>
        <div class="weather" hidden><span class="weather-icon" aria-hidden="true"></span><span class="temperature"></span></div>
        <div class="tomorrow" hidden><div class="tomorrow-label">Tomorrow</div><div class="tomorrow-title"></div></div>
        <div class="center">
          <div class="clock"><span class="time"></span><span class="period"></span></div><div class="date"></div>
          <div class="season"></div>
        </div>
        <div class="details"><div class="rank" hidden></div><div class="feast"></div></div>
        <div class="picker" hidden><button class="toggle" type="button" aria-expanded="false">Celebrations</button><div class="choices" hidden></div></div>
      </div>`;
    this.shadowRoot.querySelector(".preview-status button").addEventListener("click", () => {
      this._previewKey = null;
      this.update();
    });
    this.shadowRoot.querySelector(".art img").addEventListener("load", () => this.updateArtworkFit());
    const artTrigger = this.shadowRoot.querySelector(".art-trigger");
    artTrigger.addEventListener("click", () => {
      if (this.config.show_credit === true) return;
      const expanded = artTrigger.getAttribute("aria-expanded") === "true";
      artTrigger.setAttribute("aria-expanded", String(!expanded));
      this.shadowRoot.querySelector(".credit").hidden = expanded;
    });
    const toggle = this.shadowRoot.querySelector(".toggle");
    const choices = this.shadowRoot.querySelector(".choices");
    toggle.addEventListener("click", () => {
      choices.hidden = !choices.hidden;
      toggle.setAttribute("aria-expanded", String(!choices.hidden));
    });
    choices.addEventListener("keydown", event => {
      if (event.key === "Escape") {
        choices.hidden = true;
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
    this.update();
  }

  // Position the crop around the artwork's recorded focal point. Preserve
  // the whole image when a crop would remove too much or cut through faces.
  static artworkPlacement(width, height, boxWidth, boxHeight, focus = {}) {
    if (![width,height,boxWidth,boxHeight].every(n => Number.isFinite(n) && n > 0))
      return { contain:true, position:"center" };
    const ratio = (width / height) / (boxWidth / boxHeight);
    const vx = Math.min(1, 1 / ratio), vy = Math.min(1, ratio);
    // A portrait panel needs a tighter crop for landscape works. Keep the
    // selected subject's face inside the crop whenever its bounds are known.
    if (vx * vy < .28) return { contain:true, position:"center" };
    const clamp = n => Math.max(0, Math.min(1, n));
    const start = (visible, point, low, high) => {
      let value = Math.max(0, Math.min(1-visible, clamp(point)-visible/2));
      if (Number.isFinite(low) && Number.isFinite(high)) {
        const min = Math.max(0, high + .025 - visible);
        const max = Math.min(1-visible, low - .025);
        if (min > max) return null;
        value = Math.max(min, Math.min(max, value));
      }
      return value;
    };
    const x = start(vx, Number.isFinite(focus.x) ? focus.x : .5, focus.left, focus.right);
    const y = start(vy, Number.isFinite(focus.y) ? focus.y : .5, focus.top, focus.bottom);
    if (x === null || y === null) return { contain:true, position:"center" };
    const px = vx < 1 ? 100*x/(1-vx) : 50;
    const py = vy < 1 ? 100*y/(1-vy) : 50;
    return { contain:false, position: px+"% "+py+"%" };
  }

  updateArtworkFit() {
    const frame = this.shadowRoot.querySelector(".frame");
    const art = this.shadowRoot.querySelector(".art");
    const img = art?.querySelector("img");
    if (!frame?.classList.contains("faded") || !img || art.hidden) return;
    const box = art.getBoundingClientRect();
    const placement = LiturgicalCalendarCard.artworkPlacement(
      this._artWidth || img.naturalWidth, this._artHeight || img.naturalHeight,
      box.width, box.height, this._artFocus || {});
    art.classList.toggle("contain", placement.contain);
    art.style.setProperty("--art-position", placement.position);
  }

  fitFeastTitle() {
    if (!this.shadowRoot.querySelector(".frame")?.classList.contains("faded")) return;
    for (const selector of [".feast", ".date"]) {
      const text = this.shadowRoot.querySelector(selector);
      if (!text) continue;
      text.style.removeProperty("font-size");
      if (!text.clientWidth) continue;
      const base = parseFloat(getComputedStyle(text).fontSize);
      if (text.scrollWidth > text.clientWidth) {
        text.style.fontSize = Math.max(12, Math.floor(base * (text.clientWidth - 2) / text.scrollWidth * 10) / 10) + "px";
      }
    }
  }

  // Align the visible first glyphs, whose side bearings differ by font and
  // digit. Keep the layout boxes on the common inset.
  scheduleTextAlignment() {
    if (this._alignmentFrame) return;
    this._alignmentFrame = window.requestAnimationFrame(() => {
      this._alignmentFrame = null;
      if (!this.shadowRoot.querySelector(".frame")?.classList.contains("faded")) return;
      const selectors = [".temperature", ".time", ".date", ".season", ".rank", ".feast"];
      const signature = JSON.stringify([this.clientWidth, window.innerHeight,
        ...selectors.map(selector => {
          const el = this.shadowRoot.querySelector(selector);
          return [el?.textContent, el?.hidden];
        })]);
      if (signature === this._textLayoutSignature) return;
      this._textLayoutSignature = signature;
      this.fitFeastTitle();
      this._measureContext ||= document.createElement("canvas").getContext("2d");
      const ctx = this._measureContext;
      if (!ctx) return;
      for (const selector of selectors) {
        const el = this.shadowRoot.querySelector(selector);
        if (!el || el.hidden || !el.textContent.trim()) continue;
        const style = getComputedStyle(el);
        ctx.font = style.fontWeight + " " + style.fontSize + " " + style.fontFamily;
        const bearing = ctx.measureText(el.textContent.trim()[0]).actualBoundingBoxLeft;
        el.style.transform = Number.isFinite(bearing) ? "translateX(" + bearing + "px)" : "";
      }
    });
  }

  updateClock() {
    const clock = this.shadowRoot.querySelector(".clock");
    if (!clock) return;
    const zone = this._hass?.config?.time_zone;
    const locale = this._hass?.locale?.language || "en-US";
    const hour12 = this.config?.hour_12 ?? (this._hass?.locale?.time_format !== "24");
    const now = new Date();
    const opts = zone ? { timeZone: zone } : {};
    const parts = new Intl.DateTimeFormat(locale, { ...opts, hour:"numeric", minute:"2-digit", hour12 }).formatToParts(now);
    const period = parts.find(part => part.type === "dayPeriod")?.value || "";
    clock.querySelector(".time").textContent = parts.filter(part => part.type !== "dayPeriod").map(part => part.value).join("").trim();
    clock.querySelector(".period").textContent = period;
    clock.querySelector(".period").hidden = !period;
    this.scheduleTextAlignment();
    const date = this.shadowRoot.querySelector(".date");
    const preview = LiturgicalCalendarCard.validPreviewDate(this.config?.preview_date);
    const dateValue = preview ? new Date(this.config.preview_date + "T12:00:00Z") : now;
    const dateOpts = preview ? { timeZone:"UTC" } : opts;
    const weekday = new Intl.DateTimeFormat(locale, { ...dateOpts, weekday:"long" }).format(dateValue);
    const monthDay = new Intl.DateTimeFormat(locale, { ...dateOpts, month:"long", day:"numeric" }).format(dateValue);
    if (this.config?.artwork_layout === "faded") {
      date.textContent = new Intl.DateTimeFormat(locale, { ...dateOpts, weekday:"long", month:"long", day:"numeric" }).format(dateValue);
    } else {
      date.replaceChildren(document.createTextNode(weekday), document.createElement("br"), document.createTextNode(monthDay));
    }
  }

  update() {
    if (!this.config || !this.shadowRoot.querySelector(".frame")) return;
    this.updateClock();
    const root = this.shadowRoot;
    const preview = !!this.config.preview_date && !!this.config.entity;
    if (preview) this.ensurePreview();
    const status = root.querySelector(".preview-status");
    status.hidden = !preview && !!this.config.entity;
    if (!this.config.entity) {
      status.querySelector("span").textContent = "Example · select a Today sensor";
      status.querySelector("button").hidden = true;
    } else if (preview) {
      status.querySelector("span").textContent = this._previewError
        ? "Preview unavailable" : this._previewData ? "Preview · " + this.config.preview_date : "Loading preview…";
      status.querySelector("button").hidden = !this._previewError;
    }
    const state = preview ? (this._previewData ? { state:"preview", attributes:this._previewData } : null)
      : liturgicalCardState(this);
    const primary = state?.attributes || {};
    const day = `${this.config.entity}:${primary.date || ""}`;
    if (this._selectionDay !== day) {
      this._selectionDay = day;
      this._selection = null;
      this._pickerSignature = null;
    }
    const alternates = Array.isArray(primary.other_events) ? primary.other_events : [];
    const keyFor = (event, index) => `${event.event_key || event.display_title || event.name}:${index}`;
    const selected = alternates.find((event, index) => keyFor(event, index) === this._selection);
    if (!selected) this._selection = null;
    const a = selected || primary;
    const picker = root.querySelector(".picker");
    const choices = root.querySelector(".choices");
    const toggle = root.querySelector(".toggle");
    picker.hidden = this.config.show_picker === false || !alternates.length || !state || ["unknown", "unavailable"].includes(state.state);
    const signature = JSON.stringify([day, primary.display_title || state?.state, alternates.map(keyFor), this._selection]);
    if (signature !== this._pickerSignature) {
      this._pickerSignature = signature;
      choices.replaceChildren();
      choices.hidden = true;
      toggle.setAttribute("aria-expanded", "false");
      const addChoice = (label, key) => {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = label;
        button.setAttribute("aria-pressed", String(this._selection === key));
        button.addEventListener("click", () => {
          this._selection = key;
          this.update();
          toggle.focus();
        });
        choices.append(button);
      };
      addChoice(primary.display_title || state?.state || "Today", null);
      alternates.forEach((event, index) => addChoice(
        [event.display_title || event.name, event.rank_label].filter(Boolean).join(" · "), keyFor(event, index)));
    }
    const tomorrow = root.querySelector(".tomorrow");
    const tomorrowTitle = primary.tomorrow?.display_title;
    tomorrow.hidden = this.config.show_tomorrow !== true || !tomorrowTitle;
    tomorrow.querySelector(".tomorrow-title").textContent = tomorrowTitle || "";
    const seasons = {
      ADVENT:["#c6a6ef","#272039"], LENT:["#c6a6ef","#272039"],
      CHRISTMAS:["#e4c37d","#29251e"], EASTER:["#e4c37d","#29251e"],
      EASTER_TRIDUUM:["#d39b94","#302023"], ORDINARY_TIME:["#a4c59a","#1e2b25"]
    };
    // The celebration determines the liturgical color, even within an octave.
    // White is represented by warm gold in this decorative palette.
    const colors = {
      white:"#E4C37D", gold:"#E4C37D", red:"#E36B64",
      purple:"#B58BDD", violet:"#B58BDD", rose:"#E99CB6",
      green:"#76B681", black:"#A7A9B5"
    };
    const [seasonAccent, surface] = seasons[a.season] || ["#c6a6ef","#272039"];
    const accent = (Array.isArray(a.colors) ? a.colors : [])
      .map(color => colors[String(color).toLowerCase()])
      .find(Boolean) || seasonAccent;
    const frame = root.querySelector(".frame");
    frame.style.setProperty("--accent", accent);
    frame.style.setProperty("--surface", surface);
    const seasonColors = { ADVENT:"#C4A0ED", LENT:"#C4A0ED", CHRISTMAS:"#E4C37D",
      EASTER:"#E4C37D", EASTER_TRIDUUM:"#E6A29A", ORDINARY_TIME:"#86C791" };
    frame.style.setProperty("--season-color", seasonColors[a.season] || "#E4C37D");
    root.querySelector(".season").textContent = a.season_label || "";
    const rank = root.querySelector(".rank");
    const showRank = a.grade >= 2 && a.grade <= 6 && !!a.rank_label;
    rank.hidden = !showRank;
    rank.textContent = showRank ? a.rank_label : "";
    const previousTitle = root.querySelector(".feast").textContent;
    root.querySelector(".feast").textContent =
      state && !["unknown","unavailable"].includes(state.state)
        ? (a.display_title || (a.event_key === "Christmas" ? "Nativity of the Lord" : a.name || state.state))
        : preview ? (this._previewError ? "Preview unavailable" : "Loading preview…") : "Calendar unavailable";

    const feast = root.querySelector(".feast");
    feast.classList.toggle("long", feast.textContent.length > 32);
    feast.classList.toggle("extra-long", feast.textContent.length > 55);
    if (previousTitle !== feast.textContent) window.requestAnimationFrame(() => this.fitFeastTitle());
    const art = a.artwork;
    const figure = root.querySelector(".art");
    const img = figure.querySelector("img");
    const credit = root.querySelector(".credit");
    figure.hidden = !art?.url || this.config.show_artwork === false;
    frame.classList.toggle("faded", this.config.artwork_layout === "faded");
    frame.classList.toggle("no-art", figure.hidden);
    root.querySelector(".shade").hidden = figure.hidden;
    const trigger = figure.querySelector(".art-trigger");
    credit.hidden = figure.hidden || !(this.config.show_credit === true || trigger.getAttribute("aria-expanded") === "true");
    trigger.setAttribute("aria-label", `Artwork details${art?.title ? ": " + art.title : ""}`);
    if (art?.url) {
      this._artWidth = Number(art.width);
      this._artHeight = Number(art.height);
      this._artFocus = art.focus || {};
      figure.classList.toggle("wide", art.width / art.height >= 1.25);
      if (img.getAttribute("src") !== art.url) {
        img.src = art.url;
        window.requestAnimationFrame(() => this.updateArtworkFit());
      }
      img.alt = art.title || "";
      credit.textContent = [art.match === "thematic" ? "Illustration" : "", art.title, art.artist].filter(Boolean).join(" · ");
      try {
        const source = new URL(art.source, window.location.origin);
        if (source.protocol === "https:") credit.href = source.href;
        else credit.removeAttribute("href");
      } catch { credit.removeAttribute("href"); }
    }
    const weather = this._hass?.states?.[this.config.weather_entity];
    const weatherBox = root.querySelector(".weather");
    const temp = weather?.attributes?.temperature;
    weatherBox.hidden = temp === undefined || temp === null;
    if (!weatherBox.hidden) {
      const icon = weatherBox.querySelector(".weather-icon");
      if (icon.dataset.state !== weather.state) {
        icon.dataset.state = weather.state;
        icon.innerHTML = LiturgicalCalendarCard.weatherIcon(weather.state);
      }
      weatherBox.querySelector(".temperature").textContent = `${temp}°`;
      weatherBox.setAttribute("aria-label", `${temp}${weather.attributes.temperature_unit || "°"}, ${weather.state}`);
    }
    this.scheduleTextAlignment();
  }
}
// Native form controls keep the editor usable across Home Assistant themes.
class LiturgicalCalendarCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode:"open" });
  }

  setConfig(config) {
    this.config = { ...config };
    this.render();
  }

  set hass(hass) {
    this._hass = hass;
    this.updateEntities();
  }

  change(key, value) {
    const config = { ...this.config };
    if (value === undefined || value === "") delete config[key];
    else config[key] = value;
    this.config = config;
    this.dispatchEvent(new CustomEvent("config-changed", {
      detail:{ config }, bubbles:true, composed:true
    }));
  }

  updateEntities() {
    if (!this.config || !this.shadowRoot.querySelector("#entity")) return;
    for (const [id, selected, matches, optional] of [
      ["entity", this.config.entity, (id, s) => id.startsWith("sensor.") && s.attributes?.calendar_kind !== undefined, false],
      ["weather_entity", this.config.weather_entity, id => id.startsWith("weather."), true]
    ]) {
      const select = this.shadowRoot.querySelector("#" + id);
      const entries = Object.entries(this._hass?.states || {}).filter(([key, state]) => matches(key, state));
      const options = entries.map(([key, state]) => [key, state.attributes?.friendly_name || key]);
      if (selected && !options.some(([key]) => key === selected)) options.push([selected, selected]);
      options.sort((a,b) => a[1].localeCompare(b[1]));
      const signature = JSON.stringify([options, selected]);
      if (select.dataset.signature === signature) continue;
      select.dataset.signature = signature;
      select.replaceChildren();
      if (optional || !selected) select.add(new Option(optional ? "None" : "Select a calendar sensor", ""));
      for (const [key, label] of options) select.add(new Option(label + " (" + key + ")", key));
      select.value = selected || "";
    }
  }

  render() {
    if (!this.config) return;
    this.shadowRoot.innerHTML = `
      <style>
        :host { display:block; color:var(--primary-text-color, inherit); font:400 14px/1.45 system-ui,sans-serif; }
        .fields { display:grid; gap:14px; padding:8px 0; }
        label { display:grid; gap:5px; font-weight:550; }
        select, input[type="date"], input[type="text"] {
          box-sizing:border-box; width:100%; padding:9px; border-radius:6px;
          border:1px solid var(--divider-color,#888); background:var(--card-background-color,transparent);
          color:inherit; font:inherit; color-scheme:inherit;
        }
        .checks label { display:flex; align-items:center; gap:8px; font-weight:400; }
        .checks { display:grid; gap:6px; }
        small { color:var(--secondary-text-color,#888); font-weight:400; }
        button { justify-self:start; border:1px solid var(--divider-color,#888); border-radius:6px;
          background:transparent; color:inherit; padding:6px 10px; cursor:pointer; font:inherit; }
        details { border-top:1px solid var(--divider-color,#888); padding-top:12px; }
        summary { cursor:pointer; font-weight:600; }
        details .fields { padding-top:12px; }
      </style>
      <div class="fields">
        <label>Liturgical Calendar sensor<select id="entity"></select></label>
        <label>Weather entity<select id="weather_entity"></select></label>
        <label>Time format<select id="hour_12">
          <option value="auto">Home Assistant default</option><option value="24">24-hour</option>
          <option value="12">12-hour</option></select></label>
        <label>Artwork layout<select id="artwork_layout">
          <option value="faded">Side panel</option><option value="inset">Centered image</option>
        </select></label>
        <div class="checks">
          <label><input type="checkbox" id="show_artwork"> Show artwork</label>
          <label><input type="checkbox" id="show_credit"> Always show artwork credit</label>
          <label><input type="checkbox" id="show_picker"> Show alternate celebrations</label>
          <label><input type="checkbox" id="show_tomorrow"> Show tomorrow when cached</label>
        </div>
        <details open><summary>Date preview</summary><div class="fields">
          <label>Preview date<input type="date" id="preview_date" max="9998-12-31" min="0001-01-01">
            <small>Choose a date to preview its celebration and artwork. Leave blank for today. This setting is saved with the card.</small></label>
          <button type="button" id="clear_preview">Return to today</button>
        </div></details>
        <details><summary>Advanced</summary><div class="fields">
          <label>Card height<input type="text" id="height" placeholder="Automatic">
            <small>Optional CSS height, such as 100vh.</small></label>
        </div></details>
      </div>`;
    this.updateEntities();
    const root = this.shadowRoot;
    root.querySelector("#hour_12").value = this.config.hour_12 === undefined ? "auto" : this.config.hour_12 ? "12" : "24";
    root.querySelector("#artwork_layout").value = this.config.artwork_layout || "inset";
    root.querySelector("#preview_date").value = this.config.preview_date || "";
    root.querySelector("#height").value = this.config.height || "";
    for (const key of ["show_artwork", "show_credit", "show_picker", "show_tomorrow"]) {
      root.querySelector("#" + key).checked = this.config[key] ?? (key === "show_artwork" || key === "show_picker");
    }
    for (const key of ["entity", "weather_entity", "artwork_layout", "preview_date", "height"]) {
      root.querySelector("#" + key).addEventListener("change", event => {
        const value = event.target.value;
        if (key === "entity" && !value) return;
        if (key === "preview_date" && value && !LiturgicalCalendarCard.validPreviewDate(value)) return;
        if (key === "height" && value && !CSS.supports("height", value)) {
          event.target.setCustomValidity("Enter a valid CSS height");
          event.target.reportValidity();
          return;
        }
        event.target.setCustomValidity("");
        this.change(key, value);
      });
    }
    root.querySelector("#hour_12").addEventListener("change", event => {
      const value = event.target.value;
      this.change("hour_12", value === "auto" ? undefined : value === "12");
    });
    for (const key of ["show_artwork", "show_credit", "show_picker", "show_tomorrow"]) {
      root.querySelector("#" + key).addEventListener("change", event => this.change(key, event.target.checked));
    }
    root.querySelector("#clear_preview").addEventListener("click", () => {
      root.querySelector("#preview_date").value = "";
      this.change("preview_date", undefined);
    });
  }
}
if (!customElements.get("liturgical-calendar-card-editor")) {
  customElements.define("liturgical-calendar-card-editor", LiturgicalCalendarCardEditor);
}

if (!customElements.get("liturgical-calendar-card")) {
  customElements.define("liturgical-calendar-card", LiturgicalCalendarCard);
}
window.customCards = window.customCards || [];
window.customCards.push({ type:"liturgical-calendar-card", preview:true, name:"Liturgical Calendar",
  description:"A centered liturgical clock with locally served historical artwork." });

// Small cards use the same sensor and artwork metadata as the clock.
class LiturgicalDayCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode:"open"});
  }

  static getStubConfig(hass) {
    return {entity:LiturgicalCalendarCard.getStubConfig(hass).entity, layout:"compact"};
  }

  static getConfigElement() {
    return document.createElement("liturgical-small-card-editor");
  }

  setConfig(config) {
    if (config.entity && !/^sensor\.[a-z0-9_]+$/.test(config.entity)) throw new Error("Select a Liturgical Calendar sensor");
    if (config.layout && !["compact","season","artwork"].includes(config.layout))
      throw new Error("Layout must be compact, season, or artwork");
    this.config = {...config};
    this.render();
  }

  set hass(hass) { this._hass = hass; this.update(); }
  getCardSize() { return this.config?.layout === "artwork" ? 4 : 1; }

  render() {
    this.shadowRoot.innerHTML = `
      <style>
        :host { display:block; }
        ha-card { overflow:hidden; padding:14px 16px; border-left:4px solid var(--lit-color, var(--primary-color)); }
        .row { display:flex; align-items:center; gap:12px; }
        .copy { min-width:0; flex:1; }
        .label { color:var(--secondary-text-color); font-size:.8rem; font-weight:600; }
        .title { color:var(--primary-text-color); font-size:1.15rem; font-weight:600; line-height:1.25; overflow-wrap:anywhere; }
        .season { color:var(--secondary-text-color); font-size:.9rem; margin-top:3px; }
        .art { width:70px; height:70px; object-fit:contain; flex:none; }
        .artwork .art { width:100%; height:180px; margin-bottom:8px; }
        .season-only .title { color:var(--lit-color); }
        .source { display:block; margin-top:5px; color:var(--secondary-text-color); font-size:.75rem; }
        [hidden] { display:none !important; }
      </style>
      <ha-card><div class="row"><img class="art" hidden alt=""><div class="copy">
        <div class="label"></div><div class="title"></div><div class="season"></div>
        <a class="source" hidden target="_blank" rel="noopener noreferrer"></a>
      </div></div></ha-card>`;
    this.update();
  }

  update() {
    const card = this.shadowRoot.querySelector("ha-card");
    if (!card || !this.config) return;
    const state = liturgicalCardState(this);
    const a = state?.attributes || {};
    const layout = this.config.layout || "compact";
    const colors = {white:"#b99443",gold:"#b99443",red:"#c94747",purple:"#9065ba",
      violet:"#9065ba",rose:"#c96f93",green:"#468851",black:"#777777"};
    const seasonColors = {ADVENT:"#9065ba", LENT:"#9065ba", CHRISTMAS:"#b99443",
      EASTER:"#b99443", EASTER_TRIDUUM:"#b45f58", ORDINARY_TIME:"#468851"};
    const color = layout === "season" ? seasonColors[a.season] :
      (a.colors || []).map(c => colors[String(c).toLowerCase()]).find(Boolean);
    if (color) card.style.setProperty("--lit-color", color);
    else card.style.removeProperty("--lit-color");
    card.className = layout === "artwork" ? "artwork" : layout === "season" ? "season-only" : "";
    const root = this.shadowRoot;
    root.querySelector(".label").textContent = layout === "season" ? "Liturgical season" : (a.rank_label || "Liturgical day");
    root.querySelector(".title").textContent = layout === "season" ? (a.season_label || "Unavailable") :
      (a.display_title || state?.state || "Unavailable");
    const season = root.querySelector(".season");
    season.textContent = a.season_label || "";
    season.hidden = layout === "season";
    const image = root.querySelector(".art");
    const show = layout === "artwork" && !!a.artwork?.url;
    image.hidden = !show;
    if (show && image.getAttribute("src") !== a.artwork.url) image.src = a.artwork.url;
    image.alt = show ? (a.artwork.title || "") : "";
    image.title = show ? [a.artwork.title, a.artwork.artist].filter(Boolean).join(" · ") : "";
    const source = root.querySelector(".source");
    source.hidden = true;
    if (show && a.artwork.source) {
      try {
        const url = new URL(a.artwork.source, window.location.origin);
        if (url.protocol === "https:") {
          source.href = url.href;
          source.textContent = [a.artwork.match === "thematic" ? "Illustration" : "",
            a.artwork.title, a.artwork.artist].filter(Boolean).join(" · ");
          source.hidden = false;
        }
      } catch { /* Omit invalid source links. */ }
    }
    const row = root.querySelector(".row");
    row.style.flexDirection = layout === "artwork" ? "column" : "row";
    row.style.alignItems = layout === "artwork" ? "stretch" : "center";
  }
}

class LiturgicalSmallCardEditor extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); }
  setConfig(config) { this.config = {...config}; this.render(); }
  set hass(hass) { const first = !this._hass; this._hass = hass; if (first) this.render(); }
  render() {
    if (!this.config) return;
    this.shadowRoot.innerHTML = `
      <style>label{display:grid;gap:5px;margin:12px 0}select{padding:8px;font:inherit;color:inherit;background:var(--card-background-color,transparent);border:1px solid var(--divider-color);border-radius:6px}</style>
      <label>Today sensor<select id="entity"></select></label>
      <label>Layout<select id="layout"><option value="compact">Compact</option><option value="season">Season</option><option value="artwork">Artwork</option></select></label>`;
    const select = this.shadowRoot.querySelector("#entity");
    const states = Object.entries(this._hass?.states || {}).filter(([id,s]) =>
      id.startsWith("sensor.") && s.attributes?.calendar_kind !== undefined);
    if (this.config.entity && !states.some(([id]) => id === this.config.entity))
      select.add(new Option(this.config.entity, this.config.entity));
    for (const [id,s] of states) select.add(new Option(s.attributes.friendly_name || id, id));
    select.value = this.config.entity || "";
    this.shadowRoot.querySelector("#layout").value = this.config.layout || "compact";
    for (const key of ["entity","layout"]) this.shadowRoot.querySelector("#" + key).onchange = e => {
      this.config = {...this.config, [key]:e.target.value};
      this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:true,composed:true}));
    };
  }
}

// Entity-only editor shared by cards that do not use the day-card layout options.
class LiturgicalEntityCardEditor extends LiturgicalSmallCardEditor {
  render() {
    super.render();
    const layout = this.shadowRoot.querySelector("#layout");
    if (layout) layout.parentElement.style.display = "none";
  }
}
if (!customElements.get("liturgical-entity-card-editor"))
  customElements.define("liturgical-entity-card-editor", LiturgicalEntityCardEditor);

// An interactive preview that does not change the live Today entity.
class LiturgicalCalendarPreviewCard extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); }
  static getStubConfig(hass) { return {...LiturgicalCalendarCard.getStubConfig(hass), hour_12:false, artwork_layout:"faded"}; }
  static getConfigElement() { return document.createElement("liturgical-calendar-card-editor"); }
  setConfig(config) {
    if (config.entity && !/^sensor\.[a-z0-9_]+$/.test(config.entity)) throw new Error("Select a Liturgical Calendar sensor");
    this.config = {...config};
    this.shadowRoot.innerHTML = `
      <style>
        :host{display:block} .controls{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px}
        label{font:500 1rem system-ui,sans-serif;color:var(--primary-text-color)}
        input,button{font:inherit;color:var(--primary-text-color);background:var(--card-background-color,transparent);
          border:1px solid var(--divider-color);border-radius:6px;padding:7px}
        button{cursor:pointer}
      </style>
      <ha-card class="controls"><label>Preview date <input type="date" min="0001-01-01" max="9998-12-31"></label>
        <button type="button">Today</button></ha-card><div class="output"></div>`;
    this.input = this.shadowRoot.querySelector("input");
    this.input.value = config.preview_date || "";
    this.input.disabled = !config.entity;
    this.input.title = config.entity ? "" : "Select a Today sensor to preview another date";
    this.input.onchange = () => this.updateCard();
    this.shadowRoot.querySelector("button").onclick = () => { this.input.value = ""; this.updateCard(); };
    this.updateCard();
  }
  set hass(hass) { this._hass = hass; if (this.child) this.child.hass = hass; }
  getCardSize() { return 6; }
  updateCard() {
    const date = this.input.value;
    if (date && !LiturgicalCalendarCard.validPreviewDate(date)) return;
    const config = {...this.config};
    delete config.type;
    delete config.preview_date;
    if (date) config.preview_date = date;
    if (!this.child) {
      this.child = document.createElement("liturgical-calendar-card");
      this.shadowRoot.querySelector(".output").append(this.child);
    }
    this.child.setConfig(config);
    if (this._hass) this.child.hass = this._hass;
  }
}

for (const [name, cls] of [
  ["liturgical-day-card", LiturgicalDayCard],
  ["liturgical-small-card-editor", LiturgicalSmallCardEditor],
  ["liturgical-calendar-preview-card", LiturgicalCalendarPreviewCard]
]) if (!customElements.get(name)) customElements.define(name, cls);
window.customCards.push(
  {type:"liturgical-day-card", preview:true, name:"Liturgical Day", description:"Compact, season, or artwork card."},
  {type:"liturgical-calendar-preview-card", preview:true, name:"Liturgical Calendar Preview", description:"Choose a date to preview the full clock."}
);

// References only. The source's scripture text is never displayed or stored here.
class LiturgicalReadingsCard extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); }
  static getStubConfig(hass) {
    const entity = Object.keys(hass?.states || {}).find(id => {
      const a = hass.states[id].attributes || {};
      return id.startsWith("sensor.") && a.calendar_kind !== undefined &&
        (a.gospel || Object.values(a.readings || {}).some(Boolean));
    });
    return entity ? {entity} : {};
  }
  static getConfigElement() { return document.createElement("liturgical-entity-card-editor"); }
  setConfig(config) {
    if (config.entity && !/^sensor\.[a-z0-9_]+$/.test(config.entity)) throw new Error("Select a Liturgical Calendar sensor");
    this.config = {...config};
    this._signature = null;
    this.render();
  }
  set hass(hass) { this._hass = hass; this.update(); }
  getCardSize() { return 4; }
  render() {
    this.shadowRoot.innerHTML = `<style>
      :host{display:block} ha-card{padding:18px;border-inline-start:4px solid var(--lit-accent,var(--primary-color))}
      .heading{display:flex;align-items:center;gap:10px;color:var(--lit-accent,var(--primary-color))}
      .heading ha-icon{--mdc-icon-size:22px} h2{font-size:1.15rem;margin:0;color:var(--primary-text-color)}
      .subtitle{font-size:1rem;font-weight:500;margin:5px 0 14px;color:var(--secondary-text-color)}
      .reading{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.5fr);gap:12px;
        padding:10px 0;border-top:1px solid var(--divider-color);align-items:baseline}
      .label{color:var(--secondary-text-color)} .ref{text-align:right;font-weight:600;overflow-wrap:anywhere}
      a{display:inline-block;margin:12px 12px 0 0;color:var(--primary-color);font-size:.9rem}
      .list:empty{display:none} [hidden]{display:none!important}
    </style><ha-card><div class="heading"><ha-icon icon="mdi:book-open-page-variant"></ha-icon><h2>Daily Mass readings</h2></div>
    <div class="subtitle"></div><div class="list"></div>
    <a class="usccb" hidden href="https://bible.usccb.org/" target="_blank" rel="noopener noreferrer">USCCB daily readings ↗</a>
    <a class="source" hidden target="_blank" rel="noopener noreferrer">Reading data source ↗</a></ha-card>`;
    this.update();
  }
  update() {
    if (!this.config) return;
    const state = liturgicalCardState(this);
    const a = state?.attributes || {};
    const root = this.shadowRoot;
    const subtitle = root.querySelector(".subtitle");
    if (!subtitle) return;
    subtitle.textContent = (a.display_title || state?.state || "") + (!this.config.entity ? " · Example" : "");
    const palette = {white:"#b99443",gold:"#b99443",red:"#c94747",purple:"#9065ba",
      violet:"#9065ba",rose:"#c96f93",green:"#468851",black:"#777777"};
    const accent = (Array.isArray(a.colors) ? a.colors : [])
      .map(color => palette[String(color).toLowerCase()]).find(Boolean);
    const surface = root.querySelector("ha-card");
    if (accent) surface.style.setProperty("--lit-accent", accent);
    else surface.style.removeProperty("--lit-accent");
    const readings = {...(a.readings || {})};
    if (!readings.gospel && a.gospel) readings.gospel = a.gospel;
    const signature = JSON.stringify([subtitle.textContent, readings, a.calendar_kind, a.calendar_id, a.date, a.readings_source, this.config.usccb_link]);
    if (this._signature === signature) return;
    this._signature = signature;
    const list = root.querySelector(".list");
    list.replaceChildren();
    const labels = [["first_reading","First reading"],["responsorial_psalm","Psalm"],
      ["second_reading","Second reading"],["gospel_acclamation","Gospel acclamation"],["gospel","Gospel"]];
    for (const [key,label] of labels) {
      if (!readings[key]) continue;
      const row = document.createElement("div"); row.className = "reading";
      const name = document.createElement("span"); name.className = "label"; name.textContent = label;
      const ref = document.createElement("span"); ref.className = "ref"; ref.textContent = readings[key];
      row.append(name, ref); list.append(row);
    }
    if (!list.childElementCount) list.textContent = "No reading references available for this celebration.";
    const usccb = root.querySelector(".usccb");
    usccb.hidden = !(this.config.usccb_link ?? (a.calendar_kind === "nation" && a.calendar_id === "US"));
    const date = typeof a.date === "string" && LiturgicalCalendarCard.validPreviewDate(a.date) ? a.date : null;
    usccb.href = date ? "https://bible.usccb.org/bible/readings/" +
      date.slice(5,7) + date.slice(8,10) + date.slice(2,4) + ".cfm" : "https://bible.usccb.org/";
    const source = root.querySelector(".source");
    source.hidden = true;
    source.removeAttribute("href");
    try {
      const url = new URL(a.readings_source);
      if (url.protocol === "https:") {
        source.href = url.href;
        source.hidden = false;
      }
    } catch { /* No external source supplied. */ }
  }
}
if (!customElements.get("liturgical-readings-card")) customElements.define("liturgical-readings-card", LiturgicalReadingsCard);
window.customCards.push({type:"liturgical-readings-card", preview:true, name:"Liturgical Readings", description:"Daily Mass reading references."});

// Optional Dynamic Entity Card presentation, with a built-in fallback.
class LiturgicalDynamicCard extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); }
  static getStubConfig(hass) { return {...LiturgicalCalendarCard.getStubConfig(hass), layout:"hero"}; }
  static getConfigElement() { return document.createElement("liturgical-dynamic-card-editor"); }
  setConfig(config) {
    if (config.entity && !/^sensor\.[a-z0-9_]+$/.test(config.entity))
      throw new Error("A Liturgical Calendar Today sensor is required");
    if (config.layout && !["hero", "compact"].includes(config.layout))
      throw new Error("Layout must be hero or compact");
    this.config = {...config};
    this.render();
    if (!this._waiting && !customElements.get("dynamic-entity-card")) {
      this._waiting = true;
      customElements.whenDefined("dynamic-entity-card").then(() => {
        if (this.isConnected && this.config) this.render();
      });
    }
  }
  set hass(hass) {
    this._hass = hass;
    if (this.child) this.child.hass = hass;
    this.updateArtwork();
  }
  updateArtwork() {
    const image = this._artImage;
    if (!image) return;
    const art = liturgicalCardState(this)?.attributes?.artwork;
    const url = art?.url;
    this._artPanel.hidden = !url;
    if (url && image.getAttribute("src") !== url) image.src = url;
    image.alt = url ? (art.title || "Liturgical artwork") : "";
  }
  getCardSize() { return this.config?.layout === "compact" ? 2 : 4; }
  render() {
    if (!this.config) return;
    const entity = this.config.entity;
    const compact = this.config.layout === "compact";
    const dynamic = !!entity && !!customElements.get("dynamic-entity-card");
    const child = document.createElement(dynamic ? "dynamic-entity-card" : "liturgical-day-card");
    this._artImage = null;
    this._artPanel = null;
    if (dynamic) {
      // Entity IDs are validated above before inclusion in a template.
      child.setConfig({
        type:"custom:dynamic-entity-card", entity, layout:"compact",
        background_color:"#30261e",
        default:{font_family:"Georgia, serif", text_color:"#f4e6c9"},
        content_items:[
          {text:"LITURGICAL CALENDAR", font_family:"monospace", font_size:"10pt", text_color:"#e4b96c", bold:true},
          {entity, font_size:"19pt", bold:true},
          {template:`{{ state_attr('${entity}', 'rank_label') or '' }}`, icon:"mdi:star-four-points", text_color:"#e4b96c"}
        ],
        ticker:{template:`{{ state_attr('${entity}', 'season_label') or 'Liturgical day' }}`,
          icon:"mdi:book-cross", background_color:"#644623", text_color:"#ffe5ae"}
      });
    } else {
      child.setConfig({entity, layout:compact ? "compact" : "artwork"});
    }
    this.child = child;
    if (this._hass) child.hass = this._hass;
    if (dynamic && !compact) {
      // Preserve the entire painting. Dynamic Entity Card's hero uses cover,
      // which cuts off faces in tall works when placed in a wide card.
      const style = document.createElement("style");
      style.textContent = `:host{display:block} .shell{overflow:hidden;background:#30261e}
        .painting{background:#30261e;display:flex;justify-content:center;align-items:center}
        .painting img{display:block;width:100%;height:clamp(140px, 40vw, 280px);object-fit:contain;object-position:center}
        .painting[hidden]{display:none} dynamic-entity-card{--ha-card-border-width:0px;--ha-card-border-radius:0px;--ha-card-box-shadow:none}`;
      const shell = document.createElement("ha-card");
      shell.className = "shell";
      this._artPanel = document.createElement("div");
      this._artPanel.className = "painting";
      this._artImage = document.createElement("img");
      this._artPanel.append(this._artImage);
      shell.append(this._artPanel, child);
      this.shadowRoot.replaceChildren(style, shell);
      this.updateArtwork();
    } else {
      this.shadowRoot.replaceChildren(child);
    }
  }
}
class LiturgicalDynamicCardEditor extends LiturgicalSmallCardEditor {
  render() {
    super.render();
    const layout = this.shadowRoot.querySelector("#layout");
    if (!layout) return;
    layout.innerHTML = '<option value="hero">Artwork</option><option value="compact">Compact</option>';
    layout.value = this.config.layout || "hero";
  }
}
if (!customElements.get("liturgical-dynamic-card-editor"))
  customElements.define("liturgical-dynamic-card-editor", LiturgicalDynamicCardEditor);
if (!customElements.get("liturgical-dynamic-card")) customElements.define("liturgical-dynamic-card", LiturgicalDynamicCard);
window.customCards.push({type:"liturgical-dynamic-card", preview:true, name:"Liturgical Dynamic Card",
  description:"Uses Dynamic Entity Card when installed, with a built-in fallback."});
