import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig({plugins:[react()],envDir:"..",server:{proxy:{"/api":"http://localhost:8000"}},test:{environment:"jsdom",setupFiles:"./src/tests/setup.js",css:true}});
