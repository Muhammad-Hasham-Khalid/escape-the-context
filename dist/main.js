// Connects the browser to the game in escape.wasm: pixels, pages and sounds out, time, presses and keys in.
// All rules, words, drawing and state live in the Blood code.
import { openView, previewCosts, showPage } from "./pages.js";
import { shareWin } from "./share.js";
import { createSound } from "./sound.js";

const SAVE_KEY = "escape-the-context";
/** The size of the scene in its own pixels. A tile has 32 of them. */
const WIDE_VIEW = { width: 960, height: 540 };
const PHONE_VIEW_WIDTH = 480;
const TABLET_VIEW_WIDTH = 640;
const WIDEST_PHONE = 600;
const LARGEST_STEP = 4;
const TILE = 32;
/** Room for the signs of the columns and rows, on both sides of a maze. */
const SIGN_ROOM = 64;
/** Room for one page and for one saved game or press, in bytes. */
const PAGE_ROOM = 65536;
const WORDS_ROOM = 1024;
const DIGIT_KEY = /^[1-8]$/;

const canvas = document.getElementById("scene");
const ui = document.getElementById("ui");

function showProblem(message) {
  const problem = document.getElementById("problem");
  problem.hidden = false;
  problem.textContent = message;
}

/** How many CSS pixels one pixel of the scene gets when nothing special has to fit. */
function usualScale(width, height) {
  if (width >= height) return Math.min(width / WIDE_VIEW.width, height / WIDE_VIEW.height);
  return width / (width < WIDEST_PHONE ? PHONE_VIEW_WIDTH : TABLET_VIEW_WIDTH);
}

/** The largest scale at which the whole maze can be seen. A page without a maze has no limit. */
function mazeScale({ box, columns, rows }) {
  if (!columns) return Infinity;
  return Math.min(box.width / (columns * TILE + SIGN_ROOM), box.height / (rows * TILE + SIGN_ROOM));
}

/** A private window can refuse storage, then the game starts new. */
function loadProgress() {
  try {
    return localStorage.getItem(SAVE_KEY) ?? "";
  } catch (error) {
    console.warn("No saved progress could be read.", error);
    return "";
  }
}

function saveProgress(progress) {
  try {
    localStorage.setItem(SAVE_KEY, progress);
  } catch (error) {
    console.warn("The progress could not be saved.", error);
  }
}

async function loadWasm() {
  const { instance } = await WebAssembly.instantiateStreaming(fetch("escape.wasm"));
  instance.exports.__wasm_call_ctors?.();
  return instance.exports;
}

/** The pictures of the game as RGBA bytes. */
async function loadAtlas() {
  const response = await fetch("atlas.png");
  if (!response.ok) throw new Error(`atlas.png gave status ${response.status}`);
  const image = await createImageBitmap(await response.blob());
  const paper = document.createElement("canvas");
  paper.width = image.width;
  paper.height = image.height;
  const context = paper.getContext("2d", { willReadFrequently: true });
  context.drawImage(image, 0, 0);
  return context.getImageData(0, 0, image.width, image.height).data;
}

/** The calls into the game, with memory and text handled. */
function createGame(wasm, atlas) {
  const pixelCount = wasm.escape_most_pixels();
  const atlasCount = wasm.escape_atlas_pixels();
  if (atlas.length !== atlasCount * 4) throw new Error("atlas.png does not belong to this escape.wasm.");
  // One piece of memory, first for the pictures and then for each frame.
  const pixelAddress = wasm.blood_alloc(pixelCount * 4, 16) >>> 0;
  const pageAddress = wasm.blood_alloc(PAGE_ROOM, 16) >>> 0;
  const wordsAddress = wasm.blood_alloc(WORDS_ROOM, 16) >>> 0;
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();

  /** Writes words into the memory of the game and gives their length. */
  const send = (words) => encoder.encodeInto(words, new Uint8Array(wasm.memory.buffer, wordsAddress, WORDS_ROOM)).written;
  const read = (address, length) => decoder.decode(new Uint8Array(wasm.memory.buffer, address, length));

  const isCalm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const handle = wasm.escape_new(wordsAddress, send(loadProgress()), isCalm);
  if (handle === 0n || pixelAddress === 0 || pageAddress === 0 || wordsAddress === 0) throw new Error("The game could not get enough memory.");
  new Uint8Array(wasm.memory.buffer, pixelAddress, atlas.length).set(atlas);
  wasm.escape_load_atlas(handle, pixelAddress, atlasCount);

  return {
    pixelCount,
    act: (words) => wasm.escape_act(handle, wordsAddress, send(words)),
    visit: (route) => wasm.escape_visit(handle, wordsAddress, send(route)),
    resize: (width, height) => wasm.escape_resize(handle, width, height),
    look: ({ x, y, width, height }) => wasm.escape_window(handle, x, y, width, height),
    nextSound: () => wasm.escape_next_sound(handle),
    pageVersion: () => wasm.escape_page_version(handle),
    page: () => read(pageAddress, wasm.escape_page(handle, pageAddress, PAGE_ROOM)),
    saveVersion: () => wasm.escape_save_version(handle),
    save: () => read(wordsAddress, wasm.escape_save(handle, wordsAddress, WORDS_ROOM)),
    frame(seconds, width, height) {
      wasm.escape_frame(handle, seconds, pixelAddress, width * height);
      // Made again each frame, because the memory can move when it grows.
      return new ImageData(new Uint8ClampedArray(wasm.memory.buffer, pixelAddress, width * height * 4), width, height);
    },
  };
}

/** The scene behind the pages. */
function createScreen(game) {
  const picture = document.createElement("canvas");
  const pictureContext = picture.getContext("2d", { alpha: false });
  const context = canvas.getContext("2d", { alpha: false });
  let scale = 1;

  /** The part of the scene that no panel covers, in pixels of the scene. */
  function view() {
    const { box } = openView();
    const pixels = (length) => Math.round(length / scale);
    return { x: pixels(box.left), y: pixels(box.top), width: pixels(box.width), height: pixels(box.height) };
  }

  /** The scene grows in whole steps first, so its pixels stay sharp, and the browser then fits it smoothly. */
  function fit() {
    const { clientWidth, clientHeight } = document.documentElement;
    const smallestScale = Math.sqrt((clientWidth * clientHeight) / game.pixelCount);
    scale = Math.max(Math.min(usualScale(clientWidth, clientHeight), mazeScale(openView())), smallestScale);
    picture.width = Math.floor(clientWidth / scale);
    picture.height = Math.floor(clientHeight / scale);
    const step = Math.min(Math.max(Math.ceil(scale * devicePixelRatio), 1), LARGEST_STEP);
    canvas.width = picture.width * step;
    canvas.height = picture.height * step;
    canvas.style.width = `${clientWidth}px`;
    canvas.style.height = `${clientHeight}px`;
    game.resize(picture.width, picture.height);
    game.look(view());
  }

  return {
    fit,
    look: () => game.look(view()),
    share: (words) => shareWin(words, picture, view()),
    draw(seconds) {
      pictureContext.putImageData(game.frame(seconds, picture.width, picture.height), 0, 0);
      context.imageSmoothingEnabled = false;
      context.drawImage(picture, 0, 0, canvas.width, canvas.height);
    },
  };
}

/** Keeps the address and the page of the game the same, so that the back button works. */
function showRoute(route, isNewStep) {
  const address = `#${route}`;
  const isSame = location.hash === address || (location.hash === "" && route === "home");
  if (isSame) return;
  if (isNewStep) history.pushState(null, "", address);
  else history.replaceState(null, "", address);
}

function start([wasm, atlas]) {
  const game = createGame(wasm, atlas);
  const screen = createScreen(game);
  const sound = createSound();
  let shownPage = 0;
  let shownRoute;
  let shownSave = game.saveVersion();

  function update(isNewStep) {
    if (game.pageVersion() !== shownPage) {
      shownPage = game.pageVersion();
      const route = showPage(game.page());
      showRoute(route, isNewStep);
      if (route === shownRoute) screen.look();
      else screen.fit();
      shownRoute = route;
    }
    if (game.saveVersion() !== shownSave) {
      shownSave = game.saveVersion();
      saveProgress(game.save());
    }
    for (let number = game.nextSound(); number !== 0; number = game.nextSound()) sound.play(number - 1);
  }

  function act(words) {
    sound.unlock();
    game.act(words);
    update(true);
  }

  function visit() {
    game.visit(location.hash.slice(1));
    update(false);
  }

  function share(button) {
    screen.share(button.dataset.share.split("|")).catch((error) => {
      console.error("The picture could not be made.", error);
      button.textContent = "The picture could not be made";
    });
  }

  ui.addEventListener("click", (event) => {
    const button = event.target.closest("[data-act], [data-share]");
    if (!button) return;
    if (button.dataset.share) share(button);
    else act(button.dataset.act);
  });
  // The Escape key closes a dialog through the game, so that both know about it.
  ui.addEventListener("cancel", (event) => { event.preventDefault(); act("close"); }, true);
  window.addEventListener("keydown", (event) => {
    if (event.repeat || event.ctrlKey || event.metaKey || event.altKey || ui.querySelector("dialog")) return;
    if (DIGIT_KEY.test(event.key)) act(`send:${event.key}`);
    if (event.key.toLowerCase() === "r" && ui.querySelector(".play")) act("new");
  });
  window.addEventListener("hashchange", visit);
  window.addEventListener("resize", screen.fit);
  previewCosts();

  visit();
  document.fonts.ready.then(screen.fit);

  let previous = performance.now();
  function frame(now) {
    screen.draw(Math.max(now - previous, 0) / 1000);
    previous = now;
    update(false);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

Promise.all([loadWasm(), loadAtlas()]).then(start).catch((error) => {
  console.error(error);
  showProblem("The game could not start. Load the page again, or try a newer browser.");
});
