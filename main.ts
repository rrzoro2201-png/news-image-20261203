// Entry for make.fun news-image-20261203.
// Copies the pre-rendered one-image newspaper to /output/entry.png.
// Node 22, standard library only; no network, deterministic.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));

// The newspaper image is rendered offline by render.py (Pillow) from the
// 3D-render illustrations in assets/ and committed as entry.png; this
// entrypoint only delivers that exact file to the grader, unchanged.
