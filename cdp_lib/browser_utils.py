"""Helpers communs au-dessus de cdp.Tab — patterns génériques pour SPA modernes.

Tout ici est universel (anti-bot, React SPA click, document.body guard).
Les regles business specifiques restent dans chaque projet.
"""
import json, time


def safe_navigate(tab, url):
    """Navigation propre: ferme modal eventuel + bloque tout beforeunload futur (popup 'Quitter')."""
    tab.eval("""
    (() => {
      // Ferme tout modal ouvert sans contenteditable (welcome popups)
      const m = [...document.querySelectorAll('[role=dialog]')].find(d => d.offsetParent !== null);
      if (m && !m.querySelector('div[contenteditable=true]')) {
        const close = m.querySelector('[aria-label="Fermer la boîte de dialogue"], [aria-label="Fermer"], [aria-label="Close"]');
        if (close) close.click();
      }
      window.onbeforeunload = null;
      if (!window.__bu_blocked) {
        const orig = EventTarget.prototype.addEventListener;
        EventTarget.prototype.addEventListener = function(type, ...rest) {
          if (type === 'beforeunload' || type === 'pagehide' || type === 'unload') return;
          return orig.apply(this, [type, ...rest]);
        };
        window.__bu_blocked = true;
      }
      return true;
    })()
    """)
    time.sleep(0.3)
    try: tab.call("Page.enable")
    except Exception: pass
    tab.call("Page.navigate", {"url": url})
    try: tab.call("Page.handleJavaScriptDialog", {"accept": True})
    except Exception: pass


def close_intrusive_modals(tab):
    """Ferme tout dialog FB intrusif (welcome popup, location change, etc).
    Garde les popups de chat (avec contenteditable)."""
    tab.eval(r"""
    (() => {
      const dialogs = [...document.querySelectorAll('[role=dialog]')].filter(d => d.offsetParent);
      for (const d of dialogs) {
        if (d.querySelector('div[contenteditable=true]')) continue;
        const close = d.querySelector('[aria-label="Fermer"], [aria-label="Fermer la boîte de dialogue"], [aria-label="Close"]');
        if (close) { close.click(); continue; }
        document.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', keyCode:27, which:27, bubbles:true}));
      }
    })()
    """)


def react_safe_click(tab, selector_js):
    """Click un element en utilisant la full pointer event sequence
    (necessaire pour FB/Marketplace SPA qui filtrent les events synthetiques simples).

    selector_js: une expression JS qui retourne l'element a cliquer, ex:
        'document.querySelector("button.send")'
        '[...document.querySelectorAll("[role=button]")].find(b => /Envoyer/.test(b.innerText))'
    """
    return tab.eval(f"""
    (() => {{
      const el = ({selector_js});
      if (!el || !el.offsetParent) return {{ok:false, reason:'not_found_or_hidden'}};
      el.scrollIntoView({{block:'center'}});
      const r = el.getBoundingClientRect();
      const opts = {{
        bubbles:true, cancelable:true, view:window,
        clientX: r.left + r.width/2, clientY: r.top + r.height/2,
        screenX: r.left + r.width/2, screenY: r.top + r.height/2,
        button:0, buttons:1, pointerType:'mouse',
        isPrimary:true, pointerId:1, pressure:0.5
      }};
      el.dispatchEvent(new PointerEvent('pointerover', opts));
      el.dispatchEvent(new PointerEvent('pointerenter', opts));
      el.dispatchEvent(new MouseEvent('mouseover', opts));
      el.dispatchEvent(new MouseEvent('mouseenter', opts));
      el.dispatchEvent(new PointerEvent('pointerdown', opts));
      el.dispatchEvent(new MouseEvent('mousedown', opts));
      el.dispatchEvent(new PointerEvent('pointerup', opts));
      el.dispatchEvent(new MouseEvent('mouseup', opts));
      el.dispatchEvent(new MouseEvent('click', opts));
      return {{ok:true, txt: (el.innerText||'').trim().slice(0,40)}};
    }})()
    """)


def cdp_real_click(tab, x, y):
    """Click via CDP Input.dispatchMouseEvent (vrais events trustes au niveau OS).
    Plus fiable que dispatchEvent JS quand React filtre les synthetiques."""
    tab.call("Input.dispatchMouseEvent", {"type":"mouseMoved", "x":x, "y":y})
    time.sleep(0.15)
    tab.call("Input.dispatchMouseEvent", {"type":"mousePressed", "x":x, "y":y, "button":"left", "clickCount":1})
    time.sleep(0.1)
    tab.call("Input.dispatchMouseEvent", {"type":"mouseReleased", "x":x, "y":y, "button":"left", "clickCount":1})


def insert_text_safely(tab, selector_js, text, clear_first=True):
    """Saisie de texte fiable dans textarea/input via native React setter.

    selector_js: expression JS qui retourne l'element."""
    js_text = json.dumps(text)
    return tab.eval(f"""
    ((newText) => {{
      const el = ({selector_js});
      if (!el) return {{ok:false}};
      el.focus();
      el.scrollIntoView({{block:'center'}});
      const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
      {'setter.call(el, "");' if clear_first else ''}
      setter.call(el, newText);
      el.dispatchEvent(new Event('input', {{bubbles:true}}));
      el.dispatchEvent(new Event('change', {{bubbles:true}}));
      return {{ok:true, val:el.value.slice(0,80)}};
    }})({js_text})
    """)


def insert_text_via_typing(tab, selector_js, text):
    """Saisie via CDP Input.insertText (simule du vrai typing).
    Utiliser quand le native setter ne declenche pas les listeners React (ex: contenteditable)."""
    # 1. Focus
    r = tab.eval(f"""
    (() => {{
      const el = ({selector_js});
      if (!el) return {{ok:false}};
      el.focus();
      el.scrollIntoView({{block:'center'}});
      return {{ok:true}};
    }})()
    """)
    if not r or not r.get("ok"):
        return {"ok": False}
    time.sleep(0.3)
    tab.call("Input.insertText", {"text": text})
    return {"ok": True}


def screenshot(tab, path):
    """Capture screenshot CDP en PNG."""
    import base64
    res = tab.call("Page.captureScreenshot", {"format": "png"})
    with open(path, "wb") as f:
        f.write(base64.b64decode(res["data"]))
    return path


def page_loaded(tab, min_body_len=500):
    """Returns True si le body est charge (pas en transition).
    A utiliser apres safe_navigate dans wait_for."""
    return tab.eval(f"""
    (() => {{
      if (!document.body) return false;
      const txt = document.body.innerText || '';
      return txt.length >= {min_body_len};
    }})()
    """)


def wait_page_loaded(tab, timeout=12, min_body_len=500):
    """Attend que la page soit chargee. Retourne True si OK."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            if page_loaded(tab, min_body_len): return True
        except Exception: pass
        time.sleep(0.4)
    return False
