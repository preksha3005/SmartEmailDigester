import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@components': path.resolve(__dirname, './src/components'),
      '@hooks': path.resolve(__dirname, './src/hooks'),
      '@types': path.resolve(__dirname, './src/types'),
      '@utils': path.resolve(__dirname, './src/utils'),
      '@styles': path.resolve(__dirname, './src/styles'),
    },
  },
  // Build configuration for production
  build: {
    // Output directory (relative to project root)
    outDir: 'dist',
    // Generate sourcemaps for debugging
    sourcemap: true,
    // Minify output
    minify: 'esbuild',
    // Target modern browsers
    target: 'esnext',
    // Chunk size warning limit (in KB)
    chunkSizeWarningLimit: 1000,
    // Rollup options
    rollupOptions: {
      output: {
        // Manual chunk splitting for better caching
        manualChunks: {
          'react-vendor': ['react', 'react-dom'],
          'icons': ['react-icons'],
          'utils': ['date-fns'],
        },
      },
    },
    // Asset inline limit (in bytes) - files smaller than this will be inlined as base64
    assetsInlineLimit: 4096,
  },
  // Server configuration for development
  server: {
    port: 5173,
    strictPort: false,
    open: false,
    // Allow serving files from parent directories
    fs: {
      allow: ['..', '../..'],
    },
  },
  // Preview server configuration
  preview: {
    port: 4173,
    strictPort: false,
    open: false,
  },
  // Environment variable prefix
  envPrefix: 'VITE_',
})
