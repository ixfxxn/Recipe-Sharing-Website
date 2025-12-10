from flask import Flask, jsonify, request, send_from_directory, abort
from flask_cors import CORS
import os
import json
import uuid
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')
DATA_FILE = os.path.join(BASE_DIR, 'data', 'recipes.json')
UPLOAD_DIR = os.path.join(PUBLIC_DIR, 'uploads')

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__, static_folder=PUBLIC_DIR, static_url_path='')
CORS(app)

def read_data():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []

def write_data_atomic(data):
    tmp = DATA_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, DATA_FILE)

@app.route('/api/recipes', methods=['GET'])
def api_recipes():
    recipes = read_data()
    return jsonify(recipes)

@app.route('/api/recipes/<recipe_id>', methods=['GET'])
def api_recipe(recipe_id):
    recipes = read_data()
    for r in recipes:
        if str(r.get('id')) == str(recipe_id):
            return jsonify(r)
    return abort(404)

@app.route('/api/recipes', methods=['POST'])
def api_add_recipe():
    body = request.get_json() or {}
    title = str(body.get('title','')).strip()
    ingredients = body.get('ingredients', [])
    steps = body.get('steps', [])
    if not title or not ingredients or not steps:
        return jsonify({'error':'Missing required fields'}), 400
    new_recipe = {
        'id': str(uuid.uuid4()),
        'title': title,
        'ingredients': ingredients,
        'steps': steps,
        'prepTime': body.get('prepTime',''),
        'servings': body.get('servings',''),
        'image': body.get('image','')
    }
    recipes = read_data()
    recipes.append(new_recipe)
    try:
        write_data_atomic(recipes)
    except Exception as e:
        return jsonify({'error':'Could not save recipe'}), 500
    return jsonify(new_recipe), 201


@app.route('/api/recipes/<recipe_id>', methods=['PUT'])
def api_update_recipe(recipe_id):
    body = request.get_json() or {}
    title = str(body.get('title','')).strip()
    ingredients = body.get('ingredients', [])
    steps = body.get('steps', [])
    if not title or not ingredients or not steps:
        return jsonify({'error':'Missing required fields'}), 400
    recipes = read_data()
    updated = None
    for i, r in enumerate(recipes):
        if str(r.get('id')) == str(recipe_id):
            recipes[i] = {
                'id': str(recipe_id),
                'title': title,
                'ingredients': ingredients,
                'steps': steps,
                'prepTime': body.get('prepTime',''),
                'servings': body.get('servings',''),
                'image': body.get('image','')
            }
            updated = recipes[i]
            break
    if not updated:
        return abort(404)
    try:
        write_data_atomic(recipes)
    except Exception:
        return jsonify({'error':'Could not save recipe'}), 500
    return jsonify(updated)


@app.route('/api/recipes/<recipe_id>', methods=['DELETE'])
def api_delete_recipe(recipe_id):
    recipes = read_data()
    new_list = [r for r in recipes if str(r.get('id')) != str(recipe_id)]
    if len(new_list) == len(recipes):
        return abort(404)
    try:
        write_data_atomic(new_list)
    except Exception:
        return jsonify({'error':'Could not delete recipe'}), 500
    return jsonify({'deleted': recipe_id})

@app.route('/api/recipes/upload', methods=['POST'])
def api_upload():
    if 'image' not in request.files:
        return jsonify({'error':'No file part'}), 400
    f = request.files['image']
    if f.filename == '':
        return jsonify({'error':'No selected file'}), 400
    filename = secure_filename(f.filename)
    # avoid collisions
    name = f"{uuid.uuid4().hex}_{filename}"
    dest = os.path.join(UPLOAD_DIR, name)
    f.save(dest)
    url = f"/uploads/{name}"
    return jsonify({'url': url})

# Serve index and static files via Flask static handler
@app.route('/')
def index():
    return send_from_directory(PUBLIC_DIR, 'index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)
