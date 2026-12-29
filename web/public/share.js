// Makes a picture of a won level. It shows the maze and the result, but never the prompts that won.

/** The shape of a large picture card on social sites, 16 to 9. */
const WIDTH = 1200;
const HEIGHT = 675;
const PANEL_WIDTH = 520;
const MARGIN = 40;
const PANEL_COLOR = "#0d2015";
const TITLE_FONT = "Jersey 15";
const TEXT_FONT = "VT323";

/** Fills the picture with the middle of the scene. */
function drawScene(context, scene, view) {
  const free = WIDTH - PANEL_WIDTH;
  const scale = Math.max(free / view.width, HEIGHT / view.height);
  const width = free / scale;
  const height = HEIGHT / scale;
  const left = view.x + (view.width - width) / 2;
  const top = view.y + (view.height - height) / 2;
  context.imageSmoothingEnabled = false;
  context.drawImage(scene, left, top, width, height, PANEL_WIDTH, 0, free, HEIGHT);
}

function drawWords(context, [gameName, level, result, challenge, footer]) {
  const gameLines = gameName.split(" ").map((words) => ({ words, font: `96px "${TITLE_FONT}"`, color: "#7dffa5", height: 80 }));
  const lines = [
    ...gameLines,
    { words: level, font: `46px "${TEXT_FONT}"`, color: "#ffffff", height: 84 },
    { words: result, font: `40px "${TEXT_FONT}"`, color: "#a9cfb4", height: 46 },
    { words: challenge, font: `40px "${TEXT_FONT}"`, color: "#a9cfb4", height: 46 },
    { words: footer, font: `22px "${TEXT_FONT}"`, color: "#a9cfb4", height: 100 },
  ];
  let baseline = MARGIN;
  for (const { words, font, color, height } of lines) {
    baseline += height;
    context.font = font;
    context.fillStyle = color;
    context.fillText(words, MARGIN, baseline, PANEL_WIDTH - MARGIN * 2);
  }
}

async function drawCard(words, scene, view) {
  await Promise.all([document.fonts.load(`96px "${TITLE_FONT}"`), document.fonts.load(`40px "${TEXT_FONT}"`)]);
  const card = document.createElement("canvas");
  card.width = WIDTH;
  card.height = HEIGHT;
  const context = card.getContext("2d");
  drawScene(context, scene, view);
  context.fillStyle = PANEL_COLOR;
  context.fillRect(0, 0, PANEL_WIDTH, HEIGHT);
  drawWords(context, words);
  const blob = await new Promise((resolve) => card.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("The browser made an empty picture.");
  return new File([blob], "escape-the-context.png", { type: blob.type });
}

function download(file) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = file.name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

/**
 * Opens the share sheet of a phone. A computer saves the picture as a file.
 * `view` is the part of `scene` that shows the maze.
 */
export async function shareWin(words, scene, view) {
  const file = await drawCard(words, scene, view);
  const isTouchDevice = matchMedia("(pointer: coarse)").matches;
  if (!isTouchDevice || !navigator.canShare?.({ files: [file] })) return download(file);
  try {
    await navigator.share({ files: [file] });
  } catch (error) {
    if (error.name !== "AbortError") throw error;
  }
}
