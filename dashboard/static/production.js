(() => {
  const state = {
    data: null,
    month: new Date().toISOString().slice(0, 7),
    dragged: null,
  };

  const calendarStatuses = ['idea', 'planned', 'generating', 'editing', 'ready', 'published', 'archived'];
  const workflowStages = ['idea', 'prompting', 'generating', 'reviewing', 'editing', 'scheduled', 'published'];
  const priorities = ['normal', 'high', 'urgent', 'low'];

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

  function formatDate(value) {
    if (!value) return 'Unscheduled';
    const date = new Date(`${value}T00:00:00`);
    if (Number.isNaN(date.valueOf())) return value;
    return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  }

  function fileSize(value) {
    const size = Number(value || 0);
    if (size > 1024 * 1024 * 1024) return `${(size / (1024 * 1024 * 1024)).toFixed(1)} GB`;
    if (size > 1024 * 1024) return `${(size / (1024 * 1024)).toFixed(1)} MB`;
    if (size > 1024) return `${(size / 1024).toFixed(1)} KB`;
    return `${size} B`;
  }

  function metric(label, value, detail) {
    return `<article class="metric-card production-metric"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong><p>${escapeHtml(detail || '')}</p></article>`;
  }

  function statusBadge(status) {
    return `<span class="status-badge status-${escapeHtml(status || 'planned')}">${escapeHtml(status || 'planned')}</span>`;
  }

  function countBadge(label, value) {
    return `<span class="status-badge status-${escapeHtml(label)}">${escapeHtml(label)} ${escapeHtml(value || 0)}</span>`;
  }

  function priorityBadge(priority) {
    return `<span class="priority-badge priority-${escapeHtml(priority || 'normal')}">${escapeHtml(priority || 'normal')}</span>`;
  }

  function tags(tags) {
    const values = Array.isArray(tags) ? tags : [];
    if (!values.length) return '';
    return `<div class="tag-row">${values.slice(0, 4).map(tag => `<span>${escapeHtml(tag)}</span>`).join('')}</div>`;
  }

  function option(value, label, selected = false) {
    return `<option value="${escapeHtml(value)}" ${selected ? 'selected' : ''}>${escapeHtml(label)}</option>`;
  }

  function fillSelects() {
    const data = state.data;
    if (!data) return;
    document.querySelectorAll('[data-influencer-select]').forEach(select => {
      select.innerHTML = data.influencers.map(name => option(name, name)).join('');
    });
    document.querySelectorAll('[data-platform-select]').forEach(select => {
      select.innerHTML = data.calendar.platforms.map(name => option(name, name)).join('');
    });
    document.querySelectorAll('[data-export-platform-select]').forEach(select => {
      select.innerHTML = data.exports.platforms.map(name => option(name, name)).join('');
    });
    document.querySelectorAll('[data-export-preset-select]').forEach(select => {
      select.innerHTML = data.exports.presets.map(name => option(name, name)).join('');
    });
    document.querySelectorAll('[data-calendar-status-select]').forEach(select => {
      select.innerHTML = calendarStatuses.map(status => option(status, status)).join('');
    });
    document.querySelectorAll('[data-workflow-stage-select]').forEach(select => {
      select.innerHTML = workflowStages.map(stage => option(stage, stage)).join('');
    });
    document.querySelectorAll('[data-priority-select]').forEach(select => {
      select.innerHTML = priorities.map(priority => option(priority, priority)).join('');
    });
    document.querySelectorAll('[data-asset-select]').forEach(select => {
      select.innerHTML = [
        option('', 'No asset attached'),
        ...data.assets.map(asset => option(asset.path, `${asset.influencer} - ${asset.filename}`))
      ].join('');
    });
    document.querySelectorAll('[data-export-asset-select]').forEach(select => {
      select.innerHTML = data.assets.map(asset => option(asset.path, `${asset.influencer} - ${asset.filename}`)).join('');
    });
    document.querySelectorAll('[data-prompt-select]').forEach(select => {
      select.innerHTML = [
        option('', 'No prompt attached'),
        ...data.prompts.map(prompt => option(prompt.id, `${prompt.influencer} - ${prompt.title}`))
      ].join('');
    });
    document.querySelectorAll('[data-calendar-select]').forEach(select => {
      select.innerHTML = [
        option('', 'No calendar slot'),
        ...data.calendar.items.map(item => option(item.id, `${item.influencer} - ${item.title} (${item.scheduled_date})`))
      ].join('');
    });
  }

  function contentCard(item, compact = false) {
    const asset = item.asset ? `<span>${escapeHtml(item.asset.filename)}</span>` : '';
    const prompt = item.prompt ? `<span>${escapeHtml(item.prompt.title)}</span>` : '';
    return `<article class="content-card ${compact ? 'is-compact' : ''}" draggable="true" data-card-type="calendar" data-calendar-id="${escapeHtml(item.id)}">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <strong>${escapeHtml(item.title || 'Untitled content')}</strong>
          <p>${escapeHtml(item.influencer || 'Workspace')} · ${escapeHtml(item.platform || 'Platform')} · ${escapeHtml(formatDate(item.scheduled_date))}</p>
        </div>
        ${statusBadge(item.status)}
      </div>
      <div class="content-meta">${asset}${prompt}${priorityBadge(item.priority)}</div>
      ${tags(item.tags)}
    </article>`;
  }

  function renderMetrics() {
    const analytics = state.data.analytics.cards;
    document.getElementById('productionMetrics').innerHTML = [
      metric('Assets', analytics.total_assets, 'tracked files'),
      metric('Prompts', analytics.prompts_created, 'stored prompts'),
      metric('Exports', analytics.exports_completed, 'completed records'),
      metric('Scheduled', analytics.scheduled_posts, 'active calendar items'),
      metric('Workflow', `${analytics.workflow_completion_rate}%`, 'completion rate'),
    ].join('');
    document.getElementById('sidePipelineStats').innerHTML = [
      `<div class="setting-row"><span>Relations</span><strong>${escapeHtml(state.data.relations.total)}</strong></div>`,
      `<div class="setting-row"><span>Workflow</span><strong>${escapeHtml(state.data.workflow.total)}</strong></div>`,
      `<div class="setting-row"><span>Exports</span><strong>${escapeHtml(state.data.exports.summary.total)}</strong></div>`,
    ].join('');
    document.getElementById('productionSync').textContent = `Updated ${new Date(state.data.generated_at).toLocaleTimeString()}`;
  }

  function renderCalendar() {
    const [year, month] = state.month.split('-').map(Number);
    const first = new Date(year, month - 1, 1);
    const last = new Date(year, month, 0);
    const leading = first.getDay();
    const itemsByDay = {};
    state.data.calendar.items.forEach(item => {
      (itemsByDay[item.scheduled_date] ||= []).push(item);
    });

    const cells = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => `<div class="calendar-weekday">${day}</div>`);
    for (let index = 0; index < leading; index += 1) {
      cells.push('<div class="production-day is-empty"></div>');
    }
    for (let day = 1; day <= last.getDate(); day += 1) {
      const dateKey = `${state.month}-${String(day).padStart(2, '0')}`;
      const items = itemsByDay[dateKey] || [];
      cells.push(`<div class="production-day" data-calendar-day="${dateKey}">
        <div class="day-head"><span>${day}</span><strong>${items.length}</strong></div>
        <div class="day-items">${items.map(item => contentCard(item, true)).join('')}</div>
      </div>`);
    }
    document.getElementById('calendarGrid').innerHTML = cells.join('');
    document.getElementById('publishCounter').textContent = `${state.data.calendar.publish_counter} published`;
    document.getElementById('todayList').innerHTML = state.data.calendar.today.length
      ? state.data.calendar.today.map(item => contentCard(item)).join('')
      : '<div class="empty-card">No items today.</div>';
    document.getElementById('upcomingQueue').innerHTML = state.data.calendar.upcoming.length
      ? state.data.calendar.upcoming.slice(0, 8).map(item => contentCard(item, true)).join('')
      : '<div class="empty-card">No upcoming calendar items.</div>';
    document.getElementById('overdueList').innerHTML = state.data.calendar.overdue.length
      ? state.data.calendar.overdue.slice(0, 8).map(item => contentCard(item, true)).join('')
      : '<div class="empty-card">Nothing overdue.</div>';
  }

  function renderWeekBoard() {
    const weekly = state.data.calendar.weekly;
    document.getElementById('weekBoard').innerHTML = Object.entries(weekly).map(([day, items]) => `<div class="week-column" data-calendar-day="${escapeHtml(day)}">
      <div class="week-head"><strong>${escapeHtml(formatDate(day))}</strong><span>${items.length}</span></div>
      <div class="grid gap-3">${items.length ? items.map(item => contentCard(item, true)).join('') : '<div class="empty-card">Open</div>'}</div>
    </div>`).join('');
  }

  function workflowCard(item) {
    const progress = Number(item.progress || 0);
    const links = [
      item.asset ? item.asset.filename : '',
      item.prompt ? item.prompt.title : '',
      item.calendar_item ? item.calendar_item.title : '',
    ].filter(Boolean);
    return `<article class="pipeline-card" draggable="true" data-card-type="workflow" data-workflow-id="${escapeHtml(item.id)}">
      <div class="flex items-start justify-between gap-3">
        <strong>${escapeHtml(item.title || 'Workflow item')}</strong>
        ${priorityBadge(item.priority)}
      </div>
      <p>${escapeHtml(item.influencer || 'Workspace')} · ${escapeHtml(item.platform || 'manual')}</p>
      <div class="progress-track"><span style="width:${progress}%"></span></div>
      <div class="content-meta"><span>${progress}%</span>${links.slice(0, 2).map(link => `<span>${escapeHtml(link)}</span>`).join('')}</div>
      ${tags(item.tags)}
    </article>`;
  }

  function renderWorkflow() {
    const data = state.data.workflow;
    document.getElementById('workflowCompletion').textContent = `${data.completion_rate}% complete`;
    document.getElementById('workflowBoard').innerHTML = data.stages.map(stage => {
      const items = data.columns[stage] || [];
      return `<section class="pipeline-column" data-workflow-stage="${escapeHtml(stage)}">
        <div class="pipeline-head"><strong>${escapeHtml(stage)}</strong><span>${items.length}</span></div>
        <div class="pipeline-list">${items.length ? items.map(workflowCard).join('') : '<div class="empty-card">Open lane</div>'}</div>
      </section>`;
    }).join('');
  }

  function renderExports() {
    const summary = state.data.exports.summary;
    document.getElementById('exportSummary').innerHTML = [
      countBadge('ready', summary.ready),
      countBadge('scheduled', summary.scheduled),
      countBadge('exported', summary.exported),
    ].join('');
    document.getElementById('exportQueue').innerHTML = state.data.exports.items.length
      ? state.data.exports.items.map(item => `<article class="export-card">
        <div class="flex items-start justify-between gap-3">
          <div>
            <strong>${escapeHtml(item.title || item.destination_platform || 'Export pack')}</strong>
            <p>${escapeHtml(item.influencer || 'Workspace')} · ${escapeHtml(item.preset || 'Preset')} · ${escapeHtml(fileSize(item.total_size))}</p>
          </div>
          ${statusBadge(item.status)}
        </div>
        <div class="content-meta">
          <span>${escapeHtml(item.file_count)} files</span>
          <span>${escapeHtml(item.export_pack_path || item.asset_path || 'queue')}</span>
        </div>
      </article>`).join('')
      : '<div class="empty-card">No export records yet.</div>';
  }

  function renderRelations() {
    const items = state.data.relations.items.slice(0, 18);
    document.getElementById('relationsPanel').innerHTML = items.length
      ? items.map(item => `<article class="relation-row">
        <span>${escapeHtml(item.source_type)}</span>
        <strong>${escapeHtml(item.label)}</strong>
        <span>${escapeHtml(item.target_type)}</span>
        <p>${escapeHtml(item.influencer || 'Workspace')}</p>
      </article>`).join('')
      : '<div class="empty-card">Relations appear as prompts, assets, tasks, calendar items, and exports are linked.</div>';
  }

  function renderAnalytics() {
    const analytics = state.data.analytics;
    document.getElementById('analyticsPanel').innerHTML = Object.entries(analytics.cards).map(([label, value]) => metric(label.replaceAll('_', ' '), value, '')).join('');
    const maxActivity = Math.max(1, ...analytics.weekly_activity.map(item => item.calendar + item.workflow + item.exports));
    document.getElementById('activityChart').innerHTML = analytics.weekly_activity.map(item => {
      const total = item.calendar + item.workflow + item.exports;
      return `<div class="activity-day"><span style="height:${Math.max(8, (total / maxActivity) * 100)}%"></span><strong>${escapeHtml(item.day.slice(5))}</strong></div>`;
    }).join('');
    const maxVelocity = Math.max(1, ...analytics.production_velocity.map(item => item.value));
    document.getElementById('velocityBars').innerHTML = analytics.production_velocity.map(item => `<div class="velocity-row">
      <span>${escapeHtml(item.label)}</span>
      <div class="progress-track"><span style="width:${(item.value / maxVelocity) * 100}%"></span></div>
      <strong>${escapeHtml(item.value)}</strong>
    </div>`).join('');
    document.getElementById('influencerStats').innerHTML = analytics.per_influencer.map(item => `<article class="creator-stat-card">
      <strong>${escapeHtml(item.influencer)}</strong>
      <div class="grid grid-cols-2 gap-2">
        <span>Assets <b>${escapeHtml(item.assets)}</b></span>
        <span>Prompts <b>${escapeHtml(item.prompts)}</b></span>
        <span>Schedule <b>${escapeHtml(item.scheduled)}</b></span>
        <span>Workflow <b>${escapeHtml(item.workflow)}</b></span>
      </div>
    </article>`).join('');
  }

  function openPreview(item) {
    const modal = document.getElementById('productionPreviewModal');
    document.getElementById('productionPreviewContent').innerHTML = `<article class="panel">
      <p class="eyebrow">${escapeHtml(item.influencer || item.source_type || 'Production')}</p>
      <h3 class="panel-title mt-2">${escapeHtml(item.title || item.label || 'Production item')}</h3>
      <div class="mt-5 grid gap-3 text-sm text-sky-100/75">
        ${Object.entries(item).slice(0, 16).map(([key, value]) => `<div class="setting-row"><span>${escapeHtml(key)}</span><strong>${escapeHtml(typeof value === 'object' ? JSON.stringify(value).slice(0, 160) : value)}</strong></div>`).join('')}
      </div>
    </article>`;
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
  }

  function closePreview() {
    const modal = document.getElementById('productionPreviewModal');
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
  }

  function renderAll() {
    fillSelects();
    renderMetrics();
    renderCalendar();
    renderWeekBoard();
    renderWorkflow();
    renderExports();
    renderRelations();
    renderAnalytics();
  }

  async function loadOverview() {
    state.month = document.getElementById('productionMonth').value || state.month;
    state.data = await getJson(`/api/production/overview?month=${encodeURIComponent(state.month)}`);
    renderAll();
  }

  function formTags(form) {
    return String(new FormData(form).get('tags') || '').split(',').map(tag => tag.trim()).filter(Boolean);
  }

  function selectedValues(select) {
    return [...select.selectedOptions].map(option => option.value).filter(Boolean);
  }

  function attachForms() {
    document.getElementById('calendarForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const data = Object.fromEntries(new FormData(form));
      await getJson('/api/production/calendar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...data, tags: formTags(form) }),
      });
      form.reset();
      await loadOverview();
    });

    document.getElementById('workflowForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const data = Object.fromEntries(new FormData(form));
      await getJson('/api/production/workflow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...data, progress: Number(data.progress || 0) }),
      });
      form.reset();
      await loadOverview();
    });

    document.getElementById('exportPackForm').addEventListener('submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const data = Object.fromEntries(new FormData(form));
      const select = form.querySelector('[name="asset_paths"]');
      document.getElementById('exportPackStatus').textContent = 'Preparing local pack...';
      try {
        const record = await getJson('/api/production/exports/prepare-pack', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...data, asset_paths: selectedValues(select) }),
        });
        document.getElementById('exportPackStatus').textContent = `Prepared ${record.file_count} files at ${record.export_pack_path}`;
        form.reset();
        await loadOverview();
      } catch (error) {
        document.getElementById('exportPackStatus').textContent = 'Select at least one asset before preparing a pack.';
      }
    });
  }

  function attachInteractions() {
    document.getElementById('productionMonth').value = state.month;
    document.getElementById('refreshProduction').addEventListener('click', () => loadOverview());

    document.body.addEventListener('dragstart', event => {
      const card = event.target.closest('[data-card-type]');
      if (!card) return;
      state.dragged = {
        type: card.dataset.cardType,
        id: card.dataset.calendarId || card.dataset.workflowId,
      };
      event.dataTransfer.effectAllowed = 'move';
    });

    document.body.addEventListener('dragover', event => {
      if (event.target.closest('[data-calendar-day], [data-workflow-stage]')) event.preventDefault();
    });

    document.body.addEventListener('drop', async event => {
      const day = event.target.closest('[data-calendar-day]');
      const stage = event.target.closest('[data-workflow-stage]');
      if (!state.dragged) return;
      event.preventDefault();
      if (day && state.dragged.type === 'calendar') {
        await getJson(`/api/production/calendar/${state.dragged.id}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scheduled_date: day.dataset.calendarDay }),
        });
      }
      if (stage && state.dragged.type === 'workflow') {
        await getJson(`/api/production/workflow/${state.dragged.id}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ stage: stage.dataset.workflowStage }),
        });
      }
      state.dragged = null;
      await loadOverview();
    });

    document.body.addEventListener('click', event => {
      const close = event.target.closest('[data-preview-close]');
      if (close) closePreview();
      const calendarCard = event.target.closest('[data-calendar-id]');
      if (calendarCard && !event.target.closest('button, select, input, textarea')) {
        const item = state.data.calendar.items.find(record => record.id === calendarCard.dataset.calendarId)
          || state.data.calendar.today.find(record => record.id === calendarCard.dataset.calendarId)
          || state.data.calendar.upcoming.find(record => record.id === calendarCard.dataset.calendarId);
        if (item) openPreview(item);
      }
      const workflowCard = event.target.closest('[data-workflow-id]');
      if (workflowCard && !event.target.closest('button, select, input, textarea')) {
        const items = Object.values(state.data.workflow.columns).flat();
        const item = items.find(record => record.id === workflowCard.dataset.workflowId);
        if (item) openPreview(item);
      }
      const action = event.target.closest('[data-production-action]');
      if (action) runProductionAction(action.dataset.productionAction);
    });

    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') closePreview();
    });
  }

  function runProductionAction(action) {
    const map = {
      prompt: '/influencers/gianna#prompts',
      upload: '/influencers/gianna/assets',
      task: '#workflow',
      schedule: '#calendar',
      export: '#exports',
    };
    const target = map[action] || '#calendar';
    if (target.startsWith('#')) {
      document.querySelector(target)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    window.location.href = target;
  }

  document.addEventListener('DOMContentLoaded', async () => {
    attachForms();
    attachInteractions();
    await loadOverview();
  });
})();
