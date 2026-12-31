import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            {
              name: '3d-vendor',
              test: 'node_modules/three/',
              priority: 10,
            },
            {
              name: 'r3f-vendor',
              test: 'node_modules/@react-three/fiber/',
              priority: 10,
            },
          ],
        },
      },
    },
  },
})
