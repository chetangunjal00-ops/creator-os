(() => {
  window.CreatorMediaPipelineV1 = true;

  const pathParts = window.location.pathname.split('/').filter(Boolean);
  const slug = pathParts[1] || 'gianna';
  const creatorNames = ['Gianna', 'Fiona', 'Cressida'];
  const state = {
    items: [],
    total: 0,
    offset: 0,
    limit: 80,
    search: '',
    type: 'all',
    folder: 'all',
    status: 'all',
    favorites: false,
    influencer: 'all',
    platform: 'all',
    tag: '',
    sort: 'newest',
    layout: 'grid',
    selected: null,
    selectedIds: new Set(),
    prompts: [],
    modalIndex: -1,
    timeline: {},
    previewTouchX: 0,
    previewZoom: 1,
    dragDepth: 0,
  };

  const $ = selector => document.querySelector(selector);
  const byId = id => document.getElementById(id);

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

  function formatDate(value) {
    if (!value) return 'Unknown';
    return new Date(value).toLocaleDateString([], { year: 'numeric', month: 'short', day: '2-digit' });
  }

  function formatDateTime(value) {
    if (!value) return 'Unknown';
    return new Date(value).toLocaleString([], { year: 'numeric', month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' });
  }

  function formatBytes(value) {
    const bytes = Number(value || 0);
    if (!bytes) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB'];
    const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
    return `${(bytes / Math.pow(1024, index)).toFixed(index ? 1 : 0)} ${units[index]}`;
  }

  function formatDimensions(dimensions) {
    if (!dimensions || !dimensions.width || !dimensions.height) return 'Unknown';
    return `${dimensions.width} x ${dimensions.height}`;
  }

  function formatDuration(value) {
    const seconds = Number(value || 0);
    if (!seconds) return 'Unknown';
    const minutes = Math.floor(seconds / 60);
    const remainder = Math.floor(seconds % 60);
    return `${minutes}:${String(remainder).padStart(2, '0')}`;
  }

  function hasDraggedFiles(event) {
    return Array.from(event.dataTransfer?.types || []).includes('Files');
  }

  function titleCase(value) {
    return String(value || '').replace(/[_-]+/g, ' ').replace(/\b\w/g, character => character.toUpperCase());
  }

  function metric(label, value) {
    return `<article class="rounded-3xl border border-white/10 bg-black/20 p-4">
      <span class="block text-[11px] uppercase tracking-[0.18em] text-zinc-500">${escapeHtml(label)}</span>
      <strong class="mt-3 block text-2xl font-semibold text-zinc-100">${escapeHtml(value)}</strong>
    </article>`;
  }

  function assetPreview(asset, large = false) {
    if (asset.file_type === 'image' && asset.preview_url) {
      return `<img class="asset-browser-media" src="${escapeHtml(asset.preview_url)}" alt="${escapeHtml(asset.filename)}" loading="lazy" decoding="async" data-preview-media>`;
    }
    if (asset.file_type === 'video' && asset.preview_url) {
      return `<video class="asset-browser-media" src="${escapeHtml(asset.preview_url)}" ${large ? 'controls' : 'muted loop'} playsinline preload="metadata" data-preview-media></video>`;
    }
    return `<div class="asset-browser-fallback">${escapeHtml((asset.extension || '').replace('.', '').toUpperCase() || 'ASSET')}</div>`;
  }

  function statusBadge(status) {
    const normalized = status || 'raw';
    return `<span class="metadata-status status-${escapeHtml(normalized)}">${escapeHtml(normalized)}</span>`;
  }

  function metadataTags(tags, limit = 4) {
    return tags && tags.length
      ? tags.slice(0, limit).map(tag => `<span class="tag-badge tag-${tagTone(tag)}">${escapeHtml(tag)}</span>`).join('')
      : '<span>untagged</span>';
  }

  function tagTone(tag) {
    const tones = ['cyan', 'blue', 'violet', 'mint', 'amber'];
    let total = 0;
    String(tag || '').split('').forEach(character => { total += character.charCodeAt(0); });
    return tones[total % tones.length];
  }

  function metadataLine(label, value) {
    return `<div class="setting-row"><span>${escapeHtml(label)}</span><strong class="truncate">${escapeHtml(value || 'None')}</strong></div>`;
  }

  function promptPreviewBlock(asset, heading = 'Generated with') {
    if (!asset.prompt) {
      return `<article class="prompt-memory-card is-empty">
        <span>${escapeHtml(heading)}</span>
        <p>Attach a saved prompt to connect this asset to generation memory.</p>
      </article>`;
    }
    return `<article class="prompt-memory-card">
      <span>${escapeHtml(heading)} / ${escapeHtml(asset.prompt.category || 'prompt')}</span>
      <strong>${escapeHtml(asset.prompt.title || 'Linked Prompt')}</strong>
      <p>${escapeHtml(asset.prompt.preview || '')}</p>
      <a class="mini-link" href="/influencers/${slug}#prompts">Open prompt vault</a>
    </article>`;
  }

  function workflowUsageBlock(asset) {
    const status = asset.metadata.status || 'raw';
    return `<article class="prompt-memory-card">
      <span>Workflow usage</span>
      <strong>${escapeHtml(titleCase(status))}</strong>
      <p>This asset is currently marked ${escapeHtml(status)} in generation memory.</p>
    </article>`;
  }

  function exportHistoryBlock(asset) {
    const history = asset.export_history || [];
    if (!history.length) {
      return `<article class="prompt-memory-card is-empty">
        <span>Used by</span>
        <p>No export history is linked to this asset yet.</p>
      </article>`;
    }
    return `<article class="prompt-memory-card">
      <span>Used by</span>
      <strong>${history.length} export record${history.length === 1 ? '' : 's'}</strong>
      <div class="mt-3 grid gap-2">
        ${history.slice(0, 4).map(record => `<div class="export-mini-row">
          <span>${escapeHtml(record.destination_platform || 'Platform')}</span>
          <strong>${escapeHtml(record.status || 'scheduled')}</strong>
          <small>${escapeHtml(record.scheduled_date || record.updated_at || record.created_at || '')}</small>
        </div>`).join('')}
      </div>
    </article>`;
  }

  function variationBlock(asset) {
    const promptId = asset.metadata.prompt_id || asset.metadata.linked_prompt_id || '';
    const variations = promptId
      ? state.items.filter(item => item.path !== asset.path && (item.metadata.prompt_id || item.metadata.linked_prompt_id || '') === promptId)
      : [];
    if (!variations.length) {
      return `<article class="prompt-memory-card is-empty">
        <span>Variations</span>
        <p>No nearby variations are loaded for this prompt.</p>
      </article>`;
    }
    return `<article class="prompt-memory-card">
      <span>Variations</span>
      <strong>${variations.length} loaded asset${variations.length === 1 ? '' : 's'}</strong>
      <div class="variation-strip">
        ${variations.slice(0, 5).map(item => `<button type="button" data-open-variation="${escapeHtml(item.id)}">
          ${assetPreview(item)}
        </button>`).join('')}
      </div>
    </article>`;
  }

  function timelineLabel(asset) {
    if (!asset.created_date) return 'Older';
    const created = new Date(asset.created_date);
    const today = new Date();
    const yesterday = new Date();
    yesterday.setDate(today.getDate() - 1);
    if (created.toDateString() === today.toDateString()) return 'Today';
    if (created.toDateString() === yesterday.toDateString()) return 'Yesterday';
    return 'Older';
  }

  function groupAssets() {
    const groups = { Today: [], Yesterday: [], Older: [] };
    state.items.forEach(asset => groups[timelineLabel(asset)].push(asset));
    return groups;
  }

  function renderMetrics(summary) {
    byId('assetMetrics').innerHTML = [
      metric('Assets', summary.total || 0),
      metric('Images', summary.images || 0),
      metric('Videos', summary.videos || 0),
      metric('Starred', summary.favorites || 0),
    ].join('');
  }

  function statusOptions(selected = '') {
    return ['raw', 'selected', 'edited', 'exported', 'archived']
      .map(status => `<option value="${status}" ${status === selected ? 'selected' : ''}>${titleCase(status)}</option>`)
      .join('');
  }

  function influencerOptions(selected = '') {
    return creatorNames
      .map(name => `<option value="${name}" ${name === selected ? 'selected' : ''}>${name}</option>`)
      .join('');
  }

  function renderTagFilters(tags = []) {
    const options = byId('assetTagOptions');
    const strip = byId('tagQuickFilters');
    if (!options || !strip) return;
    options.innerHTML = tags.map(tag => `<option value="${escapeHtml(tag)}"></option>`).join('');
    strip.innerHTML = tags.slice(0, 14).map(tag => `<button class="tag-filter-chip ${state.tag === tag ? 'is-active' : ''}" type="button" data-tag-filter="${escapeHtml(tag)}">${escapeHtml(tag)}</button>`).join('');
  }

  function assetCard(asset, index) {
    const checked = state.selectedIds.has(asset.id) ? 'checked' : '';
    const selectedClass = checked ? ' is-selected' : '';
    return `<article class="asset-browser-card media-card${selectedClass}" data-asset-id="${escapeHtml(asset.id)}" data-asset-index="${index}">
      <div class="asset-card-actions">
        <label class="asset-select-control" title="Select asset">
          <input type="checkbox" data-select-asset ${checked}>
          <span></span>
        </label>
        <button class="star-button ${asset.metadata.favorite ? 'is-favorite' : ''}" type="button" data-toggle-favorite title="Favorite asset">&#9733;</button>
      </div>
      <div class="asset-browser-preview is-loading">${assetPreview(asset)}</div>
      <div class="asset-hover-actions">
        <button type="button" data-open-preview>Preview</button>
        <button type="button" data-copy-path>Copy path</button>
        <button type="button" data-open-folder>Folder</button>
      </div>
      <div class="mt-4 flex items-start justify-between gap-3">
        <div class="min-w-0">
          <h3 class="truncate text-sm font-semibold text-zinc-100">${escapeHtml(asset.filename)}</h3>
          <p class="mt-1 text-xs text-zinc-500">${escapeHtml(formatDate(asset.created_date))} &middot; ${escapeHtml(asset.file_type)} &middot; ${escapeHtml(asset.asset_group || 'assets')}</p>
        </div>
        <span class="favorite-mark ${asset.metadata.favorite ? 'is-favorite' : ''}">${asset.metadata.favorite ? 'Fav' : ''}</span>
      </div>
      <div class="mt-3 flex flex-wrap gap-1.5 text-[11px] text-zinc-500">${statusBadge(asset.metadata.status)}${metadataTags(asset.metadata.tags)}</div>
      <div class="mt-3 grid grid-cols-2 gap-2 text-[11px] text-zinc-500">
        <span>${escapeHtml(formatDimensions(asset.dimensions))}</span>
        <span class="text-right">${escapeHtml(formatBytes(asset.file_size))}</span>
      </div>
      ${asset.prompt ? `<p class="mt-3 line-clamp-2 text-xs leading-5 text-zinc-400">${escapeHtml(asset.prompt.title)} &middot; ${escapeHtml(asset.prompt.preview)}</p>` : ''}
      <div class="asset-action-bar">
        <button class="muted-button mini-button" type="button" data-open-details>Details</button>
        <button class="muted-button mini-button" type="button" data-copy-path>Copy</button>
        <button class="muted-button mini-button" type="button" data-open-folder>Folder</button>
      </div>
      <div class="asset-inline-edit">
        <select class="field compact-field" data-card-influencer>${influencerOptions(asset.metadata.influencer || titleCase(slug))}</select>
        <select class="field compact-field" data-card-status>${statusOptions(asset.metadata.status || 'raw')}</select>
      </div>
    </article>`;
  }

  function renderBulkBar() {
    const count = state.selectedIds.size;
    byId('bulkCount').textContent = `${count} selected`;
    byId('bulkBar').classList.toggle('has-selection', count > 0);
  }

  function renderGrid() {
    const grid = byId('assetGrid');
    if (!state.items.length) {
      grid.innerHTML = `<div class="empty-card">No assets match the current filters.</div>`;
    } else {
      const groups = groupAssets();
      grid.innerHTML = Object.entries(groups)
        .filter(([, assets]) => assets.length)
        .map(([label, assets]) => `<section class="timeline-section">
          <div class="timeline-heading">
            <strong>${escapeHtml(label)}</strong>
            <span>${assets.length} asset${assets.length === 1 ? '' : 's'}</span>
          </div>
          <div class="${state.layout === 'masonry' ? 'media-masonry' : 'media-grid'}">
            ${assets.map(asset => assetCard(asset, state.items.findIndex(item => item.id === asset.id))).join('')}
          </div>
        </section>`)
        .join('');
    }
    byId('assetRange').textContent = `${state.items.length} of ${state.total} shown`;
    byId('loadMoreAssets').disabled = state.items.length >= state.total;
    renderBulkBar();
    window.requestAnimationFrame(() => {
      byId('assetGrid').querySelectorAll('.asset-browser-media').forEach(media => {
        if ((media.tagName === 'IMG' && media.complete) || (media.tagName === 'VIDEO' && media.readyState > 0)) {
          media.closest('.asset-browser-preview')?.classList.remove('is-loading');
        }
      });
    });
  }

  function queryString(offset = 0) {
    const params = new URLSearchParams({
      search: state.search,
      type: state.type,
      folder: state.folder,
      status: state.status,
      favorites: String(state.favorites),
      influencer: state.influencer,
      platform: state.platform,
      tag: state.tag,
      sort: state.sort,
      limit: String(state.limit),
      offset: String(offset),
    });
    return params.toString();
  }

  async function loadAssets({ append = false } = {}) {
    const offset = append ? state.items.length : 0;
    const data = await getJson(`/api/influencers/${slug}/assets?${queryString(offset)}`);
    state.total = data.total;
    state.offset = data.offset;
    state.timeline = data.timeline || {};
    state.items = append ? [...state.items, ...data.items] : data.items;
    state.selectedIds = new Set([...state.selectedIds].filter(id => state.items.some(item => item.id === id)));
    renderMetrics(data.summary);
    renderTagFilters(data.tags || []);
    renderGrid();
  }

  function promptOptions(selectedId = '') {
    return ['<option value="">No linked prompt</option>', ...state.prompts.map(prompt => `<option value="${escapeHtml(prompt.id)}" ${prompt.id === selectedId ? 'selected' : ''}>${escapeHtml(prompt.title)}</option>`)].join('');
  }

  function renderSuggestedTags(asset) {
    const currentTags = new Set(asset.metadata.tags || []);
    const tags = (asset.suggested_tags || []).filter(tag => !currentTags.has(tag));
    byId('suggestedTags').innerHTML = tags.length
      ? `<span>Suggested tags</span><div>${tags.map(tag => `<button class="chip" type="button" data-suggested-tag="${escapeHtml(tag)}">${escapeHtml(tag)}</button>`).join('')}</div>`
      : '<span>Suggested tags</span><p>No new suggestions.</p>';
  }

  function openPanel(asset) {
    state.selected = asset;
    byId('panelTitle').textContent = asset.filename;
    byId('panelPreview').innerHTML = `<div class="asset-browser-preview is-large">${assetPreview(asset, true)}</div>`;
    byId('panelFacts').innerHTML = [
      metadataLine('Created', formatDateTime(asset.created_date)),
      metadataLine('Dimensions', formatDimensions(asset.dimensions)),
      metadataLine('Duration', formatDuration(asset.duration)),
      metadataLine('File Size', formatBytes(asset.file_size)),
      metadataLine('Type', asset.file_type),
      metadataLine('Status', asset.metadata.status),
      metadataLine('Influencer', asset.metadata.influencer || titleCase(slug)),
      metadataLine('Model', asset.metadata.generation_model),
      metadataLine('Platforms', asset.metadata.export_platforms.join(', ')),
      metadataLine('Path', asset.path),
    ].join('');
    byId('panelPrompt').innerHTML = promptPreviewBlock(asset);
    byId('panelExports').innerHTML = workflowUsageBlock(asset) + exportHistoryBlock(asset);
    const form = byId('metadataForm');
    form.elements.prompt_id.innerHTML = promptOptions(asset.metadata.prompt_id || asset.metadata.linked_prompt_id || '');
    form.elements.influencer.value = asset.metadata.influencer || titleCase(slug);
    form.elements.generation_model.value = asset.metadata.generation_model || '';
    form.elements.status.value = asset.metadata.status || 'raw';
    form.elements.tags.value = asset.metadata.tags.join(', ');
    form.elements.notes.value = asset.metadata.notes || '';
    form.elements.export_platforms.value = asset.metadata.export_platforms.join(', ');
    form.elements.favorite.checked = !!asset.metadata.favorite;
    renderSuggestedTags(asset);
    byId('metadataStatus').textContent = '';
    byId('metadataPanel').classList.add('is-open');
    byId('metadataPanel').setAttribute('aria-hidden', 'false');
  }

  function closePanel() {
    byId('metadataPanel').classList.remove('is-open');
    byId('metadataPanel').setAttribute('aria-hidden', 'true');
    state.selected = null;
  }

  function renderPreviewDetails(asset) {
    byId('previewModalDetails').innerHTML = `<div class="preview-detail-stack">
      <div>
        <p class="eyebrow">Asset Details</p>
        <h4 class="mt-2 text-lg font-semibold text-zinc-50">${escapeHtml(asset.filename)}</h4>
      </div>
      <div class="flex flex-wrap gap-2">${statusBadge(asset.metadata.status)}${metadataTags(asset.metadata.tags, 8)}</div>
      <div class="grid gap-3">
        ${metadataLine('Created', formatDateTime(asset.created_date))}
        ${metadataLine('Dimensions', formatDimensions(asset.dimensions))}
        ${metadataLine('Duration', formatDuration(asset.duration))}
        ${metadataLine('File Size', formatBytes(asset.file_size))}
        ${metadataLine('Influencer', asset.metadata.influencer || titleCase(slug))}
        ${metadataLine('Workflow', asset.metadata.status)}
        ${metadataLine('Platforms', asset.metadata.export_platforms.join(', '))}
      </div>
      ${promptPreviewBlock(asset)}
      ${workflowUsageBlock(asset)}
      ${exportHistoryBlock(asset)}
      ${variationBlock(asset)}
      <button id="previewOpenDetails" class="muted-button" type="button">Open Metadata</button>
    </div>`;
  }

  function openPreviewModal(asset) {
    if (!asset) return;
    const index = state.items.findIndex(item => item.id === asset.id);
    state.modalIndex = index >= 0 ? index : 0;
    const active = state.items[state.modalIndex] || asset;
    state.previewZoom = 1;
    byId('previewModalTitle').textContent = active.filename;
    byId('previewModalStage').innerHTML = assetPreview(active, true);
    applyPreviewZoom();
    renderPreviewDetails(active);
    byId('assetPreviewModal').classList.add('is-open');
    byId('assetPreviewModal').setAttribute('aria-hidden', 'false');
  }

  function closePreviewModal() {
    byId('previewModalStage').querySelectorAll('video').forEach(video => video.pause());
    byId('assetPreviewModal').classList.remove('is-open');
    byId('assetPreviewModal').setAttribute('aria-hidden', 'true');
    byId('previewModalStage').innerHTML = '';
    byId('previewModalDetails').innerHTML = '';
    state.modalIndex = -1;
    state.previewZoom = 1;
  }

  function navigatePreview(direction) {
    if (state.modalIndex < 0 || !state.items.length) return;
    state.modalIndex = (state.modalIndex + direction + state.items.length) % state.items.length;
    openPreviewModal(state.items[state.modalIndex]);
  }

  function applyPreviewZoom() {
    const active = state.items[state.modalIndex];
    const media = byId('previewModalStage').querySelector('[data-preview-media]');
    const reset = byId('previewZoomReset');
    if (reset) reset.textContent = `${state.previewZoom.toFixed(state.previewZoom % 1 ? 1 : 0)}x`;
    byId('previewModalStage').classList.toggle('is-zoomed', state.previewZoom > 1);
    if (!media || !active || active.file_type !== 'image') {
      if (media) media.style.transform = '';
      return;
    }
    media.style.transform = `scale(${state.previewZoom})`;
  }

  function setPreviewZoom(nextZoom) {
    const active = state.items[state.modalIndex];
    if (!active || active.file_type !== 'image') return;
    state.previewZoom = Math.max(1, Math.min(3, nextZoom));
    applyPreviewZoom();
  }

  function metadataPayloadForAsset(asset, overrides = {}) {
    const metadata = asset.metadata || {};
    return {
      path: asset.path,
      prompt_id: metadata.prompt_id || metadata.linked_prompt_id || '',
      influencer: metadata.influencer || titleCase(slug),
      generation_model: metadata.generation_model || '',
      tags: [...(metadata.tags || [])],
      notes: metadata.notes || '',
      status: metadata.status || 'raw',
      favorite: !!metadata.favorite,
      export_platforms: [...(metadata.export_platforms || [])],
      ...overrides,
    };
  }

  async function toggleFavorite(asset) {
    const payload = metadataPayloadForAsset(asset, { favorite: !asset.metadata.favorite });
    await getJson(`/api/influencers/${slug}/assets/metadata`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    asset.metadata.favorite = payload.favorite;
    if (state.favorites && !payload.favorite) {
      await loadAssets();
    } else {
      renderGrid();
    }
  }

  async function patchAsset(asset, overrides = {}) {
    const payload = metadataPayloadForAsset(asset, overrides);
    await getJson(`/api/influencers/${slug}/assets/metadata`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    await loadAssets();
    return state.items.find(item => item.path === asset.path);
  }

  async function copyAssetPath(asset) {
    const text = asset.path;
    try {
      if (navigator.clipboard) await navigator.clipboard.writeText(text);
      else window.prompt('Asset path', text);
    } catch {
      window.prompt('Asset path', text);
    }
    byId('assetRange').textContent = `Copied path: ${text}`;
  }

  async function openAssetFolder(asset) {
    await getJson(`/api/influencers/${slug}/assets/open-folder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path: asset.path }),
    });
    byId('assetRange').textContent = `Opened folder for ${asset.filename}`;
  }

  async function scanIndex({ reload = true } = {}) {
    byId('assetUploadStatus').textContent = 'Scanning local media folders...';
    const result = await getJson(`/api/influencers/${slug}/assets/scan`, { method: 'POST' });
    const added = result.asset_log?.added || 0;
    const refreshed = result.asset_log?.refreshed || 0;
    const missing = result.asset_log?.missing || 0;
    byId('assetUploadStatus').textContent = `Index updated. ${added} added, ${refreshed} refreshed, ${missing} marked missing.`;
    if (reload) await loadAssets();
  }

  async function uploadAssetFiles(files) {
    const selectedFiles = [...files].filter(Boolean);
    if (!selectedFiles.length) return;
    const folder = byId('assetUploadFolder').value || 'images';
    const assignedInfluencer = byId('assetUploadInfluencer')?.value || titleCase(slug);
    const status = byId('assetUploadStatus');
    const progress = byId('assetUploadProgress');
    const progressFill = progress.querySelector('span');
    status.classList.remove('is-success', 'is-error');
    status.classList.add('is-busy');
    progress.classList.add('is-active');
    progressFill.style.width = '0%';
    status.textContent = `Uploading ${selectedFiles.length} file${selectedFiles.length === 1 ? '' : 's'} for ${assignedInfluencer}...`;
    const uploaded = [];
    for (const [index, file] of selectedFiles.entries()) {
      const response = await fetch(`/api/influencers/${slug}/assets/upload?folder=${encodeURIComponent(folder)}&filename=${encodeURIComponent(file.name)}`, {
        method: 'POST',
        headers: {
          'Content-Type': file.type || 'application/octet-stream',
          'x-filename': file.name,
        },
        body: file,
      });
      if (!response.ok) throw new Error(await response.text());
      const saved = await response.json();
      uploaded.push(saved);
      if (assignedInfluencer) {
        await getJson(`/api/influencers/${slug}/assets/metadata`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            path: saved.path,
            prompt_id: '',
            influencer: assignedInfluencer,
            generation_model: '',
            tags: [],
            notes: '',
            status: 'raw',
            favorite: false,
            export_platforms: [],
          }),
        });
      }
      progressFill.style.width = `${Math.round(((index + 1) / selectedFiles.length) * 100)}%`;
    }
    status.classList.remove('is-busy');
    status.classList.add('is-success');
    status.textContent = `Uploaded ${uploaded.length} file${uploaded.length === 1 ? '' : 's'} to ${folder} and assigned ${assignedInfluencer}.`;
    state.folder = folder;
    byId('assetFolderFilter').value = folder;
    await scanIndex({ reload: false });
    await loadAssets();
    window.setTimeout(() => progress.classList.remove('is-active'), 800);
  }

  function selectedPaths() {
    return state.items.filter(item => state.selectedIds.has(item.id)).map(item => item.path);
  }

  function resetBulkInputs() {
    byId('bulkTags').value = '';
    byId('bulkStatus').value = '';
    byId('bulkInfluencer').value = '';
    byId('bulkMoveFolder').value = '';
    byId('bulkPlatform').value = '';
  }

  async function applyBulkAction(overrides = {}) {
    const paths = selectedPaths();
    if (!paths.length) {
      byId('assetRange').textContent = 'Select assets before running a bulk action.';
      return;
    }
    const platform = byId('bulkPlatform').value;
    const payload = {
      paths,
      tags: byId('bulkTags').value.split(',').map(tag => tag.trim()).filter(Boolean),
      status: byId('bulkStatus').value || undefined,
      influencer: byId('bulkInfluencer').value,
      target_folder: byId('bulkMoveFolder').value,
      export_platforms: platform ? [platform] : [],
      ...overrides,
    };
    await getJson(`/api/influencers/${slug}/assets/bulk`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    state.selectedIds.clear();
    resetBulkInputs();
    await loadAssets();
  }

  function bindFilters() {
    let searchTimer;
    byId('assetSearch').addEventListener('input', event => {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(async () => {
        state.search = event.target.value;
        await loadAssets();
      }, 180);
    });
    byId('assetTypeFilter').addEventListener('change', async event => {
      state.type = event.target.value;
      await loadAssets();
    });
    byId('assetFolderFilter').addEventListener('change', async event => {
      state.folder = event.target.value;
      await loadAssets();
    });
    byId('statusFilter').addEventListener('change', async event => {
      state.status = event.target.value;
      await loadAssets();
    });
    byId('favoriteFilter').addEventListener('change', async event => {
      state.favorites = event.target.value === 'true';
      await loadAssets();
    });
    byId('assetInfluencerFilter').addEventListener('change', async event => {
      state.influencer = event.target.value;
      await loadAssets();
    });
    byId('platformFilter').addEventListener('change', async event => {
      state.platform = event.target.value;
      await loadAssets();
    });
    let tagTimer;
    byId('assetTagFilter').addEventListener('input', event => {
      window.clearTimeout(tagTimer);
      tagTimer = window.setTimeout(async () => {
        state.tag = event.target.value.trim();
        await loadAssets();
      }, 180);
    });
    byId('assetSortFilter').addEventListener('change', async event => {
      state.sort = event.target.value;
      await loadAssets();
    });
    byId('clearAssetFilters').addEventListener('click', async () => {
      state.search = '';
      state.type = 'all';
      state.folder = 'all';
      state.status = 'all';
      state.favorites = false;
      state.influencer = 'all';
      state.platform = 'all';
      state.tag = '';
      state.sort = 'newest';
      byId('assetSearch').value = '';
      byId('assetTypeFilter').value = 'all';
      byId('assetFolderFilter').value = 'all';
      byId('statusFilter').value = 'all';
      byId('favoriteFilter').value = 'false';
      byId('assetInfluencerFilter').value = 'all';
      byId('platformFilter').value = 'all';
      byId('assetTagFilter').value = '';
      byId('assetSortFilter').value = 'newest';
      byId('quickFavorites').classList.remove('is-active');
      await loadAssets();
    });
    byId('tagQuickFilters').addEventListener('click', async event => {
      const button = event.target.closest('[data-tag-filter]');
      if (!button) return;
      state.tag = state.tag === button.dataset.tagFilter ? '' : button.dataset.tagFilter;
      byId('assetTagFilter').value = state.tag;
      await loadAssets();
    });
    byId('layoutMode').addEventListener('change', event => {
      state.layout = event.target.value;
      renderGrid();
    });
    byId('quickFavorites').addEventListener('click', async event => {
      state.favorites = !state.favorites;
      byId('favoriteFilter').value = String(state.favorites);
      event.currentTarget.classList.toggle('is-active', state.favorites);
      await loadAssets();
    });
  }

  function bindUpload() {
    const setUploadError = error => {
      const status = byId('assetUploadStatus');
      status.classList.remove('is-busy', 'is-success');
      status.classList.add('is-error');
      status.textContent = error.message || String(error);
      byId('assetUploadProgress').classList.remove('is-active');
    };
    byId('refreshAssets').addEventListener('click', () => scanIndex().catch(error => {
      setUploadError(error);
    }));
    byId('loadMoreAssets').addEventListener('click', () => loadAssets({ append: true }));
    byId('assetUploadInput').addEventListener('change', event => {
      uploadAssetFiles(event.target.files).catch(setUploadError);
      event.target.value = '';
    });
    byId('assetDropzone').addEventListener('dragover', event => {
      event.preventDefault();
      event.currentTarget.classList.add('is-dragging');
    });
    byId('assetDropzone').addEventListener('dragleave', event => {
      event.currentTarget.classList.remove('is-dragging');
    });
    byId('assetDropzone').addEventListener('drop', event => {
      event.preventDefault();
      event.currentTarget.classList.remove('is-dragging');
      state.dragDepth = 0;
      byId('assetDragOverlay')?.classList.remove('is-active');
      uploadAssetFiles(event.dataTransfer.files).catch(setUploadError);
    });
    window.addEventListener('dragenter', event => {
      if (!hasDraggedFiles(event)) return;
      state.dragDepth += 1;
      byId('assetDragOverlay')?.classList.add('is-active');
    });
    window.addEventListener('dragleave', () => {
      state.dragDepth = Math.max(0, state.dragDepth - 1);
      if (!state.dragDepth) byId('assetDragOverlay')?.classList.remove('is-active');
    });
    window.addEventListener('dragover', event => {
      if (hasDraggedFiles(event)) event.preventDefault();
    });
    window.addEventListener('drop', event => {
      if (hasDraggedFiles(event)) event.preventDefault();
      state.dragDepth = 0;
      byId('assetDragOverlay')?.classList.remove('is-active');
    });
  }

  function bindAssetGrid() {
    const grid = byId('assetGrid');
    grid.addEventListener('change', event => {
      const checkbox = event.target.closest('[data-select-asset]');
      if (!checkbox) return;
      const card = checkbox.closest('.asset-browser-card');
      const asset = state.items.find(item => item.id === card?.dataset.assetId);
      if (!asset) return;
      if (checkbox.checked) state.selectedIds.add(asset.id);
      else state.selectedIds.delete(asset.id);
      card.classList.toggle('is-selected', checkbox.checked);
      renderBulkBar();
    });
    grid.addEventListener('click', event => {
      const card = event.target.closest('.asset-browser-card');
      if (!card) return;
      const asset = state.items.find(item => item.id === card.dataset.assetId);
      if (!asset) return;
      if (event.target.closest('.asset-inline-edit')) return;
      if (event.target.closest('.asset-select-control')) return;
      if (event.target.closest('[data-toggle-favorite]')) {
        toggleFavorite(asset).catch(error => {
          byId('assetRange').textContent = error.message;
        });
        return;
      }
      if (event.target.closest('[data-copy-path]')) {
        copyAssetPath(asset).catch(error => { byId('assetRange').textContent = error.message; });
        return;
      }
      if (event.target.closest('[data-open-folder]')) {
        openAssetFolder(asset).catch(error => { byId('assetRange').textContent = error.message; });
        return;
      }
      if (event.target.closest('[data-open-details]')) {
        openPanel(asset);
        return;
      }
      openPreviewModal(asset);
    });
    grid.addEventListener('change', event => {
      const card = event.target.closest('.asset-browser-card');
      if (!card) return;
      const asset = state.items.find(item => item.id === card.dataset.assetId);
      if (!asset) return;
      if (event.target.closest('[data-card-status]')) {
        patchAsset(asset, { status: event.target.value }).catch(error => { byId('assetRange').textContent = error.message; });
      }
      if (event.target.closest('[data-card-influencer]')) {
        patchAsset(asset, { influencer: event.target.value }).catch(error => { byId('assetRange').textContent = error.message; });
      }
    });
    grid.addEventListener('pointerenter', event => {
      const video = event.target.closest('.asset-browser-card')?.querySelector('video');
      if (video) video.play().catch(() => {});
    }, true);
    grid.addEventListener('pointerleave', event => {
      const video = event.target.closest('.asset-browser-card')?.querySelector('video');
      if (video) {
        video.pause();
        video.currentTime = 0;
      }
    }, true);
    grid.addEventListener('load', event => {
      if (event.target.matches('.asset-browser-media')) {
        event.target.closest('.asset-browser-preview')?.classList.remove('is-loading');
      }
    }, true);
    grid.addEventListener('loadedmetadata', event => {
      if (event.target.matches('video')) {
        event.target.closest('.asset-browser-preview')?.classList.remove('is-loading');
        const card = event.target.closest('.asset-browser-card');
        const asset = state.items.find(item => item.id === card?.dataset.assetId);
        if (asset) asset.duration = event.target.duration;
      }
    }, true);
  }

  function bindPanels() {
    byId('metadataPanel').addEventListener('click', event => {
      if (event.target.closest('[data-close-panel]')) closePanel();
    });
    byId('previewAssetButton').addEventListener('click', () => openPreviewModal(state.selected));
    byId('assetPreviewModal').addEventListener('click', event => {
      if (event.target.closest('[data-close-preview]')) closePreviewModal();
      const detailsButton = event.target.closest('#previewOpenDetails');
      if (detailsButton && state.modalIndex >= 0) openPanel(state.items[state.modalIndex]);
      const variationButton = event.target.closest('[data-open-variation]');
      if (variationButton) {
        const asset = state.items.find(item => item.id === variationButton.dataset.openVariation);
        if (asset) openPreviewModal(asset);
      }
    });
    byId('assetPreviewModal').addEventListener('touchstart', event => {
      state.previewTouchX = event.changedTouches[0]?.clientX || 0;
    }, { passive: true });
    byId('assetPreviewModal').addEventListener('touchend', event => {
      const endX = event.changedTouches[0]?.clientX || 0;
      const delta = endX - state.previewTouchX;
      if (Math.abs(delta) < 48) return;
      navigatePreview(delta > 0 ? -1 : 1);
    }, { passive: true });
    byId('previewPrev').addEventListener('click', () => navigatePreview(-1));
    byId('previewNext').addEventListener('click', () => navigatePreview(1));
    byId('previewMobilePrev').addEventListener('click', () => navigatePreview(-1));
    byId('previewMobileNext').addEventListener('click', () => navigatePreview(1));
    byId('previewMobileDetails').addEventListener('click', () => {
      if (state.modalIndex >= 0) openPanel(state.items[state.modalIndex]);
    });
    byId('previewMobileCopy').addEventListener('click', () => {
      if (state.modalIndex >= 0) copyAssetPath(state.items[state.modalIndex]).catch(error => { byId('assetRange').textContent = error.message; });
    });
    byId('previewZoomIn').addEventListener('click', () => setPreviewZoom(state.previewZoom + 0.25));
    byId('previewZoomOut').addEventListener('click', () => setPreviewZoom(state.previewZoom - 0.25));
    byId('previewZoomReset').addEventListener('click', () => setPreviewZoom(1));
    byId('previewModalStage').addEventListener('dblclick', () => setPreviewZoom(state.previewZoom > 1 ? 1 : 2));
    byId('previewModalStage').addEventListener('loadedmetadata', event => {
      if (!event.target.matches('video') || state.modalIndex < 0) return;
      state.items[state.modalIndex].duration = event.target.duration;
      renderPreviewDetails(state.items[state.modalIndex]);
    }, true);
    document.addEventListener('keydown', event => {
      if (state.modalIndex < 0) return;
      if (event.key === 'Escape') closePreviewModal();
      if (event.key === 'ArrowLeft') navigatePreview(-1);
      if (event.key === 'ArrowRight') navigatePreview(1);
      if (event.key === '+' || event.key === '=') setPreviewZoom(state.previewZoom + 0.25);
      if (event.key === '-' || event.key === '_') setPreviewZoom(state.previewZoom - 0.25);
      if (event.key === '0') setPreviewZoom(1);
    });
  }

  function bindMetadataForm() {
    byId('suggestedTags').addEventListener('click', event => {
      const button = event.target.closest('[data-suggested-tag]');
      if (!button) return;
      const form = byId('metadataForm');
      const tags = new Set(form.elements.tags.value.split(',').map(tag => tag.trim()).filter(Boolean));
      tags.add(button.dataset.suggestedTag);
      form.elements.tags.value = [...tags].join(', ');
    });
    byId('metadataForm').addEventListener('submit', async event => {
      event.preventDefault();
      if (!state.selected) return;
      const form = event.currentTarget;
      const payload = {
        path: state.selected.path,
        prompt_id: form.elements.prompt_id.value,
        influencer: form.elements.influencer.value,
        generation_model: form.elements.generation_model.value,
        tags: form.elements.tags.value.split(',').map(tag => tag.trim()).filter(Boolean),
        notes: form.elements.notes.value,
        status: form.elements.status.value,
        favorite: form.elements.favorite.checked,
        export_platforms: form.elements.export_platforms.value.split(',').map(platform => platform.trim()).filter(Boolean),
      };
      byId('metadataStatus').textContent = 'Saving metadata...';
      await getJson(`/api/influencers/${slug}/assets/metadata`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      byId('metadataStatus').textContent = 'Metadata saved.';
      await loadAssets();
      const updated = state.items.find(item => item.path === payload.path);
      if (updated) openPanel(updated);
    });
  }

  function bindBulkActions() {
    byId('applyBulkAction').addEventListener('click', () => applyBulkAction().catch(error => {
      byId('assetRange').textContent = error.message;
    }));
    byId('archiveBulkAction').addEventListener('click', () => applyBulkAction({ status: 'archived' }).catch(error => {
      byId('assetRange').textContent = error.message;
    }));
    byId('exportBulkAction').addEventListener('click', () => applyBulkAction({ status: 'exported', target_folder: 'exports' }).catch(error => {
      byId('assetRange').textContent = error.message;
    }));
  }

  async function hydrate() {
    const [profile, prompts] = await Promise.all([
      getJson(`/api/influencers/${slug}`),
      getJson(`/api/influencers/${slug}/prompts`),
    ]);
    state.prompts = prompts.items;
    document.title = `${profile.name} Assets | Creator OS`;
    byId('pageTitle').textContent = `${profile.name} Media Pipeline`;
    byId('workspaceRoot').textContent = profile.root;
    byId('workspaceLink').href = `/influencers/${profile.slug}`;
    byId('workspaceLink').textContent = profile.name;
    byId('settingsLink').href = `/influencers/${profile.slug}#settings`;
    byId('assetInfluencerFilter').value = 'all';
    const uploadInfluencer = byId('assetUploadInfluencer');
    if (uploadInfluencer) uploadInfluencer.value = profile.name;
    byId('pageGlow').style.background = `radial-gradient(circle at top left, rgba(32, 184, 216, 0.18), transparent 34rem), radial-gradient(circle at 85% 12%, rgba(${profile.theme.rgb}, 0.18), transparent 30rem), linear-gradient(135deg, #061535 0%, #0b2a61 48%, #123c82 100%)`;
    bindFilters();
    bindUpload();
    bindAssetGrid();
    bindPanels();
    bindMetadataForm();
    bindBulkActions();
    await loadAssets();
  }

  hydrate().catch(error => {
    document.body.insertAdjacentHTML('beforeend', `<pre class="fixed bottom-4 left-4 right-4 rounded-2xl border border-red-900/40 bg-black p-4 text-xs text-red-200">${escapeHtml(error.message)}</pre>`);
  });
})();
