# Como Iniciar o Visualizador Web do Compêndio (CRUD Edition)

O Compêndio não é apenas um visualizador estático, ele é agora equipado com uma infraestrutura interativa de Backend que escuta solicitações de Edição (Editar, Deletar e Adicionar Novas Entradas) e salva direto nos bancos do seu Foundry.

Siga os passos abaixo para iniciar de forma segura a nova infraestrutura.

### Passo 1: Abrir o terminal no projeto
Abra o seu terminal (Prompt de Comando, PowerShell ou o terminal integrado do VS Code) garantindo que você está na pasta raiz do projeto:
`c:\Users\mukas\.gemini\antigravity\scratch\wod20-compendium`

### Passo 2: Inicializar o Servidor API (Backend)
O nosso servidor rodará uma aplicação `Flask` que é encarregada tanto de servir os scripts estáticos do frontal quanto ouvir e aplicar suas edições nos bancos `.db`. 
Ligue executando o ambiente virtual com o Core do servidor:

```bash
cd wod20-compendium-pt-br\tools\compendium-viewer
.\venv\Scripts\Activate.ps1
python backend\server.py
```

Ou, se preferir usar o caminho direto (requer PowerShell 7+ ou cuidado com a sintaxe no Windows):

```bash
.\wod20-compendium-pt-br\tools\compendium-viewer\venv\python.exe .\wod20-compendium-pt-br\tools\compendium-viewer\backend\server.py
```

Você verá a mensagem: 
`Iniciando Mestre-Backend em http://localhost:8005`

### Passo 3: Acessar pelo Navegador (Frontend)
Com o comando rodando quietamente no terminal e sem desligar a janela, abra o seu navegador de internet (Chrome, Safari, Edge) e acesse a porta atualizada:

👉 **http://localhost:8005/**

*(Nota: O Frontend agora busca automagicamente todos os arquivos `.css` e `.js` da raiz encapsulada em `viewer/frontend/` graças ao roteiro da API).*

### Adendo: Biblioteca de Ícones
Se quiser continuar remodelando os botões da UI, note que o Compêndio foi dotado da fonte `Material Symbols Outlined`.
Isto significa que em qualquer lugar do HTML (ou criando novos scripts), você não precisa de imagens. Basta adicionar a tag do Google, por exemplo:
`<span class="material-symbols-outlined">delete</span>` 
E a palavra "delete" se transformará automagicamente em uma lixeira gótica vetorial redimensionável (veja todas as opções em: `https://fonts.google.com/icons`).

### Para Encerrar:
Quando você terminar de usar as ferramentas de edição, basta ir até o terminal onde você rodou o comando Python e apertar simultaneamente as teclas **`Ctrl + C`** para desligar o servidor Flask. Caso use o Foundry ao mesmo tempo, as atualizações gravadas no Viewer só recarregarão de verdade se você fechar e abrir seu Mundo no VTT novamente.
