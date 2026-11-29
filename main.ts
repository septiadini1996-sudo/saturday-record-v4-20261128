// The Saturday Record, fourth edition — entry program for make.fun's
// news-image-20261128.
//
// The page itself is entry.png, drawn by tools/render.py from the wire
// copy in tools/wirecopy.py and committed beside this file. This program
// delivers those exact bytes to the grader: it copies entry.png into the
// output directory, then reads the copy back and checks it against the
// gate's shape — a whole PNG, at most 1 MiB, at most 1024 by 1024
// pixels — warning on stderr about anything that strays, so a problem
// shows in a local run before it can reach a submission.
//
// Run it the way the grader does, with the output directory standing in:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

copyFileSync(source, target);

// --- guardian checks on the delivered bytes ------------------------------

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

const bytes = readFileSync(target);
const warnings: string[] = [];

if (bytes.length > MAX_BYTES) {
  warnings.push(`entry.png is ${bytes.length} bytes, past the ${MAX_BYTES}-byte cap`);
}

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = bytes.length >= 8 && PNG_SIGNATURE.every((v, i) => bytes[i] === v);
if (!isPng) {
  warnings.push('entry.png does not start with the PNG signature');
} else {
  // Walk the chunks: the header must describe the image the gate allows,
  // and the file must run whole through to its IEND chunk.
  let at = 8;
  let sawIend = false;
  while (at + 8 <= bytes.length) {
    const length = bytes.readUInt32BE(at);
    const type = bytes.toString('ascii', at + 4, at + 8);
    if (type === 'IHDR' && length >= 13) {
      const w = bytes.readUInt32BE(at + 8);
      const h = bytes.readUInt32BE(at + 12);
      if (w > MAX_SIDE || h > MAX_SIDE) {
        warnings.push(`entry.png is ${w}x${h} pixels, past the ${MAX_SIDE}x${MAX_SIDE} cap`);
      }
    }
    if (type === 'IEND') {
      sawIend = true;
      break;
    }
    at += 12 + length; // length field + type + data + CRC
  }
  if (!sawIend) {
    warnings.push('entry.png ends before its IEND chunk — not a whole PNG');
  }
}

for (const warning of warnings) console.error(`main.ts: ${warning}`);
