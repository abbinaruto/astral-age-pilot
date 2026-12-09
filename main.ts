// Astral Age pilot entry for u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.
// The program hands in the sheet of stills of the pilot video: it copies
// keyframes.jpg (8 stills of video.mp4, made with the kit's exact ffmpeg
// commands) to /output/entry.png and prints that path.
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const sheet = join(here, "keyframes.jpg");

// Gate self-check: the sheet must exist and stay under the 1 MiB gate
// (1004x886 JPEG, 8 stills in time order, 4 across and 2 down).
const size = statSync(sheet).size;
if (size > 1_048_576) {
  throw new Error(`keyframes.jpg is ${size} bytes, over the 1 MiB gate`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const out = join(outDir, "entry.png");
copyFileSync(sheet, out);
console.log(out);
