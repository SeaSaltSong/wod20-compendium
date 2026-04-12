# Guia de Manutenção e Migração do Compêndio WoD20

Este documento detalha as mudanças arquiteturais e as novas ferramentas implementadas para suportar a organização por pastas nativa do Foundry VTT v11+ e o fluxo de tradução automática.

## 1. Visão Geral da Arquitetura

O projeto foi reestruturado para permitir que o conteúdo traduzido (em arquivos `.db`) seja injetado em moldes JSON (`Hotfix/`) que contêm a hierarquia de pastas correta. 

### Estrutura de Pastas Relevante:
- `wod20-compendium-pt-br/Hotfix/`: Contém os arquivos JSON exportados do Foundry (em inglês) que servem como "moldes" para as pastas.
- `wod20-compendium-pt-br/tools/manaMigrate/`: Script para unir os bancos de dados traduzidos aos moldes JSON.
- `wod20-compendium-pt-br/tools/translation/`: Pipeline de tradução para textos e nomes de pastas.
- `wod20-compendium-pt-br/tools/buildrelease/`: Ferramenta para empacotar o módulo final.

---

## 2. Ferramentas e Processos

### A. Migração para Pastas (Mana's Compendium Importer)
Para gerar os arquivos JSON finais prontos para as pastas do Foundry:

1. **Local**: `wod20-compendium-pt-br/tools/manaMigrate/migrate.js` (Node.js)
2. **O que faz**: 
   - Lê os itens traduzidos dos arquivos `.db`.
   - Lê a hierarquia de pastas dos arquivos JSON em `Hotfix/`.
   - Gera um novo JSON na pasta `output/` onde cada item traduzido está associado ao ID de pasta correto.
3. **Comando**:
   ```bash
   node tools/manaMigrate/migrate.js
   ```

### B. Tradução de Nomes de Pastas
O script de tradução principal foi atualizado para suportar a tradução exclusiva dos nomes das pastas dentro dos arquivos JSON.

1. **Local**: `wod20-compendium-pt-br/tools/translation/translate_main.py` (Python)
2. **Novas Opções**:
   - `--all-folders`: Traduz os nomes de todas as pastas em todos os arquivos JSON dentro de `Hotfix/`.
   - `--folders [arquivo]`: Traduz um arquivo específico.
3. **Comando**:
   ```powershell
   python translate_main.py --all-folders
   ```

### C. Geração de Release
O script de build foi corrigido para funcionar de forma independente e salvar os pacotes `.zip` organizadamente.

1. **Local**: `wod20-compendium-pt-br/tools/buildrelease/build_release.py` (Python)
2. **O que faz**: Lê a versão do `module.json`, ignora pastas de desenvolvimento e cria um `.zip` na pasta `Releases/`.
3. **Comando**:
   ```powershell
   python build_release.py
   ```

---

## 3. Fluxo de Trabalho Recomendado

Sempre que houver novos itens traduzidos ou mudanças na estrutura:

1. **Atualize as traduções** dos itens nos arquivos `.db` originais.
2. **Traduza os nomes das pastas** (se houver pastas novas no Hotfix):
   ```powershell
   python translate_main.py --all-folders
   ```
3. **Gere os arquivos de migração**:
   ```bash
   node tools/manaMigrate/migrate.js
   ```
4. **Importe no Foundry** usando o módulo *Mana's Compendium Importer* a partir da pasta `output/`.
5. **Gere o Release** para distribuição:
   ```powershell
   python build_release.py
   ```

---
*Documentação gerada automaticamente para o projeto WoD20 Compendium PT-BR.*
