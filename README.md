# WoD20-Compendium (Tradução PT-BR)
Módulo de compêndios traduzidos para o sistema World of Darkness 20th Anniversary no Foundry VTT.

## 🇧🇷 Tradução PT-BR
Este repositório é um fork do projeto original, focado na tradução completa para o Português do Brasil e na inclusão de ferramentas de gerenciamento.

---

## 🛠️ Ferramentas do Desenvolvedor

### 1. Compendium Viewer & Editor
Localizado em `tools/compendium-viewer/`, esta é uma ferramenta web para visualizar e editar os arquivos `.db` do Foundry sem precisar abrir o jogo.

- **Modos de Operação**:
  - **Local**: Conecta a um servidor Flask (`backend/server.py`) para edição direta nos arquivos do seu computador.
  - **Nuvem (GitHub API)**: Permite edição colaborativa direta pelo navegador. Integrado com a API do GitHub para realizar commits automáticos.
- **Funcionalidades**:
  - Visualização formatada de Poderes, Itens e Referências.
  - Persistência de filtros e histórico de buscas.
  - Interface temática Gótica/Vampiro.

### 2. Gerador de Releases
Localizado em `tools/buildrelease/build_release.py`, este script automatiza a criação do pacote de distribuição.
- Lê a versão automaticamente do `module.json`.
- Gera um `.zip` limpo na pasta `Releases/` na raiz do projeto, ignorando arquivos de backup e ferramentas.

---

# Original README
A Compendium for use with JohanFalt's [WoD 20 system](https://github.com/JohanFalt/Foundry_WoD20) for Foundry

# Install
manifest: https://raw.githubusercontent.com/SeaSaltSong/wod20-compendium/main/module.json

# Hotfix Notes - VERY IMPORTANT
Foundry 11 introduced native support for compendium folders. This broke my previous methods of exporting compendiums for distribution here. You will notice that all previous compendiums are not organized in folders, and instead have everything dumped into the root compendium.

A simple, hot fox solution is as follows:

1. Install [Mana's Compendium Importer](https://gitlab.com/mkahvi/fvtt-compendium-importer)
2. Receive files from the [Hotfix Folder](https://github.com/SeaSaltSong/wod20-compendium/tree/main/Hotfix). (These can also be downloaded from the latest release)
3. Use Mana's Compnedium Importer to import the .json files for the available compendiums

This will keep folder structure and allow ease of use. This solution is temporary until I figure out how to maintain folder structure with the module.

In the mean time, this will still have the raw, unorganized compendiums still while I play with and manage them.

# Additional Modules
This module is by no means required, but can prove more useful depending on your game.
- KayelGee's [Moar Folders](https://github.com/KayelGee/moar-folders)
When using Moar Folders, set folder depth to 5. This will allow things such as the Necromancy discipline in V20 to be placed directly in disciplines, instead of being on its own.

## Current Compendiums
- VtM Core 20th Anniversary
- Select VtM Bloodline Disciplines
- Select VtM Lore of the Clans content
- Rules Reference Journal for VtM
- CtD Core 20th Anniversary
- Rules Reference Journal for CtD
- WtA 20th Anniversary content [Provided by WattGrego. Unformated from thier original formatting]
- M20 20th Anniversary content [Provided by Grandsome. Unformated from thier original formatting]

## Planned
I am working on compendiums for the games I am actively running/plan to run in the near future which influences the order of release. They are as follows:
- VtM - Lore of the Clans (Minus Elder disciplines)
- VtM Core: Bloodline Disciplines
- VtM Core: Elder Disciplines
- VtM - Lore of the Clans (Elder disciplines)
- VtM - Rites of the Blood
- MtA Core [Formatting Grandome's Contribution]
- MtA - How do you do that?
- MtA - Book of Secrets
- Rules Reference Journal for MtA

Then in no particular order:
- WtA Core [Formatting WattGrego's Contribution]
- WtO Core
- DtF Core ( ͡° ͜ʖ ͡°)
