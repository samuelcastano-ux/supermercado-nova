import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Configuración de Vite para SuperMercado Nova Frontend
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true,
  },
})
