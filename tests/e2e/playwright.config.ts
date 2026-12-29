import { defineConfig, devices } from '@playwright/test';
import { proxyLaunchOptions } from './proxy';

// Override with TVBO_BASE_URL when pointing at another instance.
const BASE_URL = process.env.TVBO_BASE_URL || 'http://localhost:8169';

export default defineConfig({
  testDir: './specs',
  // Seed the docs fixture user + a sample saved model so the account-page
  // screenshots/screencasts run for real instead of skipping. No-ops gracefully
  // when the docker dev stack is not reachable.
  globalSetup: './global-setup.ts',
  // A cold stack answers slowly.
  timeout: 90_000,
  expect: { timeout: 20_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: BASE_URL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    launchOptions: { ...proxyLaunchOptions(), args: process.platform === 'darwin' ? ['--use-angle=metal'] : [] }, // a Mac draws the 3D figures on its graphics chip
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  ],
});
