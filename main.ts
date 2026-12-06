// News image, Sunday 6 December 2026 — "The Sunday Gazette".
//
// Grader entrypoint. The image is rendered ahead of time by render.py
// (PIL, run locally) and shipped beside this file as entry.png; this
// program only copies it into the grader's output directory.
// Node stdlib only, no network, deterministic: the same bytes every run.
//
// The output directory itself is never removed — in the grader sandbox
// /output is a mount the program cannot delete — only its contents are
// cleared before the copy lands.

import { copyFileSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");

// Gate limits from the competition rules: at most 1 MiB, at most 1024x1024.
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function jpegSize(buf: Buffer): { width: number; height: number } | null {
  // Walk the JPEG segments to the first frame header (SOF0..SOF15).
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8 || buf[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 < buf.length && buf[at] === 0xff) {
    const marker = buf[at + 1]!;
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2;
    } else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { height: (buf[at + 5]! << 8) | buf[at + 6]!, width: (buf[at + 7]! << 8) | buf[at + 8]! };
    } else if (marker === 0xd9 || marker === 0xda) {
      return null;
    } else {
      at += 2 + ((buf[at + 2]! << 8) | buf[at + 3]!);
    }
  }
  return null;
}

const bytes = readFileSync(src);
const size = jpegSize(bytes);
if (size === null) {
  console.error("entry.png is not a readable JPEG");
  process.exit(1);
}
if (bytes.length > MAX_BYTES) {
  console.error(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
  process.exit(1);
}
if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  console.error(`entry.png is ${size.width}x${size.height} (max ${MAX_SIDE}x${MAX_SIDE})`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
for (const name of readdirSync(outDir)) {
  rmSync(join(outDir, name), { recursive: true, force: true });
}
copyFileSync(src, join(outDir, "entry.png"));
const written = statSync(join(outDir, "entry.png"));
console.log(`wrote entry.png (${written.size} bytes, ${size.width}x${size.height}) to ${outDir}`);
