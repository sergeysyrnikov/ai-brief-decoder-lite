import { defineConfig } from "wxt";

export default defineConfig({
  srcDir: "src",
  manifest: {
    name: "AI Brief Decoder Lite",
    description: "Decode client briefs into structured project insights",
    permissions: ["clipboardWrite"],
    host_permissions: ["http://localhost:8001/*"],
  },
});
