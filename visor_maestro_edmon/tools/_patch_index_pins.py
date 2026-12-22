p = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\visor\index.html"
t = open(p, encoding="utf8", newline="").read()
nl = "\r\n" if "\r\n" in t else "\n"
def rep(a, b, cnt=1):
    global t
    a = a.replace("\n", nl); b = b.replace("\n", nl)
    assert t.count(a) == cnt, (t.count(a), a[:60])
    t = t.replace(a, b)

# 1) estado de edición
rep("    let pins = [];\n    let pinMode = false;\n", "    let pins = [];\n    let pinMode = false;\n    let pinEditando = null;      // número del pin con el editor abierto\n    let pinReubicando = null;    // número del pin esperando un clic para reubicarse\n")

# 2) botones Editar + editor en la tarjeta
rep("        btns.append(bGo, bDel);\n\n        card.append(head, desc, coord, btns);\n",
"""        const bEd = document.createElement('button');
        bEd.className = 'pin-mini-btn';
        bEd.textContent = pinEditando === p.numero ? 'Cerrar edición' : 'Editar';
        bEd.addEventListener('click', () => { pinEditando = (pinEditando === p.numero) ? null : p.numero; renderPinsList(); });
        btns.style.gridTemplateColumns = '1fr 1fr 1fr';
        btns.append(bGo, bEd, bDel);

        card.append(head, desc, coord, btns);
        if (pinEditando === p.numero) card.append(buildPinEditor(p));
""")

# 3) constructor del editor (se inserta antes de renderPinsList)
rep("    function renderPinsList() {\n", """    function buildPinEditor(p) {
      const box = document.createElement('div');
      box.style.cssText = 'display:grid;gap:6px;margin-top:6px;padding:8px;border:1px dashed var(--pin);border-radius:8px;background:rgba(0,0,0,.18)';
      const ta = document.createElement('textarea');
      ta.value = p.descripcion || '';
      ta.rows = 3;
      ta.style.cssText = 'width:100%;resize:vertical;font:inherit;font-size:12px;padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--panel2,#1b2531);color:inherit';
      const fila = document.createElement('div');
      fila.style.cssText = 'display:grid;grid-template-columns:repeat(3,1fr);gap:6px';
      const mk = (lab, val) => {
        const w = document.createElement('label');
        w.style.cssText = 'display:grid;gap:2px;font-size:10.5px;color:var(--muted)';
        w.textContent = lab;
        const i = document.createElement('input');
        i.type = 'number'; i.step = '0.01'; i.value = val;
        i.style.cssText = 'width:100%;padding:5px;border-radius:6px;border:1px solid var(--border);background:var(--panel2,#1b2531);color:inherit;font:inherit;font-size:12px';
        w.appendChild(i); fila.appendChild(w); return i;
      };
      const iX = mk('X (m)', p.local_torre_m.X), iY = mk('Y (m)', p.local_torre_m.Y), iZ = mk('Z (m)', p.local_torre_m.Z);
      const acc = document.createElement('div');
      acc.className = 'pin-card-btns';
      const bOk = document.createElement('button');
      bOk.className = 'pin-mini-btn primary'; bOk.textContent = 'Aplicar cambios';
      bOk.addEventListener('click', async () => {
        const X = Number(iX.value), Y = Number(iY.value), Z = Number(iZ.value);
        if (![X, Y, Z].every(Number.isFinite)) { statusEl.textContent = 'Coordenadas inválidas.'; return; }
        const geo = gltfToGeoref(new THREE.Vector3(X, Z, -Y), p.objeto_3d);
        Object.assign(p, geo, { descripcion: ta.value.trim() || p.descripcion, editado: new Date().toISOString() });
        pinEditando = null;
        rebuildPinMarkers(); renderPinsList(); await persistPins();
        statusEl.textContent = `Pin #${p.numero} actualizado.`;
      });
      const bRe = document.createElement('button');
      bRe.className = 'pin-mini-btn'; bRe.textContent = pinReubicando === p.numero ? 'Cancelar reubicación' : 'Reubicar con clic';
      bRe.addEventListener('click', () => {
        pinReubicando = (pinReubicando === p.numero) ? null : p.numero;
        mainEl.classList.toggle('pin-mode', pinReubicando !== null || pinMode);
        statusEl.textContent = pinReubicando !== null ? `Hacé clic en el modelo para mover el Pin #${p.numero} (Esc cancela).` : 'Reubicación cancelada.';
        renderPinsList();
      });
      acc.append(bOk, bRe);
      box.append(ta, fila, acc);
      return box;
    }

    function renderPinsList() {
""")

# 4) clic de reubicación en pointerup
rep("      if (!pinMode || e.button !== 0) return;\n      if (Math.hypot(e.clientX - downX, e.clientY - downY) > 5) return; // dragged, not clicked\n",
    "      if ((!pinMode && pinReubicando === null) || e.button !== 0) return;\n      if (Math.hypot(e.clientX - downX, e.clientY - downY) > 5) return; // dragged, not clicked\n")
rep("      const hit = hits[0];\n      const num = nextPinNumber();\n",
"""      const hit = hits[0];
      if (pinReubicando !== null) {
        const pin = pins.find((q) => q.numero === pinReubicando);
        if (pin) {
          const g2 = gltfToGeoref(hit.point, hit.object.name || 'modelo');
          Object.assign(pin, g2, { editado: new Date().toISOString() });
          statusEl.textContent = `Pin #${pin.numero} reubicado a X=${g2.local_torre_m.X} Y=${g2.local_torre_m.Y} Z=${g2.local_torre_m.Z}.`;
          pinReubicando = null; mainEl.classList.toggle('pin-mode', pinMode);
          rebuildPinMarkers(); renderPinsList(); persistPins();
        }
        return;
      }
      const num = nextPinNumber();
""")
# Esc cancela reubicación
rep("        if (pinMode) { pinMode = false; updatePinModeUI(); }\n        return;\n", "        if (pinMode) { pinMode = false; updatePinModeUI(); }\n        if (pinReubicando !== null) { pinReubicando = null; mainEl.classList.toggle('pin-mode', pinMode); renderPinsList(); }\n        return;\n")
open(p, "w", encoding="utf8", newline="").write(t)
print("ok")
