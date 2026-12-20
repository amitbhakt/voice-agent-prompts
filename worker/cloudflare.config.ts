import { bindings, defineConfig } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig({
  worker: {
    name: "voice-agent-prompts-stats",
    entrypoint,
    compatibilityDate: "2026-12-20",
    observability: {
      enabled: true,
      headSamplingRate: 1,
      traces: {
        enabled: true,
      },
    },
    env: {
      ALLOWED_ORIGIN: bindings.text(
        "https://voiceaiprompts.pages.dev,https://amitbhakt.github.io,https://prompts.callbuddy.online"
      ),
      // Public OAuth app ID. GITHUB_CLIENT_SECRET is stored as a Worker secret.
      GITHUB_CLIENT_ID: bindings.text("Iv23lisMVUT765d1ng6m"),
      DB: bindings.d1({
        name: "voice-agent-prompts-stats",
        id: "fc32d22e-0170-4f07-a1f5-39be42160eca",
      }),
    },
  },
});
