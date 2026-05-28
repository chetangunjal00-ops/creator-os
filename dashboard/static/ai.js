(() => {
  const state = { data: null };

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"]/g, character => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;'
    }[character]));
  }

  async function getJson(url, options) {
    const response = await fetch(url, options);
    if (!response.ok) throw new Error(await response.text());
    return response.json();
  }

  function option(value, label, selected = false) {
    return `<option value="${escapeHtml(value)}" ${selected ? 'selected' : ''}>${escapeHtml(label)}</option>`;
  }

  function metric(label, value, detail) {
    return `<article class="metric-card ai-metric"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong><p>${escapeHtml(detail || '')}</p></article>`;
  }

  function badge(value) {
    return `<span class="status-badge status-${escapeHtml(String(value).toLowerCase())}">${escapeHtml(value)}</span>`;
  }

  function tags(values) {
    const list = Array.isArray(values) ? values : [];
    return list.length ? `<div class="tag-row">${list.map(tag => `<span>${escapeHtml(tag)}</span>`).join('')}</div>` : '';
  }

  function fileSize(value) {
    const size = Number(value || 0);
    if (size > 1024 * 1024 * 1024) return `${(size / (1024 * 1024 * 1024)).toFixed(1)} GB`;
    if (size > 1024 * 1024) return `${(size / (1024 * 1024)).toFixed(1)} MB`;
    if (size > 1024) return `${(size / 1024).toFixed(1)} KB`;
    return `${size} B`;
  }

  function fillSelects() {
    const data = state.data;
    document.querySelectorAll('[data-ai-influencer]').forEach(select => {
      const previous = select.value;
      select.innerHTML = data.influencers.map(name => option(name, name, name === previous)).join('');
    });
    document.querySelectorAll('[data-ai-style]').forEach(select => {
      select.innerHTML = data.presets.style.map(item => option(item, item)).join('');
    });
    document.querySelectorAll('[data-ai-shot]').forEach(select => {
      select.innerHTML = data.presets.shot.map(item => option(item, item)).join('');
    });
    document.querySelectorAll('[data-ai-lighting]').forEach(select => {
      select.innerHTML = data.presets.lighting.map(item => option(item, item)).join('');
    });
    document.querySelectorAll('[data-ai-camera]').forEach(select => {
      select.innerHTML = data.presets.camera.map(item => option(item, item)).join('');
    });
    document.querySelectorAll('[data-ai-asset]').forEach(select => {
      select.innerHTML = [
        option('', 'No asset selected'),
        ...data.assets.map(asset => option(asset.path, `${asset.influencer} - ${asset.filename}`))
      ].join('');
    });
    document.querySelectorAll('[data-ai-prompt]').forEach(select => {
      select.innerHTML = [
        option('', 'No linked prompt'),
        ...data.prompts.map(prompt => option(prompt.id, `${prompt.influencer} - ${prompt.title}`))
      ].join('');
    });
    const preferred = document.getElementById('preferredModelSelect');
    preferred.innerHTML = data.models.map(model => option(model.id, `${model.priority}. ${model.name}`, data.preferred_model && data.preferred_model.id === model.id)).join('');
  }

  function renderMetrics() {
    const summary = state.data.queue.summary;
    const online = state.data.models.filter(model => model.connection_state === 'online').length;
    const enabled = state.data.models.filter(model => model.enabled).length;
    const memory = state.data.memory;
    document.getElementById('aiMetrics').innerHTML = [
      metric('Models', state.data.models.length, `${enabled} enabled`),
      metric('Online', online, 'simulated state'),
      metric('Queue', summary.total, `${summary.running || 0} running`),
      metric('Prompt History', memory.prompt_history.length, 'stored in AI memory'),
      metric('Actions', memory.recent_actions.length, 'mock local actions'),
    ].join('');
    document.getElementById('aiSync').textContent = `Updated ${new Date(state.data.generated_at).toLocaleTimeString()}`;
  }

  function renderProviderHooks() {
    document.getElementById('providerHooks').innerHTML = state.data.hook_points.map(hook => `<div class="setting-row">
      <span>${escapeHtml(hook.provider)}</span>
      <strong>${escapeHtml(hook.hook_point)}</strong>
    </div>`).join('');
  }

  function modelCard(model) {
    return `<article class="ai-model-card" data-model-id="${escapeHtml(model.id)}">
      <div class="flex items-start justify-between gap-3">
        <div>
          <strong>${escapeHtml(model.name)}</strong>
          <p>${escapeHtml(model.provider)} · ${escapeHtml(model.type)} · priority ${escapeHtml(model.priority)}</p>
        </div>
        ${badge(model.connection_state)}
      </div>
      <div class="ai-capabilities">${model.capabilities.map(capability => `<span>${escapeHtml(capability)}</span>`).join('')}</div>
      <div class="mt-4 grid gap-2">
        <div class="velocity-row"><span>VRAM</span><div class="progress-track"><span style="width:${model.vram_usage}%"></span></div><strong>${model.vram_usage}%</strong></div>
        <div class="velocity-row"><span>Queue</span><div class="progress-track"><span style="width:${Math.min(100, model.queue_load * 18)}%"></span></div><strong>${model.queue_load}</strong></div>
      </div>
      ${tags(model.tags)}
      <div class="ai-card-actions">
        <button class="muted-button" type="button" data-model-toggle>${model.enabled ? 'Disable' : 'Enable'}</button>
        <button class="muted-button" type="button" data-model-state>${model.connection_state === 'online' ? 'Set Offline' : 'Set Online'}</button>
        <button class="muted-button" type="button" data-model-preferred>${model.preferred ? 'Preferred' : 'Make Preferred'}</button>
        <button class="muted-button" type="button" data-model-up>Up</button>
        <button class="muted-button" type="button" data-model-down>Down</button>
      </div>
      <p class="mt-3 text-xs text-sky-100/55">${escapeHtml(model.last_activity || 'No activity')}</p>
    </article>`;
  }

  function renderModels() {
    document.getElementById('modelGrid').innerHTML = state.data.models.map(modelCard).join('');
  }

  function queueCard(job) {
    return `<article class="ai-queue-card" data-job-id="${escapeHtml(job.id)}">
      <div class="flex items-start justify-between gap-3">
        <div>
          <strong>${escapeHtml(job.model_name || job.provider || 'AI Job')}</strong>
          <p>${escapeHtml(job.influencer)} · ${escapeHtml(job.capability)} · ${escapeHtml(job.workflow_stage)}</p>
        </div>
        ${badge(job.status)}
      </div>
      <div class="progress-track"><span style="width:${Number(job.progress || 0)}%"></span></div>
      <div class="content-meta">
        <span>${escapeHtml(job.progress || 0)}%</span>
        <span>${escapeHtml(job.eta || 'mock queue')}</span>
        <span>${escapeHtml(job.priority || 'normal')}</span>
      </div>
      <p>${escapeHtml(job.prompt_text || 'No prompt text attached')}</p>
      <div class="ai-card-actions">
        <button class="muted-button" type="button" data-job-run>Run Mock</button>
        <button class="muted-button" type="button" data-job-complete>Complete</button>
        <button class="muted-button" type="button" data-job-retry>Retry</button>
        <button class="muted-button" type="button" data-job-cancel>Cancel</button>
      </div>
    </article>`;
  }

  function renderQueue() {
    const summary = state.data.queue.summary;
    document.getElementById('queueSummary').innerHTML = ['queued', 'running', 'completed', 'failed', 'cancelled']
      .map(status => badge(`${status} ${summary[status] || 0}`)).join('');
    const groups = ['queued', 'running', 'completed', 'failed', 'cancelled'];
    document.getElementById('queueBoard').innerHTML = groups.map(group => {
      const items = state.data.queue.items.filter(job => job.status === group);
      return `<section class="ai-queue-column">
        <div class="pipeline-head"><strong>${escapeHtml(group)}</strong><span>${items.length}</span></div>
        <div class="grid gap-3 mt-3">${items.length ? items.map(queueCard).join('') : '<div class="empty-card">No jobs</div>'}</div>
      </section>`;
    }).join('');
  }

  function renderTools() {
    document.getElementById('workflowActionButtons').innerHTML = state.data.tools.map(tool => (
      `<button class="muted-button" type="button" data-workflow-action="${escapeHtml(tool.id)}">${escapeHtml(tool.label)}</button>`
    )).join('');
  }

  function renderResources() {
    const resources = state.data.resources;
    const ramPercent = resources.ram.used_percent ?? 0;
    document.getElementById('resourceMonitor').innerHTML = [
      resourceRow('CPU', `${resources.cpu.usage_percent}%`, resources.cpu.usage_percent, `${resources.cpu.cores} cores`),
      resourceRow('RAM', `${ramPercent}%`, ramPercent, resources.ram.total ? fileSize(resources.ram.total) : 'standard library monitor'),
      resourceRow('GPU', `${resources.gpu.usage_percent}%`, resources.gpu.usage_percent, resources.gpu.source),
      resourceRow('VRAM', `${resources.vram.used_percent}%`, resources.vram.used_percent, resources.vram.source),
      resourceRow('Disk', `${resources.disk.used_percent}%`, resources.disk.used_percent, `${fileSize(resources.disk.free)} free`),
      `<div class="ai-resource-card"><strong>Active Processes</strong>${resources.active_processes.map(item => `<p>${escapeHtml(item.name)} · ${escapeHtml(item.status)}</p>`).join('')}</div>`,
    ].join('');
  }

  function resourceRow(label, value, percent, detail) {
    return `<div class="ai-resource-card">
      <div class="flex items-center justify-between gap-3"><strong>${escapeHtml(label)}</strong><span>${escapeHtml(value)}</span></div>
      <div class="progress-track"><span style="width:${Math.max(0, Math.min(Number(percent || 0), 100))}%"></span></div>
      <p>${escapeHtml(detail)}</p>
    </div>`;
  }

  function renderHistory() {
    const promptHistory = state.data.memory.prompt_history.slice(0, 8);
    const generation = state.data.memory.generation_history.slice(0, 8);
    const actions = state.data.memory.recent_actions.slice(0, 8);
    document.getElementById('promptHistory').innerHTML = promptHistory.length
      ? promptHistory.map(item => `<article class="ai-history-card"><strong>${escapeHtml(item.action)}</strong><p>${escapeHtml(item.prompt || 'Prompt action')}</p><span>${escapeHtml(item.created_at)}</span></article>`).join('')
      : '<div class="empty-card">No prompt history yet.</div>';
    document.getElementById('generationHistory').innerHTML = [...generation, ...actions].slice(0, 10).map(item => `<article class="ai-history-card">
      <strong>${escapeHtml(item.action || item.status || 'AI event')}</strong>
      <p>${escapeHtml(item.detail || item.type || item.provider || 'Local mock event')}</p>
      <span>${escapeHtml(item.created_at)}</span>
    </article>`).join('') || '<div class="empty-card">No generation history yet.</div>';
  }

  function renderAll() {
    fillSelects();
    renderMetrics();
    renderProviderHooks();
    renderModels();
    renderQueue();
    renderTools();
    renderResources();
    renderHistory();
  }

  async function loadOverview() {
    state.data = await getJson('/api/ai/overview');
    renderAll();
  }

  function promptFormPayload(action) {
    const form = document.getElementById('promptAssistantForm');
    const data = Object.fromEntries(new FormData(form));
    data.action = action;
    data.blocks = String(data.blocks || '').split(',').map(item => item.trim()).filter(Boolean);
    return data;
  }

  async function runPromptAction(action) {
    const response = await getJson('/api/ai/prompt-action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(promptFormPayload(action)),
    });
    const result = Array.isArray(response.result) ? response.result.map(item => `- ${item}`).join('\n') : response.result;
    document.getElementById('promptAssistantOutput').textContent = result;
    await loadOverview();
  }

  async function createQueueJob() {
    const payload = promptFormPayload('expand_prompt');
    const preferred = state.data.preferred_model || state.data.models[0] || {};
    await getJson('/api/ai/queue', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        influencer: payload.influencer,
        model_id: preferred.id || '',
        provider: preferred.provider || '',
        capability: preferred.capabilities && preferred.capabilities.includes('image') ? 'image' : 'text',
        prompt_text: payload.prompt,
        negative_prompt: payload.negative_prompt,
        workflow_stage: 'prompting',
      }),
    });
    await loadOverview();
    document.getElementById('queue').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  async function saveTemplate() {
    const payload = promptFormPayload('expand_prompt');
    const name = window.prompt('Template name');
    if (!name) return;
    await getJson('/api/ai/templates', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...payload, name }),
    });
    await loadOverview();
  }

  async function runWorkflowAction(action) {
    const form = document.getElementById('workflowActionForm');
    const data = Object.fromEntries(new FormData(form));
    data.action = action;
    const response = await getJson('/api/ai/workflow-action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    document.getElementById('workflowActionOutput').textContent = Array.isArray(response.result)
      ? response.result.join(', ')
      : response.result;
    await loadOverview();
  }

  async function patchModel(modelId, payload) {
    await getJson(`/api/ai/models/${encodeURIComponent(modelId)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    await loadOverview();
  }

  async function patchJob(jobId, payload) {
    await getJson(`/api/ai/queue/${encodeURIComponent(jobId)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    await loadOverview();
  }

  async function postJobAction(jobId, action) {
    await getJson(`/api/ai/queue/${encodeURIComponent(jobId)}/${action}`, { method: 'POST' });
    await loadOverview();
  }

  function attachEvents() {
    document.body.addEventListener('click', async event => {
      const jump = event.target.closest('[data-ai-jump]');
      if (jump) document.querySelector(jump.dataset.aiJump)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

      const promptAction = event.target.closest('[data-prompt-action]');
      if (promptAction) await runPromptAction(promptAction.dataset.promptAction);

      const workflowAction = event.target.closest('[data-workflow-action]');
      if (workflowAction) await runWorkflowAction(workflowAction.dataset.workflowAction);

      const modelCard = event.target.closest('[data-model-id]');
      if (modelCard) {
        const model = state.data.models.find(item => item.id === modelCard.dataset.modelId);
        if (event.target.closest('[data-model-toggle]')) await patchModel(model.id, { enabled: !model.enabled });
        if (event.target.closest('[data-model-state]')) await patchModel(model.id, { connection_state: model.connection_state === 'online' ? 'offline' : 'online', vram_usage: model.connection_state === 'online' ? 0 : 36 });
        if (event.target.closest('[data-model-preferred]')) await patchModel(model.id, { preferred: true, enabled: true });
        if (event.target.closest('[data-model-up]')) await patchModel(model.id, { priority: Math.max(1, Number(model.priority || 99) - 1) });
        if (event.target.closest('[data-model-down]')) await patchModel(model.id, { priority: Math.min(99, Number(model.priority || 1) + 1) });
      }

      const queueCard = event.target.closest('[data-job-id]');
      if (queueCard) {
        const jobId = queueCard.dataset.jobId;
        if (event.target.closest('[data-job-run]')) await patchJob(jobId, { status: 'running', progress: 48, eta: 'mock running' });
        if (event.target.closest('[data-job-complete]')) await patchJob(jobId, { status: 'completed', progress: 100, eta: 'complete' });
        if (event.target.closest('[data-job-retry]')) await postJobAction(jobId, 'retry');
        if (event.target.closest('[data-job-cancel]')) await postJobAction(jobId, 'cancel');
      }
    });

    document.getElementById('preferredModelSelect').addEventListener('change', event => {
      patchModel(event.target.value, { preferred: true, enabled: true });
    });
    document.getElementById('queuePromptButton').addEventListener('click', createQueueJob);
    document.getElementById('saveTemplateButton').addEventListener('click', saveTemplate);
  }

  document.addEventListener('DOMContentLoaded', async () => {
    attachEvents();
    await loadOverview();
  });
})();
