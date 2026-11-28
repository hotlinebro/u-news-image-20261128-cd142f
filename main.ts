// news-image-20261128 entry (Node 22, standard library only).
// The image is entry.png beside this file, drawn by draw.py from the verified
// news of Saturday 28 November 2026. This program copies it to the output
// directory and reports on stderr if it breaks the gate's picture limits.
// The gate itself still checks the whole file; passing here is no promise.
//
// Local run:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const SOURCE = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const DEST = join(OUT_DIR, 'entry.png');

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SOURCE, DEST);

// The copy must be complete: the destination has to exist and match the
// source byte for byte in size, or the run has failed and should say so.
const copied = statSync(DEST);
if (copied.size !== statSync(SOURCE).size) {
  throw new Error(`main.ts: copied entry.png is ${copied.size} bytes, source is ${statSync(SOURCE).size}`);
}

// Gate limits (RULES.txt): at most 1 MiB, at most 1024x1024 pixels, PNG or JPEG.
const LIMITS = { maxBytes: 1048576, maxWidth: 1024, maxHeight: 1024 };

for (const line of pictureProblems(SOURCE, LIMITS)) console.error(line);

/** One line per gate limit the picture at `file` breaks, or none. */
function pictureProblems(file: URL, limits: typeof LIMITS): string[] {
  const fd = openSync(file, 'r');
  let bytes: number;
  let head: Buffer;
  try {
    bytes = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(bytes, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const name = file.pathname.slice(file.pathname.lastIndexOf('/') + 1);
  const size = pictureSize(head);
  const problems: string[] = [];
  if (bytes > limits.maxBytes) {
    problems.push(`${name} is ${bytes.toLocaleString('en-US')} bytes (max ${limits.maxBytes.toLocaleString('en-US')})`);
  }
  if (size === null) {
    problems.push(`${name} is neither a PNG nor a JPEG whose size can be read`);
  } else if (size.width > limits.maxWidth || size.height > limits.maxHeight) {
    problems.push(`${name} is ${size.width}x${size.height} pixels (max ${limits.maxWidth}x${limits.maxHeight})`);
  } else if (size.width < 1 || size.height < 1) {
    problems.push(`${name} is ${size.width}x${size.height} pixels (min 1x1)`);
  }
  if (problems.length === 0) return [];
  return [`main.ts: copied ${name} but the gate refuses it:`, ...problems.map((p) => `  ${p}`)];
}

/** Width and height from a PNG IHDR or a JPEG frame header, or null. */
function pictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number =>
    ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngSig.every((v, i) => b[i] === v) &&
      String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: u16(at + 7), height: u16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
