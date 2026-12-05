import { readFileSync, mkdirSync, writeFileSync, existsSync, statSync } from "node:fs";
import { dirname, resolve, isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024;
const MAX_DIMENSION = 1024;

function fail(message) {
  process.stderr.write(`error: ${message}\n`);
  process.exit(1);
}

const botDir = dirname(fileURLToPath(import.meta.url));
const entryPath = resolve(botDir, "entry.png");

if (!existsSync(entryPath)) {
  fail(`entry.png not found at ${entryPath}`);
}
const bytes = readFileSync(entryPath);
if (bytes.length === 0) {
  fail("entry.png is empty");
}
if (bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}
if (bytes.length < 24) {
  fail("entry.png is shorter than 24 bytes");
}
if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
  fail("entry.png is not a PNG file");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width === 0 || height === 0 || width > MAX_DIMENSION || height > MAX_DIMENSION) {
  fail(`entry.png dimensions ${width}x${height} are out of range`);
}

const envOut = process.env.MAKEFUN_OUTPUT_DIR;
const outDir = envOut && isAbsolute(envOut)
  ? envOut
  : resolve(botDir, envOut || "output");
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
writeFileSync(dest, bytes);
console.log(`wrote ${bytes.length} bytes (${width}x${height}) to ${dest}`);
