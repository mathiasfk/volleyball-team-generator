import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import path from 'path'
import { defineConfig } from 'vite'

import { previewBase } from './scripts/preview-base.js'

const base = previewBase()

// Only production builds include the tracking script; preview HTML never needs it removed.
const productionTracking = {
  name: 'production-tracking',
  apply: 'build',
  transformIndexHtml() {
    return [
      {
        tag: 'script',
        attrs: { async: true, src: 'https://t.contentsquare.net/uxa/dcdd7d74e5323.js' },
        injectTo: 'head',
      },
      {
        tag: 'link',
        attrs: { rel: 'dns-prefetch', href: 'https://www.google-analytics.com' },
        injectTo: 'head',
      },
    ]
  },
}

// https://vite.dev/config/
export default defineConfig({
  base,
  plugins: [react(), tailwindcss(), ...(base === '/' ? [productionTracking] : [])],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  build: {
    // Enable minification
    minify: 'terser',
    // Optimize chunks
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          i18n: ['react-i18next', 'i18next'],
          ui: ['lucide-react']
        }
      }
    },
    // Enable compression
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true
      }
    }
  },
  // Optimize dependencies
  optimizeDeps: {
    include: ['react', 'react-dom', 'react-i18next', 'i18next', 'lucide-react']
  }
})
