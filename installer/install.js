const el = id => document.getElementById(id)
const password = el('password')
let ru = navigator.language.startsWith('ru')
let image, meta, binary, manifest, failed = false
const labels = [...document.querySelectorAll('[data-ru]')]
for (const node of labels) node.dataset.en = node.textContent

function render() {
  const lang = ru ? 'ru' : 'en'
  document.documentElement.lang = lang
  el('lang').textContent = ru ? 'English' : 'Русский'
  for (const node of labels) node.textContent = node.dataset[lang]
  el('status').textContent = failed
    ? (ru ? 'Ошибка проверки файлов. Обновите страницу.' : 'File verification failed. Reload the page.')
    : image ? '' : (ru ? 'Проверяем образ…' : 'Verifying image…')
}
el('lang').onclick = () => { ru = !ru; render() }
el('show').onchange = () => { password.type = el('show').checked ? 'text' : 'password' }
function prepare() {
  el('flash').disabled = true
  URL.revokeObjectURL(binary)
  URL.revokeObjectURL(manifest)
  el('install').manifest = null
  if (!image || !el('erase').checked || !password.validity.valid) return
  const personalized = image.slice()
  personalized.set(new TextEncoder().encode(password.value.padEnd(32)), meta.offset)
  binary = URL.createObjectURL(new Blob([personalized]))
  const data = {name:'ZhiJia Dawn', version:meta.version, new_install_prompt_erase:false,
    builds:[{chipFamily:'ESP32-C3', parts:[{path:binary, offset:0}]}]}
  manifest = URL.createObjectURL(new Blob([JSON.stringify(data)], {type:'application/json'}))
  el('install').manifest = manifest
  el('flash').disabled = false
}
password.oninput = el('erase').onchange = prepare
render()
try {
  await import('./vendor/install-button.js')
  meta = await (await fetch('image.json', {cache:'no-store'})).json()
  const bytes = new Uint8Array(await (await fetch('factory.bin')).arrayBuffer())
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))
  if (Array.from(hash, b => b.toString(16).padStart(2,'0')).join('') !== meta.sha256 ||
      bytes.length !== 4194304 || meta.offset < 2097152 || meta.offset + 32 > bytes.length ||
      !bytes.slice(meta.offset, meta.offset+32).every(b => b === 33)) throw Error('image')
  image = bytes
  prepare()
} catch (error) {
  failed = true
  console.error(error)
}
render()
