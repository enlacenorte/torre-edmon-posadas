/**
 * Static Web Bridge for Torre Edmon Interactive 3D Floorplan on Vercel.
 * Maps local Studio /api/* endpoints cleanly to static JSON assets, browser localStorage,
 * and direct file downloads so the 3D viewer runs 100% client-side with zero backend errors.
 */
(function () {
  window.__EDMON_STATIC_WEB__ = true;
  const nativeFetch = window.fetch.bind(window);

  function jsonResp(obj, status = 200) {
    return new Response(JSON.stringify(obj), {
      status,
      headers: { 'Content-Type': 'application/json' },
    });
  }

  function triggerDownload(urlOrData, filename) {
    const a = document.createElement('a');
    a.href = urlOrData;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  // Hide desktop-only buttons cleanly in public web mode
  document.addEventListener('DOMContentLoaded', () => {
    const style = document.createElement('style');
    style.textContent = `
      #btn-open-folder, #flow-credit-pill,
      button.tab-btn[data-tab="ia"], #tab-ia { display: none !important; }
    `;
    document.head.appendChild(style);
  });

  window.fetch = async function (input, init) {
    const rawUrl = typeof input === 'string' ? input : (input && input.url) || '';
    const url = rawUrl.startsWith(window.location.origin)
      ? rawUrl.slice(window.location.origin.length)
      : rawUrl;
    const method = ((init && init.method) || 'GET').toUpperCase();

    if (!url.startsWith('/api/')) {
      return nativeFetch(input, init);
    }

    if (url === '/api/health') {
      return jsonResp({ status: 'ok', mode: 'vercel_static_3d' });
    }

    if (url === '/api/canon') {
      return nativeFetch('/assets/canon.json');
    }

    if (url === '/api/tags') {
      return nativeFetch('/assets/tags.json');
    }

    if (url.startsWith('/api/edits/')) {
      const mode = url.split('/api/edits/')[1].split('?')[0];
      try {
        const saved = localStorage.getItem(`edmon_3d_edits_${mode}`);
        if (saved) return jsonResp(JSON.parse(saved));
      } catch (_) {}
      return jsonResp({ scene_mode: mode, transforms: {}, hidden: [], pins: [] });
    }

    if (url === '/api/edits' && method === 'POST') {
      try {
        const body = JSON.parse(init.body || '{}');
        const mode = body.scene_mode || 'interior_10a';
        localStorage.setItem(`edmon_3d_edits_${mode}`, JSON.stringify(body));
      } catch (_) {}
      return jsonResp({ status: 'ok', saved: 'localStorage' });
    }

    if (url === '/api/capture/photo' && method === 'POST') {
      try {
        const body = JSON.parse(init.body || '{}');
        const ts = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
        const name = `Torre_Edmon_3D_${body.scene_mode || 'vista'}_${ts}.png`;
        if (body.data_url) triggerDownload(body.data_url, name);
        return jsonResp({
          status: 'ok',
          rel_path: name,
          url: body.data_url || '',
          message: `Imagen descargada: ${name}`,
        });
      } catch (err) {
        return jsonResp({ status: 'error', detail: String(err) }, 400);
      }
    }

    if (url === '/api/capture/video' && method === 'POST') {
      try {
        const fd = init.body;
        const blob = fd && typeof fd.get === 'function' ? fd.get('file') : null;
        const ts = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
        const name = `Torre_Edmon_3D_Recorrido_${ts}.webm`;
        if (blob instanceof Blob) {
          const objUrl = URL.createObjectURL(blob);
          triggerDownload(objUrl, name);
          setTimeout(() => URL.revokeObjectURL(objUrl), 5000);
        }
        return jsonResp({ status: 'ok', rel_path: name, message: `Video descargado: ${name}` });
      } catch (err) {
        return jsonResp({ status: 'error', detail: String(err) }, 400);
      }
    }

    if (url.startsWith('/api/status')) {
      return jsonResp({
        google_flow: { available: false, credits: 0, email: null },
        google_ai_studio: false,
        fal_ai: false,
        ffmpeg: false,
        models: {},
        mode: 'vercel_static_3d',
      });
    }

    if (url === '/api/gallery') {
      return jsonResp({ captures: [], videos_3d: [], drafts_ai: [], approved: [], refs_v107: [] });
    }

    if (url === '/api/ai/estimate') {
      return jsonResp({ est_usd: 0, est_flow_credits: 0, cost_label: 'Modo Web 3D Público' });
    }

    return jsonResp({ status: 'ok', mode: 'vercel_static_3d' });
  };
})();
