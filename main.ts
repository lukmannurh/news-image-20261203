// news-image-20261203 entry (Node 22, standard library only).
//
// The entry image is entry.png beside this file: a one-page newspaper
// front page drawn programmatically (see draw_news.py) summing up the
// world news of Thursday 3 December 2026. This program copies it to
// /output/entry.png and validates it against the gate limits first:
// a whole PNG, at most 1 MiB and at most 1024 by 1024 pixels.
// Any violation fails loudly (exit 1) instead of submitting bad bytes.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = join(fileURLToPath(new URL('.', import.meta.url)), 'entry.png');
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const DEST = join(OUT_DIR, 'entry.png');

const MAX_BYTES = 1_048_576;
const MAX_WIDTH = 1024;
const MAX_HEIGHT = 1024;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

if (!existsSync(SRC)) fail(`entry.png is missing next to main.ts (${SRC})`);

const buf = readFileSync(SRC);
if (buf.length > MAX_BYTES) {
  fail(`entry.png is ${buf.length.toLocaleString('en-US')} bytes (max ${MAX_BYTES.toLocaleString('en-US')})`);
}

// PNG signature + IHDR dimensions (bytes 16-23, big-endian).
const PNG_SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (buf.length < 24 || !PNG_SIG.every((v, i) => buf[i] === v)) {
  fail('entry.png is not a PNG (bad signature)');
}
if (buf.toString('ascii', 12, 16) !== 'IHDR') fail('entry.png has no IHDR chunk');
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > MAX_WIDTH || height > MAX_HEIGHT) {
  fail(`entry.png is ${width}x${height} pixels (max ${MAX_WIDTH}x${MAX_HEIGHT})`);
}
if (width < 1 || height < 1) fail(`entry.png is ${width}x${height} pixels (min 1x1)`);

copyFileSync(SRC, DEST);
console.log(`main.ts: copied entry.png (${buf.length} bytes, ${width}x${height}) to ${DEST}`);
