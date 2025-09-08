# Pailey Website

Next.js (App Router) + TypeScript + Tailwind site for Pailey.

## Dev

```bash
cd website
# create .env.local and set NEXT_PUBLIC_API_BASE=http://localhost:8000
npm i
npm run dev
```

Open http://localhost:3001

## Scripts
- dev: start local dev server
- build: production build
- start: start built server
- lint: ESLint
- typecheck: TypeScript check
- test: Vitest run
- mock: run dev with NEXT_PUBLIC_USE_MOCK=1

## Deploy (Vercel)
- Push to GitHub
- Import repo in Vercel
- Select /website as root
- Set NEXT_PUBLIC_API_BASE env
- Deploy
