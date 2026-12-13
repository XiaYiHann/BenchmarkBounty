import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as esbuild from "esbuild";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const entryFile = path.join(__dirname, "src", "main.tsx");
const cssFile = path.join(__dirname, "src", "styles.css");
const outFile = path.join(__dirname, "Benchmark-Bounty.html");

const jsBuild = await esbuild.build({
  entryPoints: [entryFile],
  bundle: true,
  write: false,
  format: "iife",
  platform: "browser",
  target: ["es2020"],
  jsx: "automatic",
  minify: true,
  sourcemap: false,
  define: {
    "process.env.NODE_ENV": '"production"',
    "process.env": "{}",
  },
  logLevel: "info",
});

const rawJs = jsBuild.outputFiles[0].text;
const rawCss = fs.readFileSync(cssFile, "utf8");
const cssTransform = await esbuild.transform(rawCss, {
  loader: "css",
  minify: true,
});

const safeCss = cssTransform.code.replace(/<\/style/gi, "<\\/style");
const safeJs = rawJs.replace(/<\/script/gi, "<\\/script");

const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Benchmark Bounty · Who benchmarks the benchmarks?</title>
<style>${safeCss}</style>
</head>
<body>
<div id="root"></div>
<script>${safeJs}</script>
</body>
</html>
`;

// Offline & content hygiene assertions
const forbiddenPatterns = [
  /fonts\.googleapis\.com/i,
  /fonts\.gstatic\.com/i,
  /cdn\.jsdelivr\.net/i,
  /unpkg\.com/i,
  /cdnjs\.cloudflare\.com/i,
  /<link[^>]+href=["']https?:/i,
  /<script[^>]+src=["']https?:/i,
  /MiniMath/i,
  /\.scratch/i,
  /initial-brief/i,
  /仍在运行/,
];

for (const pattern of forbiddenPatterns) {
  if (pattern.test(html)) {
    throw new Error(`Build hygiene check failed: matched ${pattern}`);
  }
}

fs.writeFileSync(outFile, html, "utf8");
const sizeKb = (Buffer.byteLength(html, "utf8") / 1024).toFixed(1);
console.log(`Built ${path.relative(process.cwd(), outFile)} (${sizeKb} KB, single-file offline HTML)`);
