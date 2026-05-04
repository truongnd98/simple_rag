const API = 'http://localhost:8000';

// ── Tab navigation ──────────────────────────────────────────────
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
  });
});

// ── Upload mode toggle ──────────────────────────────────────────
document.querySelectorAll('.mode-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const isFile = btn.dataset.mode === 'file';
    document.getElementById('upload-form').classList.toggle('hidden', isFile);
    document.getElementById('file-upload-form').classList.toggle('hidden', !isFile);
    document.getElementById('upload-result').classList.add('hidden');
  });
});

// ── Helpers ─────────────────────────────────────────────────────
function showToast(msg, isError = false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = `toast${isError ? ' error' : ''}`;
  setTimeout(() => t.classList.add('hidden'), 3000);
}

function setLoading(btn, on) {
  btn.disabled = on;
  btn.classList.toggle('loading', on);
}

async function apiFetch(path, body) {
  const res = await fetch(API + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? JSON.stringify(err));
  }
  return res.json();
}

async function apiFetchForm(path, formData) {
  const res = await fetch(API + path, { method: 'POST', body: formData });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? JSON.stringify(err));
  }
  return res.json();
}

function scoreColor(score) {
  if (score >= 0.8) return '#166534';
  if (score >= 0.5) return '#0071e3';
  return '#8e8e93';
}

function renderCard(r, index) {
  const score = typeof r.score === 'number' ? r.score.toFixed(3) : '—';
  return `
    <div class="result-card">
      <div class="card-meta">
        <span class="card-id">#${index + 1} · ${r.chunk_id ?? r.id ?? ''}</span>
        <span class="card-score" style="color:${scoreColor(r.score)};background:transparent">${score}</span>
      </div>
      <div class="card-text">${escapeHtml(r.text)}</div>
      <div class="card-doc">doc_id: ${r.doc_id}</div>
    </div>`;
}

function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function showUploadResult(data) {
  const result = document.getElementById('upload-result');
  result.className = 'result-box';
  result.innerHTML = `Uploaded successfully<br>
    <strong>doc_id:</strong> ${data.doc_id}<br>
    <strong>chunks:</strong> ${data.chunk_count}`;
}

function showUploadError(msg) {
  const result = document.getElementById('upload-result');
  result.className = 'result-box error';
  result.textContent = `Error: ${msg}`;
}

// ── Upload (raw text) ────────────────────────────────────────────
document.getElementById('upload-form').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  document.getElementById('upload-result').classList.add('hidden');

  const tags = document.getElementById('doc-tags').value
    .split(',').map(t => t.trim()).filter(Boolean);

  setLoading(btn, true);
  try {
    const data = await apiFetch('/documents', {
      title: document.getElementById('doc-title').value,
      content: document.getElementById('doc-content').value,
      department: document.getElementById('doc-department').value,
      classification: document.getElementById('doc-classification').value,
      tags,
    });
    showUploadResult(data);
    e.target.reset();
    showToast('Document uploaded');
  } catch (err) {
    showUploadError(err.message);
    showToast(err.message, true);
  } finally {
    setLoading(btn, false);
  }
});

// ── Upload (file) ────────────────────────────────────────────────
document.getElementById('file-upload-form').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  document.getElementById('upload-result').classList.add('hidden');

  const fileInput = document.getElementById('doc-file');
  if (!fileInput.files.length) return;

  const fd = new FormData();
  fd.append('file', fileInput.files[0]);
  fd.append('title', document.getElementById('file-title').value);
  fd.append('department', document.getElementById('file-department').value);
  fd.append('classification', document.getElementById('file-classification').value);
  fd.append('tags', document.getElementById('file-tags').value);

  setLoading(btn, true);
  try {
    const data = await apiFetchForm('/documents/file', fd);
    showUploadResult(data);
    e.target.reset();
    showToast('File uploaded');
  } catch (err) {
    showUploadError(err.message);
    showToast(err.message, true);
  } finally {
    setLoading(btn, false);
  }
});

// ── Search ───────────────────────────────────────────────────────
document.getElementById('search-form').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  const container = document.getElementById('search-results');
  container.innerHTML = '';

  const department = document.getElementById('search-department').value || null;

  setLoading(btn, true);
  try {
    const data = await apiFetch('/search', {
      query: document.getElementById('search-query').value,
      top_k: parseInt(document.getElementById('search-topk').value),
      department,
    });
    if (!data.results.length) {
      container.innerHTML = '<p style="color:#8e8e93;font-size:14px">No results found.</p>';
    } else {
      container.innerHTML = data.results.map(renderCard).join('');
    }
  } catch (err) {
    showToast(err.message, true);
  } finally {
    setLoading(btn, false);
  }
});

// ── RAG ──────────────────────────────────────────────────────────
document.getElementById('rag-form').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  const answerBox = document.getElementById('rag-answer');
  const answerText = document.getElementById('rag-answer-text');
  const sourcesBox = document.getElementById('rag-sources');

  answerBox.classList.add('hidden');
  sourcesBox.innerHTML = '';

  const department = document.getElementById('rag-department').value || null;

  setLoading(btn, true);
  try {
    const data = await apiFetch('/rag', {
      query: document.getElementById('rag-query').value,
      top_k: parseInt(document.getElementById('rag-topk').value),
      department,
    });
    answerText.textContent = data.answer;
    answerBox.classList.remove('hidden');

    if (data.sources?.length) {
      sourcesBox.innerHTML =
        '<div class="sources-label">Sources</div>' +
        data.sources.map(renderCard).join('');
    }
  } catch (err) {
    showToast(err.message, true);
  } finally {
    setLoading(btn, false);
  }
});
