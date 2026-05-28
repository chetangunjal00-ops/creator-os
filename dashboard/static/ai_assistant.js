(() => {
  'use strict';

  // AI Assistant integration with existing API
  class AIAssistant {
    constructor() {
      this.conversationHistory = [];
      this.isProcessing = false;
      this.init();
    }

    init() {
      // Initialize if elements exist
      this.bindEvents();
      this.loadConversationHistory();
    }

    bindEvents() {
      // Bind to existing AI prompt form if it exists
      const promptForm = document.getElementById('promptAssistantForm');
      if (promptForm) {
        promptForm.addEventListener('submit', (e) => this.handlePromptSubmit(e));
      }

      // Bind to AI queue actions
      document.addEventListener('click', (e) => {
        if (e.target.matches('.ai-action-btn')) {
          this.handleAIAction(e);
        }
      });
    }

    async handlePromptSubmit(e) {
      e.preventDefault();
      const form = e.target;
      const textarea = form.querySelector('textarea[name="prompt"]');
      const prompt = textarea.value.trim();

      if (!prompt) return;

      this.showLoading('Generating response...');
      textarea.disabled = true;

      try {
        const response = await this.sendPrompt(prompt);
        this.displayResponse(response);
        this.addToHistory(prompt, response);
        textarea.value = '';
      } catch (error) {
        console.error('AI prompt failed:', error);
        this.showError('Failed to generate response. Please try again.');
      } finally {
        this.hideLoading();
        textarea.disabled = false;
        textarea.focus();
      }
    }

    async sendPrompt(prompt, context = 'web_interface') {
      const response = await fetch('/api/ai/gianna/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          prompt: prompt,
          context: context,
          history: this.conversationHistory.slice(-5) // Last 5 messages for context
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      return data.response || data;
    }

    async handleAIAction(e) {
      const action = e.target.dataset.action;
      const itemId = e.target.dataset.id;

      if (!action) return;

      this.showLoading('Processing AI action...');

      try {
        let result;
        switch (action) {
          case 'generate_variations':
            result = await this.generateVariations(itemId);
            break;
          case 'expand_prompt':
            result = await this.expandPrompt(itemId);
            break;
          case 'clean_prompt':
            result = await this.cleanPrompt(itemId);
            break;
          case 'convert_to_cinematic':
            result = await this.convertToCinematic(itemId);
            break;
          default:
            throw new Error('Unknown AI action');
        }

        this.displayActionResult(action, result);
      } catch (error) {
        console.error('AI action failed:', error);
        this.showError('AI action failed. Please try again.');
      } finally {
        this.hideLoading();
      }
    }

    async generateVariations(itemId) {
      // This would call the existing /api/ai/prompt-action endpoint
      const response = await fetch('/api/ai/prompt-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'generate_variations',
          item_id: itemId
        })
      });

      if (!response.ok) throw new Error('Failed to generate variations');
      return await response.json();
    }

    async expandPrompt(itemId) {
      const response = await fetch('/api/ai/prompt-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'expand_prompt',
          item_id: itemId
        })
      });

      if (!response.ok) throw new Error('Failed to expand prompt');
      return await response.json();
    }

    async cleanPrompt(itemId) {
      const response = await fetch('/api/ai/prompt-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'clean_prompt',
          item_id: itemId
        })
      });

      if (!response.ok) throw new Error('Failed to clean prompt');
      return await response.json();
    }

    async convertToCinematic(itemId) {
      const response = await fetch('/api/ai/prompt-action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action: 'convert_to_cinematic',
          item_id: itemId
        })
      });

      if (!response.ok) throw new Error('Failed to convert prompt');
      return await response.json();
    }

    displayResponse(response) {
      // Display in existing AI response area
      const responseArea = document.getElementById('aiResponseArea') || document.getElementById('promptResponse');
      if (responseArea) {
        responseArea.innerHTML = this.formatResponse(response);
        responseArea.classList.add('animate-fade-in');
      }

      // Also show toast notification
      this.showToast('AI response generated', 'success');
    }

    displayActionResult(action, result) {
  const message = this.getActionMessage(action, result);
  this.showToast(message, 'success');

  const outputArea =
    document.getElementById('promptResponse') ||
    document.getElementById('aiResponseArea');

  if (outputArea) {
    let formatted = '';

    if (Array.isArray(result.result)) {
      formatted = result.result
        .map(item => `<div class="ai-response-item">${item}</div>`)
        .join('');
    } else {
      formatted = `
        <div class="ai-response-item">
          ${String(result.result).replace(/\n/g, '<br>')}
        </div>
      `;
    }

    outputArea.innerHTML = formatted;
  }

  if (window.refreshUI) {
    window.refreshUI();
  }
}

    formatResponse(response) {
      if (typeof response === 'string') {
        return response.replace(/\n/g, '<br>');
      }

      if (Array.isArray(response)) {
        return response.map(item =>
          `<div class="ai-response-item">${item}</div>`
        ).join('');
      }

      return JSON.stringify(response, null, 2);
    }

    getActionMessage(action, result) {
      const messages = {
        generate_variations: 'Generated prompt variations',
        expand_prompt: 'Expanded prompt with details',
        clean_prompt: 'Cleaned and optimized prompt',
        convert_to_cinematic: 'Converted to cinematic style'
      };
      return messages[action] || 'AI action completed';
    }

    addToHistory(prompt, response) {
      this.conversationHistory.push({
        prompt,
        response,
        timestamp: new Date().toISOString()
      });

      // Keep only last 10 conversations
      if (this.conversationHistory.length > 10) {
        this.conversationHistory = this.conversationHistory.slice(-10);
      }

      this.saveConversationHistory();
    }

    saveConversationHistory() {
      try {
        localStorage.setItem('creator_os_ai_history', JSON.stringify(this.conversationHistory));
      } catch (e) {
        console.warn('Failed to save AI conversation history');
      }
    }

    loadConversationHistory() {
      try {
        const history = localStorage.getItem('creator_os_ai_history');
        if (history) {
          this.conversationHistory = JSON.parse(history);
        }
      } catch (e) {
        console.warn('Failed to load AI conversation history');
      }
    }

    showLoading(message = 'Processing...') {
      this.hideLoading(); // Remove any existing

      const loading = document.createElement('div');
      loading.id = 'aiLoading';
      loading.className = 'ai-loading-overlay';
      loading.innerHTML = `
        <div class="ai-loading-content">
          <div class="ai-loading-spinner"></div>
          <p>${message}</p>
        </div>
      `;

      document.body.appendChild(loading);
      this.isProcessing = true;
    }

    hideLoading() {
      const loading = document.getElementById('aiLoading');
      if (loading) {
        loading.remove();
      }
      this.isProcessing = false;
    }

    showError(message) {
      this.showToast(message, 'error');
    }

    showToast(message, type = 'info') {
      // Remove existing toast
      const existing = document.querySelector('.ai-toast');
      if (existing) existing.remove();

      const toast = document.createElement('div');
      toast.className = `ai-toast ai-toast-${type} animate-slide-in-down`;
      toast.innerHTML = `
        <div class="ai-toast-content">
          <span class="ai-toast-icon">${this.getToastIcon(type)}</span>
          <span class="ai-toast-message">${message}</span>
        </div>
      `;

      document.body.appendChild(toast);

      // Auto-remove after 3 seconds
      setTimeout(() => {
        if (toast.parentNode) {
          toast.classList.add('animate-fade-out');
          setTimeout(() => toast.remove(), 300);
        }
      }, 3000);
    }

    getToastIcon(type) {
      const icons = {
        success: '✓',
        error: '✕',
        info: 'ℹ',
        warning: '⚠'
      };
      return icons[type] || icons.info;
    }

    // Integration with existing AI queue system
    async queueAIJob(jobData) {
      try {
        const response = await fetch('/api/ai/queue', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(jobData)
        });

        if (!response.ok) throw new Error('Failed to queue AI job');

        const result = await response.json();
        this.showToast('AI job queued successfully', 'success');
        return result;
      } catch (error) {
        console.error('Failed to queue AI job:', error);
        this.showError('Failed to queue AI job');
        throw error;
      }
    }

    // Get AI queue status
    async getQueueStatus() {
      try {
        const response = await fetch('/api/ai/queue');
        if (!response.ok) throw new Error('Failed to get queue status');
        return await response.json();
      } catch (error) {
        console.error('Failed to get queue status:', error);
        return { jobs: [] };
      }
    }

    // Retry failed AI job
    async retryJob(jobId) {
      try {
        const response = await fetch(`/api/ai/queue/${jobId}/retry`, {
          method: 'POST'
        });

        if (!response.ok) throw new Error('Failed to retry job');

        this.showToast('Job retry initiated', 'success');
        return await response.json();
      } catch (error) {
        this.showError('Failed to retry job');
        throw error;
      }
    }

    // Cancel AI job
    async cancelJob(jobId) {
      try {
        const response = await fetch(`/api/ai/queue/${jobId}/cancel`, {
          method: 'POST'
        });

        if (!response.ok) throw new Error('Failed to cancel job');

        this.showToast('Job cancelled', 'success');
        return await response.json();
      } catch (error) {
        this.showError('Failed to cancel job');
        throw error;
      }
    }
  }

  // AI Assistant toast and loading styles (add to existing CSS)
  const styles = `
    <style>
      .ai-loading-overlay {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(4px);
        z-index: 9999;
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .ai-loading-content {
        background: rgba(248, 251, 255, 0.95);
        border: 1px solid rgba(31, 95, 191, 0.2);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
      }

      .ai-loading-spinner {
        width: 32px;
        height: 32px;
        border: 3px solid rgba(31, 95, 191, 0.2);
        border-top: 3px solid #1f5fbf;
        border-radius: 50%;
        animation: ai-spin 1s linear infinite;
        margin: 0 auto 12px;
      }

      @keyframes ai-spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
      }

      .ai-toast {
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 10000;
        min-width: 300px;
        max-width: 400px;
      }

      .ai-toast-content {
        background: rgba(248, 251, 255, 0.95);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(31, 95, 191, 0.2);
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .ai-toast-success .ai-toast-content {
        border-color: rgba(16, 185, 129, 0.3);
      }

      .ai-toast-error .ai-toast-content {
        border-color: rgba(239, 68, 68, 0.3);
      }

      .ai-toast-icon {
        font-size: 18px;
        font-weight: bold;
        flex-shrink: 0;
      }

      .ai-toast-success .ai-toast-icon {
        color: #10b981;
      }

      .ai-toast-error .ai-toast-icon {
        color: #ef4444;
      }

      .ai-response-item {
        background: rgba(31, 95, 191, 0.05);
        border: 1px solid rgba(31, 95, 191, 0.1);
        border-radius: 8px;
        padding: 12px;
        margin: 8px 0;
      }

      .animate-fade-out {
        animation: fadeOut 0.3s ease forwards;
      }

      @keyframes fadeOut {
        to {
          opacity: 0;
          transform: translateY(-10px);
        }
      }
    </style>
  `;

  // Inject styles
  document.head.insertAdjacentHTML('beforeend', styles);

  // Initialize AI Assistant
  const aiAssistant = new AIAssistant();

  // Export for global access
  window.CreatorOS = window.CreatorOS || {};
  window.CreatorOS.ai = aiAssistant;

  // Handle page-specific AI integrations
  document.addEventListener('DOMContentLoaded', () => {

    loadRuntimeQueue();

    // AI page specific features
    if (window.location.pathname === '/ai') {
      aiAssistant.initAIPageFeatures();
    }

    // Add AI action buttons to relevant elements
    aiAssistant.addAIActionButtons();
});

  // Extend AI Assistant with page-specific features
  AIAssistant.prototype.initAIPageFeatures = function() {
    // Add quick action buttons for common AI tasks
    const quickActions = [
      { label: 'Generate Prompt Variations', action: 'generate_variations' },
      { label: 'Expand Current Prompt', action: 'expand_prompt' },
      { label: 'Clean & Optimize', action: 'clean_prompt' },
      { label: 'Convert to Cinematic', action: 'convert_to_cinematic' }
    ];

    const actionsContainer = document.createElement('div');
    actionsContainer.className = 'ai-quick-actions';
    actionsContainer.innerHTML = `
      <h3>Quick AI Actions</h3>
      <div class="ai-actions-grid">
        ${quickActions.map(action => `
          <button class="ai-action-btn" data-action="${action.action}">
            ${action.label}
          </button>
        `).join('')}
      </div>
    `;

    const aiContainer = document.querySelector('.panel') || document.querySelector('main');
    if (aiContainer) {
      aiContainer.appendChild(actionsContainer);
    }
  };

  AIAssistant.prototype.addAIActionButtons = function() {
    // Add AI action buttons to prompts, tasks, etc.
    document.querySelectorAll('.prompt-card, .task-card').forEach(card => {
      if (!card.querySelector('.ai-action-btn')) {
        const actions = card.querySelector('.card-actions') || card;
        const aiBtn = document.createElement('button');
        aiBtn.className = 'ai-action-btn muted-button';
        aiBtn.textContent = 'AI Actions';
        aiBtn.dataset.id = card.dataset.id;
        actions.appendChild(aiBtn);
      }
    });
  };

})();
async function loadRuntimeQueue() {
    try {
        const response = await fetch('/database/task_runtime.json');
        const tasks = await response.json();

        const queueBoard = document.getElementById('queueBoard');

        if (!queueBoard) return;

        queueBoard.innerHTML = '';

        if (!tasks.length) {
            queueBoard.innerHTML = `
                <div class="empty-card">
                    No runtime tasks queued.
                </div>
            `;
            return;
        }

        tasks.reverse().forEach(task => {
            const card = document.createElement('div');

            card.className = 'queue-card';

            card.innerHTML = `
    <div class="asset-preview-card">

        <div class="asset-preview-image">
            <img
                src="/incoming_downloads/default-preview.jpg"
                alt="preview"
            >
        </div>

        <div class="asset-preview-content">

            <div class="queue-card-head">
                <span>${task.type}</span>
                <span>${task.status}</span>
            </div>

            <div class="queue-card-body">
                <strong>${task.payload.influencer || 'Unknown'}</strong>
            </div>

            <div class="asset-meta">
                <span>${task.payload.action || 'workflow'}</span>
            </div>

        </div>

    </div>
`;

            queueBoard.appendChild(card);
        });

    } catch (error) {
        console.error('Runtime queue failed', error);
    }
}