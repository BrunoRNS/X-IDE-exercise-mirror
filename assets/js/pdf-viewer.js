import * as pdfjsLib from '../vendor/pdfjs/pdf.min.mjs';

pdfjsLib.GlobalWorkerOptions.workerSrc = new URL('../vendor/pdfjs/pdf.worker.min.mjs', import.meta.url).href;

const canvas = document.querySelector('#pdf-canvas');
const context = canvas.getContext('2d');
const stage = document.querySelector('.pdf-stage');
const status = document.querySelector('#pdf-status');
const pageInfo = document.querySelector('#page-info');
const zoomLabel = document.querySelector('#zoom-label');
const previous = document.querySelector('#prev-page');
const next = document.querySelector('#next-page');
const zoomOut = document.querySelector('#zoom-out');
const zoomIn = document.querySelector('#zoom-in');
const openLink = document.querySelector('#open-pdf');

const state = { pdf: null, page: 1, zoom: 1, render: null };
const requested = new URLSearchParams(location.search).get('file') || '';
const publicRoot = new URL('../../public/', import.meta.url);

function sameOriginUrl(value) {
  try {
    const url = new URL(value, location.href);
    return url.origin === location.origin && url.pathname.startsWith(publicRoot.pathname) ? url.href : '';
  } catch {
    return '';
  }
}

function fail(message) {
  status.hidden = false;
  status.classList.add('error');
  status.textContent = message;
  canvas.hidden = true;
  pageInfo.textContent = '';
  previous.disabled = true;
  next.disabled = true;
  zoomOut.disabled = true;
  zoomIn.disabled = true;
}

function updateControls() {
  const total = state.pdf?.numPages || 0;
  pageInfo.textContent = total ? `Página ${state.page} de ${total}` : '';
  previous.disabled = state.page <= 1;
  next.disabled = !total || state.page >= total;
  zoomLabel.textContent = `${Math.round(state.zoom * 100)}%`;
}

async function renderPage(number) {
  if (!state.pdf) return;
  const total = state.pdf.numPages;
  state.page = Math.min(total, Math.max(1, number));
  updateControls();
  state.render?.cancel();
  const page = await state.pdf.getPage(state.page);
  const base = page.getViewport({ scale: 1 });
  const available = Math.max(240, stage.clientWidth - 32);
  const viewport = page.getViewport({ scale: (available / base.width) * state.zoom });
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.floor(viewport.width * ratio);
  canvas.height = Math.floor(viewport.height * ratio);
  canvas.style.width = `${Math.floor(viewport.width)}px`;
  canvas.hidden = false;
  canvas.setAttribute('aria-label', `Página ${state.page} de ${total} do enunciado`);
  const task = page.render({
    canvasContext: context,
    viewport,
    transform: ratio === 1 ? null : [ratio, 0, 0, ratio, 0, 0],
  });
  state.render = task;
  try {
    await task.promise;
  } catch (error) {
    if (error?.name !== 'RenderingCancelledException') fail('Não foi possível exibir esta página.');
    return;
  }
  status.hidden = true;
  stage.scrollTop = 0;
}

async function load() {
  const source = sameOriginUrl(requested);
  if (!source) {
    fail('O endereço do PDF é inválido ou não pertence a este site.');
    return;
  }
  openLink.href = source;
  openLink.hidden = false;
  try {
    state.pdf = await pdfjsLib.getDocument({ url: source, isEvalSupported: false }).promise;
    await renderPage(1);
  } catch {
    fail('Não foi possível carregar este PDF. Use o link “Abrir PDF” para visualizá-lo em outra aba.');
  }
}

previous.addEventListener('click', () => renderPage(state.page - 1));
next.addEventListener('click', () => renderPage(state.page + 1));
zoomOut.addEventListener('click', () => {
  state.zoom = Math.max(0.5, state.zoom - 0.2);
  renderPage(state.page);
});
zoomIn.addEventListener('click', () => {
  state.zoom = Math.min(3, state.zoom + 0.2);
  renderPage(state.page);
});
window.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    event.preventDefault();
    window.parent.postMessage({ type: 'xide-close-viewer' }, location.origin);
    return;
  }
  if (!state.pdf) return;
  if (event.key === 'ArrowLeft') renderPage(state.page - 1);
  if (event.key === 'ArrowRight') renderPage(state.page + 1);
});
let resizeTimer;
window.addEventListener('resize', () => {
  if (!state.pdf) return;
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => renderPage(state.page), 150);
});

updateControls();
load();
