import { defineConfig } from 'vite';

export default defineConfig({
  root: '.',
  // Relative asset paths so the build works at username.github.io/<repo>/.
  base: './',
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
  },
  preview: {
    host: '0.0.0.0',
    port: 4173,
    allowedHosts: ['hfab'],
  },
});
