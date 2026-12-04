"""Build the source download and an atomic offline cache from the finished static site."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
download = dist / 'downloads'
download.mkdir(exist_ok=True)
entries = ['src', 'public', 'scripts', 'tests', '.github', 'README.md',
           'DATA_SOURCES.md', 'TEST_REPORT.md', 'package.json', 'package-lock.json',
           'index.html', 'vite.config.ts', 'tsconfig.json', 'postcss.config.cjs',
           'tailwind.config.cjs', '.gitignore']
with ZipFile(download / 'world-explorer-source.zip', 'w', ZIP_DEFLATED) as archive:
    for entry in entries:
        path = root / entry
        files = sorted(path.rglob('*')) if path.is_dir() else [path]
        for item in files:
            if item.is_file() and '__pycache__' not in item.parts:
                archive.write(item, 'world-explorer/' + str(item.relative_to(root)))
files = sorted(p for p in dist.rglob('*') if p.is_file() and p.name != 'sw.js' and download not in p.parents)
digest = hashlib.sha256()
urls = []
for path in files:
    url = './' + path.relative_to(dist).as_posix()
    urls.append(url)
    digest.update(url.encode())
    digest.update(path.read_bytes())
worker = """
const scope = self.registration.scope;
const prefix = 'world-explorer:' + scope + ':';
const name = prefix + VERSION;
const files = FILES.map(p => new URL(p, scope).href);
self.addEventListener('install', event => {
  event.waitUntil(caches.open(name).then(cache => cache.addAll(files)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(prefix) && key !== name).map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || !request.url.startsWith(scope)) return;
  const key = request.mode === 'navigate' && [scope, new URL('index.html',scope).href].includes(request.url.split('?')[0])
    ? new URL('index.html',scope).href : request.url;
  if (files.includes(key)) event.respondWith(caches.open(name).then(cache => cache.match(key)).then(hit => hit || fetch(request)));
});
"""
(dist / 'sw.js').write_text(worker.replace('VERSION', json.dumps(digest.hexdigest()[:16])).replace('FILES', json.dumps(urls)), encoding='utf-8')
