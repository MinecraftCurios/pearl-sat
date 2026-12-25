'use strict'
const el=id=>document.getElementById(id)
const parts=['Mac','Windows','iPhone']
const endpoint='https://api.github.com/repos/MinecraftCurios/pearl-sat/releases'
const savedKey='pearl.release-counts'
function display(value,cached){
  for(const platform of parts)el(platform).textContent=value.counts[platform].toLocaleString()
  el('all').textContent=Object.values(value.counts).reduce((a,b)=>a+b,0).toLocaleString()
  el('counter').textContent=(cached?'Last available counts from ':'Updated ')+new Date(value.stamp).toLocaleString()+'.'
}
async function counts(){
  let last
  try{last=JSON.parse(localStorage.getItem(savedKey))}catch{}
  if(last&&Date.now()-last.stamp<180000){display(last,true);return}
  try{
    const totals={Mac:0,Windows:0,iPhone:0}
    let page=1
    while(page<=20){
      const response=await fetch(endpoint+'?per_page=100&page='+page,{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(10000)})
      if(!response.ok)throw new Error('No response')
      const releases=await response.json()
      if(page===1&&!releases.length)throw new Error('No release')
      for(const rel of releases){
        if(rel.draft)continue
        for(const item of rel.assets){
          for(const p of parts)if(item.name==='Pearl-'+p+'.zip')totals[p]+=item.download_count
        }
      }
      if(releases.length<100)break
      page++
    }
    const entry={stamp:Date.now(),counts:totals}
    display(entry,false)
    try{localStorage.setItem(savedKey,JSON.stringify(entry))}catch{}
  }catch{
    if(last?.counts)display(last,true)
    else el('counter').textContent='GitHub counts are temporarily unavailable. Check your connection or try again later.'
  }
}
counts()
const save=el('save'),statusText=el('status'),bar=document.querySelector('progress')
const baseURL=new URL('../',location.href)
const urlFor=n=>new URL(n,baseURL).href
let saving=false,paused=false
async function offline(){
  if(!('serviceWorker' in navigator&&'caches' in window))throw Error('unavailable')
  await Promise.race([navigator.serviceWorker.ready,new Promise((_,reject)=>setTimeout(()=>reject(Error('not ready')),14000))])
  const res=await fetch(urlFor('offline.json'))
  if(!res.ok)throw Error('not ready')
  const {cache,files}=await res.json()
  if(!cache.startsWith('pearl-sat-')||!files.every(n=>urlFor(n).startsWith(baseURL.href)))throw Error('bad index')
  const store=await caches.open(cache)
  const todo=async()=>{
    const seen=new Set((await store.keys()).map(req=>req.url))
    return files.map(urlFor).filter(u=>!seen.has(u))
  }
  function report(left){
    bar.max=files.length;bar.value=files.length-left
    bar.hidden=left===0||left===files.length
    save.disabled=!left
    save.textContent=left?'Save lessons offline':'✓ Saved in this browser'
    statusText.textContent=left?'Keep this page open while saving.':'All lessons and recordings are ready offline.'
  }
  report((await todo()).length)
  save.onclick=async()=>{
    if(saving){paused=true;save.disabled=true;return}
    saving=true;paused=false;save.textContent='Pause saving'
    let failed=false
    try{
      const list=await todo()
      let remaining=list.length
      bar.hidden=false
      const update=()=>{bar.value=files.length-remaining;statusText.textContent='Saving lessons · '+Math.round(bar.value/files.length*100)+'%'}
      update()
      async function worker(){
        while(!paused&&list.length){
          const url=list.pop()
          try{
            const r=await fetch(url,{signal:AbortSignal.timeout(90000)})
            if(!r.ok||r.redirected)throw Error('No file')
            if(!await store.match(url))await store.put(url,r)
            remaining--;update()
          }catch{failed=true;paused=true}
        }
      }
      await Promise.all(Array.from({length:3},worker))
      const left=(await todo()).length
      report(left)
      if(left){
        save.textContent='Resume saving'
        statusText.textContent=failed?'Check storage and Wi-Fi, then resume.':'Paused. Saved lessons will be kept.'
      }
    }catch{
      save.disabled=false;save.textContent='Try again';statusText.textContent='Check your connection and available storage.'
    }finally{saving=false}
  }
}
offline().catch(()=>{save.textContent='Offline storage unavailable';statusText.textContent='Try a regular Chrome or Safari tab, or use a ZIP above.'})
