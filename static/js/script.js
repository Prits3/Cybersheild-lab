// ── Sidebar collapse ─────────────────────────────────────
const sidebar  = document.getElementById('sidebar');
const mainWrap = document.getElementById('mainWrap');
const toggle   = document.getElementById('sidebarToggle');

if (toggle) {
  let collapsed = false;
  toggle.addEventListener('click', () => {
    collapsed = !collapsed;
    sidebar.style.width       = collapsed ? '64px' : 'var(--sidebar-w)';
    mainWrap.style.marginLeft = collapsed ? '64px' : 'var(--sidebar-w)';
    toggle.textContent        = collapsed ? '›' : '‹';
  });
}

// ── Expo mode ─────────────────────────────────────────────
const expoToggle    = document.getElementById('expoToggle');
const expoIndicator = document.getElementById('expoIndicator');
const htmlEl        = document.documentElement;

if (expoToggle) {
  expoToggle.addEventListener('click', () => {
    const on = htmlEl.classList.toggle('expo');
    expoIndicator.textContent        = on ? 'ON'  : 'OFF';
    expoIndicator.style.color        = on ? 'var(--accent)' : '';
    expoIndicator.style.background   = on ? 'rgba(0,255,179,0.15)' : '';
  });
}

// ── Modal helpers ─────────────────────────────────────────
function openModal(id)  { document.getElementById(id)?.classList.add('open'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('open'); }

document.addEventListener('click', e => {
  // Close button with data-close-modal attribute
  const btn = e.target.closest('[data-close-modal]');
  if (btn) { closeModal(btn.dataset.closeModal); return; }

  // Click outside the modal box closes it
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('open');
  }
});

// Escape key closes any open modal
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-overlay.open')
            .forEach(m => m.classList.remove('open'));
  }
});

// ── Business View toggle ──────────────────────────────────
const bizToggle = document.getElementById('bizToggle');
if (bizToggle) {
  bizToggle.addEventListener('click', () => openModal('bizModal'));
}

// ── Export Report button (dashboard only) ─────────────────
const exportBtn = document.getElementById('exportReportBtn');
if (exportBtn) {
  exportBtn.addEventListener('click', () => openModal('exportModal'));
}
