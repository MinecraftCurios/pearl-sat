if ('serviceWorker' in navigator && window.isSecureContext) {
  const base = new URL('./',document.currentScript.src)
  navigator.serviceWorker.register(new URL('sw.js',base),{scope:base.href})
    .catch(()=>{ /* Online study still works if caching is disabled. */ })
}
