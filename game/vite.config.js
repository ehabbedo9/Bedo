import { defineConfig } from 'vite';

// Relative URLs and no CDN: everything ships inside the APK.
export default defineConfig({ base: './' });
