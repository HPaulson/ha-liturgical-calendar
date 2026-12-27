/* Optional, explicitly configured dashboard swipe navigation for Home Assistant. */
const swipeDirection = (dx, dy) => {
  if (Math.abs(dx) < 80 || Math.abs(dx) < 1.8 * Math.abs(dy)) return null;
  return dx < 0 ? "left" : "right";
};

const isInteractive = (path) => path.some((node) =>
  node?.matches?.("button, a, input, select, textarea, ha-slider, ha-switch, " +
    "ha-icon-button, mwc-button, [role=button], [contenteditable=true], " +
    "video, audio, .no-dashboard-swipe"));

const validDashboardPath = (path) =>
  typeof path === "string" && /^\/[A-Za-z0-9_-]+\/[A-Za-z0-9_-]+\/?$/.test(path);

class DashboardSwipeNavigation extends HTMLElement {
  setConfig(config) {
    if (!validDashboardPath(config.path) ||
        (config.left && !validDashboardPath(config.left)) ||
        (config.right && !validDashboardPath(config.right)) ||
        (!config.left && !config.right)) {
      throw new Error("Provide a dashboard view path and at least one left or right destination");
    }
    this.config = { ...config };
    this.style.display = "none";
  }

  getCardSize() { return 0; }

  connectedCallback() {
    if (this.listening) return;
    this.listening = true;
    this.start = (event) => {
      this.gesture = null;
      if (!this.config || !this.onView() || event.touches.length !== 1 ||
          isInteractive(event.composedPath())) return;
      const touch = event.touches[0];
      this.gesture = { x: touch.clientX, y: touch.clientY, time: Date.now() };
    };
    this.end = (event) => {
      const gesture = this.gesture;
      this.gesture = null;
      if (!gesture || !this.onView() || event.touches.length ||
          event.changedTouches.length !== 1 || Date.now() - gesture.time > 1200) return;
      const touch = event.changedTouches[0];
      const direction = swipeDirection(touch.clientX - gesture.x, touch.clientY - gesture.y);
      const destination = direction && this.config[direction];
      if (!destination || destination.replace(/\/$/, "") === location.pathname.replace(/\/$/, "")) return;
      history.pushState(null, "", destination);
      window.dispatchEvent(new Event("location-changed", { bubbles: true, composed: true }));
    };
    this.cancel = () => { this.gesture = null; };
    document.addEventListener("touchstart", this.start, { passive: true, capture: true });
    document.addEventListener("touchend", this.end, { passive: true, capture: true });
    document.addEventListener("touchcancel", this.cancel, { passive: true, capture: true });
  }

  onView() {
    return location.pathname.replace(/\/$/, "") === this.config.path.replace(/\/$/, "");
  }

  disconnectedCallback() {
    if (!this.listening) return;
    document.removeEventListener("touchstart", this.start, true);
    document.removeEventListener("touchend", this.end, true);
    document.removeEventListener("touchcancel", this.cancel, true);
    this.gesture = null;
    this.listening = false;
  }
}

if (!customElements.get("liturgical-swipe-navigation")) {
  customElements.define("liturgical-swipe-navigation", DashboardSwipeNavigation);
}
