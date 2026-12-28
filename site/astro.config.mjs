import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://labarboza14.github.io',
  base: '/lastro-checagem',
  output: 'static',
  build: {
    inlineStylesheets: 'always',
  },
});
