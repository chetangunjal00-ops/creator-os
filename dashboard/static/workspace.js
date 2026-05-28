(function () {
  const slug = window.location.pathname.split('/').filter(Boolean).pop();
  const stages = ['idea', 'prompting', 'generating', 'editing', 'posting', 'archived'];
  const stageLabels = {
    idea: 'Idea',
    prompting: 'Prompting',
    generating: 'Generating',
    editing: 'Editing',
    posting: 'Posting',
    archived: 'Archived',
  };
  const platformLabels = ['Instagram', 'Fanvue', 'TikTok', 'X'];

  let workspaceName = 'workspace';
  let currentIdentity = {};
  let calendarItems = [];
  let calendarMonth = '';
  let assetOptions = [];
  let exportItems = [];
  const promptState = {
    items: [],
    query: '',
    category: 'all',
    folder: 'all',
  };

  function element(id) {
    return document.getElementById(id);
  }

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"]/g, character => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
    }[character]));
  }

  async function getJson(url, options) {
    const response = await fetch(url, options);
    if (!response.ok) throw new Error(await response.text());
    return response.json();
  }

  async function sendJson(url, method, body) {
    return getJson(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
  }

  function titleize(value) {
    return String(value || '').replace(/[_-]+/g, ' ').replace(/\b\w/g, character => character.toUpperCase());
  }

  function todayInputDate() {
    const now = new Date();
    const offset = now.getTimezoneOffset();
    return new Date(now.getTime() - offset * 60000).toISOString().slice(0, 10);
  }

  function currentMonthValue() {
    return todayInputDate().slice(0, 7);
  }

  function avatarMarkup(identity, fallbackName) {
    const initials = identity.initials || String(fallbackName || 'OS').slice(0, 2).toUpperCase();
    if (identity.avatar_url) {
      return `<img src="${escapeHtml(identity.avatar_url)}" alt="${escapeHtml(identity.display_name || fallbackName)} avatar" loading="lazy">`;
    }
    return `<span>${escapeHtml(initials)}</span>`;
  }

  function renderAvatar(targetId, identity, fallbackName) {
    const target = element(targetId);
    if (target) target.innerHTML = avatarMarkup(identity, fallbackName);
  }

  function miniMetric(label, value) {
    return `<article class="rounded-3xl border border-white/10 bg-black/20 p-4"><span class="block text-[11px] uppercase tracking-[0.18em] text-zinc-500">${escapeHtml(label)}</span><strong class="mt-3 block text-2xl font-semibold text-zinc-100">${escapeHtml(value)}</strong></article>`;
  }

  function fileRow(file) {
    const extension = (file.extension || '').replace('.', '').toUpperCase() || 'FILE';
    return `<article class="asset-row">
      <div class="asset-thumb">
${(() => {
    const path = (file.path || "").toLowerCase();

    if (
        path.endsWith(".mp4") ||
        path.endsWith(".webm") ||
        path.endsWith(".mov")
    ) {
        return `
            <video
                src="/${file.path}"
                muted
                autoplay
                loop
                playsinline
            ></video>
        `;
    }

    if (
        path.endsWith(".png") ||
        path.endsWith(".jpg") ||
        path.endsWith(".jpeg") ||
        path.endsWith(".webp")
    ) {
        return `
            <img
                src="/${file.path}"
                alt="${file.name}"
            >
        `;
    }

    return `<span>${extension}</span>`;
})()}
</div>
      <div class="min-w-0 flex-1">
        <strong class="block truncate text-sm font-medium text-zinc-100">${escapeHtml(file.name || file.filename)}</strong>
        <p class="mt-1 truncate text-xs text-zinc-500">${escapeHtml(file.path)}</p>
      </div>
    </article>`;
  }

  function identityCard(label, value, detail) {
    return `<article class="rounded-3xl border border-white/10 bg-white/[0.03] p-4 shadow-insetline">
      <span class="block text-[11px] uppercase tracking-[0.18em] text-zinc-500">${escapeHtml(label)}</span>
      <strong class="mt-3 block truncate text-lg font-semibold text-zinc-100">${escapeHtml(value || 'Not set')}</strong>
      <p class="mt-2 text-xs leading-5 text-zinc-500">${escapeHtml(detail)}</p>
    </article>`;
  }

  function identityProfileCard(identity, fallbackName) {
    return `<article class="identity-profile-card rounded-3xl border border-white/10 bg-white/[0.03] p-4 shadow-insetline">
      <div class="flex items-center gap-4">
        <div class="profile-avatar profile-avatar-md">${avatarMarkup(identity, fallbackName)}</div>
        <div class="min-w-0">
          <span class="block text-[11px] uppercase tracking-[0.18em] text-zinc-500">Profile Identity</span>
          <strong class="mt-2 block truncate text-lg font-semibold text-zinc-100">${escapeHtml(identity.display_name || fallbackName)}</strong>
          <p class="mt-1 text-xs leading-5 text-zinc-500">${escapeHtml(identity.avatar_url ? 'Avatar loaded from profile folder' : 'Fallback initials avatar')}</p>
        </div>
      </div>
    </article>`;
  }

  function identityMetadataCards(identity) {
    const metadataCards = [
      identityCard('Niche', identity.niche || 'Not set', 'Editable profile identity field'),
      identityCard('Tone', identity.tone || 'Not set', 'Editable profile identity field'),
      identityCard('Platform Focus', identity.platform_focus || 'Not set', 'Editable profile identity field'),
    ];
    const extraEntries = Object.entries(identity.metadata || {});
    if (!extraEntries.length) return metadataCards;
    return [
      ...metadataCards,
      ...extraEntries.slice(0, 5).map(([key, value]) => identityCard(titleize(key), value, 'Loaded from identity.json')),
    ];
  }

  function renderBrandNotes(notes) {
    if (!notes.length) {
      return `<div class="empty-card">No local brand notes yet. Add brand_notes.md or brand_notes.txt inside the ${escapeHtml(workspaceName)} folder to populate this section.</div>`;
    }
    return notes.map(note => `<article class="setting-row"><span>${escapeHtml(note)}</span><strong>Note</strong></article>`).join('');
  }

  function promptMetric(label, value) {
    return `<article class="rounded-3xl border border-white/10 bg-black/20 p-3"><span class="block text-[10px] uppercase tracking-[0.16em] text-zinc-500">${escapeHtml(label)}</span><strong class="mt-2 block text-lg font-semibold text-zinc-100">${escapeHtml(value)}</strong></article>`;
  }

  function promptMatches(prompt) {
    const query = promptState.query.toLowerCase();
    const category = prompt.category || 'general';
    const folder = prompt.folder || category;
    if (promptState.category !== 'all' && promptState.category !== category) return false;
    if (promptState.folder !== 'all' && promptState.folder !== folder) return false;
    if (!query) return true;
    return [
      prompt.title,
      category,
      folder,
      prompt.notes,
      prompt.prompt_text,
      ...(prompt.tags || []),
    ].join(' ').toLowerCase().includes(query);
  }

  function promptTags(prompt) {
    const tags = prompt.tags && prompt.tags.length
      ? prompt.tags.map(tag => `<span>${escapeHtml(tag)}</span>`).join('')
      : '<span>untagged</span>';
    return `<div class="mt-3 flex flex-wrap gap-1.5 text-[11px] text-zinc-500">${tags}</div>`;
  }

  function promptPreview(prompt) {
    const text = String(prompt.prompt_text || '').replace(/\s+/g, ' ').trim();
    return text.length > 240 ? `${text.slice(0, 240)}...` : text;
  }

  function promptActionButton(label, promptId, action, extraClass = '') {
    return `<button class="copy-button ${extraClass}" type="button" data-prompt-id="${escapeHtml(promptId)}" data-prompt-action="${escapeHtml(action)}">${escapeHtml(label)}</button>`;
  }

  function promptCard(prompt) {
    const folder = prompt.folder || prompt.category || 'general';
    return `<article class="prompt-card">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div class="min-w-0">
          <div class="flex flex-wrap gap-2 text-[11px] uppercase tracking-[0.18em] text-zinc-500">
            <span>${escapeHtml(prompt.category || 'general')}</span>
            <span>${escapeHtml(folder)}</span>
            <span>${escapeHtml(prompt.quality_rating || 0)}/5</span>
            ${prompt.favorite ? '<span>favorite</span>' : ''}
            ${(prompt.versions || []).length ? `<span>${escapeHtml((prompt.versions || []).length)} versions</span>` : ''}
          </div>
          <h4 class="mt-3 text-lg font-semibold text-zinc-100">${escapeHtml(prompt.title)}</h4>
        </div>
        <div class="flex flex-wrap gap-2">
          ${promptActionButton('Copy', prompt.id, 'copy')}
          ${promptActionButton(prompt.favorite ? 'Unfavorite' : 'Favorite', prompt.id, 'favorite')}
          ${promptActionButton('Duplicate', prompt.id, 'duplicate')}
          ${promptActionButton('Delete', prompt.id, 'delete', 'delete-button')}
        </div>
      </div>
      <p class="mt-4 rounded-3xl border border-white/10 bg-black/20 p-4 text-sm leading-6 text-zinc-300">${escapeHtml(promptPreview(prompt))}</p>
      ${promptTags(prompt)}
      ${(prompt.linked_assets || []).length ? `<div class="linked-assets-strip">${prompt.linked_assets.slice(0, 4).map(asset => `<span>${escapeHtml(asset.filename)} · ${escapeHtml(asset.status)}</span>`).join('')}</div>` : ''}
      ${prompt.notes ? `<p class="mt-3 text-xs leading-5 text-zinc-500">${escapeHtml(prompt.notes)}</p>` : ''}
    </article>`;
  }

  function promptSummary() {
    const categories = new Set(promptState.items.map(item => item.category || 'general'));
    const folders = new Set(promptState.items.map(item => item.folder || item.category || 'general'));
    return {
      total: promptState.items.length,
      categories: categories.size,
      folders: folders.size,
      favorites: promptState.items.filter(item => item.favorite).length,
    };
  }

  function renderPromptFilters() {
    const categoryFilter = element('promptCategoryFilter');
    const folderFilter = element('promptFolderFilter');
    const categories = [...new Set(promptState.items.map(item => item.category || 'general'))].sort();
    const folders = [...new Set(promptState.items.map(item => item.folder || item.category || 'general'))].sort();
    if (promptState.category !== 'all' && !categories.includes(promptState.category)) promptState.category = 'all';
    if (promptState.folder !== 'all' && !folders.includes(promptState.folder)) promptState.folder = 'all';
    categoryFilter.innerHTML = ['<option value="all">All categories</option>', ...categories.map(category => `<option value="${escapeHtml(category)}">${escapeHtml(category)}</option>`)].join('');
    folderFilter.innerHTML = ['<option value="all">All folders</option>', ...folders.map(folder => `<option value="${escapeHtml(folder)}">${escapeHtml(folder)}</option>`)].join('');
    categoryFilter.value = promptState.category;
    folderFilter.value = promptState.folder;
  }

  function renderPromptVault(summary = promptSummary()) {
    const filtered = promptState.items.filter(promptMatches);
    element('promptVaultMetrics').innerHTML = [
      promptMetric('Prompts', summary.total || 0),
      promptMetric('Shown', filtered.length),
      promptMetric('Folders', summary.folders || 0),
      promptMetric('Favorites', summary.favorites || 0),
    ].join('');
    element('promptFiles').innerHTML = filtered.length
      ? filtered.map(promptCard).join('')
      : '<div class="empty-card">No saved prompts match the current search.</div>';
  }

  function renderPromptLibrary(summary) {
    renderPromptFilters();
    renderPromptVault(summary);
  }

  async function refreshPrompts() {
    const promptData = await getJson(`/api/influencers/${slug}/prompts`);
    promptState.items = promptData.items;
    renderPromptLibrary(promptData.summary);
    updatePromptSelects();
    return promptData;
  }

  function updatePromptSelects() {
    const options = ['<option value="">No prompt</option>', ...promptState.items.map(prompt => `<option value="${escapeHtml(prompt.id)}">${escapeHtml(prompt.title)}</option>`)].join('');
    document.querySelectorAll('select[name="prompt_id"]').forEach(select => {
      const current = select.value;
      select.innerHTML = options;
      select.value = current;
    });
  }

  function updateAssetSelects() {
    const options = ['<option value="">No asset</option>', ...assetOptions.map(asset => `<option value="${escapeHtml(asset.path)}">${escapeHtml(asset.filename)}</option>`)].join('');
    document.querySelectorAll('select[name="asset_path"]').forEach(select => {
      const current = select.value;
      select.innerHTML = options;
      select.value = current;
    });
  }

  async function refreshAssetOptions() {
    const data = await getJson(`/api/influencers/${slug}/assets?limit=200`);
    assetOptions = data.items || [];
    updateAssetSelects();
    return data;
  }

  function fillIdentityForm(identity) {
    const form = element('identityForm');
    form.elements.display_name.value = identity.display_name || workspaceName;
    form.elements.accent_color.value = identity.accent_color || '';
    form.elements.bio.value = identity.bio || '';
    form.elements.niche.value = identity.niche || '';
    form.elements.tone.value = identity.tone || '';
    form.elements.platform_focus.value = identity.platform_focus || '';
    form.elements.status_line.value = identity.status_line || '';
  }

  function renderIdentity(identity, data, promptData) {
    currentIdentity = identity;
    const accentRgb = identity.accent_rgb || data.theme.rgb;
    workspaceName = data.name;
    document.title = `${identity.display_name || data.name} Workspace | AI Influencer OS`;
    document.documentElement.style.setProperty('--profile-rgb', accentRgb);
    document.documentElement.style.setProperty('--profile-soft-rgb', data.theme.soft_rgb);
    element('pageGlow').style.background = `radial-gradient(circle at top left, rgba(32, 184, 216, 0.18), transparent 34rem), radial-gradient(circle at 85% 12%, rgba(${accentRgb}, 0.2), transparent 30rem), linear-gradient(135deg, #061535 0%, #0b2a61 48%, #123c82 100%)`;
    element('accentSwatch').style.background = identity.accent_color || `rgba(${accentRgb}, 0.28)`;
    element('accentName').textContent = identity.accent_color || data.theme.accent;
    element('profileName').textContent = `${identity.display_name || data.name} Workspace`;
    element('profileStatusLine').textContent = identity.status_line || 'Local identity profile';
    element('profileBio').textContent = identity.bio || 'Local workspace for identity notes, prompt inventory, assets, and operating metrics. Creative choices remain manual.';
    element('recentAssetsTitle').textContent = `Latest ${data.name} Files`;
    element('promptVaultTitle').textContent = `${data.name} Prompts`;
    element('assetSourceLabel').textContent = `/${data.slug}`;
    element('assetBrowserNav').href = `/influencers/${data.slug}/assets`;
    element('assetBrowserLink').href = `/influencers/${data.slug}/assets`;
    element('promptArchiveLink').href = '/prompts?influencer=' + encodeURIComponent(data.name);
    element('profileRoot').textContent = data.root;
    renderAvatar('sidebarAvatar', identity, data.name);
    renderAvatar('headerAvatar', identity, data.name);
    const profileHero = element('overview');
    const profileBanner = element('profileBanner');
    if (identity.banner_url) {
      profileHero.classList.add('has-banner');
      profileBanner.style.backgroundImage = `linear-gradient(90deg, rgba(6, 21, 53, 0.92), rgba(13, 55, 128, 0.58)), url("${identity.banner_url}")`;
    } else {
      profileHero.classList.remove('has-banner');
      profileBanner.style.backgroundImage = '';
    }
    element('profileMetrics').innerHTML = [
      miniMetric('Files', Object.values(data.folder_counts).reduce((sum, count) => sum + count, 0)),
      miniMetric('Prompts', promptData.summary.total || 0),
      miniMetric('Recent', data.recent_content.length),
      miniMetric('Assets', data.assets.length),
    ].join('');
    element('identityOverview').innerHTML = [
      identityProfileCard(identity, data.name),
      identityCard('Status', identity.status_line || 'Ready', 'Optional status line from identity.json'),
      identityCard('Accent', identity.accent_color || data.theme.accent, identity.accent_color ? 'Loaded from identity.json' : 'Workspace theme fallback'),
      identityCard('Profile Folder', identity.profile_folder_exists ? 'Detected' : 'Fallback', `${data.slug}/profile/avatar.jpg, banner.jpg, identity.json`),
      ...identityMetadataCards(identity),
    ].join('');
    fillIdentityForm(identity);
  }

  async function refreshIdentity() {
    const [data, promptData] = await Promise.all([
      getJson(`/api/influencers/${slug}`),
      refreshPrompts(),
    ]);
    renderIdentity(data.identity || {}, data, promptData);
    element('recentContent').innerHTML = data.recent_content.length ? data.recent_content.map(fileRow).join('') : '<div class="empty-card">No recent content files yet.</div>';
    element('brandNotes').innerHTML = renderBrandNotes(data.brand_notes || []);
    return data;
  }

  async function uploadProfileFile(kind, file) {
    if (!file) return;
    const status = element('identityStatus');
    status.textContent = `Uploading ${kind}...`;
    const response = await fetch(`/api/influencers/${slug}/profile/${kind}?filename=${encodeURIComponent(file.name)}`, {
      method: 'POST',
      headers: {
        'Content-Type': file.type || 'application/octet-stream',
        'x-filename': file.name,
      },
      body: file,
    });
    if (!response.ok) throw new Error(await response.text());
    status.textContent = `${titleize(kind)} updated.`;
    await refreshIdentity();
  }

  function workflowCard(task) {
    const stage = stages.includes(task.stage) ? task.stage : 'idea';
    const stageIndex = stages.indexOf(stage);
    const previousStage = stages[Math.max(stageIndex - 1, 0)];
    const nextStage = stages[Math.min(stageIndex + 1, stages.length - 1)];
    return `<article class="kanban-card" draggable="true" data-task-id="${escapeHtml(task.id)}" data-task-influencer="${escapeHtml(task.influencer || workspaceName)}">
      <strong>${escapeHtml(task.title)}</strong>
      <div class="mt-3 flex flex-wrap gap-1.5 text-[11px] text-zinc-500">
        <span>${escapeHtml(task.influencer || workspaceName)}</span>
        ${task.platform ? `<span>${escapeHtml(task.platform)}</span>` : '<span>local task</span>'}
        ${task.due_date ? `<span>${escapeHtml(task.due_date)}</span>` : ''}
      </div>
      ${task.notes ? `<p>${escapeHtml(task.notes)}</p>` : ''}
      <div class="kanban-touch-actions">
        <button type="button" data-workflow-move="${escapeHtml(previousStage)}" ${stageIndex === 0 ? 'disabled' : ''}>Back</button>
        <button type="button" data-workflow-move="${escapeHtml(nextStage)}" ${stageIndex === stages.length - 1 ? 'disabled' : ''}>Next</button>
      </div>
    </article>`;
  }

  function renderWorkflow(data) {
    element('workflowStatus').textContent = `${data.total || 0} production tasks`;
    element('workflowBoard').innerHTML = stages.map(stage => {
      const items = (data.columns && data.columns[stage]) || [];
      return `<section class="kanban-column" data-stage="${escapeHtml(stage)}">
        <div class="kanban-column-head">
          <strong>${escapeHtml(stageLabels[stage])}</strong>
          <span>${items.length}</span>
        </div>
        <div class="kanban-dropzone">${items.length ? items.map(workflowCard).join('') : '<div class="empty-card">No cards</div>'}</div>
      </section>`;
    }).join('');
  }

  async function refreshWorkflow() {
    const scope = element('workflowScope').value || 'workspace';
    const data = await getJson(`/api/influencers/${slug}/workflow?scope=${encodeURIComponent(scope)}`);
    renderWorkflow(data);
  }

  async function moveWorkflowTask(card, stage) {
    if (!card || !stage) return;
    const taskInfluencer = card.dataset.taskInfluencer ? card.dataset.taskInfluencer.toLowerCase() : slug;
    await sendJson(`/api/influencers/${taskInfluencer}/workflow/${card.dataset.taskId}`, 'PATCH', { stage });
    await refreshWorkflow();
    await refreshAnalytics();
  }

  function groupCalendarItems(items) {
    return items.reduce((groups, item) => {
      (groups[item.scheduled_date] ||= []).push(item);
      return groups;
    }, {});
  }

  function calendarCell(day, dateValue, items) {
    return `<button class="calendar-day" type="button" data-date="${escapeHtml(dateValue)}">
      <span>${escapeHtml(day)}</span>
      <div>${items.slice(0, 3).map(item => `<i>${escapeHtml(item.platform)}: ${escapeHtml(item.title)}${item.asset ? ' / asset' : ''}${item.prompt ? ' / prompt' : ''}</i>`).join('')}</div>
    </button>`;
  }

  function renderCalendar() {
    const [year, month] = calendarMonth.split('-').map(Number);
    const firstDay = new Date(year, month - 1, 1);
    const daysInMonth = new Date(year, month, 0).getDate();
    const groups = groupCalendarItems(calendarItems);
    const cells = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => `<div class="calendar-weekday">${day}</div>`);
    for (let i = 0; i < firstDay.getDay(); i += 1) cells.push('<div class="calendar-day is-empty"></div>');
    for (let day = 1; day <= daysInMonth; day += 1) {
      const dateValue = `${calendarMonth}-${String(day).padStart(2, '0')}`;
      cells.push(calendarCell(day, dateValue, groups[dateValue] || []));
    }
    element('calendarGrid').innerHTML = cells.join('');
  }

  async function refreshCalendar() {
    calendarMonth = element('calendarMonth').value || currentMonthValue();
    const data = await getJson(`/api/influencers/${slug}/calendar?month=${encodeURIComponent(calendarMonth)}`);
    calendarItems = data.items || [];
    renderCalendar();
  }

  function exportMetric(label, value) {
    return `<span class="mini-pill">${escapeHtml(label)} ${escapeHtml(value)}</span>`;
  }

  function exportCard(record) {
    return `<article class="export-card">
      <div class="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <div class="min-w-0">
          <span>${escapeHtml(record.status || 'scheduled')}</span>
          <strong>${escapeHtml(record.destination_platform || 'Export')}</strong>
          <p>${escapeHtml(record.asset ? record.asset.filename : record.asset_path || 'No asset attached')}</p>
        </div>
        <button class="copy-button" type="button" data-export-id="${escapeHtml(record.id)}" data-export-action="mark-exported">Mark Exported</button>
      </div>
      ${record.prompt ? `<div class="linked-assets-strip"><span>${escapeHtml(record.prompt.title)}</span></div>` : ''}
      ${record.scheduled_date ? `<p class="mt-3 text-xs text-zinc-500">${escapeHtml(record.scheduled_date)}</p>` : ''}
      ${record.notes ? `<p class="mt-2 text-xs text-zinc-500">${escapeHtml(record.notes)}</p>` : ''}
    </article>`;
  }

  function renderExports(data) {
    exportItems = data.items || [];
    element('exportMetrics').innerHTML = [
      exportMetric('Total', data.summary?.total || 0),
      exportMetric('Scheduled', data.summary?.scheduled || 0),
      exportMetric('Exported', data.summary?.exported || 0),
      exportMetric('History', data.summary?.history || 0),
    ].join('');
    element('exportList').innerHTML = exportItems.length
      ? exportItems.map(exportCard).join('')
      : '<div class="empty-card">No export records yet. Track manual exports here when assets leave the workspace.</div>';
  }

  async function refreshExports() {
    const data = await getJson(`/api/influencers/${slug}/exports`);
    renderExports(data);
  }

  function analyticsCard(card) {
    return `<article class="status-card is-idle">
      <div class="flex items-start justify-between gap-3">
        <div>
          <span>${escapeHtml(card.label)}</span>
          <strong>${escapeHtml(card.value)}</strong>
        </div>
        <i aria-hidden="true"></i>
      </div>
      <p>${escapeHtml(card.detail)}</p>
    </article>`;
  }

  async function refreshAnalytics() {
    const data = await getJson(`/api/influencers/${slug}/analytics`);
    element('analyticsCards').innerHTML = Object.values(data).map(analyticsCard).join('');
  }

  function renderSearchResults(data) {
    element('globalSearchResults').innerHTML = data.items.length
      ? data.items.map(item => `<a class="search-result" href="${escapeHtml(item.url)}"><span>${escapeHtml(item.type)}</span><strong>${escapeHtml(item.title)}</strong><p>${escapeHtml(item.detail)}</p></a>`).join('')
      : '<div class="empty-card">No matching Creator OS records.</div>';
  }

  function renderCommandResults(data) {
    element('commandResults').innerHTML = data.items.length
      ? data.items.map((item, index) => `<a class="search-result" href="${escapeHtml(item.url)}" data-command-result="${index}"><span>${escapeHtml(item.type)}</span><strong>${escapeHtml(item.title)}</strong><p>${escapeHtml(item.detail)}</p></a>`).join('')
      : '<div class="empty-card">No command matches yet.</div>';
    setActiveCommandResult(data.items.length ? 0 : -1);
  }

  function openCommandBar() {
    element('commandBar').classList.add('is-open');
    element('commandBar').setAttribute('aria-hidden', 'false');
    element('commandInput').focus();
    setActiveCommandResult(0);
  }

  function closeCommandBar() {
    element('commandBar').classList.remove('is-open');
    element('commandBar').setAttribute('aria-hidden', 'true');
    commandIndex = -1;
  }

  let searchTimer;
  let commandTimer;
  let commandIndex = -1;

  function commandResults() {
    return [...element('commandResults').querySelectorAll('[data-command-result]')];
  }

  function setActiveCommandResult(index) {
    const results = commandResults();
    if (!results.length) {
      commandIndex = -1;
      return;
    }
    commandIndex = (index + results.length) % results.length;
    results.forEach((result, resultIndex) => {
      result.classList.toggle('is-active', resultIndex === commandIndex);
      if (resultIndex === commandIndex) result.scrollIntoView({ block: 'nearest' });
    });
  }

  function activateCommandResult() {
    const result = commandResults()[commandIndex];
    if (result) window.location.href = result.href;
  }
  function queueGlobalSearch(value) {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(async () => {
      if (!value.trim()) {
        element('globalSearchResults').innerHTML = '<div class="empty-card">Search prompts, assets, tasks, and influencer workspaces.</div>';
        return;
      }
      const data = await getJson(`/api/search?q=${encodeURIComponent(value)}`);
      renderSearchResults(data);
    }, 180);
  }

  function queueCommandSearch(value) {
    window.clearTimeout(commandTimer);
    commandTimer = window.setTimeout(async () => {
      if (!value.trim()) {
        element('commandResults').innerHTML = '<div class="empty-card">Type to search local prompts, assets, influencers, tasks, and exports.</div>';
        setActiveCommandResult(-1);
        return;
      }
      const data = await getJson(`/api/search?q=${encodeURIComponent(value)}`);
      renderCommandResults(data);
    }, 140);
  }

  async function refreshSettings() {
    const settings = await getJson('/api/settings');
    const form = element('settingsForm');
    form.elements.theme.value = settings.theme || 'light';
    form.elements.autoscan_assets.checked = !!settings.autoscan_assets;
    form.elements.backup_note.value = settings.backup_note || '';
    element('settingsOutput').textContent = JSON.stringify(settings, null, 2);
  }

  function showSettingsOutput(value) {
    element('settingsOutput').textContent = typeof value === 'string' ? value : JSON.stringify(value, null, 2);
  }

  async function hydrate() {
    element('calendarMonth').value = currentMonthValue();
    await refreshIdentity();
    await Promise.all([
      refreshAssetOptions(),
      refreshWorkflow(),
      refreshCalendar(),
      refreshExports(),
      refreshAnalytics(),
      refreshSettings(),
    ]);
    element('globalSearchResults').innerHTML = '<div class="empty-card">Search prompts, assets, tasks, and influencer workspaces.</div>';
    element('commandResults').innerHTML = '<div class="empty-card">Press Ctrl + K any time to search the local operating system.</div>';
  }

  function bindEvents() {
    element('identityForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const payload = Object.fromEntries(new FormData(form).entries());
      element('identityStatus').textContent = 'Saving identity...';
      const identity = await sendJson(`/api/influencers/${slug}/identity`, 'PATCH', payload);
      element('identityStatus').textContent = 'Identity saved.';
      await refreshIdentity();
      currentIdentity = identity;
    });

    element('avatarUpload').addEventListener('change', event => uploadProfileFile('avatar', event.target.files[0]).catch(showError));
    element('bannerUpload').addEventListener('change', event => uploadProfileFile('banner', event.target.files[0]).catch(showError));

    element('promptSearch').addEventListener('input', event => {
      promptState.query = event.target.value;
      renderPromptLibrary();
    });
    element('promptCategoryFilter').addEventListener('change', event => {
      promptState.category = event.target.value;
      renderPromptLibrary();
    });
    element('promptFolderFilter').addEventListener('change', event => {
      promptState.folder = event.target.value;
      renderPromptLibrary();
    });
    element('promptForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const status = element('promptFormStatus');
      const data = Object.fromEntries(new FormData(form).entries());
      data.tags = String(data.tags || '').split(',').map(tag => tag.trim()).filter(Boolean);
      data.category = data.category || 'general';
      data.folder = data.folder || data.category;
      data.quality_rating = Number(data.quality_rating || 3);
      data.favorite = form.elements.favorite.checked;
      status.textContent = 'Saving prompt...';
      await sendJson(`/api/influencers/${slug}/prompts`, 'POST', data);
      form.reset();
      form.elements.quality_rating.value = '3';
      promptState.query = '';
      promptState.category = 'all';
      promptState.folder = 'all';
      element('promptSearch').value = '';
      status.textContent = 'Prompt saved.';
      await refreshPrompts();
      await refreshAnalytics();
    });
    element('promptFiles').addEventListener('click', async event => {
      const button = event.target.closest('button[data-prompt-id][data-prompt-action]');
      if (!button) return;
      const prompt = promptState.items.find(item => item.id === button.dataset.promptId);
      if (!prompt) return;
      const action = button.dataset.promptAction;
      if (action === 'copy') {
        await navigator.clipboard.writeText(prompt.prompt_text);
        button.textContent = 'Copied';
        window.setTimeout(() => { button.textContent = 'Copy'; }, 1200);
        return;
      }
      button.disabled = true;
      if (action === 'favorite') {
        await sendJson(`/api/influencers/${slug}/prompts/${prompt.id}`, 'PATCH', { favorite: !prompt.favorite });
      }
      if (action === 'duplicate') {
        await getJson(`/api/influencers/${slug}/prompts/${prompt.id}/duplicate`, { method: 'POST' });
      }
      if (action === 'delete' && window.confirm('Delete this prompt from prompts.json?')) {
        await getJson(`/api/influencers/${slug}/prompts/${prompt.id}`, { method: 'DELETE' });
      }
      await refreshPrompts();
      await refreshAnalytics();
    });

    element('workflowForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const payload = Object.fromEntries(new FormData(form).entries());
      await sendJson(`/api/influencers/${slug}/workflow`, 'POST', payload);
      form.reset();
      form.elements.stage.value = 'idea';
      await refreshWorkflow();
      await refreshAnalytics();
    });
    element('workflowScope').addEventListener('change', refreshWorkflow);
    element('workflowBoard').addEventListener('dragstart', event => {
      const card = event.target.closest('.kanban-card');
      if (card) event.dataTransfer.setData('text/plain', card.dataset.taskId);
    });
    element('workflowBoard').addEventListener('dragover', event => {
      if (event.target.closest('.kanban-column')) event.preventDefault();
    });
    element('workflowBoard').addEventListener('click', async event => {
      const button = event.target.closest('[data-workflow-move]');
      if (!button || button.disabled) return;
      const card = button.closest('.kanban-card');
      await moveWorkflowTask(card, button.dataset.workflowMove);
    });
    element('workflowBoard').addEventListener('drop', async event => {
      const column = event.target.closest('.kanban-column');
      if (!column) return;
      event.preventDefault();
      const taskId = event.dataTransfer.getData('text/plain');
      if (!taskId) return;
      const card = element('workflowBoard').querySelector(`[data-task-id="${taskId}"]`);
      await moveWorkflowTask(card, column.dataset.stage);
    });

    element('calendarMonth').addEventListener('change', refreshCalendar);
    element('calendarGrid').addEventListener('click', event => {
      const day = event.target.closest('.calendar-day[data-date]');
      if (!day) return;
      element('calendarForm').elements.scheduled_date.value = day.dataset.date;
    });
    element('calendarForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const payload = Object.fromEntries(new FormData(form).entries());
      payload.content_type = payload.content_type || 'post';
      payload.notes = payload.notes || '';
      payload.status = payload.status || 'planned';
      await sendJson(`/api/influencers/${slug}/calendar`, 'POST', payload);
      form.reset();
      form.elements.platform.value = platformLabels[0];
      await refreshCalendar();
      await refreshAnalytics();
    });

    element('exportForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const payload = Object.fromEntries(new FormData(form).entries());
      await sendJson(`/api/influencers/${slug}/exports`, 'POST', payload);
      form.reset();
      form.elements.destination_platform.value = platformLabels[0];
      form.elements.status.value = 'scheduled';
      updatePromptSelects();
      updateAssetSelects();
      await refreshExports();
      await refreshAnalytics();
    });
    element('exportList').addEventListener('click', async event => {
      const button = event.target.closest('[data-export-id][data-export-action]');
      if (!button) return;
      if (button.dataset.exportAction === 'mark-exported') {
        await sendJson(`/api/influencers/${slug}/exports/${button.dataset.exportId}`, 'PATCH', { status: 'exported' });
        await refreshExports();
        await refreshAnalytics();
      }
    });

    element('globalSearchInput').addEventListener('input', event => queueGlobalSearch(event.target.value));
    element('commandInput').addEventListener('input', event => queueCommandSearch(event.target.value));
    element('commandInput').addEventListener('keydown', event => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        setActiveCommandResult(commandIndex + 1);
      }
      if (event.key === 'ArrowUp') {
        event.preventDefault();
        setActiveCommandResult(commandIndex - 1);
      }
      if (event.key === 'Enter') {
        event.preventDefault();
        activateCommandResult();
      }
    });
    element('commandBar').addEventListener('click', event => {
      if (event.target.closest('[data-command-close]')) closeCommandBar();
      const result = event.target.closest('[data-command-result]');
      if (result) commandIndex = Number(result.dataset.commandResult);
    });
    document.addEventListener('keydown', event => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        openCommandBar();
      }
      if (event.key === 'Escape') closeCommandBar();
    });
    element('quickActions').addEventListener('click', event => {
      const button = event.target.closest('[data-quick-action]');
      if (!button) return;
      const action = button.dataset.quickAction;
      if (action === 'prompt') {
        location.hash = '#prompts';
        element('promptForm').elements.title.focus();
      }
      if (action === 'asset') {
        window.location.href = `/influencers/${slug}/assets`;
      }
      if (action === 'task' || action === 'workflow') {
        location.hash = '#workflow';
        element('workflowForm').elements.title.focus();
      }
      if (action === 'schedule') {
        location.hash = '#calendar';
        element('calendarForm').elements.scheduled_date.value = todayInputDate();
        element('calendarForm').elements.title.focus();
      }
    });

    element('settingsForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const payload = {
        theme: form.elements.theme.value,
        autoscan_assets: form.elements.autoscan_assets.checked,
        compact_mode: false,
        backup_note: form.elements.backup_note.value,
      };
      const settings = await sendJson('/api/settings', 'PATCH', payload);
      showSettingsOutput(settings);
    });
    element('backupButton').addEventListener('click', async () => {
      showSettingsOutput(await getJson('/api/settings/backup', { method: 'POST' }));
    });
    element('restoreLatestBackupButton').addEventListener('click', async () => {
      if (!window.confirm('Restore the latest JSON backup? A pre-restore backup will be created first.')) return;
      try {
        showSettingsOutput(await getJson('/api/settings/backups/latest/restore', { method: 'POST' }));
        await Promise.all([refreshIdentity(), refreshWorkflow(), refreshCalendar(), refreshExports(), refreshAnalytics(), refreshSettings()]);
      } catch (error) {
        showSettingsOutput(error.message);
      }
    });
    element('exportButton').addEventListener('click', async () => {
      showSettingsOutput(await getJson('/api/settings/export'));
    });
    element('clearStorageButton').addEventListener('click', () => {
      localStorage.clear();
      showSettingsOutput('Browser local storage cleared for this app.');
    });
    element('restoreInput').addEventListener('change', async event => {
      const file = event.target.files[0];
      if (!file) return;
      const bundle = JSON.parse(await file.text());
      const payload = bundle.files ? { files: bundle.files } : bundle;
      showSettingsOutput(await sendJson('/api/settings/restore', 'POST', payload));
      await refreshSettings();
    });
  }

  function showError(error) {
    document.body.insertAdjacentHTML('beforeend', `<pre class="fixed bottom-4 left-4 right-4 z-50 rounded-2xl border border-red-900/40 bg-black p-4 text-xs text-red-200">${escapeHtml(error.message)}</pre>`);
  }

  bindEvents();
  hydrate().catch(showError);
}());
