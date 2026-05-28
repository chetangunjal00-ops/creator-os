(() => {
  'use strict';

  // Content Execution System
  class ContentExecutionSystem {
    constructor() {
      this.templates = [];
      this.captions = [];
      this.queue = [];
      this.hashtags = [];
      this.metrics = {};
      this.currentInfluencer = 'gianna';
      this.currentCategory = 'fitness';

      this.init();
    }

    async init() {
      await this.loadData();
      this.renderPromptTemplates();
      this.renderCaptionGenerator();
      this.renderContentQueue();
      this.renderQuickActions();
      this.updateMetrics();
      this.bindEvents();
    }

    async loadData() {
      try {
        const [templatesRes, captionsRes, queueRes, hashtagsRes, metricsRes] = await Promise.all([
          fetch('/api/content/prompt-templates'),
          fetch('/api/content/captions'),
          fetch('/api/content/queue'),
          fetch('/api/content/hashtags'),
          fetch('/api/content/metrics')
        ]);

        const [templatesData, captionsData, queueData, hashtagsData, metricsData] = await Promise.all([
          templatesRes.json(),
          captionsRes.json(),
          queueRes.json(),
          hashtagsRes.json(),
          metricsRes.json()
        ]);

        this.templates = templatesData.templates || [];
        this.captions = captionsData.captions || [];
        this.queue = queueData.queue || [];
        this.hashtags = hashtagsData.packs || [];
        this.metrics = metricsData;
      } catch (error) {
        console.error('Failed to load content data:', error);
      }
    }

    renderPromptTemplates() {
      const container = document.getElementById('promptTemplates');
      if (!container) return;

      const filteredTemplates = this.templates.filter(t =>
        (!this.currentInfluencer || t.influencer === this.currentInfluencer) &&
        (!this.currentCategory || t.category === this.currentCategory)
      );

      container.innerHTML = `
        <div class="prompt-templates-grid">
          ${filteredTemplates.map(template => `
            <div class="prompt-template-card" data-id="${template.id}">
              <div class="template-header">
                <h3>${template.name}</h3>
                <div class="template-actions">
                  <button class="template-edit" data-action="edit">✏️</button>
                  <button class="template-duplicate" data-action="duplicate">📋</button>
                  <button class="template-delete" data-action="delete">🗑️</button>
                </div>
              </div>
              <div class="template-category">${template.category} • ${template.influencer}</div>
              <div class="template-content">${template.template}</div>
              <div class="template-variables">
                Variables: ${template.variables.join(', ') || 'None'}
              </div>
            </div>
          `).join('')}
        </div>
        <button class="add-template-btn" id="addTemplateBtn">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
          Add Template
        </button>
      `;
    }

    renderCaptionGenerator() {
      const container = document.getElementById('captionGenerator');
      if (!container) return;

      container.innerHTML = `
        <div class="caption-generator-controls">
          <select id="captionType">
            <option value="short">Short Caption</option>
            <option value="cta">CTA Caption</option>
            <option value="affiliate">Affiliate Caption</option>
            <option value="reel">Instagram Reel</option>
            <option value="tiktok">TikTok Caption</option>
          </select>
          <select id="captionInfluencer">
            <option value="gianna">Gianna</option>
            <option value="fiona">Fiona</option>
            <option value="cressida">Cressida</option>
          </select>
          <select id="captionCategory">
            <option value="fitness">Fitness</option>
            <option value="luxury">Luxury</option>
            <option value="goth">Goth</option>
            <option value="beauty">Beauty</option>
            <option value="fashion">Fashion</option>
          </select>
          <button id="generateCaptionBtn" class="generate-btn">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
            </svg>
            Generate
          </button>
        </div>
        <div class="caption-output" id="captionOutput">
          <div class="caption-placeholder">Select options and click Generate to create a caption</div>
        </div>
        <div class="caption-actions">
          <button id="saveCaptionBtn" class="save-btn" disabled>Save to Library</button>
          <button id="copyCaptionBtn" class="copy-btn" disabled>Copy</button>
        </div>
      `;
    }

    renderContentQueue() {
      const container = document.getElementById('contentQueue');
      if (!container) return;

      const statusColors = {
        pending: '#fbbf24',
        generating: '#3b82f6',
        approved: '#10b981',
        exported: '#8b5cf6',
        failed: '#ef4444',
        scheduled: '#f59e0b'
      };

      container.innerHTML = `
        <div class="queue-filters">
          <select id="queueStatusFilter">
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="generating">Generating</option>
            <option value="approved">Approved</option>
            <option value="exported">Exported</option>
            <option value="scheduled">Scheduled</option>
            <option value="failed">Failed</option>
          </select>
          <select id="queueTypeFilter">
            <option value="">All Types</option>
            <option value="image_prompt">Image Prompt</option>
            <option value="reel_prompt">Reel Prompt</option>
            <option value="caption">Caption</option>
            <option value="cta">CTA</option>
            <option value="hashtag_pack">Hashtag Pack</option>
          </select>
        </div>
        <div class="queue-list">
          ${this.queue.map(item => `
            <div class="queue-item ${item.status}" data-id="${item.id}">
              <div class="queue-header">
                <div class="queue-type">${item.type.replace('_', ' ').toUpperCase()}</div>
                <div class="queue-status" style="background: ${statusColors[item.status] || '#6b7280'}">
                  ${item.status}
                </div>
              </div>
              <div class="queue-content">
                <div class="queue-prompt">${item.prompt}</div>
                ${item.generated_content ? `<div class="queue-result">${item.generated_content}</div>` : ''}
              </div>
              <div class="queue-meta">
                <span>${item.influencer} • ${item.category}</span>
                <span>${new Date(item.created_at).toLocaleDateString()}</span>
              </div>
              <div class="queue-actions">
                ${item.status === 'pending' ? '<button class="queue-approve" data-action="approve">✓ Approve</button>' : ''}
                ${item.status === 'approved' ? '<button class="queue-export" data-action="export">📤 Export</button>' : ''}
                <button class="queue-delete" data-action="delete">🗑️</button>
              </div>
            </div>
          `).join('')}
        </div>
      `;
    }

    renderQuickActions() {
      const container = document.getElementById('quickActions');
      if (!container) return;

      container.innerHTML = `
        <div class="quick-actions-grid">
          <button class="quick-action-btn" data-action="generate_image_prompt">
            <div class="action-icon">🎨</div>
            <div class="action-label">Image Prompt</div>
          </button>
          <button class="quick-action-btn" data-action="generate_reel_prompt">
            <div class="action-icon">🎬</div>
            <div class="action-label">Reel Prompt</div>
          </button>
          <button class="quick-action-btn" data-action="generate_caption">
            <div class="action-icon">📝</div>
            <div class="action-label">Caption</div>
          </button>
          <button class="quick-action-btn" data-action="generate_cta">
            <div class="action-icon">📢</div>
            <div class="action-label">CTA</div>
          </button>
          <button class="quick-action-btn" data-action="generate_hashtags">
            <div class="action-icon">#</div>
            <div class="action-label">Hashtags</div>
          </button>
        </div>
      `;
    }

    async updateMetrics() {
      try {
        const response = await fetch('/api/content/metrics');
        this.metrics = await response.json();
        this.renderMetrics();
      } catch (error) {
        console.error('Failed to update metrics:', error);
      }
    }

    renderMetrics() {
      const container = document.getElementById('contentMetrics');
      if (!container) return;

      container.innerHTML = `
        <div class="metrics-grid">
          <div class="metric-card">
            <span>Prompts Today</span>
            <strong>${this.metrics.prompts_generated_today || 0}</strong>
            <p>Generated prompts</p>
          </div>
          <div class="metric-card">
            <span>Exports Today</span>
            <strong>${this.metrics.exports_completed_today || 0}</strong>
            <p>Completed exports</p>
          </div>
          <div class="metric-card">
            <span>Pending Queue</span>
            <strong>${this.metrics.pending_queue || 0}</strong>
            <p>Items waiting</p>
          </div>
          <div class="metric-card">
            <span>Scheduled Posts</span>
            <strong>${this.metrics.scheduled_posts || 0}</strong>
            <p>Ready to post</p>
          </div>
          <div class="metric-card">
            <span>Total Templates</span>
            <strong>${this.metrics.template_count || 0}</strong>
            <p>Prompt templates</p>
          </div>
          <div class="metric-card">
            <span>Caption Library</span>
            <strong>${this.metrics.caption_count || 0}</strong>
            <p>Saved captions</p>
          </div>
        </div>
      `;
    }

    bindEvents() {
      // Quick actions
      document.addEventListener('click', (e) => {
        const actionBtn = e.target.closest('.quick-action-btn');
        if (actionBtn) {
          const action = actionBtn.dataset.action;
          this.handleQuickAction(action);
        }

        // Queue actions
        const queueBtn = e.target.closest('.queue-approve, .queue-export, .queue-delete');
        if (queueBtn) {
          const itemId = queueBtn.closest('.queue-item').dataset.id;
          const action = queueBtn.dataset.action;
          this.handleQueueAction(itemId, action);
        }

        // Template actions
        const templateBtn = e.target.closest('.template-edit, .template-duplicate, .template-delete');
        if (templateBtn) {
          const templateId = templateBtn.closest('.prompt-template-card').dataset.id;
          const action = templateBtn.dataset.action;
          this.handleTemplateAction(templateId, action);
        }
      });

      // Caption generator
      const generateBtn = document.getElementById('generateCaptionBtn');
      if (generateBtn) {
        generateBtn.addEventListener('click', () => this.generateCaption());
      }

      const saveBtn = document.getElementById('saveCaptionBtn');
      if (saveBtn) {
        saveBtn.addEventListener('click', () => this.saveCaption());
      }

      const copyBtn = document.getElementById('copyCaptionBtn');
      if (copyBtn) {
        copyBtn.addEventListener('click', () => this.copyCaption());
      }

      // Filters
      const statusFilter = document.getElementById('queueStatusFilter');
      const typeFilter = document.getElementById('queueTypeFilter');
      if (statusFilter) statusFilter.addEventListener('change', () => this.filterQueue());
      if (typeFilter) typeFilter.addEventListener('change', () => this.filterQueue());
    }

    async handleQuickAction(action) {
      const actions = {
        generate_image_prompt: { type: 'image_prompt', prompt: 'Generate a creative image prompt' },
        generate_reel_prompt: { type: 'reel_prompt', prompt: 'Generate a compelling reel concept' },
        generate_caption: { type: 'caption', prompt: 'Generate an engaging caption' },
        generate_cta: { type: 'cta', prompt: 'Generate a call-to-action caption' },
        generate_hashtags: { type: 'hashtag_pack', prompt: 'Generate relevant hashtags' }
      };

      const config = actions[action];
      if (!config) return;

      await this.createQueueItem({
        type: config.type,
        influencer: this.currentInfluencer,
        category: this.currentCategory,
        prompt: config.prompt
      });

      // Trigger generation
      this.generateContent(config.type, this.currentInfluencer, this.currentCategory, config.prompt);
    }

    async createQueueItem(item) {
      try {
        const response = await fetch('/api/content/queue', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(item)
        });

        if (response.ok) {
          await this.loadData();
          this.renderContentQueue();
        }
      } catch (error) {
        console.error('Failed to create queue item:', error);
      }
    }

    async generateContent(type, influencer, category, prompt = '') {
      try {
        const response = await fetch('/api/content/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type,
            influencer,
            category,
            prompt
          })
        });

        const result = await response.json();
        if (result.success) {
          // Update the queue item with generated content
          const queueItem = this.queue.find(item =>
            item.type === type &&
            item.influencer === influencer &&
            item.category === category &&
            item.status === 'pending'
          );

          if (queueItem) {
            await this.updateQueueItem(queueItem.id, {
              status: 'approved',
              generated_content: result.content
            });
          }
        }
      } catch (error) {
        console.error('Failed to generate content:', error);
      }
    }

    async updateQueueItem(itemId, updates) {
      try {
        const response = await fetch(`/api/content/queue/${itemId}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(updates)
        });

        if (response.ok) {
          await this.loadData();
          this.renderContentQueue();
          this.updateMetrics();
        }
      } catch (error) {
        console.error('Failed to update queue item:', error);
      }
    }

    async handleQueueAction(itemId, action) {
      const actions = {
        approve: { status: 'approved' },
        export: { status: 'exported', exported_at: new Date().toISOString() },
        delete: null
      };

      if (action === 'delete') {
        if (confirm('Delete this queue item?')) {
          try {
            await fetch(`/api/content/queue/${itemId}`, { method: 'DELETE' });
            await this.loadData();
            this.renderContentQueue();
            this.updateMetrics();
          } catch (error) {
            console.error('Failed to delete queue item:', error);
          }
        }
      } else {
        const updates = actions[action];
        if (updates) {
          await this.updateQueueItem(itemId, updates);
        }
      }
    }

    async handleTemplateAction(templateId, action) {
      const template = this.templates.find(t => t.id === templateId);
      if (!template) return;

      if (action === 'delete') {
        if (confirm('Delete this template?')) {
          try {
            await fetch(`/api/content/prompt-templates/${templateId}`, { method: 'DELETE' });
            await this.loadData();
            this.renderPromptTemplates();
          } catch (error) {
            console.error('Failed to delete template:', error);
          }
        }
      } else if (action === 'duplicate') {
        const duplicate = { ...template };
        delete duplicate.id;
        duplicate.name += ' (Copy)';
        duplicate.created_at = new Date().toISOString();
        duplicate.updated_at = new Date().toISOString();

        try {
          await fetch('/api/content/prompt-templates', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(duplicate)
          });
          await this.loadData();
          this.renderPromptTemplates();
        } catch (error) {
          console.error('Failed to duplicate template:', error);
        }
      }
      // Edit functionality can be implemented later
    }

    async generateCaption() {
      const type = document.getElementById('captionType').value;
      const influencer = document.getElementById('captionInfluencer').value;
      const category = document.getElementById('captionCategory').value;

      const output = document.getElementById('captionOutput');
      output.innerHTML = '<div class="loading">Generating caption...</div>';

      try {
        const response = await fetch('/api/content/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'caption',
            influencer,
            category
          })
        });

        const result = await response.json();
        if (result.success) {
          output.innerHTML = `<div class="generated-caption">${result.content}</div>`;
          document.getElementById('saveCaptionBtn').disabled = false;
          document.getElementById('copyCaptionBtn').disabled = false;
          this.generatedCaption = result.content;
        } else {
          output.innerHTML = `<div class="error">Failed to generate caption: ${result.error}</div>`;
        }
      } catch (error) {
        output.innerHTML = `<div class="error">Error: ${error.message}</div>`;
      }
    }

    async saveCaption() {
      if (!this.generatedCaption) return;

      const type = document.getElementById('captionType').value;
      const influencer = document.getElementById('captionInfluencer').value;
      const category = document.getElementById('captionCategory').value;

      try {
        await fetch('/api/content/captions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type,
            influencer,
            category,
            text: this.generatedCaption,
            hashtags: [],
            emojis: []
          })
        });

        alert('Caption saved to library!');
        document.getElementById('saveCaptionBtn').disabled = true;
      } catch (error) {
        console.error('Failed to save caption:', error);
      }
    }

    async copyCaption() {
      if (!this.generatedCaption) return;

      try {
        await navigator.clipboard.writeText(this.generatedCaption);
        alert('Caption copied to clipboard!');
      } catch (error) {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = this.generatedCaption;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        alert('Caption copied to clipboard!');
      }
    }

    filterQueue() {
      const statusFilter = document.getElementById('queueStatusFilter').value;
      const typeFilter = document.getElementById('queueTypeFilter').value;

      const items = document.querySelectorAll('.queue-item');
      items.forEach(item => {
        const status = item.classList[1]; // Second class is status
        const type = item.querySelector('.queue-type').textContent.toLowerCase().replace(' ', '_');

        const statusMatch = !statusFilter || status === statusFilter;
        const typeMatch = !typeFilter || type.includes(typeFilter);

        item.style.display = statusMatch && typeMatch ? 'block' : 'none';
      });
    }
  }

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new ContentExecutionSystem());
  } else {
    new ContentExecutionSystem();
  }

  // Export for global access
  window.CreatorOS = window.CreatorOS || {};
  window.CreatorOS.content = ContentExecutionSystem;
})();