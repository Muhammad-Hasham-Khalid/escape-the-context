// Puts the pages that the game writes on the screen, and keeps focus, scrolling, title and address right.

const ui = document.getElementById("ui");
const announcer = document.getElementById("announcer");
/** Where the focus goes when its button is gone or cannot be pressed. */
const NEXT_FOCUS = "[data-focus], .card:not(:disabled), .chat";

/** The action of the button that opened the dialog. The focus goes back to it. */
let dialogOpener;

function openDialog() {
  const dialog = ui.querySelector("dialog");
  if (!dialog) return;
  dialog.showModal();
  (dialog.querySelector("[data-focus]") ?? dialog.querySelector("h2")).focus({ preventScroll: true });
}

function scrollChat() {
  const chat = ui.querySelector("[data-scroll=end]");
  if (chat) chat.scrollTop = chat.scrollHeight;
}

/** The browser reads a change here aloud. */
function announce() {
  const words = ui.querySelector("[data-announce]")?.textContent ?? "";
  if (announcer.textContent !== words) announcer.textContent = words;
}

/** Every page is new HTML, so the focus has to be put back by name. */
function restoreFocus(action, isNewPage) {
  if (ui.querySelector("dialog")) return;
  if (isNewPage) return ui.querySelector("h1")?.focus({ preventScroll: true });
  const same = action && [...ui.querySelectorAll("[data-act]:not(:disabled)")].find((element) => element.dataset.act === action);
  (same || ui.querySelector(NEXT_FOCUS))?.focus({ preventScroll: true });
}

/** Shows a page and gives its route. */
export function showPage(html) {
  const oldRoute = ui.querySelector("main")?.dataset.route;
  const hadDialog = ui.querySelector("dialog") !== null;
  const focused = ui.contains(document.activeElement) ? document.activeElement.dataset.act : undefined;
  ui.innerHTML = html;
  if (!hadDialog && ui.querySelector("dialog")) dialogOpener = focused;
  const { route, title } = ui.querySelector("main").dataset;
  document.title = route === "home" ? title : `${title} · Escape the context`;
  openDialog();
  scrollChat();
  announce();
  const isNewPage = oldRoute !== undefined && oldRoute !== route;
  if (isNewPage || hadDialog || focused) restoreFocus(hadDialog ? dialogOpener : focused, isNewPage);
  return route;
}

/** The part of the window that no panel covers, and the size of the maze in it, if there is one. */
export function openView() {
  const view = ui.querySelector("[data-window]");
  return { box: view.getBoundingClientRect(), columns: Number(view.dataset.columns ?? 0), rows: Number(view.dataset.rows ?? 0) };
}

/** Shows in the context bar how much a prompt would cost, while a hand or the focus is on it. */
export function previewCosts() {
  const show = (event) => {
    const cost = event.target.closest?.("[data-cost]")?.dataset.cost ?? 0;
    ui.querySelector(".context")?.style.setProperty("--cost", cost);
  };
  ui.addEventListener("pointerover", show);
  ui.addEventListener("focusin", show);
}
