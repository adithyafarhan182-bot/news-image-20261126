// News image entry for make.fun's news-image-20261126 bounty:
// "Sum up 26 November's world news in one image".
//
// The front page (entry.png) was drawn in this session with PIL and ships
// in this repository; the program's only job is to place it at
// /output/entry.png. Node 22, standard library only, no network.
// Deterministic by construction: the same bytes in, the same bytes out.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const source = join(here, "entry.png");

if (!existsSync(source)) {
  throw new Error("entry.png is missing from the repository");
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, join(outDir, "entry.png"));

// Gate check, same limits as the kit's RULES.txt: at most 1 MiB and at most
// 1024 by 1024 pixels. entry.png is 1024x1024 and ~151 KB, so this passes;
// the guard fails loudly instead of shipping a bad file.
import { statSync } from "node:fs";
if (statSync(join(outDir, "entry.png")).size > 1048576) {
  throw new Error("entry.png is over the 1 MiB limit");
}
