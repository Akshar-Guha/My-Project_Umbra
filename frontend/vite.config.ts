import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    strictPort: true,
    proxy: {
      // Auth and user endpoints hit user-service directly in dev
      '/api/token': {
        target: 'http://localhost:8001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
      '/api/register': {
        target: 'http://localhost:8001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
      '/api/users': {
        target: 'http://localhost:8001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
      // Courses via API Gateway to avoid browser CORS preflight
      '/api/courses': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        // Add trailing slash to avoid FastAPI 307 redirect that points to internal host
        rewrite: (path) => path.replace(/^\/api\/courses\/?$/, '/course/courses/'),
      },
      // Recommendations via API Gateway -> recommendation-service
      // e.g. /api/recommendations/...  ->  /recommendation/recommendations/...
      '/api/recommendations': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api\/recommendations/, '/recommendation/recommendations'),
      },
      // MCP and LLM served by the monolith API app on port 9000 in dev
      '/api/mcp': {
        target: 'http://localhost:9000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '/api/v1'),
      },
      '/api/llm': {
        target: 'http://localhost:9000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '/api/v1'),
      },
      // All other API goes to the gateway; strip /api
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
});
