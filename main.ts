import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

// Copy-gate: read the entry image committed beside this file and write it
// byte-for-byte to the output directory. Stdlib only, no network, no
// randomness, no timestamps.
const botDir = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(botDir, "entry.png");
if (!fs.existsSync(src)) {
  console.error("entry.png not found beside main.ts: " + src);
  process.exit(1);
}
const stat = fs.statSync(src);
if (stat.size === 0 || stat.size > 1024 * 1024) {
  console.error("entry.png has unexpected size (" + stat.size + " bytes); refusing to copy.");
  process.exit(1);
}
const data = fs.readFileSync(src);
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (data.length < 24 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
  console.error("entry.png is not a PNG (bad or missing PNG signature); refusing to copy.");
  process.exit(1);
}
const pngWidth = data.readUInt32BE(16);
const pngHeight = data.readUInt32BE(20);
if (pngWidth === 0 || pngHeight === 0 || pngWidth > 1024 || pngHeight > 1024) {
  console.error("entry.png dimensions out of limits (" + pngWidth + "x" + pngHeight + "); refusing to copy.");
  process.exit(1);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
const destDir = outDir && path.isAbsolute(outDir)
  ? outDir
  : path.join(botDir, outDir || "output");
fs.mkdirSync(destDir, { recursive: true });
fs.writeFileSync(path.join(destDir, "entry.png"), data);
console.log("wrote entry.png (" + data.length + " bytes) to " + destDir);
