(function () {
  async function apiGet(url) {
    const res = await fetch(url, { credentials: 'include' });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const msg = (data && data.message) ? data.message : 'Request failed';
      throw new Error(msg);
    }
    return data;
  }

  async function apiPost(url, payload) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const msg = (data && data.message) ? data.message : 'Request failed';
      throw new Error(msg);
    }
    return data;
  }

  function el(id) {
    return document.getElementById(id);
  }

  function escapeHtml(str) {
    return String(str)
      .replaceAll('&', '&amp;')
      .replaceAll('<', '<')
      .replaceAll('>', '>')
      .replaceAll('"', '"')
      .replaceAll("'", '&#039;');
  }

  function renderTaskRow(task) {
    const priorityBadge =
      task.priority === 'High'
        ? 'bg-danger'
        : task.priority === 'Medium'
          ? 'bg-warning'
          : 'bg-success';

    const statusBadge =
      task.status === 'Completed'
        ? 'bg-success'
        : task.status === 'In Progress'
          ? 'bg-info'
          : 'bg-warning';

    return `
      <tr>
        <td>${escapeHtml(task.title)}</td>
        <td>${escapeHtml(task.description || '')}</td>
        <td><span class="badge ${priorityBadge}">${escapeHtml(task.priority)}</span></td>
        <td><span class="badge ${statusBadge}">${escapeHtml(task.status)}</span></td>
        <td>${new Date(task.created_date).toLocaleString()}</td>
        <td>
          <div class="btn-group" role="group">
            <button type="button" class="btn btn-sm btn-outline-primary" data-action="setStatus" data-id="${task.id}" data-status="Pending">Pending</button>
            <button type="button" class="btn btn-sm btn-outline-info" data-action="setStatus" data-id="${task.id}" data-status="In Progress">In Progress</button>
            <button type="button" class="btn btn-sm btn-outline-success" data-action="setStatus" data-id="${task.id}" data-status="Completed">Completed</button>
            <button type="button" class="btn btn-sm btn-outline-danger" data-action="delete" data-id="${task.id}">Delete</button>
          </div>
        </td>
      </tr>
    `;
  }

  let tasks = [];
  let taskChart = null;

  function updateDashboardCounts() {
    const pending = tasks.filter(t => t.status === 'Pending').length;
    const inProgress = tasks.filter(t => t.status === 'In Progress').length;
    const completed = tasks.filter(t => t.status === 'Completed').length;

    el('total_tasks').textContent = tasks.length;
    el('pending_tasks').textContent = pending;
    el('in_progress_tasks').textContent = inProgress;
    el('completed_tasks').textContent = completed;

    return { pending, inProgress, completed };
  }

  function renderChart() {
    const ctx = el('taskChart');
    if (!ctx) return;

    const { pending, inProgress, completed } = updateDashboardCounts();

    const data = {
      labels: ['Pending', 'In Progress', 'Completed'],
      datasets: [
        {
          data: [pending, inProgress, completed],
          backgroundColor: ['#ffc107', '#0dcaf0', '#198754'],
        },
      ],
    };

    if (taskChart && typeof taskChart.destroy === 'function') taskChart.destroy();

    taskChart = new Chart(ctx, {
      type: 'doughnut',
      data,
      options: { responsive: true },
    });
  }

  function setTasks(newTasks) {
    tasks = Array.isArray(newTasks) ? newTasks : [];

    const list = el('tasks_list');
    if (!list) return;

    if (tasks.length === 0) {
      list.innerHTML = `
        <tr>
          <td colspan="6" class="text-center text-muted py-5">
            <i class="fas fa-inbox fa-3x mb-3"></i>
            <div>No tasks yet. Create one to get started!</div>
          </td>
        </tr>
      `;
    } else {
      list.innerHTML = tasks.map(renderTaskRow).join('');
    }

    renderChart();
  }

  async function loadTasks() {
    const data = await apiGet('/api/tasks');
    if (data && data.success) setTasks(data.tasks || []);
  }

  async function addTask(payload) {
    const data = await apiPost('/api/tasks', payload);
    if (data && data.success) {
      await loadTasks();
    }
  }

  async function deleteTask(taskId) {
    const res = await fetch(`/api/tasks/${taskId}`, {
      method: 'DELETE',
      credentials: 'include',
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      throw new Error((data && data.message) ? data.message : 'Delete failed');
    }
    await loadTasks();
  }

  async function setTaskStatus(taskId, status) {
    const res = await fetch(`/api/tasks/${taskId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ status }),
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      throw new Error((data && data.message) ? data.message : 'Update failed');
    }
    await loadTasks();
  }

  function wireEvents() {
    const saveBtn = el('saveTaskBtn');
    if (saveBtn) {
      saveBtn.addEventListener('click', async () => {
        const title = el('title')?.value?.trim();
        const description = el('description')?.value || '';
        const priority = el('priority')?.value || 'Medium';
        const status = 'Pending';

        if (!title) return;

        try {
          await addTask({ title, description, priority, status });
          // close modal
          const modalEl = document.getElementById('addTaskModal');
          if (modalEl) {
            const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
            modal.hide();
          }
          // reset form title only (keep dropdown)
          if (el('title')) el('title').value = '';
          if (el('description')) el('description').value = '';
        } catch (e) {
          console.error(e);
          alert(e.message || 'Failed to add task');
        }
      });
    }

    const list = el('tasks_list');
    if (list) {
      list.addEventListener('click', async (ev) => {
        const btn = ev.target.closest('button[data-action]');
        if (!btn) return;
        const action = btn.getAttribute('data-action');
        const taskId = Number(btn.getAttribute('data-id'));
        if (!taskId) return;

        try {
          if (action === 'delete') {
            await deleteTask(taskId);
          } else if (action === 'setStatus') {
            const status = btn.getAttribute('data-status');
            await setTaskStatus(taskId, status);
          }
        } catch (e) {
          console.error(e);
          alert(e.message || 'Action failed');
        }
      });
    }
  }

  function wireSocket() {
    // Optional: real-time updates if socket is connected
    try {
      if (!window.io) return;
      const socket = window.io({ withCredentials: true });

      socket.on('connect', () => {
        // no-op; server joins user room on connect
      });

      socket.on('task_update', (payload) => {
        if (payload && payload.task) {
          // simplest: reload
          loadTasks().catch(() => {});
        }
      });

      socket.on('notification', () => {
        // no-op for now
      });
    } catch (e) {
      console.warn('Socket init failed', e);
    }
  }

  function showDebugError(msg, details) {
    const list = el('tasks_list');
    if (!list) return;
    const safeMsg = escapeHtml(msg);
    const safeDetails = escapeHtml(details || '');
    list.innerHTML = `
      <div class="text-center text-danger py-5">
        <i class="fas fa-triangle-exclamation fa-2x mb-3"></i>
        <div class="fw-bold">${safeMsg}</div>
        ${safeDetails ? `<div class="text-muted small mt-2">${safeDetails}</div>` : ''}
      </div>
    `;
  }

  document.addEventListener('DOMContentLoaded', () => {
    wireEvents();
    wireSocket();

    loadTasks().catch((e) => {
      const msg = e && e.message ? e.message : String(e);
      console.error('loadTasks failed:', e);
      showDebugError('Failed to load tasks', msg);
    });
  });
})();

