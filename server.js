const express = require('express');
const path = require('path');
const fs = require('fs');
const fsp = fs.promises;
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const rateLimit = require('express-rate-limit');
const multer = require('multer');

const app = express();
const DATA_FILE = path.join(__dirname, 'data', 'recipes.json');
const UPLOAD_DIR = path.join(__dirname, 'public', 'uploads');

// ensure upload dir exists
try { fs.mkdirSync(UPLOAD_DIR, { recursive: true }); } catch(e) {}

// middleware
app.use(helmet());
app.use(cors());
app.use(morgan('dev'));
app.use(express.json({ limit: '1mb' }));
app.use(express.static(path.join(__dirname, 'public')));

app.use(rateLimit({ windowMs: 60 * 1000, max: 120 }));

const upload = multer({ dest: UPLOAD_DIR, limits: { fileSize: 5 * 1024 * 1024 } });

async function readData(){
  try{
    const raw = await fsp.readFile(DATA_FILE, 'utf8');
    return JSON.parse(raw || '[]');
  }catch(e){
    return [];
  }
}

// atomic write: write to temp then rename
async function writeDataAtomic(data){
  const tmp = DATA_FILE + '.tmp';
  await fsp.writeFile(tmp, JSON.stringify(data, null, 2), 'utf8');
  await fsp.rename(tmp, DATA_FILE);
}

// GET all recipes
app.get('/api/recipes', async (req, res) => {
  try{
    const recipes = await readData();
    res.json(recipes);
  }catch(e){
    res.status(500).json({ error: 'Could not read recipes' });
  }
});

// GET single recipe
app.get('/api/recipes/:id', async (req, res) => {
  try{
    const recipes = await readData();
    const r = recipes.find(x => x.id === req.params.id);
    if (!r) return res.status(404).json({ error: 'Not found' });
    res.json(r);
  }catch(e){
    res.status(500).json({ error: 'Could not read recipes' });
  }
});

// POST upload image
app.post('/api/recipes/upload', upload.single('image'), (req, res) => {
  if (!req.file) return res.status(400).json({ error: 'No file uploaded' });
  // return public URL
  const url = `/uploads/${req.file.filename}`;
  res.json({ url });
});

// POST new recipe
app.post('/api/recipes', async (req, res) => {
  try{
    const body = req.body || {};
    const title = (body.title || '').trim();
    const ingredients = Array.isArray(body.ingredients) ? body.ingredients.map(s=>String(s).trim()).filter(Boolean) : [];
    const steps = Array.isArray(body.steps) ? body.steps.map(s=>String(s).trim()).filter(Boolean) : [];
    const prepTime = String(body.prepTime || '').trim();
    const servings = String(body.servings || '').trim();
    const image = String(body.image || '').trim();

    if (!title || ingredients.length === 0 || steps.length === 0) {
      return res.status(400).json({ error: 'Missing required fields: title, ingredients, steps' });
    }

    const newRecipe = {
      id: Date.now().toString(36) + Math.random().toString(36).slice(2,8),
      title,
      ingredients,
      steps,
      prepTime,
      servings,
      image
    };

    const recipes = await readData();
    recipes.push(newRecipe);
    await writeDataAtomic(recipes);
    res.status(201).json(newRecipe);
  }catch(e){
    console.error(e);
    res.status(500).json({ error: 'Could not save recipe' });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Server listening on http://localhost:${PORT}`));
