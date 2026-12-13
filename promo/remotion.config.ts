import fs from "node:fs";
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
Config.setPixelFormat("yuv420p");
Config.setCodec("h264");
Config.setCrf(17);
Config.setConcurrency(4);

const defaultMacChrome =
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const browserExecutable =
  process.env.REMOTION_BROWSER_EXECUTABLE ||
  (fs.existsSync(defaultMacChrome) ? defaultMacChrome : undefined);

if (browserExecutable) {
  Config.setBrowserExecutable(browserExecutable);
}
