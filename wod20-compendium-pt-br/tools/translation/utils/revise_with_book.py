import json
import os
import re

DB_PATH = r"wod20-compendium-pt-br\packs\V20-Compendium.db"
JSON_PATH = r"wod20-compendium-pt-br\tools\translation\data\v20_pdf_clean.json"

def clean_text(text):
    # Remover o footer "VAMPIRO: A MÁSCARA - EDIÇÃO DE 20º ANIVERSÁRIO xxx"
    text = re.sub(r'VAMPIRO:\s*A\s*MÁSCARA\s*-\s*EDIÇÃO\s*DE\s*20º\s*ANIVERSÁRIO\s*\d+', '', text, flags=re.IGNORECASE)
    # Limpar espaços extras
    text = re.sub(r'\s+', ' ', text).strip()
    # Adicionar tags <p> primitivas
    return f"<p>{text}</p>" if text else ""

def revise_db():
    if not os.path.exists(JSON_PATH):
        print("Arquivo JSON limpo não encontrado!")
        return

    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        book_powers = json.load(f)

    # Criar um dict lower e sem bolinhas focado no book_powers
    clean_book = {}
    for k, v in book_powers.items():
        # tira os pontos e os parenteses e limpa - ex: "Fascínio (Presença)"
        k_clean = re.sub(r'\(.*?\)', '', k).strip().lower()
        clean_book[k_clean] = v

    print(f"Lidos {len(clean_book)} poderes do dicionário oficial.")

    tmp_path = DB_PATH + ".tmp"
    replaced_count = 0

    with open(DB_PATH, 'r', encoding='utf-8') as fin, open(tmp_path, 'w', encoding='utf-8') as fout:
        for line in fin:
            if not line.strip(): continue
            try:
                data = json.loads(line)
                name = data.get('name', '')
                
                # limpa name ignorando bolinhas
                clean_name = re.sub(r'^[○●\s]+', '', name).strip().lower()

                if clean_name in clean_book:
                    v = clean_book[clean_name]
                    
                    desc = clean_text(v.get('description', ''))
                    syst = clean_text(v.get('system', ''))
                    
                    if desc or syst:
                        data['system']['description'] = desc
                        # Muitas vezes guardam mecânica em 'details'
                        data['system']['details'] = syst
                        replaced_count += 1

                fout.write(json.dumps(data, ensure_ascii=False) + '\n')
            except Exception as e:
                print(f"Erro linha: {e}")
                fout.write(line)

    os.replace(tmp_path, DB_PATH)
    print(f"Sucesso! {replaced_count} entradas foram reescritas com descricoes do livro V20 PT-BR.")

if __name__ == '__main__':
    print(f"Injetando os textos do livro no {DB_PATH} ...")
    revise_db()
