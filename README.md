# Recipe Sharing Site

Simple Node/Express server that serves static pages and provides two API endpoints:

- `GET /api/recipes` — returns all recipes from `recipes.json`
- `POST /api/recipes` — accepts a new recipe (JSON) and appends it to `recipes.json`

Run locally (PowerShell):

```powershell
cd "c:\Users\ixfxx\Desktop\recipe sharing website"
npm install
npm start
```

Open `http://localhost:3000` in your browser.

Notes:
- The data file is `recipes.json` at the project root. The server will append new recipes to this file.
- Front-end files are under `public/`.
