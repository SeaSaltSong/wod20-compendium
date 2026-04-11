/* ─── app.js — WoD20 Compendium Viewer & Editor ─── */

const API_BASE = "http://localhost:8005/api";

const PACK_FILES = [
  { label: 'V20 Compêndio',        path: '../../../packs/V20-Compendium.db', file: 'V20-Compendium.db' },
  { label: 'W20 Compêndio',        path: '../../../packs/W20-Compendium.db', file: 'W20-Compendium.db' },
  { label: 'C20 Compêndio',        path: '../../../packs/C20-Compendium.db', file: 'C20-Compendium.db' },
  { label: 'Atores WoD20',         path: '../../../packs/WoD20-Actors.db', file: 'WoD20-Actors.db' },
  { label: 'Referência de Regras', path: '../../../packs/WoD20-RulesReference.db', file: 'WoD20-RulesReference.db' },
  { label: 'M20 Armas (Lâminas)',  path: '../../../packs/Grandsome/M20-Weapons-Blades.db', file: 'Grandsome/M20-Weapons-Blades.db' },
  { label: 'M20 Armas (Clubes)',   path: '../../../packs/Grandsome/M20-Weapons-Clubs.db', file: 'Grandsome/M20-Weapons-Clubs.db' },
  { label: 'M20 Armas (Fogo)',     path: '../../../packs/Grandsome/M20-Weapons-Firearms.db', file: 'Grandsome/M20-Weapons-Firearms.db' },
  { label: 'M20 Armas (Naturais)', path: '../../../packs/Grandsome/M20-Weapons-Naturals.db', file: 'Grandsome/M20-Weapons-Naturals.db' },
  { label: 'M20 Armas (Improv.)',  path: '../../../packs/Grandsome/M20-Weapons-FistsImprovised.db', file: 'Grandsome/M20-Weapons-FistsImprovised.db' },
  { label: 'M20 Armaduras',        path: '../../../packs/Grandsome/M20-Armor.db', file: 'Grandsome/M20-Armor.db' },
  { label: 'M20 Manobras',         path: '../../../packs/Grandsome/M20-manoeuvres.db', file: 'Grandsome/M20-manoeuvres.db' },
  { label: 'M20 Qualid./Def.',     path: '../../../packs/Grandsome/M20-MeritsFlaws.db', file: 'Grandsome/M20-MeritsFlaws.db' },
  { label: 'M20 Rotes Padrão',     path: '../../../packs/Grandsome/M20-Standard-Rotes.db', file: 'Grandsome/M20-Standard-Rotes.db' },
  { label: 'M20 Rotes Adicionais', path: '../../../packs/Grandsome/M20-Additional-Rotes.db', file: 'Grandsome/M20-Additional-Rotes.db' },
];

let allEntries  = [];
let filtered    = [];
let activeEntry = null;
let activePack  = null;
let isEditMode  = false;
let isFullView  = false;
let quillDesc   = null;
let quillDetails = null;

const g = id => document.getElementById(id);
const fileListEl    = g('fileList');
const entryListEl   = g('entryList');
const listCountEl   = g('listCount');
const emptyStateEl  = g('emptyState');
const searchInputEl = g('searchInput');
const typeFilterEl  = g('typeFilter');
const gameFilterEl  = g('gameFilter');
const levelFilterEl = g('levelFilter');
const parentFilterEl= g('parentFilter');
const sortSelectEl  = g('sortSelect');
const detailRefEl    = g('detailRef');
const toastEl       = g('toast');
const btnNewRecord  = g('btn-new-record');
const btnSettings   = g('btnSettings');
const githubStatusEl = g('githubStatus');
const settingsModal = g('settingsModal');
const closeSettings = g('closeSettings');
const saveSettings  = g('saveSettings');
const clearSettings = g('clearSettings');
const cooldownOverlay = g('cooldownOverlay');
const cooldownTimer   = g('cooldownTimer');
const recentSearchesListEl = g('recentSearchesList');

const STORAGE_KEYS = {
  FILTERS: 'wod20_compendium_filters',
  SEARCHES: 'wod20_compendium_recent_searches',
  GITHUB: 'wod20_compendium_github_config'
};

let GITHUB_CONFIG = {
  token: '',
  owner: '',
  repo: '',
  branch: 'main',
  basePath: 'wod20-compendium-pt-br',
  forceLocal: false
};

const isLocalActive = () => {
    if (GITHUB_CONFIG.forceLocal) return true;
    const host = window.location.hostname;
    return (host === 'localhost' || host === '127.0.0.1');
};

const detailContentEl       = g('detailContent');
const detailPlaceholderEl   = g('detailPlaceholder');
const detailCloseEl         = g('detailClose');
const detailImgEl           = g('detailImg');
const detailNameEl          = g('detailName');
const detailBadgesEl        = g('detailBadges');
const detailMetaEl          = g('detailMeta');
const detailStatsEl         = g('detailStats');
const detailDescEl          = g('detailDesc');
const detailDetailsEl       = g('detailDetails');
const detailDescSectionEl   = g('detailDescSection');
const detailDetailsSectionEl = g('detailDetailsSection');

const crudButtonsEl = document.createElement('div');
crudButtonsEl.style.marginTop = '15px';
crudButtonsEl.style.display = 'flex';
crudButtonsEl.style.gap = '10px';
detailNameEl.parentNode.insertBefore(crudButtonsEl, detailNameEl.nextSibling);

const btnEdit = document.createElement('button');
btnEdit.className = 'btn-crud';
btnEdit.innerHTML = '<span class="material-symbols-outlined">edit</span> Editar';

const btnViewFull = document.createElement('button');
btnViewFull.className = 'btn-crud';
btnViewFull.style.background = '#2a3a5a';
btnViewFull.innerHTML = '<span class="material-symbols-outlined">visibility</span> Detalhes';

const btnDelete = document.createElement('button');
btnDelete.className = 'btn-crud btn-danger';
btnDelete.innerHTML = '<span class="material-symbols-outlined">delete</span> Deletar';

crudButtonsEl.appendChild(btnEdit);
crudButtonsEl.appendChild(btnViewFull);
crudButtonsEl.appendChild(btnDelete);

function toast(msg, ms = 2200) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  setTimeout(() => toastEl.classList.remove('show'), ms);
}

function genId(length=16) {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    let result = '';
    for (let i = 0; i < length; i++) result += chars.charAt(Math.floor(Math.random() * chars.length));
    return result;
}

function stripHtml(html) {
  const d = document.createElement('div');
  d.innerHTML = html;
  return d.textContent || '';
}

const TYPE_LABELS = {
  'wod.types.background':          'Antecedente',
  'wod.types.discipline':          'Disciplina',
  'wod.types.disciplinepath':      'Caminho',
  'wod.types.disciplinepathpower': 'Poder de Caminho',
  'wod.types.disciplinepower':     'Poder',
  'wod.types.flaw':                'Defeito',
  'wod.types.merit':               'Qualidade',
  'wod.types.othertraits':         'Outro Traço',
  'wod.types.ritual':              'Ritual',
};

function typeLabel(t) {
  if (!t) return '—';
  return TYPE_LABELS[t] || t.replace('wod.types.', '').replace(/([A-Z])/g, ' $1').trim();
}

function gameLabel(g) {
  const map = { vampire: 'Vampiro', werewolf: 'Lobisomem', mage: 'Mago', changeling: 'Changeling', wraith: 'Espectro' };
  return map[g] || g || '';
}

function levelDots(lvl) {
  const n = parseInt(lvl) || 0;
  if (n <= 0) return '';
  return '●'.repeat(Math.min(n, 5));
}

function colorForType(subtype) {
  if (!subtype) return '#3a3060';
  if (subtype.includes('discipline') || subtype.includes('ritual') || subtype.includes('power')) return '#8b2020';
  if (subtype.includes('merit') || subtype.includes('flaw') || subtype.includes('feature'))      return '#1a5c2a';
  if (subtype.includes('weapon') || subtype.includes('armor') || subtype.includes('manoeuvre'))  return '#5c3a1a';
  if (subtype.includes('actor')) return '#1a3a6c';
  return '#3a3060';
}

function parseDb(text) {
  const results = [];
  const lines = text.split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    try {
      results.push(JSON.parse(trimmed));
    } catch (e) {}
  }
  return results;
}

function setListState(state, message) {
  entryListEl.innerHTML = '';
  emptyStateEl.style.display = 'none';

  if (state === 'loading' || state === 'error') {
    const div = document.createElement('div');
    div.className = 'loading';
    if (state === 'error') div.style.color = '#e07070';
    div.textContent = message || '';
    entryListEl.appendChild(div);
  } else if (state === 'empty') {
    emptyStateEl.style.display = 'flex';
  }
}

async function githubApiRequest(path, method = 'GET', body = null) {
  if (!GITHUB_CONFIG.token) throw new Error("GitHub Token não configurado.");
  const url = `https://api.github.com/repos/${GITHUB_CONFIG.owner}/${GITHUB_CONFIG.repo}/${path}`;
  const headers = {
    'Authorization': `token ${GITHUB_CONFIG.token}`,
    'Accept': 'application/vnd.github.v3+json',
    'Content-Type': 'application/json'
  };
  const options = { method, headers };
  if (body) options.body = JSON.stringify(body);
  
  const res = await fetch(url, options);
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.message || "Erro na API do GitHub");
  }
  return res.json();
}

async function commitToGitHub(filePath, content, message) {
  try {
    let sha = null;
    try {
      const fileData = await githubApiRequest(`contents/${filePath}?ref=${GITHUB_CONFIG.branch}`);
      sha = fileData.sha;
    } catch (e) {
    }

    const res = await githubApiRequest(`contents/${filePath}`, 'PUT', {
      message,
      content: btoa(unescape(encodeURIComponent(content))),
      sha,
      branch: GITHUB_CONFIG.branch
    });
    return res;
  } catch (err) {
    console.error("GitHub Commit Error:", err);
    throw err;
  }
}

function loadGitHubConfig() {
  const saved = localStorage.getItem(STORAGE_KEYS.GITHUB);
  if (saved) {
    GITHUB_CONFIG = { ...GITHUB_CONFIG, ...JSON.parse(saved) };
    g('ghToken').value = GITHUB_CONFIG.token;
    g('ghOwner').value = GITHUB_CONFIG.owner;
    g('ghForceLocal').checked = GITHUB_CONFIG.forceLocal;
    
    if (isLocalActive()) {
        githubStatusEl.style.display = 'block';
        githubStatusEl.textContent = 'Modo Local';
        githubStatusEl.style.background = '#2a3a5a';
        githubStatusEl.title = 'Salvando no Servidor Flask local';
    } else {
        githubStatusEl.style.display = 'block';
        githubStatusEl.textContent = 'GitHub: On';
        githubStatusEl.style.background = 'var(--accent-dim)';
        githubStatusEl.title = 'Salvando via GitHub API';
    }
  } else {
    githubStatusEl.style.display = 'block';
    githubStatusEl.textContent = 'Local Mode';
    githubStatusEl.style.background = 'var(--bg-card)';
  }
}

function saveGitHubConfigUI() {
  const config = {
    token: g('ghToken').value.trim(),
    owner: g('ghOwner').value.trim(),
    repo: g('ghRepo').value.trim(),
    branch: g('ghBranch').value.trim() || 'main',
    basePath: g('ghPath').value.trim() || 'wod20-compendium-pt-br',
    forceLocal: g('ghForceLocal').checked
  };
  
  if (!config.token || !config.owner || !config.repo) {
    toast("Preencha Token, Dono e Repositório!");
    return;
  }
  
  localStorage.setItem(STORAGE_KEYS.GITHUB, JSON.stringify(config));
  GITHUB_CONFIG = config;
  settingsModal.style.display = 'none';
  loadGitHubConfig();
  toast("Configurações do GitHub salvas!");
}

function clearGitHubConfigUI() {
  localStorage.removeItem(STORAGE_KEYS.GITHUB);
  GITHUB_CONFIG = { token: '', owner: '', repo: '', branch: 'main', basePath: 'wod20-compendium-pt-br' };
  g('ghToken').value = '';
  g('ghOwner').value = '';
  g('ghRepo').value = '';
  settingsModal.style.display = 'none';
  loadGitHubConfig();
  toast("Configurações limpas. Usando modo Local.");
}

function startCooldown(seconds = 60) {
  cooldownOverlay.style.display = 'flex';
  let remaining = seconds;
  cooldownTimer.textContent = remaining;
  
  const interval = setInterval(() => {
    remaining--;
    cooldownTimer.textContent = remaining;
    if (remaining <= 0) {
      clearInterval(interval);
      // Force refreshing the whole page with a timestamp to bypass browser cache
      const url = new URL(window.location.href);
      url.searchParams.set('v', Date.now());
      window.location.href = url.toString();
    }
  }, 1000);
}

async function loadPackEntries(pack) {
  activePack = pack;
  allEntries  = [];
  filtered    = [];
  activeEntry = null;
  detailContentEl.hidden     = true;
  detailPlaceholderEl.hidden = false;
  listCountEl.textContent    = 'Carregando…';
  typeFilterEl.innerHTML     = '<option value="">Todos os tipos</option>';
  searchInputEl.value        = '';

  setListState('loading', `Carregando ${pack.label}…`);

  try {
    const res = await fetch(`${pack.path}?t=${Date.now()}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const text = await res.text();
    allEntries = parseDb(text);

    toast(`✓ ${allEntries.length} itens carregados`);
    buildFilters();
    
    loadFiltersFromSession();
    
    applyFilters();
    renderRecentSearches();
    return allEntries.length;
  } catch (err) {
    setListState('error', `Erro: ${err.message}`);
    listCountEl.textContent = '— itens';
    toast(`⚠ Erro: API server offline?`, 4000);
    return 0;
  }
}

function buildSidebar() {
  PACK_FILES.forEach((pack, idx) => {
    const li = document.createElement('li');
    li.className = 'file-list__item';
    li.dataset.idx = String(idx);
    li.innerHTML = `<span class="file-list__name" title="${pack.label}">${pack.label}</span>
                    <span class="file-list__count" id="fcount-${idx}">…</span>`;

    li.addEventListener('click', () => {
      fileListEl.querySelectorAll('.file-list__item').forEach(i => i.classList.remove('active'));
      li.classList.add('active');
      isEditMode = false;
      isFullView = false;
      loadPackEntries(pack).then(n => {
        const el = document.getElementById(`fcount-${idx}`);
        if (el) el.textContent = n;
      });
    });

    fileListEl.appendChild(li);
  });
}

function buildFilters() {
  const types = new Set(), games = new Set(), levels = new Set(), parents = new Set();
  for (const e of allEntries) {
    const t = e.system?.type || e.type || ''; if (t) types.add(t);
    const g = e.system?.game || ''; if (g) games.add(g);
    const l = e.system?.level || ''; if (l !== '') levels.add(l);
    const p = e.system?.parentid || ''; if (p) parents.add(p);
  }
  typeFilterEl.innerHTML = '<option value="">Todos os tipos</option>';
  [...types].sort().forEach(t => { const opt = document.createElement('option'); opt.value = t; opt.textContent = typeLabel(t); typeFilterEl.appendChild(opt); });
  
  gameFilterEl.innerHTML = '<option value="">Todos os Sistemas</option>';
  [...games].sort().forEach(g => { const opt = document.createElement('option'); opt.value = g; opt.textContent = gameLabel(g); gameFilterEl.appendChild(opt); });
  gameFilterEl.style.display = games.size > 0 ? '' : 'none';

  levelFilterEl.innerHTML = '<option value="">Todos os Níveis</option>';
  [...levels].map(Number).sort((a,b)=>a-b).forEach(l => { const opt = document.createElement('option'); opt.value = l; opt.textContent = `Nível ${l}`; levelFilterEl.appendChild(opt); });
  levelFilterEl.style.display = levels.size > 0 ? '' : 'none';

  parentFilterEl.innerHTML = '<option value="">Todas as Categorias</option>';
  [...parents].sort().forEach(p => { const opt = document.createElement('option'); opt.value = p; opt.textContent = p; parentFilterEl.appendChild(opt); });
  parentFilterEl.style.display = parents.size > 0 ? '' : 'none';
}

function applyFilters() {
  const q    = searchInputEl.value.toLowerCase().trim();
  const type   = typeFilterEl.value;
  const game   = gameFilterEl.value;
  const level  = levelFilterEl.value;
  const parent = parentFilterEl.value;
  const sort   = sortSelectEl.value;

  filtered = allEntries.filter(e => {
    const name    = (e.name || '').toLowerCase();
    const desc    = stripHtml(e.system?.description || '').toLowerCase();
    const matchQ  = !q || name.includes(q) || desc.includes(q);
    const matchT  = !type || (e.system?.type || e.type || '') === type;
    const matchG  = !game || (e.system?.game || '') === game;
    const matchL  = !level || String(e.system?.level || '') === level;
    const matchP  = !parent || (e.system?.parentid || '') === parent;
    return matchQ && matchT && matchG && matchL && matchP;
  });

  filtered.sort((a, b) => {
    if (sort === 'name')  return (a.name || '').localeCompare(b.name || '', 'pt-BR');
    if (sort === 'level') return (parseInt(a.system?.level) || 0) - (parseInt(b.system?.level) || 0);
    if (sort === 'type')  return (a.system?.type || '').localeCompare(b.system?.type || '');
    return 0;
  });

  renderList();
  saveFiltersToSession();
}

function saveFiltersToSession() {
  const state = {
    q: searchInputEl.value,
    type: typeFilterEl.value,
    game: gameFilterEl.value,
    level: levelFilterEl.value,
    parent: parentFilterEl.value,
    sort: sortSelectEl.value
  };
  sessionStorage.setItem(STORAGE_KEYS.FILTERS, JSON.stringify(state));
}

function loadFiltersFromSession() {
  const saved = sessionStorage.getItem(STORAGE_KEYS.FILTERS);
  if (!saved) return;
  try {
    const state = JSON.parse(saved);
    if (state.q !== undefined) searchInputEl.value = state.q;
    if (state.type !== undefined) typeFilterEl.value = state.type;
    if (state.game !== undefined) gameFilterEl.value = state.game;
    if (state.level !== undefined) levelFilterEl.value = state.level;
    if (state.parent !== undefined) parentFilterEl.value = state.parent;
    if (state.sort !== undefined) sortSelectEl.value = state.sort;
  } catch (e) {
    console.error("Erro ao carregar filtros da sessão", e);
  }
}

function addRecentSearch(q) {
  if (!q || q.length < 2) return;
  let searches = getRecentSearches();
  searches = searches.filter(s => s.toLowerCase() !== q.toLowerCase());
  searches.unshift(q);
  searches = searches.slice(0, 5);
  localStorage.setItem(STORAGE_KEYS.SEARCHES, JSON.stringify(searches));
  renderRecentSearches();
}

function getRecentSearches() {
  const saved = localStorage.getItem(STORAGE_KEYS.SEARCHES);
  return saved ? JSON.parse(saved) : [];
}

function renderRecentSearches() {
  if (!recentSearchesListEl) return;
  const searches = getRecentSearches();
  recentSearchesListEl.innerHTML = searches.map(s => `<option value="${s}">`).join('');
}

function renderList() {
  listCountEl.textContent = `${filtered.length} ${filtered.length === 1 ? 'item' : 'itens'}`;
  if (filtered.length === 0) { setListState('empty'); return; }
  entryListEl.innerHTML = '';
  emptyStateEl.style.display = 'none';

  const frag = document.createDocumentFragment();
  for (let i = 0; i < filtered.length; i++) {
    const entry = filtered[i], subtype = entry.system?.type || '', color = colorForType(subtype);
    const level = parseInt(entry.system?.level) || 0, parent = entry.system?.parentid || '', game = entry.system?.game || '';
    const dots = levelDots(level), li = document.createElement('li');
    li.className = 'entry-item';

    const colorBar = document.createElement('div'); colorBar.className = 'entry-color'; colorBar.style.background = color;
    const body = document.createElement('div'); body.className = 'entry-body';
    
    const nameEl = document.createElement('div'); nameEl.className = 'entry-name'; nameEl.textContent = entry.name || '(sem nome)';
    const tagsEl = document.createElement('div'); tagsEl.className = 'entry-tags';
    
    const tagType = document.createElement('span'); tagType.className = 'tag tag-type'; tagType.textContent = typeLabel(subtype); tagsEl.appendChild(tagType);
    if (dots) { const t = document.createElement('span'); t.className = 'tag tag-level'; t.textContent = dots; tagsEl.appendChild(t); }
    if (parent) { const t = document.createElement('span'); t.className = 'tag tag-parent'; t.textContent = parent; tagsEl.appendChild(t); }
    if (game) { const t = document.createElement('span'); t.className = 'tag tag-game'; t.textContent = gameLabel(game); tagsEl.appendChild(t); }

    body.appendChild(nameEl); body.appendChild(tagsEl); li.appendChild(colorBar); li.appendChild(body);
    li.addEventListener('click', () => {
      entryListEl.querySelectorAll('.entry-item.active').forEach(el => el.classList.remove('active'));
      li.classList.add('active');
      activeEntry = entry;
      isEditMode = false;
      isFullView = false;
      showDetail(entry);
    });
    frag.appendChild(li);
  }
  entryListEl.appendChild(frag);
}

function showDetail(entry) {
  const sys = entry.system || {};
  detailPlaceholderEl.hidden = true;
  detailContentEl.hidden     = false;

  btnEdit.className = 'btn-crud';
  btnEdit.innerHTML = '<span class="material-symbols-outlined">edit</span> Editar';
  btnDelete.style.display = '';
  btnViewFull.style.display = isEditMode ? 'none' : '';

  const imgSrc = entry.img || '';
  if (imgSrc) { detailImgEl.src = '../' + imgSrc.replace(/^\.\.\//, ''); detailImgEl.style.display = 'block'; } else detailImgEl.style.display = 'none';
  if(isEditMode || isFullView) {
      const disabledAttr = isFullView ? 'disabled' : '';
      const readOnlyStyle = isFullView ? 'opacity: 0.8; cursor: default;' : '';
      
      detailNameEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:12px; width:100%; margin-bottom: 20px;">
          <input id="editName" type="text" value="${entry.name}" ${disabledAttr} style="width:100%;font-size:24px;background:#1a1423;color:#e8e0d5;border:1px solid #4a3f6b;padding:8px;border-radius:4px;${readOnlyStyle}" placeholder="Nome do Item">
          
          <div class="meta-edit-row" style="margin-top: 0;">
            <div class="meta-edit-group" style="flex: 3;">
              <label>Caminho da Imagem</label>
              <input id="editImg" type="text" value="${entry.img || ''}" ${disabledAttr} class="edit-meta-input" style="font-size: 13px; ${readOnlyStyle}" placeholder="Caminho da Imagem">
            </div>
            ${isFullView ? '' : `
            <div class="meta-edit-group" style="flex: 2;">
              <label>Ícones Padrão</label>
              <select id="iconQuickSelect" class="edit-meta-select" style="font-size: 13px;">
                <option value="">-- Selecionar --</option>
                <option value="systems/worldofdarkness/assets/img/items/power_vampire.svg">Poder (Vampiro)</option>
                <option value="systems/worldofdarkness/assets/img/items/power_werewolf.svg">Poder (Lobisomem)</option>
                <option value="systems/worldofdarkness/assets/img/items/power_mage.svg">Poder (Mago)</option>
                <option value="systems/worldofdarkness/assets/img/items/power_changeling.svg">Poder (Changeling)</option>
                <option value="systems/worldofdarkness/assets/img/items/armor.svg">Armadura</option>
                <option value="systems/worldofdarkness/assets/img/items/meleeweapons.svg">Arma Branca</option>
                <option value="systems/worldofdarkness/assets/img/items/rangedweapons.svg">Arma de Fogo</option>
                <option value="systems/worldofdarkness/assets/img/items/feature.svg">Qualidade/Defeito</option>
                <option value="systems/worldofdarkness/assets/img/items/ritual.svg">Ritual</option>
                <option value="icons/svg/item-bag.svg">Bolsa (Foundry)</option>
              </select>
            </div>`}
          </div>
        </div>
      `;
      
      const entryType = entry.type || '';
      
      const ITEM_TYPES = ['Power', 'Feature', 'Armor', 'Melee Weapon', 'Ranged Weapon', 'Item', 'Trait'];
      let itemTypeOptions = ITEM_TYPES.map(t => `<option value="${t}" ${entryType === t ? 'selected' : ''}>${t}</option>`).join('');
      if (entryType && !ITEM_TYPES.includes(entryType)) {
          itemTypeOptions += `<option value="${entryType}" selected>${entryType} (Outro)</option>`;
      }
      
      let typeInputHtml = `
        <div class="meta-edit-row">
          <div class="meta-edit-group">
            <label>Tipo de Item (Foundry)</label>
            <select id="editItemType" class="edit-meta-select" ${disabledAttr} style="${readOnlyStyle}">${itemTypeOptions}</select>
          </div>
      `;

      let currentType = sys.type || '';
      let typeOptions = Object.keys(TYPE_LABELS).map(k => `<option value="${k}" ${currentType === k ? 'selected' : ''}>${TYPE_LABELS[k]}</option>`).join('');
      if (currentType && !Object.keys(TYPE_LABELS).includes(currentType)) {
          const prettyType = currentType.replace('wod.types.', '').replace(/([A-Z])/g, ' $1').trim();
          typeOptions += `<option value="${currentType}" selected>${prettyType} (Outro)</option>`;
      }
      typeInputHtml += `
          <div class="meta-edit-group">
            <label>Subtipo (Sistema)</label>
            <select id="editType" class="edit-meta-select" ${disabledAttr} style="${readOnlyStyle}">${typeOptions}</select>
          </div>
        </div>
      `;
      
      detailBadgesEl.innerHTML = typeInputHtml;
      
      detailMetaEl.innerHTML = `
        <div class="meta-edit-row">
          <div class="meta-edit-group">
            <label>Categoria</label>
            <input id="editParent" type="text" value="${sys.parentid||''}" ${disabledAttr} class="edit-meta-input" placeholder="ex: Disciplinas" style="${readOnlyStyle}">
          </div>
          <div class="meta-edit-group">
            <label>Level</label>
            <input id="editLevel" type="number" value="${sys.level||0}" ${disabledAttr} class="edit-meta-input" min="0" style="${readOnlyStyle}">
          </div>
          <div class="meta-edit-group">
            <label>Ref</label>
            <input id="editRef" type="text" value="${sys.reference||''}" ${disabledAttr} class="edit-meta-input" placeholder="ex: V20 152" style="${readOnlyStyle}">
          </div>
          <div class="meta-edit-group">
            <label>Jogo</label>
            <select id="editGame" class="edit-meta-input" ${disabledAttr} style="${readOnlyStyle}">
              <option value="vampire" ${sys.game === 'vampire' ? 'selected' : ''}>Vampiro</option>
              <option value="werewolf" ${sys.game === 'werewolf' ? 'selected' : ''}>Lobisomem</option>
              <option value="mage" ${sys.game === 'mage' ? 'selected' : ''}>Mago</option>
              <option value="changeling" ${sys.game === 'changeling' ? 'selected' : ''}>Changeling</option>
              <option value="wraith" ${sys.game === 'wraith' ? 'selected' : ''}>Espectro</option>
              <option value="promethean" ${sys.game === 'promethean' ? 'selected' : ''}>Promethean</option>
              <option value="hunter" ${sys.game === 'hunter' ? 'selected' : ''}>Caçador</option>
              <option value="demon" ${sys.game === 'demon' ? 'selected' : ''}>Demônio</option>
              <option value="" ${!sys.game ? 'selected' : ''}>Nenhum</option>
            </select>
          </div>
        </div>
        <div class="meta-edit-row" style="margin-top: 10px;">
          <div class="meta-edit-group" style="flex: 2;">
            <label>Atributo (Dice1)</label>
            <input id="editDice1" type="text" value="${sys.dice1||''}" ${disabledAttr} class="edit-meta-input" placeholder="ex: intelligence" style="${readOnlyStyle}">
          </div>
          <div class="meta-edit-group" style="flex: 2;">
            <label>Habilidade (Dice2)</label>
            <input id="editDice2" type="text" value="${sys.dice2||''}" ${disabledAttr} class="edit-meta-input" placeholder="ex: occult" style="${readOnlyStyle}">
          </div>
          <div class="meta-edit-group">
            <label>Dificuldade</label>
            <input id="editDifficulty" type="number" value="${sys.difficulty||''}" ${disabledAttr} class="edit-meta-input" placeholder="ex: 6" style="${readOnlyStyle}">
          </div>
        </div>
        <div class="meta-edit-row checkboxes-row" style="margin-top: 15px;">
            <label class="checkbox-label"><input type="checkbox" id="editIsrollable" ${sys.isrollable ? 'checked' : ''} ${disabledAttr}> Rolável</label>
            <label class="checkbox-label"><input type="checkbox" id="editSpendWillpower" ${sys.spendwillpower ? 'checked' : ''} ${disabledAttr}> Gasta FW</label>
            <label class="checkbox-label"><input type="checkbox" id="editSpendBlood" ${sys.spendblood ? 'checked' : ''} ${disabledAttr}> Gasta Sangue</label>
            <label class="checkbox-label"><input type="checkbox" id="editSpendRage" ${sys.spendrage ? 'checked' : ''} ${disabledAttr}> Gasta Fúria</label>
            <label class="checkbox-label"><input type="checkbox" id="editSpendGnosis" ${sys.spendgnosis ? 'checked' : ''} ${disabledAttr}> Gasta Gnose</label>
            <label class="checkbox-label"><input type="checkbox" id="editSpendGlamour" ${sys.spendglamour ? 'checked' : ''} ${disabledAttr}> Gasta Glamour</label>
        </div>`;
      
      detailStatsEl.innerHTML = '';
      detailStatsEl.style.display = 'block';

      if (entryType === 'Melee Weapon' || entryType === 'Ranged Weapon') {
        const attackAttr = sys.attack?.attribute || 'dexterity';
        const attackAbility = sys.attack?.ability || 'melee';
        const damageAttr = sys.damage?.attribute || 'strength';
        const damageBonus = sys.damage?.bonus || 0;
        const damageType = sys.damage?.type || 'lethal';
        
        detailStatsEl.innerHTML = `
          <div class="weapon-edit-section">
            <div class="weapon-section-title">Stats de Arma</div>
            <div class="meta-edit-row">
              <div class="meta-edit-group">
                <label>Atributo Ataque</label>
                <select id="editAttackAttr" class="edit-meta-input" ${disabledAttr} style="${readOnlyStyle}">
                  <option value="dexterity" ${attackAttr === 'dexterity' ? 'selected' : ''}>Destreza</option>
                  <option value="strength" ${attackAttr === 'strength' ? 'selected' : ''}>Força</option>
                </select>
              </div>
              <div class="meta-edit-group">
                <label>Habilidade Ataque</label>
                <select id="editAttackAbility" class="edit-meta-input" ${disabledAttr} style="${readOnlyStyle}">
                  <option value="melee" ${attackAbility === 'melee' ? 'selected' : ''}>Armas Brancas</option>
                  <option value="firearms" ${attackAbility === 'firearms' ? 'selected' : ''}>Armas de Fogo</option>
                </select>
              </div>
              <div class="meta-edit-group">
                <label>Dificul.</label>
                <input id="editWeaponDiff" type="number" value="${sys.difficulty||6}" ${disabledAttr} class="edit-meta-input" style="${readOnlyStyle}">
              </div>
            </div>
            <div class="meta-edit-row" style="margin-top:10px;">
              <div class="meta-edit-group">
                <label>Bônus Dano</label>
                <input id="editDamageBonus" type="number" value="${damageBonus}" ${disabledAttr} class="edit-meta-input" style="${readOnlyStyle}">
              </div>
              <div class="meta-edit-group">
                <label>Tipo Dano</label>
                <select id="editDamageType" class="edit-meta-input" ${disabledAttr} style="${readOnlyStyle}">
                  <option value="bashing" ${damageType === 'bashing' ? 'selected' : ''}>Contusão</option>
                  <option value="lethal" ${damageType === 'lethal' ? 'selected' : ''}>Letal</option>
                  <option value="aggravated" ${damageType === 'aggravated' ? 'selected' : ''}>Agravado</option>
                </select>
              </div>
            </div>
          </div>
        `;
      }

      if (entryType === 'Armor') {
        detailStatsEl.innerHTML = `
          <div class="weapon-edit-section">
            <div class="weapon-section-title">Stats de Armadura</div>
            <div class="meta-edit-row">
              <div class="meta-edit-group"><label>Soak B</label><input id="editSoakBashing" type="number" value="${sys.soak?.bashing||0}" ${disabledAttr} class="edit-meta-input" style="${readOnlyStyle}"></div>
              <div class="meta-edit-group"><label>Soak L</label><input id="editSoakLethal" type="number" value="${sys.soak?.lethal||0}" ${disabledAttr} class="edit-meta-input" style="${readOnlyStyle}"></div>
              <div class="meta-edit-group"><label>Soak A</label><input id="editSoakAggravated" type="number" value="${sys.soak?.aggravated||0}" ${disabledAttr} class="edit-meta-input" style="${readOnlyStyle}"></div>
            </div>
          </div>
        `;
      }
      
      detailDescSectionEl.hidden = false;
      detailDescEl.innerHTML = `
        <div id="editDesc" class="editor-container" style="height:200px;background:#0d0914;color:#d4cfc9;border:1px solid #2d2442;">${sys.description||''}</div>`;
      
      detailDetailsSectionEl.hidden = false;
      detailDetailsEl.innerHTML = `
        <div id="editDetails" class="editor-container" style="height:150px;background:#0d0914;color:#d4cfc9;border:1px solid #2d2442;">${sys.details||''}</div>`;
      
      detailRefEl.textContent = '';
      
      setTimeout(() => {
          quillDesc = new Quill('#editDesc', { theme: 'snow', readOnly: isFullView });
          quillDesc.root.innerHTML = sys.description || '';
          quillDetails = new Quill('#editDetails', { theme: 'snow', readOnly: isFullView });
          quillDetails.root.innerHTML = sys.details || '';
          
          if (!isFullView) {
              const iconSel = g('iconQuickSelect');
              const imgInput = g('editImg');
              if (iconSel && imgInput) {
                iconSel.addEventListener('change', () => { if (iconSel.value) { imgInput.value = iconSel.value; detailImgEl.src = '../' + iconSel.value; detailImgEl.style.display = 'block'; } });
                imgInput.addEventListener('input', () => { detailImgEl.src = '../' + imgInput.value.replace(/^\.\.\//, ''); detailImgEl.style.display = imgInput.value ? 'block' : 'none'; });
              }
          }
      }, 0);
      
      if (isFullView) {
          btnEdit.className = 'btn-crud';
          btnEdit.innerHTML = '<span class="material-symbols-outlined">edit</span> Editar';
          btnDelete.style.display = '';
      } else {
          btnEdit.className = 'btn-crud btn-primary';
          btnEdit.innerHTML = '<span class="material-symbols-outlined">save</span> Salvar';
          btnDelete.style.display = 'none';
      }
  } else {
      detailNameEl.textContent = entry.name || '(sem nome)';
      const entryType = entry.type || '';
      const subtype = sys.type || '', level = parseInt(sys.level) || 0, game = sys.game || '', ref = sys.reference || '', dots = levelDots(level);
      detailBadgesEl.innerHTML = '';
      
      if (entryType) { 
        const b = document.createElement('span'); 
        b.className = 'badge badge-type'; 
        b.textContent = entryType; 
        detailBadgesEl.appendChild(b); 
      }
      if (subtype && subtype !== entryType) { const b = document.createElement('span'); b.className = 'badge badge-type'; b.style.background = '#4a3f6b'; b.textContent = typeLabel(subtype); detailBadgesEl.appendChild(b); }
      if (dots) { const b = document.createElement('span'); b.className = 'badge badge-level'; b.textContent = `${dots} Nível ${level}`; detailBadgesEl.appendChild(b); }
      if (ref) { const b = document.createElement('span'); b.className = 'badge badge-ref'; b.textContent = `📖 ${ref}`; detailBadgesEl.appendChild(b); }

      const metaParts = [];
      if (sys.parentid) metaParts.push(`<strong>Categoria:</strong> ${sys.parentid}`);
      if (sys.category && sys.category !== sys.type) metaParts.push(`<strong>Classe:</strong> ${sys.category}`);
      detailMetaEl.innerHTML = metaParts.join(' &nbsp;·&nbsp; ');
      
      let techHtml = `
        <div class="technical-grid">
          <div class="tech-item"><label>Dice 1</label><span>${sys.dice1 || '—'}</span></div>
          <div class="tech-item"><label>Dice 2</label><span>${sys.dice2 || '—'}</span></div>
          <div class="tech-item"><label>Dificul.</label><span>${sys.difficulty || '—'}</span></div>
          <div class="tech-item"><label>Sistema</label><span>${gameLabel(game) || '—'}</span></div>
        </div>
        <div class="tech-checkboxes">
          <span class="tech-check ${sys.isrollable?'active':''}">Rolável</span>
          <span class="tech-check ${sys.spendwillpower?'active':''}">Força Vontade</span>
          <span class="tech-check ${sys.spendblood?'active':''}">Sangue</span>
          <span class="tech-check ${sys.spendrage?'active':''}">Fúria</span>
          <span class="tech-check ${sys.spendgnosis?'active':''}">Gnose</span>
          <span class="tech-check ${sys.spendglamour?'active':''}">Glamour</span>
        </div>
      `;

      if (entryType.includes('Weapon')) {
          techHtml += `
            <div class="technical-grid" style="margin-top:10px; border-top:1px solid #2d2442; padding-top:10px;">
              <div class="tech-item"><label>Dano</label><span>${sys.damage?.attribute || ''} + ${sys.damage?.bonus || 0} (${sys.damage?.type || ''})</span></div>
              <div class="tech-item"><label>Ataque</label><span>${sys.attack?.attribute || ''} + ${sys.attack?.ability || ''}</span></div>
              <div class="tech-item"><label>Ocult.</label><span>${sys.conceal || '—'}</span></div>
            </div>
          `;
      } else if (entryType === 'Armor') {
          techHtml += `
             <div class="technical-grid" style="margin-top:10px; border-top:1px solid #2d2442; padding-top:10px;">
              <div class="tech-item"><label>Absorção</label><span>B:${sys.soak?.bashing} L:${sys.soak?.lethal} A:${sys.soak?.aggravated}</span></div>
              <div class="tech-item"><label>Penalidade</label><span>${sys.dexpenalty || 0}</span></div>
            </div>
          `;
      }

      detailStatsEl.innerHTML = techHtml;
      if (!detailStatsEl.classList.contains('show-full')) {
          detailStatsEl.style.display = 'none';
      } else {
          detailStatsEl.style.display = 'block';
      }
      
      const desc = sys.description || '';
      detailDescSectionEl.hidden = !(desc && desc.trim() && desc !== '<p></p>');
      if (!detailDescSectionEl.hidden) detailDescEl.innerHTML = desc;

      const details = sys.details || '';
      detailDetailsSectionEl.hidden = !(details && details.trim() && details !== '<p></p>');
      if (!detailDetailsSectionEl.hidden) detailDetailsEl.innerHTML = details;
      
      detailRefEl.textContent = ref ? `Referência: ${ref}` : '';
  }
}

btnEdit.addEventListener('click', async () => {
    if (!activeEntry || !activePack) return;
    
    if (isEditMode) {
        const itemData = { ...activeEntry };
        itemData.name = g('editName').value;
        itemData.img = g('editImg').value;
        
        const editItemTypeEl = g('editItemType');
        if (editItemTypeEl) itemData.type = editItemTypeEl.value;
        
        const editTypeEl = g('editType');
        if (editTypeEl) {
            if (!itemData.system) itemData.system = {};
            itemData.system.type = editTypeEl.value;
        }
        
        if (!itemData.system) itemData.system = {};
        itemData.system.parentid = g('editParent').value;
        itemData.system.level = g('editLevel').value;
        itemData.system.reference = g('editRef').value;
        itemData.system.game = g('editGame').value;
        itemData.system.dice1 = g('editDice1').value;
        itemData.system.dice2 = g('editDice2').value;
        itemData.system.difficulty = g('editDifficulty').value;
        itemData.system.isrollable = g('editIsrollable')?.checked || false;
        itemData.system.spendwillpower = g('editSpendWillpower')?.checked || false;
        itemData.system.spendblood = g('editSpendBlood')?.checked || false;
        itemData.system.spendrage = g('editSpendRage')?.checked || false;
        itemData.system.spendgnosis = g('editSpendGnosis')?.checked || false;
        itemData.system.spendglamour = g('editSpendGlamour')?.checked || false;
        itemData.system.description = quillDesc ? quillDesc.root.innerHTML : g('editDesc').value;
        itemData.system.details = quillDetails ? quillDetails.root.innerHTML : g('editDetails').value;

        const entryType = itemData.type || '';
        if (entryType === 'Melee Weapon' || entryType === 'Ranged Weapon') {
            itemData.system.attack = {
                attribute: g('editAttackAttr').value,
                ability: g('editAttackAbility').value,
                isrollable: true
            };
            itemData.system.damage = {
                attribute: g('editDamageAttr').value,
                bonus: parseInt(g('editDamageBonus').value) || 0,
                type: g('editDamageType').value
            };
            itemData.system.difficulty = g('editWeaponDiff').value;
        }

        if (entryType === 'Armor') {
            itemData.system.soak = {
                bashing: parseInt(g('editSoakBashing').value) || 0,
                lethal: parseInt(g('editSoakLethal').value) || 0,
                aggravated: parseInt(g('editSoakAggravated').value) || 0
            };
            itemData.system.dexpenalty = parseInt(g('editDexPenalty').value) || 0;
        }
        
        try {
            if (GITHUB_CONFIG.token && !isLocalActive()) {
              toast("Salvando no GitHub...");
              const idx = allEntries.findIndex(e => e._id === itemData._id);
              if (idx !== -1) allEntries[idx] = itemData;
              const jsonl = allEntries.map(e => JSON.stringify(e)).join('\n') + '\n';
              const cleanPath = activePack.file;
              const fullPath = GITHUB_CONFIG.basePath ? `${GITHUB_CONFIG.basePath}/packs/${cleanPath}` : `packs/${cleanPath}`;
              await commitToGitHub(fullPath, jsonl, `Edit: ${itemData.name}`);
              toast("✓ Salvo no GitHub! Sincronizando...");
              isEditMode = false;
              startCooldown(60);
            } else {
              const resp = await fetch(API_BASE+'/save', {
                  method: 'POST', headers: {'Content-Type': 'application/json'},
                  body: JSON.stringify({ pack: activePack.file, item: itemData })
              });
              if (!resp.ok) throw new Error('Falha ao salvar');
              toast('✓ Módulo Atualizado com Sucesso!', 3000);
              isEditMode = false;
              const idx = allEntries.findIndex(e => e._id === itemData._id);
              if (idx !== -1) allEntries[idx] = itemData;
              applyFilters();
              showDetail(itemData);
            }
        } catch(e) {
            toast('Erro: '+e.message, 4000);
        }
    } else {
        isEditMode = true;
        showDetail(activeEntry);
    }
});

btnViewFull.addEventListener('click', () => {
    if (!activeEntry) return;
    isFullView = !isFullView;
    if (isFullView) isEditMode = false;
    showDetail(activeEntry);
    btnViewFull.classList.toggle('active', isFullView);
    btnViewFull.style.background = isFullView ? '#4a3f6b' : '#2a3a5a';
});

btnDelete.addEventListener('click', async () => {
    if (!activeEntry || !activePack || isEditMode) return;
    if (!confirm('Tem certeza que deseja deletar permanentemente este registro do compêndio?')) return;
    
    try {
    if (GITHUB_CONFIG.token && !isLocalActive()) {
      toast("Deletando no GitHub...");
      allEntries = allEntries.filter(e => e._id !== activeEntry._id);
      const jsonl = allEntries.map(e => JSON.stringify(e)).join('\n') + '\n';
      const cleanPath = activePack.file;
      const fullPath = GITHUB_CONFIG.basePath ? `${GITHUB_CONFIG.basePath}/packs/${cleanPath}` : `packs/${cleanPath}`;
      await commitToGitHub(fullPath, jsonl, `Delete: ${activeEntry.name}`);
      toast("✓ Deletado no GitHub! Sincronizando...");
      startCooldown(60);
    } else {
      const res = await fetch(`${API_BASE}/delete`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          pack: activePack.file,
          id: activeEntry._id
        })
      });
      if (!res.ok) throw new Error("Erro ao deletar no servidor local");
      toast("✓ Registro deletado!");
      allEntries = allEntries.filter(e => e._id !== activeEntry._id);
      activeEntry = null;
      detailContentEl.hidden = true;
      detailPlaceholderEl.hidden = false;
      renderList();
    }
  } catch (err) {
    toast(`Erro: ${err.message}`);
  }
});

if(btnNewRecord) {
    btnNewRecord.addEventListener('click', () => {
        if(!activePack) return alert('Selecione um compêndio (pasta) à esquerda primeiro!');
        activeEntry = {
            _id: genId(), 
            name: "Novo Item", 
            type: "Power", 
            img: "../systems/worldofdarkness/assets/img/items/power_vampire.svg",
            system: {
                iscreated: true,
                isactive: false,
                isvisible: true,
                version: "3.1.0",
                parentid: "",
                worldanvil: "",
                reference: "",
                description: "<p></p>",
                details: "",
                property: [],
                bonuslist: [],
                type: "wod.types.disciplinepower",
                level: "1",
                value: 0,
                max: 5,
                category: "wod.power.thaumaturgy",
                dice1: "",
                dice2: "",
                bonus: 0,
                difficulty: "",
                isrollable: false,
                spendwillpower: false,
                spendrage: false,
                spendgnosis: false,
                spendblood: false,
                spendglamour: false,
                game: "vampire",
                arttype: ""
            },
            effects: [],
            flags: {
                core: {}
            },
            _stats: {
                systemId: "worldofdarkness",
                systemVersion: "3.3.4",
                coreVersion: "11.306",
                createdTime: Date.now(),
                modifiedTime: Date.now(),
                lastModifiedBy: "CompendiumEditor"
            },
            ownership: {
                default: 3
            },
            folder: null,
            sort: 0
        };
        isEditMode = true;
        showDetail(activeEntry);
    });
}

searchInputEl.addEventListener('input',   applyFilters);
searchInputEl.addEventListener('change', () => addRecentSearch(searchInputEl.value));
typeFilterEl.addEventListener('change',   applyFilters);
gameFilterEl.addEventListener('change',   applyFilters);
levelFilterEl.addEventListener('change',  applyFilters);
parentFilterEl.addEventListener('change', applyFilters);
sortSelectEl.addEventListener('change',   applyFilters);
detailCloseEl.addEventListener('click', () => {
  detailContentEl.hidden = true; detailPlaceholderEl.hidden = false; activeEntry = null;
  isEditMode = false; isFullView = false;
  entryListEl.querySelectorAll('.entry-item.active').forEach(el => el.classList.remove('active'));
});

btnSettings.addEventListener('click', () => {
  settingsModal.style.display = 'flex';
  const config = JSON.parse(localStorage.getItem(STORAGE_KEYS.GITHUB) || '{}');
  g('ghToken').value = config.token || '';
  g('ghOwner').value = config.owner || '';
  g('ghRepo').value = config.repo || '';
  g('ghBranch').value = config.branch || 'main';
  g('ghPath').value = config.basePath || 'wod20-compendium-pt-br';
});

closeSettings.addEventListener('click', () => settingsModal.style.display = 'none');
saveSettings.addEventListener('click', saveGitHubConfigUI);
clearSettings.addEventListener('click', clearGitHubConfigUI);

window.addEventListener('click', (e) => {
  if (e.target === settingsModal) settingsModal.style.display = 'none';
});

// Initialization
loadGitHubConfig();
buildSidebar();

// Load first pack automatically
const firstSidebarItem = fileListEl.querySelector('.file-list__item');
if (firstSidebarItem) {
  firstSidebarItem.classList.add('active');
  loadPackEntries(PACK_FILES[0]).then(n => {
    const el = document.getElementById('fcount-0');
    if (el) el.textContent = n;
  });
}

// Resize Handle Logic
document.addEventListener('mousedown', function(e) {
  if (e.target.classList.contains('resize-handle')) {
    e.preventDefault();
    const handle = e.target;
    const targetId = handle.getAttribute('data-target');
    const targetEl = document.getElementById(targetId);
    const startY = e.clientY;
    const startHeight = parseInt(document.defaultView.getComputedStyle(targetEl).height, 10);

    function onMouseMove(e) {
      const newHeight = startHeight + e.clientY - startY;
      if (newHeight > 100) targetEl.style.height = newHeight + 'px';
    }

    function onMouseUp() {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseup', onMouseUp);
    }

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
  }
});
