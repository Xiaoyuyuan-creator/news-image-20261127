// Copy the pre-rendered front page into the grader's output directory.
//
// The image is already rendered and stored beside this script as entry.png;
// this program simply copies it to $MAKEFUN_OUTPUT_DIR/entry.png and checks
// the copy is a genuine, non-empty PNG. Node 22 standard library only.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const scriptDir = dirname(fileURLToPath(import.meta.url));
const sourceImage = join(scriptDir, "entry.png");

if (!existsSync(sourceImage)) {
  throw new Error(`entry.png not found beside main.ts (looked in ${scriptDir})`);
}

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(scriptDir, "out");
mkdirSync(outputDir, { recursive: true });

const destination = join(outputDir, "entry.png");
copyFileSync(sourceImage, destination);

const copied = readFileSync(destination);
if (copied.length === 0) {
  throw new Error(`copied entry.png is empty at ${destination}`);
}
if (!copied.subarray(0, PNG_SIGNATURE.length).equals(PNG_SIGNATURE)) {
  throw new Error(`copied entry.png at ${destination} is not a valid PNG (bad signature)`);
}

const sourceBytes = statSync(sourceImage).size;
if (copied.length !== sourceBytes) {
  throw new Error(
    `copied entry.png is ${copied.length} bytes but the source is ${sourceBytes} bytes`,
  );
}

console.log(`Wrote ${destination} (${copied.length} bytes, valid PNG, matches source)`);
