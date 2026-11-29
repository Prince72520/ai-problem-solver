# ---------- App.jsx ----------
p = r"..\frontend\src\App.jsx"
s = open(p, encoding="utf-8").read()
if "x-access-code" in s:
    print("App ALREADY DONE")
else:
    NEW = """const API = '/api'

const _fetch = window.fetch.bind(window)
window.fetch = async (url, opts = {}) => {
  if (String(url).startsWith(API)) {
    const code = localStorage.getItem('ac') || window.prompt('Access code daalo:') || ''
    localStorage.setItem('ac', code)
    opts = { ...opts, headers: { ...(opts.headers || {}), 'x-access-code': code } }
    const res = await _fetch(url, opts)
    if (res.status === 401) localStorage.removeItem('ac')
    return res
  }
  return _fetch(url, opts)
}"""
    s = s.replace("const API = 'http://127.0.0.1:8000'", NEW, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("App patched" if "x-access-code" in s else "App NO CHANGE")

# ---------- vite.config.js ----------
v = r"..\frontend\vite.config.js"
c = open(v, encoding="utf-8").read()
if "allowedHosts" in c:
    print("vite ALREADY DONE")
else:
    SERVER = """defineConfig({
  server: {
    host: true,
    allowedHosts: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\\/api/, ''),
      },
    },
  },"""
    c = c.replace("defineConfig({", SERVER, 1)
    open(v, "w", encoding="utf-8").write(c)
    print("vite patched" if "allowedHosts" in c else "vite NO CHANGE")