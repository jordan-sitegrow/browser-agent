"""Petit client CDP pour piloter Chrome via remote-debugging-port=9222.

Lancement Chrome (géré par setup/bootstrap.py, port 9222, profil dédié):
  chrome --remote-debugging-port=9222 --remote-allow-origins=* \\
         --user-data-dir=<repo>/.chrome-profile

CLI:
  py -m cdp_lib.cdp status
  py -m cdp_lib.cdp eval "<expr>"
  py -m cdp_lib.cdp nav "<url>"

Module:
  from cdp_lib import Tab
  with Tab.for_url("example.com") as tab:
      tab.eval("...")
"""
import json, sys, os, urllib.request
import websocket  # websocket-client

CDP = "http://127.0.0.1:9222"


def list_pages():
    with urllib.request.urlopen(f"{CDP}/json") as r:
        return [t for t in json.load(r) if t.get("type") == "page"]


def fb_tab():
    """Retourne le premier onglet (page) actif. Conservé pour compat — préférer Tab.for_url()."""
    pages = list_pages()
    if pages:
        return pages[0]
    raise RuntimeError("Aucun onglet trouve")


class Tab:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=20)
        self._id = 0

    @classmethod
    def fb(cls):
        return cls(fb_tab()["webSocketDebuggerUrl"])

    @classmethod
    def for_url(cls, pattern):
        """Retourne un Tab pour le 1er onglet dont URL matche le pattern (regex ou substring)."""
        import re as _re
        for t in list_pages():
            if _re.search(pattern, t.get("url", "")):
                return cls(t["webSocketDebuggerUrl"])
        raise RuntimeError(f"Aucun onglet matchant {pattern}")

    def close(self):
        try: self.ws.close()
        except Exception: pass

    def __enter__(self): return self
    def __exit__(self, *a): self.close()

    def call(self, method, params=None):
        self._id += 1
        msg_id = self._id
        self.ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
        while True:
            data = json.loads(self.ws.recv())
            if data.get("id") == msg_id:
                if "error" in data:
                    raise RuntimeError(f"{method}: {data['error']}")
                return data.get("result", {})

    def eval(self, expr, await_promise=False):
        r = self.call("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": await_promise,
        })
        result = r.get("result", {})
        if result.get("subtype") == "error":
            raise RuntimeError(f"JS error: {result.get('description')}")
        return result.get("value")

    def doc_root(self):
        return self.call("DOM.getDocument", {"depth": 0})["root"]["nodeId"]

    def query(self, selector):
        nid = self.call("DOM.querySelector", {"nodeId": self.doc_root(), "selector": selector})["nodeId"]
        if not nid:
            raise RuntimeError(f"Selecteur introuvable: {selector}")
        return nid

    def set_file(self, selector, *paths):
        node_id = self.query(selector)
        abs_paths = [os.path.abspath(p) for p in paths]
        self.call("DOM.setFileInputFiles", {"nodeId": node_id, "files": abs_paths})

    def type_text(self, selector, value):
        """Set value sur input/textarea via React native setter + dispatch input/change."""
        js_value = json.dumps(value)
        js_sel = json.dumps(selector)
        expr = f"""
        (() => {{
          const el = document.querySelector({js_sel});
          if (!el) return {{ok:false, err:'not found'}};
          el.focus();
          const tag = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
          const setter = Object.getOwnPropertyDescriptor(tag, 'value').set;
          setter.call(el, {js_value});
          el.dispatchEvent(new Event('input', {{bubbles:true}}));
          el.dispatchEvent(new Event('change', {{bubbles:true}}));
          return {{ok:true, value: el.value}};
        }})()
        """
        return self.eval(expr)

    def click(self, selector):
        js_sel = json.dumps(selector)
        return self.eval(f"""
        (() => {{
          const el = document.querySelector({js_sel});
          if (!el) return {{ok:false, err:'not found'}};
          el.scrollIntoView({{block:'center'}});
          el.click();
          return {{ok:true, tag: el.tagName, text: (el.innerText||'').slice(0,80)}};
        }})()
        """)

    def click_text(self, role, text):
        """Cherche un element role=button/menuitem/etc. dont le texte contient `text` et clique."""
        js_role = json.dumps(role)
        js_text = json.dumps(text)
        return self.eval(f"""
        (() => {{
          const els = [...document.querySelectorAll('[role='+JSON.stringify({js_role})+']')];
          const t = ({js_text}).toLowerCase();
          const m = els.find(e => (e.innerText||'').toLowerCase().includes(t));
          if (!m) return {{ok:false, candidates: els.slice(0,8).map(e => (e.innerText||'').slice(0,60))}};
          m.scrollIntoView({{block:'center'}});
          m.click();
          return {{ok:true, text: (m.innerText||'').slice(0,80)}};
        }})()
        """)

    def wait_for(self, expr, timeout=10, interval=0.3):
        """Attend qu'une expression JS retourne truthy. Retourne la valeur."""
        import time
        end = time.time() + timeout
        while time.time() < end:
            try:
                v = self.eval(expr)
                if v: return v
            except Exception:
                pass
            time.sleep(interval)
        return None


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status":
        for t in list_pages():
            print(f"- {t.get('title','')[:60]:60s} {t.get('url','')[:90]}")
        return
    with Tab.fb() as tab:
        if cmd == "title":
            print(json.dumps(tab.eval("({url: location.href, title: document.title, ready: document.readyState})"), indent=2, ensure_ascii=False))
        elif cmd == "eval":
            print(json.dumps(tab.eval(sys.argv[2]), indent=2, ensure_ascii=False))
        elif cmd == "nav":
            print(json.dumps(tab.call("Page.navigate", {"url": sys.argv[2]}), indent=2, ensure_ascii=False))
        elif cmd == "setfile":
            tab.set_file(sys.argv[2], sys.argv[3])
            print("OK")
        elif cmd == "type":
            print(json.dumps(tab.type_text(sys.argv[2], sys.argv[3]), indent=2, ensure_ascii=False))
        elif cmd == "click":
            print(json.dumps(tab.click(sys.argv[2]), indent=2, ensure_ascii=False))
        else:
            print(__doc__)


if __name__ == "__main__":
    main()
