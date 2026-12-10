import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
const apiProxyTarget = process.env.API_PROXY_TARGET || "http://localhost:8000";
export default defineConfig({plugins:[react()],envDir:"..",server:{proxy:{"/api":apiProxyTarget}},test:{environment:"jsdom",setupFiles:"./src/tests/setup.js",css:true}});
