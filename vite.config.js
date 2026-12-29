import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";

// The build is one self-contained HTML file, so it opens with a double-click.
export default defineConfig({
  base: "./",
  plugins: [react(), viteSingleFile()],
  build: { chunkSizeWarningLimit: 20000 },
});
