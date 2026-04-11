# Documentação do Pipeline de Tradução WoD20

Este documento descreve o novo processo de tradução modularizado para o compêndio de World of Darkness 20th Anniversary Edition (V20).

## Arquitetura do Projeto

A estrutura de tradução foi centralizada e organizada para separar a lógica de extração, tradução e manipulação de dados.

```text
tools/translation/
├── data/
│   ├── terminology.json       # Glossário unificado (Atributos, Disciplinas, etc.)
│   └── (PDFs e JSONs de cache)
├── docs/
│   └── pipeline_documentation.md  # Este arquivo
├── utils/
│   ├── argon_handler.py       # Interface com Argos Translate (Lazy Loading)
│   ├── db_handler.py          # Manipulação de arquivos .db (NDJSON)
│   └── pdf_extractor.py       # Extração semântica de textos do PDF Oficial
├── translate_main.py          # Orquestrador central da pipeline
└── translation_config.json    # Configurações globais e mapeamento de páginas
```

## Componentes Principais

### 1. `translate_main.py` (O Cérebro)
Este script coordena todo o fluxo de tradução:
- Carrega a configuração e a terminologia.
- Gera um "Cache Semântico" a partir do PDF oficial (poupando chamadas ao Argos).
- Itera sobre os arquivos `.db` da pasta raiz `/packs`.
- Traduz nomes e descrições, priorizando o texto oficial do PDF e usando o Argos Translate como fallback.

### 2. `pdf_extractor.py` (Extração Oficial)
Utiliza a biblioteca `PyMuPDF` para ler o manual PDF. Ele procura por títulos (marcados com bolinhas) e separa automaticamente o que é **Descrição** do que é **Sistema**.

### 3. `argon_handler.py` (Tradução Automática)
Gerencia a tradução via IA offline. Ele garante que os pacotes `en -> pt` estejam instalados e aplica a terminologia oficial sobre o resultado da tradução para evitar inconsistências (ex: traduzir "Strength" como "Força" sempre).

### 4. `db_handler.py` (Entrada/Saída)
Lida com o formato NDJSON usado pelo Foundry VTT, garantindo que os IDs e a estrutura dos registros sejam preservados integralmente.

## Configuração (`translation_config.json`)

O pipeline é controlado por este arquivo JSON. Seus principais parâmetros são:

### `global_settings`
- `target_databases`: Lista dos arquivos `.db` na pasta `/packs` que devem ser processados. Se estiver vazia, processa tudo.

### `pdf_settings`
- `default_pdf_path`: Caminho para o arquivo PDF oficial do V20.

### `sections`
Define intervalos de páginas e tipos de conteúdo para extração:
- `start_page` / `end_page`: Intervalo de páginas no PDF.
- `output_file`: (Legado) Onde salvar o cache intermediário se necessário.

## Glossário (`terminology.json`)

Localizado em `data/terminology.json`, este dicionário mapeia termos em inglês para português e é dividido em categorias:
- `attributes`, `talents`, `skills`, `knowledges`
- `disciplines`, `powers`
- `maneuvers`, `equipment`, `general`

Qualquer termo adicionado aqui será substituído automaticamente em **Nomes** e **Descrições** durante o processo.

---
**Nota:** Arquivos antigos das pastas `parsers/` e `translation_core/` foram removidos para evitar redundância.
