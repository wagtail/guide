import { defineConfig } from '@playwright/test';

export default defineConfig({
  testMatch: 'capture.spec.ts',
  workers: 1,
  outputDir: './results',
  reporter: [['list'], ['html', { outputFolder: './report', open: 'never' }]],
  snapshotPathTemplate: '{testDir}/reference/{arg}{ext}',
  updateSnapshots: 'none',
  use: {
    baseURL: process.env.BAKERYDEMO_URL ?? 'http://127.0.0.1:8000',
    viewport: { width: 1280, height: 800 },
    colorScheme: 'light',
    reducedMotion: 'reduce',
    timezoneId: 'UTC',
    locale: 'en-GB',
    actionTimeout: 10000,
  },
});
