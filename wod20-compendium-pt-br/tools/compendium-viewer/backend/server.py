from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import os
import json

VIEWER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE_DIR = os.path.dirname(os.path.dirname(VIEWER_DIR))

PACKS_DIR = os.path.join(MODULE_DIR, "packs")
FRONTEND_DIR = os.path.join(VIEWER_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='/')
CORS(app)

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_viewer_root(filename):
    path = os.path.join(FRONTEND_DIR, filename)
    if os.path.exists(path):
        return send_from_directory(FRONTEND_DIR, filename)
    return "Not Found", 404

@app.route('/systems/<path:filename>')
def serve_systems(filename):
    path = os.path.join(VIEWER_DIR, "systems", filename)
    if os.path.exists(path):
        return send_from_directory(os.path.join(VIEWER_DIR, "systems"), filename)
    return "Not Found", 404

@app.route('/icons/<path:filename>')
def serve_icons(filename):
    path = os.path.join(MODULE_DIR, "icons", filename)
    if os.path.exists(path):
        return send_from_directory(os.path.join(MODULE_DIR, "icons"), filename)
    return "Not Found", 404

@app.route('/packs/<path:filename>')
@app.route('/wod20-compendium-pt-br/packs/<path:filename>')
def serve_packs(filename):
    # Rota para servir os packs localmente (suporta ambos caminhos)
    path = os.path.join(PACKS_DIR, filename)
    if os.path.exists(path):
        return send_file(path)
    return "Not Found", 404

# --- API CRUD ---

@app.route('/api/packs', methods=['GET'])
def get_packs():
    try:
        files = [f for f in os.listdir(PACKS_DIR) if f.endswith('.db')]
        return jsonify(files)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/save', methods=['POST'])
def save_item():
    data = request.json
    pack_name = data.get('pack')
    item = data.get('item')
    
    if not pack_name or not item or '_id' not in item:
        return jsonify({"error": "Dados invalidos (pack, item ou _id faltando)."}), 400
        
    db_path = os.path.join(PACKS_DIR, pack_name)
    if not os.path.exists(db_path):
        return jsonify({"error": "Pack DB nao encontrado."}), 404
        
    updated = False
    
    # Lendo todo o arquivo DB
    lines = []
    with open(db_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Processa e acha id
    for idx, line in enumerate(lines):
        if not line.strip(): continue
        try:
            row = json.loads(line)
            if row.get('_id') == item['_id']:
                # Update: Substituir linha por item via dumps
                lines[idx] = json.dumps(item, ensure_ascii=False) + '\n'
                updated = True
                break
        except json.JSONDecodeError:
            pass
            
    if not updated:
        # Se nao achou, e um registro novo! (Append).
        lines.append(json.dumps(item, ensure_ascii=False) + '\n')
        
    # Escreve de volta com lock teorico
    with open(db_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
        
    return jsonify({"success": True, "action": "updated" if updated else "created"}), 200


@app.route('/api/delete', methods=['POST'])
def delete_item():
    data = request.json
    pack_name = data.get('pack')
    item_id = data.get('_id')
    
    if not pack_name or not item_id:
        return jsonify({"error": "Dados invalidos (pack ou _id faltando)."}), 400
        
    db_path = os.path.join(PACKS_DIR, pack_name)
    if not os.path.exists(db_path):
        return jsonify({"error": "Pack DB nao encontrado."}), 404
        
    deleted = False
    lines = []
    with open(db_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    new_lines = []
    for line in lines:
        if not line.strip(): continue
        try:
            row = json.loads(line)
            if row.get('_id') == item_id:
                deleted = True
                continue # Pula a linha
        except:
            pass
        new_lines.append(line)
        
    if deleted:
        with open(db_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
            
    return jsonify({"success": True, "action": "deleted" if deleted else "not_found"}), 200


if __name__ == '__main__':
    print("Iniciando Mestre-Backend em http://localhost:8005")
    # Forcando o flask a relatar os erros na porta facil 8005
    app.run(host='0.0.0.0', port=8005, debug=False)
