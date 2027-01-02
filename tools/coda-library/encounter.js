// Repeat spacing in the visible waveform only. Never feeds caller or coda counts.
function pulseDoublets(x,rate,lo,hi){
 if(rate<20000||hi-lo>rate*.501)return null
 const y=new Float64Array(hi-lo),e=new Float64Array(y.length)
 const h=Math.round(.00009*rate),w=Math.round(.00021*rate),radius=Math.round(.0001*rate)
 for(let i=1;i<y.length;i++)y[i]=x[lo+i]-x[lo+i-1]
 let sum=0
 for(let i=0;i<y.length;i++){
  sum+=y[i]*y[i]
  if(i>2*h)sum-=y[i-2*h-1]**2
  if(i>=2*h)e[i-h]=sum
 }
 const floor=Math.max(1e-14,e.slice().sort()[e.length>>1]*14)
 const peaks=[]
 for(let i=w+radius;i<e.length-w-radius;i++){
  if(e[i]<floor||e[i]<e[i-1]||e[i]<=e[i+1])continue
  const prev=peaks.at(-1)
  if(i-prev<rate*.00048){
   if(e[prev]>=e[i])continue
   peaks.pop()
  }
  peaks.push(i)
 }
 const pairs=[]
 for(let j=1;j<peaks.length;j++){
  const a=peaks[j-1],b=peaks[j]
  if(a-peaks[j-2]<2.5*(b-a)||peaks[j+1]-b<2.5*(b-a))continue
  if(b-a>rate*.008||Math.max(e[a],e[b])>16*Math.min(e[a],e[b]))continue
  let corr=0,lag
  for(let d=b-a-radius;d<=b-a+radius;d++){
   if(d<=2*w)continue
   let xy=0,xx=0,yy=0
   for(let i=a-w;i<=a+w;i++){xy+=y[i]*y[i+d];xx+=y[i]**2;yy+=y[i+d]**2}
   const r=xy/Math.sqrt(xx*yy)
   if(Math.abs(r)>Math.abs(corr)){corr=r;lag=d}
  }
  if(Math.abs(corr)>=.65)pairs.push({a:a+lo,b:b+lo,lag,corr})
 }
 let best=[]
 for(const p of pairs){
  const same=[]
  for(const q of pairs){
   if(q.a===same.at(-1)?.b||Math.sign(q.corr)!==Math.sign(p.corr)||Math.abs(q.lag-p.lag)>Math.max(1,rate*.00005))continue
   same.push(q)
  }
  if(same.length>best.length)best=same
 }
 if(best.length<3)return null
 const median=arr=>{arr.sort((a,b)=>a-b);return (arr[arr.length>>1]+arr[(arr.length-1)>>1])/2}
 const gaps=best.slice(1).map((p,i)=>(p.a-best[i].a)*1000/rate)
 return {pairs:best,ms:median(best.map(p=>p.lag))*1000/rate,gaps}
}
// Sample times are on the same decoded channel clock as the spectrogram.
// Keep one bounded block per plot. Never stretch an old block onto a new clock.
function waveformStrip(id){
 const node=document.getElementById(id)
 const note=id==='ecWave'?document.getElementById('ecDoublets'):null
 let block,task,controller,view
 function cancel(){
  clearTimeout(task);controller?.abort();controller=null
 }
 function draw(){
  const {start,span,left,right,marks,key}=view
  const [g,w,h]=canvas(id),width=w-left-right,mid=h/2
  const ratio=node.width/w
  g.fillStyle='#051e29';g.fillRect(0,0,w,h)
  g.fillStyle='#90b1bd';g.textAlign='left'
  g.fillText('Waveform',6,16)
  node.dataset.ready='false'
  if(!block||block.key!==key||start<block.start-1/block.rate||start+span>block.start+(block.x.length+1)/block.rate){
   g.fillText('Loading samples…',left+10,mid+4);return false
  }
  const {x,rate}=block
  const a=(start-block.start)*rate,n=span*rate
  const lo=Math.max(0,Math.ceil(a)),hi=Math.min(x.length,Math.ceil(a+n))
  let peak=0
  for(let i=lo;i<hi;i++)peak=Math.max(peak,Math.abs(x[i]))
  const gain=(mid-8)/(peak||1)
  g.font='11px system-ui'
  g.fillText(peak?(20*Math.log10(peak)).toFixed(1)+' dBFS':'Silent',6,left?mid+18:h-5)
  g.save();g.beginPath();g.rect(left,0,width,h);g.clip()
  g.fillStyle='#2e5360';g.fillRect(left,mid,width,1)
  for(const t of marks){
   g.fillStyle='#ffda5555';g.fillRect(left+(t-start)*width/span,0,1,h)
  }
  g.strokeStyle='#69e0ca';g.beginPath()
  const cols=Math.round(width*ratio)
  if(hi-lo<=cols*1.5){
   g.lineWidth=1
   for(let i=lo;i<hi;i++)g.lineTo(left+(i-a)*width/n,mid-x[i]*gain)
  }else{
   // Connect per-pixel extrema in time order, retaining both polarities.
   g.lineWidth=1/ratio
   for(let j=0,i=lo;j<cols&&i<hi;j++){
    const end=Math.min(hi,Math.ceil(a+(j+1)*n/cols))
    let min=i,max=i
    for(;i<end;i++){if(x[i]<x[min])min=i;if(x[i]>x[max])max=i}
    const u=left+(j+.5)*width/cols
    g.lineTo(u,mid-x[Math.min(min,max)]*gain);g.lineTo(u,mid-x[Math.max(min,max)]*gain)
   }
  }
  g.stroke()
  const result=note&&pulseDoublets(x,rate,lo,hi)
  if(result){
   g.strokeStyle='#ffda72';g.lineWidth=1.5;g.beginPath()
   for(const p of result.pairs){
    const u=left+(p.a-a)*width/n,v=left+(p.b-a)*width/n
    g.moveTo(u,11);g.lineTo(u,5);g.lineTo(v,5);g.lineTo(v,11)
   }
   g.stroke()
   const {pairs,ms,gaps}=result
   const correlations=pairs.map(p=>p.corr)
   const sign=correlations[0]>0?'Same polarity':'Opposite polarity'
   const range=Math.min(...correlations).toFixed(2)+' to '+Math.max(...correlations).toFixed(2)
   note.textContent=pairs.length+' pulse pairs · '+ms.toFixed(3)+' ms median lag · '+Math.min(...gaps).toFixed(1)+'–'+Math.max(...gaps).toFixed(1)+' ms between matched starts. '+sign+' · waveform correlation '+range+'. Origin uncertain. No size estimate from pairs alone.'
   note.hidden=false
  }
  g.restore()
  node.dataset.ready='true';node.dataset.start=start;node.dataset.span=span
  node.dataset.samples=hi-lo
  return true
 }
 function update(uid,ch,start,span,duration,left,right,marks){
  cancel()
  if(note)note.hidden=true
  node.hidden=!uid||span>2.00001||span<=0
  if(node.hidden){node.dataset.ready='false';view=null;return}
  const key=uid+'/'+ch
  view={key,start,span,left,right,marks}
  if(draw())return
  task=setTimeout(async()=>{
   const req=controller=new AbortController()
   const offset=Math.max(0,start-.45),size=Math.min(duration-offset,span+.9)
   try{
    const res=await fetch('/library/waveform?id='+encodeURIComponent(uid)+'&ch='+ch+'&offset='+offset+'&duration='+size,{signal:req.signal})
    if(!res.ok)throw Error('No samples')
    const buf=await res.arrayBuffer()
    if(controller!==req)return
    const [rate,first]=new Float64Array(buf,0,2)
    block={key,rate,start:first/rate,x:new Float32Array(buf,16)}
    if(!draw())throw Error('Incomplete samples')
   }catch(e){
    if(controller!==req)return
    const [g]=canvas(id);g.fillStyle='#a8c8c6';g.fillText('Waveform unavailable',left+10,44)
   }
  },75)
 }
 return {update,hide:()=>update(null)}
}
// Per-recording or bounded local analysis. No review writes.
const encounter=(()=>{
 const el=id=>document.getElementById(id),set=(id,s)=>el(id).textContent=s
 const player=new Audio(),colors={A:'#68e4c9',B:'#e9a6fd',C:'#83dcff',D:'#ffb788'}
 const gold='#ffda55',blue='#8dc7ff',dim='#a8c8c6',grey='#92b1b6'
 let data,site,start=0,span=30,group,line,lanes=[],active,playing,offset,raf,clickTargets=[],choices=[],generation=0
 const stamp=t=>Math.floor(t/60)+':'+(Math.floor(t)%60+'').padStart(2,'0')
 const visible=t=>t>=start&&t<=start+span
 const intersects=l=>l.mid+l.points.at(-1)[0]>=start&&l.mid+l.points[0][0]<=start+span
 const inWindow=g=>g.times[0]<=start+span&&g.times.at(-1)>=start
 function stroke(g,x,y,x2,y2,color,width=1){
  g.strokeStyle=color;g.lineWidth=width;g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.stroke()
 }
 function textAt(g,s,x,y,col=dim,align='left'){g.textAlign=align;g.fillStyle=col;g.fillText(s,x,y)}
 function stop(){
  if(playing){
   pausedKind=player.ended?null:playing
   if(!player.ended&&Number.isFinite(player.currentTime))playhead=offset+player.currentTime
  }
  set('hearText','▶ Coda')
  for(const mark of el('rhythm').children)mark.classList.remove('active')
  player.pause();cancelAnimationFrame(raf);playing=null;pointer();set('shortPlay','▶ Replay')
  set('ecPlay',playhead!=null&&visible(playhead)?'▶ Resume':'▶ Play window');set('ecHear','▶ Hear group')
  if(active&&data&&!el('ecBody').hidden&&!el('detail').hidden){
   lanesPlot()
   if(line&&choices.length&&!el('ecGeometry').hidden)trackControls()
  }
 }
 async function play(which){
  if(!data||data.reason)return
  if(playing===which||which==='group'&&playing==='inspect'){stop();return}
  stop();audio.pause();stopNeighbor()
  offset=which==='coda'?Math.max(0,scene.times[0]-.08):which==='group'?Math.max(0,group.times[0]-.3):which==='inspect'||which==='trajectory'?playhead:playhead!=null&&visible(playhead)&&playhead<start+span-.01?playhead:start
  hover=null;playhead=offset;pointer()
  const duration=which==='coda'?Math.min(data.duration,scene.times.at(-1)+.12)-offset:which==='group'?group.times.at(-1)-offset+.5:which==='inspect'?1.3:which==='trajectory'?Math.max(.05,trackEnd(line)-offset):Math.max(.05,start+span-offset)
  player.src='/library/encounter.wav?id='+active+'&ch='+scene.channel+'&offset='+offset+'&duration='+duration
  player.preservesPitch=false;player.playbackRate=+el('ecSpeed').value
  playing=which;pausedKind=null
  try{
   await player.play()
   set('ecPlay','Ⅱ Pause')
   if(which==='coda')set('hearText','Ⅱ Pause')
   if(which==='group'||which==='inspect')set('ecHear','Ⅱ Pause')
   if(which==='trajectory'){set('ecReplay','Ⅱ Pause track');set('oceanPlay','Ⅱ Pause')}
   function tick(){
    if(player.paused)return
    const t=offset+player.currentTime
    if(scene)Array.from(el('rhythm').children).forEach((m,i)=>m.classList.toggle('active',t>=scene.times[i]&&t-scene.times[i]<.095))
    playhead=t;hover=null;set('ecClock',stamp(t)+' · '+t.toFixed(3)+' s');pointer();paintTrack(t)
    raf=requestAnimationFrame(tick)
   }
   tick()
  }catch(e){if(e.name!=='AbortError'){stop();set('ecClock','Audio unavailable')}}
 }
 player.onended=()=>{playhead=null;trajectoryTime=null;stop()}
 const wave=waveformStrip('ecWave')
 const stage=el('ecStage'),spec=el('ecSpectrum')
 let playhead=null,hover=null,pending=0,layers=[],busy=false,requested=null,frame=0,settle=0
 const leftEdge=()=>stage.clientWidth<500?74:102
 const pixels=()=>Math.max(1,stage.clientWidth-leftEdge()-12)
 const fraction=x=>clamp((x-leftEdge())/pixels(),0,1)
 const timeAtX=x=>start+fraction(x)*span
 const px=t=>leftEdge()+(t-start)/span*pixels()
 const within=(tile)=>tile.start<=start+.00001&&tile.start+tile.span>=start+span-.00001
 function pointer(){
  const t=hover??playhead
  const bar=el('ecPointer')
  bar.hidden=t==null||!visible(t)
  if(!bar.hidden)bar.style.left=px(t)+'px'
 }
 const density=()=>Math.max(2,Math.min(3,devicePixelRatio||1))
 const targetWidth=()=>Math.min(4096,Math.max(1500,Math.ceil(pixels()*density())))
 const targetHeight=()=>Math.min(900,Math.max(360,Math.ceil(spec.clientHeight*density())))
 function covers(t){
  return within(t)&&t.img.naturalHeight>=targetHeight()&&
    t.img.naturalWidth*span/t.span+1>=Math.min(targetWidth(),span*(data.sr||scene.sr||48000))
 }
 function drawSpectrum(){
  const [g,w,h]=canvas('ecSpectrum')
  const left=leftEdge()
  g.save();g.beginPath();g.rect(left,0,pixels(),h);g.clip()
  // Always position cached pixels in recording time, including during a live pinch.
  if(data.reason){
   textAt(g,'Marks only',6,22)
   for(const q of data.display.filter(inWindow)){
    for(const t of q.times)if(visible(t))stroke(g,px(t),25,px(t),h-16,q.uid===active?gold:blue,1.5)
   }
   g.restore();pointer();return true
  }
  const tiles=layers.filter(t=>t.start<start+span&&t.start+t.span>start)
  const best=tiles.findLast(covers)
  g.imageSmoothingQuality='high'
  for(const t of best?[best]:tiles.sort((a,b)=>a.img.naturalWidth/a.span-b.img.naturalWidth/b.span)){
   g.drawImage(t.img,px(t.start),0,t.span/span*pixels(),h)
  }
  for(const a of data.display.filter(inWindow))for(const t of a.times)if(visible(t)){
   stroke(g,px(t),0,px(t),10,colors[a.lane]||gold,2)
  }
  g.restore()
  for(const [x,gap] of data.breaks||[])if(visible(x)){
   stroke(g,px(x),0,px(x),h,'#ff936e',2)
   textAt(g,'Clock gap '+gap+' s',clamp(px(x),left+45,w-55),h-11,'#ffba93','center')
  }
  const top=(data.sr||48000)*.000485
  for(const f of [.5,1,2,5,10,20,40,80].filter(f=>f<top)){
   const y=clamp(h*Math.log(top/f)/Math.log(top/.5),12,h-4)
   textAt(g,f+' kHz',left-10,y,dim,'right')
  }
  const ready=!!best
  spec.dataset.detail=best?best.img.naturalWidth+'×'+best.img.naturalHeight:''
  if(!ready)textAt(g,'Loading detail…',left+10,h-9)
  spec.dataset.start=start;spec.dataset.span=span;spec.dataset.ready=String(ready)
  pointer()
  return ready
 }
 async function loadSpectrum(){
  if(busy||!requested)return
  const tile=requested;requested=null;busy=true
  try{
   const img=new Image()
   img.src='/library/viewport.webp?id='+tile.uid+'&ch='+tile.ch+'&offset='+tile.start+'&duration='+tile.span+'&width='+tile.width+'&height='+tile.height
   await img.decode()
   if(tile.uid!==active||tile.ch!==scene?.channel||tile.ticket!==generation)return
   layers.push({...tile,img});if(layers.length>7)layers.shift()
   if(active&&scene&&!el('ecBody').hidden)drawSpectrum()
  }catch(e){
   if(active&&within(tile))set('ecReadout','Could not load recording detail')
  }finally{busy=false;loadSpectrum()}
 }
 function spectrum(){
  wave.update(data.reason?null:active,scene.channel,start,span,data.duration,leftEdge(),12,
              data.display.filter(inWindow).flatMap(q=>q.times))
  clearTimeout(pending);requested=null
  if(drawSpectrum())return
  pending=setTimeout(()=>{
   if(!active||!scene||el('ecBody').hidden)return
   const size=Math.min(data.duration,span*1.16,span*4096/targetWidth())
   requested={uid:active,ch:scene.channel,ticket:generation,start:clamp(start-(size-span)/2,0,data.duration-size),span:size,
    width:Math.ceil(targetWidth()*size/span),height:targetHeight()}
   loadSpectrum()
  },105)
 }
 function showContext(r){
  const strip=el('contextClips'),toggle=el('contextToggle'),info=el('contextInfo')
  const excerpts=scene.excerpts||[],short=data.duration<=30
  strip.replaceChildren();info.replaceChildren()
  el('contextBar').hidden=!!data.reason||(!short&&!excerpts.length)
  const around=el('ecAround')
  around.onclick=()=>{
   const t=playhead!=null&&visible(playhead)?playhead:group&&inWindow(group)?(group.times[0]+group.times.at(-1))/2:start+span/2
   span=Math.min(60,data.duration);windowAt(t-span/2,group)
  }
  if(el('contextBar').hidden)return
  const head=document.createElement('strong')
  head.textContent=(excerpts.length?r.rec+' · ':'')+data.duration.toFixed(2)+' s available'
  info.append(head)
  const before=scene.times[0],after=data.duration-scene.times.at(-1)
  info.append(' · '+before.toFixed(2)+' s before first click · '+Math.max(0,after).toFixed(2)+' s after last')
  toggle.hidden=excerpts.length<2
  if(toggle.hidden)return
  info.append(' · '+r.date+' · Separate clips in release order. Gaps unknown.')
  function center(){
   const b=strip.querySelector('[aria-current]')
   if(b)strip.scrollLeft=b.offsetLeft-strip.firstElementChild.offsetLeft+(b.clientWidth-strip.clientWidth)/2
  }
  toggle.onclick=()=>{
   strip.hidden=!strip.hidden
   toggle.setAttribute('aria-expanded',String(!strip.hidden))
   toggle.textContent=strip.hidden?'Show clips':'Hide clips'
   if(!strip.hidden)center()
  }
  for(const clip of excerpts){
   const target=rows.find(q=>q.id===clip.id)
   if(!target)continue
   const b=document.createElement('button'),img=new Image(),label=document.createElement('span'),duration=document.createElement('small')
   img.alt='Clip '+clip.number+' spectrogram'
   img.loading='lazy'
   img.src='/library/viewport.webp?id='+encodeURIComponent(clip.id)+'&offset=0&duration='+clip.duration+'&width=512&height=160'
   img.onerror=()=>{img.alt='Preview unavailable'}
   duration.textContent=clip.duration.toFixed(2)+' s'
   label.append(duration,'▶ '+clip.number+(clip.caller&&clip.caller!=='UNID'?' · '+clip.caller:''))
   b.title='Open and play '+target.rec+' · '+target.n+' clicks'
   b.setAttribute('aria-label',b.title)
   if(target===r)b.setAttribute('aria-current','true')
   b.append(img,label);strip.append(b)
   b.onclick=async()=>{
    if(target!==current)await choose(target)
    if(active!==target.id||current!==target||data.reason)return
    span=data.duration;windowAt(0,data.groups.find(g=>g.uid===active))
    el('encounter').scrollIntoView({block:'start'})
    play('window')
   }
  }
  requestAnimationFrame(center)
 }
 function viewLabel(){
  const around=el('ecAround')
  around.hidden=!!data.reason||span>=Math.min(60,data.duration)-.001
  around.textContent=data.duration<=60?'Full recording':'60 s context'

  const custom=el('ecCustom')
  custom.textContent=span<1?Math.round(span*1000)+' ms':span.toFixed(2)+' s'
  el('ecSpan').value=[.1,.5,2,6,15,30,60].includes(span)?String(span).replace(/^0\./ ,'.'):'custom'
  el('ecOut').disabled=span>=Math.min(60,data.duration);el('ecIn').disabled=span<=.06
  set('ecWindow',start.toFixed(3)+' – '+(start+span).toFixed(3)+' s in file')
 }
 function motion(x,factor,pan=0){
  if(!active||!data)return false
  const f=fraction(x),target=timeAtX(x),next=clamp(span/factor,.06,Math.min(data.duration,60))
  const from=clamp(target-next*f+pan*span/pixels(),0,data.duration-next)
  if(next===span&&Math.abs(start-from)<1e-8)return false
  span=next;start=from;hover=null
  stage.focus({preventScroll:true})
  if(!frame)frame=requestAnimationFrame(()=>{
   frame=0
   if(!active||!scene)return
   lanes=[...new Set(data.display.filter(inWindow).map(g=>g.lane).filter(Boolean))].sort()
   viewLabel();overview();lanesPlot();spectrum()
  })
  clearTimeout(settle)
  settle=setTimeout(()=>{
   if(!active||!scene)return
   if(!group||!inWindow(group))group=data.display.find(inWindow)
   if(playing!=='trajectory'&&(!line||!intersects(line)))line=data.lines.filter(intersects).sort((a,b)=>Math.abs(a.mid-start-span/2)-Math.abs(b.mid-start-span/2))[0]
   if(!playing&&!visible(playhead))playhead=null
   render()
  },120)
 }
 trackpad(stage,motion)
 trackpad(el('hourStrip'),(x,f,pan)=>motion(leftEdge()+pixels()*.5,f,pan))
 el('ecIn').onclick=()=>motion(stage.clientWidth/2,2)
 el('ecOut').onclick=()=>motion(stage.clientWidth/2,.5)
 const localX=e=>e.clientX-stage.getBoundingClientRect().left
 let dragStart=null,hasMoved=false,touches=new Map(),prevPinch=null
 stage.onpointerdown=e=>{
  if(e.button)return
  stage.focus({preventScroll:true})
  touches.set(e.pointerId,localX(e))
  e.target.setPointerCapture(e.pointerId)
  if(touches.size===1){dragStart=localX(e);hasMoved=false}
  if(touches.size===2){prevPinch=[...touches.values()];hasMoved=true;dragStart=null}
 }
 stage.onpointermove=e=>{
  const x=localX(e)
  if(touches.has(e.pointerId))touches.set(e.pointerId,x)
  if(prevPinch&&touches.size===2){
   const [a,b]=prevPinch,[u,v]=[...touches.values()]
   if(Math.abs(a-b)>4&&Math.abs(u-v)>4)motion((a+b)/2,Math.abs((u-v)/(a-b)),(a+b-u-v)/2)
   prevPinch=[u,v];return
  }
  if(dragStart!=null&&(hasMoved||Math.abs(x-dragStart)>3)){
   hasMoved=true;motion(x,1,dragStart-x);dragStart=x;return
  }
  hover=x>=leftEdge()&&x<=stage.clientWidth-12?timeAtX(x):null
  const y=(e.clientY-spec.getBoundingClientRect().top)/spec.clientHeight
  set('ecReadout',hover==null?'':hover.toFixed(4)+' s'+(!data.reason&&y>=0&&y<=1?' · '+(.5*Math.pow((data.sr||48000)*.00097,1-y)).toFixed(2)+' kHz':''))
  if(!playing)pointer()
 }
 stage.onpointerup=stage.onpointercancel=e=>{
  touches.delete(e.pointerId);prevPinch=null;dragStart=null
 }
 stage.onpointerleave=()=>{hover=null;pointer();set('ecReadout','')}
 stage.addEventListener('click',e=>{if(hasMoved){e.stopPropagation();hasMoved=false}},true)
 stage.ondblclick=e=>{
  if(e.target===spec||e.target===el('ecWave'))motion(localX(e),2)
 }
 function seekPlay(x){
  if(x<leftEdge())return
  const t=timeAtX(x)
  stop();playhead=t;hover=null;play('window')
 }
 spec.onclick=el('ecWave').onclick=e=>seekPlay(localX(e))
 stage.onkeydown=e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return
  if(e.code==='Space'){if(!e.repeat){if(playing)stop();else if(pausedKind==='trajectory'&&line===trajectoryLine&&line)playTrack();else play('window')}}
  else if(e.key==='ArrowRight'||e.key==='ArrowLeft')motion(0,1,(e.key==='ArrowRight'?1:-1)*pixels()*(e.shiftKey?.8:.1))
  else if(e.key==='+'||e.key==='='||e.key==='-')motion(hover==null?stage.clientWidth/2:px(hover),e.key==='-'?.5:2)
  else if(e.key==='Escape'){stop();playhead=null;pointer()}
  else return
  e.stopPropagation();e.preventDefault()
 }
 let stripDrag=false
 el('hourStrip').onpointerdown=e=>{stripDrag=true;e.target.setPointerCapture(e.pointerId)}
 el('hourStrip').onpointermove=e=>{
  if(!stripDrag)return
  const center=clamp(e.offsetX/e.target.clientWidth,0,1)*data.duration
  motion(0,1,(center-start-span/2)*pixels()/span)
 }
 el('hourStrip').onpointerup=el('hourStrip').onpointercancel=()=>stripDrag=false
 const inset=el('ecSpecBox'),insetPlot=el('ecSpecPlot')
 trackpad(inset,(x,f,pan)=>{
  const old=insetPlot.offsetWidth,width=clamp(old*f,440,7040)
  const pos=(inset.getBoundingClientRect().left+x-insetPlot.getBoundingClientRect().left)/old
  insetPlot.style.width=width+'px'
  inset.scrollLeft=pos*width-x+pan
  return old!==width||!!pan
 })
 inset.onclick=e=>{
  if(!group)return
  const rect=insetPlot.getBoundingClientRect()
  const t=(group.times[0]+group.times.at(-1))/2-1+2*(e.clientX-rect.left)/rect.width
  stop();playhead=t;play('inspect')
 }

 function overview(){
  const [g,w,h]=canvas('hourStrip'),X=t=>t/data.duration*w
  for(const [t,db] of data.peaks)stroke(g,X(t),h-16,X(t),h-16-Math.min(28,(db-20)*.8),'#42767c')
  for(const l of data.lines)stroke(g,X(l.mid+l.points[0][0]),3,X(l.mid+l.points.at(-1)[0]),3,blue,2)
  for(const a of data.display)stroke(g,X(a.times[0]),9,X(a.times[0]),h-16,['likely','labelled'].includes(a.trust)?gold:colors[a.lane]||grey,2)
  g.fillStyle='#ffffff26';g.fillRect(X(start),0,X(span),h-14)
  g.strokeStyle='white';g.lineWidth=1;g.strokeRect(X(start),1,Math.max(2,X(span)),h-16)
  for(let i=0;i<5;i++){
   const t=data.duration*i/5
   textAt(g,data.duration<60?t.toFixed(1)+' s':stamp(t),X(t)+2,h-3)
  }
 }
 function lanesPlot(cursor){
  el('lanePlot').style.setProperty('--lanes',lanes.length+1)
  const [g,w,h]=canvas('lanePlot'),left=w<500?74:102,W=w-left-12,X=t=>left+W*(t-start)/span
  const echoY=h-55,dy=(echoY-50)/(lanes.length+1)
  clickTargets=[]
  const nt=w<500?3:5
  for(let k=0;k<=nt;k++){
   const t=start+k*span/nt,x=X(t)
   stroke(g,x,7,x,h-27,'#183f45')
   textAt(g,t.toFixed(span<.5?3:span<3?2:span<=6?1:0)+'s',x,h-7,dim,k===nt?'right':'center')
  }
  textAt(g,'All peaks',6,24)
  for(const [t,d,p] of data.peaks)if(visible(t))stroke(g,X(t),38,X(t),37-Math.min(31,(d-23)*.85),p?'#e8b2fa':'#518188')
  for(const [i,v] of [...lanes,null].entries()){
   const y=53+i*dy
   g.fillStyle=colors[v]||grey;g.textAlign='left';g.fillText(v||'Unassigned',6,y+4,left-10)
   stroke(g,left,y,w-12,y,'#245158')
  }
  for(const a of data.display.filter(inWindow)){
   const y=53+(a.lane?lanes.indexOf(a.lane):lanes.length)*dy
   const x1=Math.max(left,X(a.times[0])),x2=Math.min(w-12,X(a.times.at(-1)))
   const color=colors[a.lane]||grey
   if(group===a){g.fillStyle='#ffffff22';g.fillRect(x1-6,y-17,x2-x1+12,34)}
   g.strokeStyle=['likely','labelled'].includes(a.trust)?gold:color;g.lineWidth=1.3
   g.strokeRect(x1-3,y-12,x2-x1+6,24)
   for(const t of a.times)if(visible(t))stroke(g,X(t),y-7,X(t),y+7,color,2)
   clickTargets.push({x:(x1+x2)/2,y,a})
  }
  textAt(g,'Echoes',6,echoY,blue)
  const echoes=data.lines.filter(intersects)
  for(const q of shortList())for(const [t] of q.points)if(visible(t)){
   const y=echoY+(echoes.length?12:0)
   stroke(g,X(t),y-4,X(t),y+4,'#70ead9',2)
   clickTargets.push({x:X(t),y,a:shortGroup(q),short:true})
  }
  if(!echoes.length&&!shortList().length)textAt(g,'No supported track in view',left+4,echoY+3)
  echoes.forEach((l,i)=>{
   const y=echoY+(i-(echoes.length-1)/2)*13
   for(const [u,ms] of l.points){
    const t=l.mid+u
    if(!visible(t))continue
    const Y=y-clamp((ms-l.ms)*1.5,-5,5)
    stroke(g,X(t),Y,X(t+ms/1000),Y,l===line?blue:'#46768f',2)
    g.fillStyle=l===line?blue:'#6191ab';g.beginPath();g.arc(X(t),Y,2.5,0,2*Math.PI);g.fill()
    clickTargets.push({x:X(t),y:Y,l})
   }
  })
  if(cursor!=null&&visible(cursor))stroke(g,X(cursor),1,X(cursor),h-23,'white',1.6)
 }
 function picture(){
  if(!group||data.reason||!el('ecSpec').open)return
  const img=el('ecImage'),idx=data.groups.indexOf(group)
  if(img.dataset.group===String(idx))return
  insetPlot.style.width='440px';img.hidden=true;img.dataset.group=idx
  const begin=(group.times[0]+group.times.at(-1))/2-1
  el('ecSpecPlot').querySelectorAll('i').forEach(m=>m.remove())
  set('ecImageCaption','Loading recording…')
  img.onload=()=>{
   img.hidden=false
   for(const t of data.groups[idx].times){
    const tick=document.createElement('i')
    tick.style.left=(t-begin)*50+'%';el('ecSpecPlot').append(tick)
   }
   el('ecSpecBox').scrollLeft=(440-el('ecSpecBox').clientWidth)/2
   set('ecImageCaption',begin.toFixed(3)+'–'+(begin+2).toFixed(3)+' s in file · mint marks show group clicks')
  }
  img.onerror=()=>set('ecImageCaption','Spectrogram unavailable')
  img.src='/library/encounter.webp?id='+active+'&ch='+scene.channel+'&group='+idx+(data.at==null?'':'&at='+data.at)
 }
 el('ecSpec').ontoggle=picture
 const length=v=>v<4?4.833+1.453*v-.001*v*v:5.736+1.258*v
 function laneSize(voice){
  const peers=voice?data.groups.filter(q=>q.voice===voice&&q.pulse):[]
  const estimates=peers.reduce((n,q)=>n+q.votes,0)
  const ip=estimates>=5&&peers.length>1?peers.reduce((n,q)=>n+q.votes*q.pulse,0)/estimates:null
  return {estimates,peers,ip}
 }
 function groupInfo(){
  const a=group
  el("ecSpec").hidden=!!data.reason||!a||a.times[0]<1||a.times.at(-1)+1>data.duration;picture()
  el('ecGroups').value=a?data.groups.indexOf(a):''
  el('ecPrevGroup').disabled=a===data.display[0]||!data.display.some(g=>g.times[0]<start)&&!a
  el('ecNextGroup').disabled=a===data.display.at(-1)||!data.display.some(g=>g.times[0]>start+span)&&!a
  el('ecEntry').hidden=!a?.uid;el('ecHear').disabled=!a;el('ecGaps').hidden=!a
  if(!a){
   set('ecLabel','No group selected');set('ecRhythm','Choose a group to jump to its time.')
   set('ecQuality','');set('ecDetails','');return
  }
  const gaps=a.times.slice(1).map((t,i)=>Math.round((t-a.times[i])*1000))
  set('ecLabel',(a.callerName?'Caller label · '+a.callerName:a.lane?'Possible '+a.lane:'Unassigned')+' · '+(a.trust==='labelled'?'Expert label':a.trust==='likely'?'Likely coda':a.trust==='lead'?'Unreviewed':a.uid?'Weak candidate':a.echo?'Possible echo':'Unreviewed candidate'))
  const [g,w,h]=canvas('ecGaps'),X=t=>14+(w-28)*(t-a.times[0])/(a.times.at(-1)-a.times[0])
  const col=colors[a.lane]||grey
  stroke(g,14,26,w-14,26,'#335e66')
  a.times.forEach((t,i)=>{
   stroke(g,X(t),9,X(t),43,col,3)
   if(current.rhythm!=='Plot peaks only'&&i&&X(t)-X(a.times[i-1])>26)textAt(g,gaps[i-1],(X(t)+X(a.times[i-1]))/2,61,dim,'center')
  })
  set('ecRhythm',current.rhythm==='Plot peaks only'?a.times.length+' approximate peaks · clicks may merge':a.times.length+' clicks · '+gaps.join(' / ')+' ms')
  set('ecDetails',a.catalogue?(a.caller?'Catalogue caller · '+a.caller:'Catalogue click times. No independent caller assignment.'):a.overlap|| (a.missed?'Library only. The detector missed one or more clicks.':'Within-group similarity '+a.w.toFixed(2)+'. '+(a.voice?'Lowest match in lane '+a.lowest.toFixed(2)+'.':'No consistent lane match.')+
    (a.pulse?' '+a.votes+' clicks show repeats at '+a.pulse.toFixed(2)+' ms.':'')))
  if(a.callerName)set('ecDetails','Source label · '+a.callerName+(a.callerName==='Non-wearer'?' · May include several individuals.':''))
  else if(a.soundGroup)set('ecDetails','Across this group, the lowest pairwise median waveform match is '+a.matchFloor.toFixed(2)+' and the largest spectral difference is '+a.bandSpread.toFixed(1)+' dB. Echoes can also match.')
  const {estimates,peers,ip}=laneSize(a.lane==='Group '+a.voice?a.voice:null)
  set('ecQuality',ip?'Lane '+a.voice+' · '+estimates+' clicks across '+peers.length+' groups. '+length(ip).toFixed(1)+' m if internal pulses ('+length(ip-.15).toFixed(1)+'–'+length(ip+.15).toFixed(1)+' m for ±0.15 ms). Calibration, echoes and equipment add uncertainty.':'No reliable lane size. A similar sound does not identify an individual.')
 }
 function echoInfo(){
  choices=[]
  el('ocean').hidden=!site
  el('ecLines').value=line?data.lines.indexOf(line):''
  if(!line){
   set('ecEcho',data.reason?'Click timings only':data.altered?'Altered audio':'No local delay track')
   if(selectedShort)set('ecEcho',shortList().length+' short-delay groups · surface origin uncertain')
   set('ecFit','');set('ecLimit',selectedShort?'Select a mint mark to inspect its relative geometry.':data.reason|| (data.altered?'Echo inference excluded.':'No trajectory can be assigned.'))
   el('ecGeometry').hidden=true;paintOcean(playhead??group?.times[0]??start);return
  }
  set('ecEcho',line.ms.toFixed(2)+' ms · '+line.points.length+' pairs')
  set('ecFit',line.slope.toFixed(3)+' ms/s drift · '+line.residual.toFixed(2)+' ms RMS residual')
  if(!site?.receiver||site.bottom<=site.receiver){
   set('ecLimit',site?.receiver?'The logged water and sensor depths coincide. Height above the bottom is unresolved.':'A measured delay alone cannot locate a caller. Recorder geometry unavailable.')
   el('ecGeometry').hidden=true;paintOcean(playhead??group?.times[0]??start);return
  }
  const linked=data.groups.filter(g=>g.track===data.lines.indexOf(line))
  set('ecLimit',(linked.length?'Possible link to '+linked.length+' groups.':'No caller link. These paths belong to a hypothetical source.')+(site?' Station DEM differs from the log by '+Math.abs(site.z[50][50]-site.bottom).toFixed(1)+' m.':''))
  choices=line.scenarios??=paths(site,line)
  el('ecGeometry').hidden=!choices.length
  if(!choices.length)set('ecLimit','No sampled path fits the receiver and seabed constraints.')
  if(!choices.length)paintOcean(playhead??group?.times[0]??start)
  if(choices.length){
   el('ecPathSlider').max=choices.length-1
   el('ecPathSlider').value=line.picked??Math.floor(choices.length/2)
   pathInfo()
  }
 }
 function trackStart(l){return l.mid+l.points[0][0]}
 function trackEnd(l){return l.mid+l.points.at(-1)[0]}
 function trackTime(l,t){return t!=null&&t>=trackStart(l)&&t<=trackEnd(l)}
 let lastPaint=0,pausedKind=null,trajectoryLine=null,trajectoryTime=null
 function trackControls(){
  const first=trackStart(line),last=trackEnd(line)
  const changes=choices.map(q=>q.depths[2]-q.depths[0])
  const a=Math.min(...changes),b=Math.max(...changes)
  const direction=a<0&&b>0?'Both rising and diving fit.':a>=0?'Sampled paths deepen.':'Sampled paths rise.'
  set('ecDirection',direction+' Modelled depth change '+a.toFixed(1)+' to '+b.toFixed(1)+' m over '+(last-first).toFixed(1)+' s.')
  el('ecScrub').min=first;el('ecScrub').max=last
  const playingHere=playing==='trajectory'&&trajectoryLine===line
  set('ecReplay',playingHere?'Ⅱ Pause track':pausedKind==='trajectory'&&trajectoryLine===line&&trackTime(line,playhead)?'▶ Resume track':'▶ Play track')
  const t=playhead??(trajectoryLine===line?trajectoryTime:null)??(trackTime(line,group?.times[0])?group.times[0]:first)
  paintTrack(t,true)
 }
 function paintTrack(t,force=false){
  if(!force&&performance.now()-lastPaint<45)return
  lastPaint=performance.now()
  paintOcean(t)
  if(!line||!choices.length||el('ecGeometry').hidden)return
  const p=choices[line.picked],a=p.times[0],b=p.times[2],u=t-line.mid
  const inside=trackTime(line,t)
  const [g,w,h]=canvas('ecDelay'),X=x=>48+(w-62)*(x-a)/(b-a)
  const fitted=x=>line.ms+x*line.slope
  const obs=line.points.map(v=>v[1]),lo=Math.min(...obs,fitted(a),fitted(b))-.3,hi=Math.max(...obs,fitted(a),fitted(b))+.3
  const Y=lag=>10+(hi-lag)/(hi-lo)*(h-26)
  for(const v of [hi,lo])textAt(g,v.toFixed(1),4,Y(v)+4)
  const band=line.residual
  g.beginPath()
  for(const [x,y] of [[a,-1],[b,-1],[b,1],[a,1]])g.lineTo(X(x),Y(fitted(x)+y*band))
  g.closePath();g.fillStyle='#8dc7ff35';g.fill()
  stroke(g,X(a),Y(fitted(a)),X(b),Y(fitted(b)),blue)
  for(const [x,ms] of line.points){
   g.fillStyle=Math.abs(u-x)<.14?gold:'#c2deef'
   g.beginPath();g.arc(X(x),Y(ms),Math.abs(u-x)<.14?4:2.4,0,Math.PI*2);g.fill()
  }
  const path=el('ecPath'),marker=el('ecPathCursor')
  marker.hidden=!inside
  el('ecScrub').value=t
  if(!inside){
   set('ecNow',t.toFixed(2)+' s · Outside measured track')
   set('ecRange','No depth extrapolation beyond the first and last echo pairs.')
   set('ecActivity','');return
  }
  const z=depthAt(p,u)
  const rangeDepths=choices.map(q=>depthAt(q,u))
  const moment=X(u)
  stroke(g,moment,0,moment,h,gold,1.5)
  marker.style.left=moment+'px'
  marker.style.setProperty('--depth',(12+(path.clientHeight-42)*(ordinate(p,z)-minDepth)/Math.max(1,maxDepth-minDepth))+'px')
  const nearest=line.points.reduce((best,v)=>Math.abs(v[0]-u)<Math.abs(best[0]-u)?v:best)
  const gap=Math.abs(nearest[0]-u)
  set('ecNow',t.toFixed(2)+' s · '+fitted(u).toFixed(2)+' ms fit · '+z.toFixed(1)+' m example · '+(z-p.depths[0]).toFixed(1)+' m change')
  set('ecRange','Sampled depths '+extent(rangeDepths,0)+' m · '+(gap<=.15?'pair at '+nearest[1].toFixed(2)+' ms':'nearest pair '+gap.toFixed(1)+' s away'))
  const recent=data.display.filter(q=>q.times[0]<=t&&q.times.at(-1)+.25>=t)
  const clicks=data.peaks.filter(([x])=>x>t-1&&x<=t).length
  set('ecActivity',recent.length?'Heard concurrently · '+recent.map(q=>(q.lane||'Unassigned')+(q.trust==='labelled'?' · expert label':q.trust==='likely'?' · likely coda':q.trust==='lead'?' · unreviewed':q.uid?' · weak candidate':' · candidate')).join(' / '):clicks+' strong peaks in the preceding second')
 }
 let resumeScrub=false
 function cue(t){
  if(!line)return
  t=clamp(t,trackStart(line),trackEnd(line))
  // Bounded WAV clips may not support HTTP byte seeks. Restart once on release.
  if(playing){resumeScrub=true;stop()}
  trajectoryTime=t;trajectoryLine=line;pausedKind='trajectory'
  hover=null;playhead=t;pointer();paintTrack(t,true)
  set('ecClock',t.toFixed(3)+' s in file')
 }
 function playTrack(){
  if(!line)return
  if(playing==='trajectory'&&trajectoryLine===line){stop();return}
  const resume=trajectoryLine===line&&trackTime(line,playhead)&&playhead<trackEnd(line)-.05
  const t=resume?playhead:trackStart(line),l=line
  stop()
  span=clamp(trackEnd(l)-trackStart(l)+.8,1,60)
  windowAt(trackStart(l)-.4,group&&group.times[0]>=trackStart(l)&&group.times[0]<=trackEnd(l)?group:null,l)
  trajectoryLine=l;trajectoryTime=t;playhead=t
  stage.focus({preventScroll:true})
  play('trajectory')
 }
 const sea=createOceanView(el,i=>{el('ecPathSlider').value=i;pathInfo()},a=>{
  selectGroup(a);play('group')
 })
 const shortList=()=> (data.short||[]).filter(q=>q.points[0][0]<=start+span&&q.points.at(-1)[0]>=start)
 const shortGroup=q=>data.groups.find(g=>g.uid===q.uid)
 let selectedShort,modeKey
 function shortSetup(){
  const list=shortList(),bar=el('shortBar'),picker=el('shortPick')
  bar.hidden=!list.length
  if(!list.length){selectedShort=null;modeKey=null;return}
  const key=data.name+'|'+site?.receiver+'|'+data.channel+'|'+list.map(q=>q.uid).join(',')
  if(key!==modeKey){
   modeKey=key
   el('shortMode').value=site?.receiver&&el('analysis').value!=='short'?'site':'relative'
   picker.replaceChildren(...list.map(q=>new Option(q.points[0][0].toFixed(3)+' s · '+q.points.length+' clicks',q.uid)))
   const depths=site?.receiver?[site.receiver]:[1,3,5,10,20,50]
   el('shortMic').replaceChildren(...depths.map(z=>new Option(z+' m',z)))
   el('shortMic').value=site?.receiver||3
   el('shortMic').disabled=!!site?.receiver
   el('shortSpeed').value='0';el('shortRange').value='20'
  }
  selectedShort=list.find(q=>q.uid===group?.uid)||list.find(q=>q.uid===picker.value)||list[0]
  picker.value=selectedShort.uid
  if(!site?.receiver&&+el('shortMic').value===3){
   const minDepth=Math.max(...selectedShort.points.map(p=>p[1]+1))*.75/48
   if(minDepth>=3)el('shortMic').value=minDepth<5?5:minDepth<10?10:20
  }
 }
 el('shortPick').onchange=e=>selectGroup(shortGroup(shortList().find(q=>q.uid===e.target.value)))
 el('shortSeek').oninput=e=>{
  const t=+e.target.value
  const target=shortList().find(q=>q.uid===e.target.dataset.uid)
  stop()
  if(target){selectedShort=target;el('shortPick').value=target.uid}
  playhead=t;hover=null;pointer();lanesPlot();paintOcean(t)
  set('ecClock',t.toFixed(3)+' s')
 }
 el('shortPlay').onclick=()=>{
  if(playing==='group'){stop();return}
  selectGroup(shortGroup(shortList().find(q=>q.uid===el('shortPick').value)||selectedShort));play('group')
 }
 for(const key of ['shortMode','shortMic','shortRange','shortSpeed'])el(key).onchange=()=>paintOcean(playhead??group?.times[0]??start)
 function relativeState(t){
  if(!selectedShort||el('shortMode').value!=='relative')return
  const q=shortList().find(x=>t>=x.points[0][0]&&t<=x.points.at(-1)[0])||selectedShort
  el('shortPick').value=q.uid
  const pts=q.points,first=pts[0][0],last=pts.at(-1)[0],live=t>=first&&t<=last
  const seek=el('shortSeek')
  seek.min=first;seek.max=last;seek.value=live?t:first
  seek.dataset.uid=q.uid
  set('shortClock',(live?t:first).toFixed(3)+' s')
  if(el('shortData').dataset.uid!==q.uid+data.channel){
   el('shortData').dataset.uid=q.uid+data.channel
   set('shortData',pts.map(([time,n,c])=>time.toFixed(3)+' s   '+(n/48).toFixed(3)+' ms   r = '+c.toFixed(3)).join('\n'))
  }
  const z=+el('shortMic').value,r=+el('shortRange').value,v=+el('shortSpeed').value
  const ticks=pts.map(p=>p[1]),lo=Math.min(...ticks),hi=Math.max(...ticks)
  const corr=pts.map(p=>p[2]),fixed=hi-lo<=2
  const valid=(hi+1)*.75/48<z && r+Math.min(0,v)*(last-first)>0
  const depths=pts.flatMap(([time,n])=>[-1,1].map(e=>surfaceDepth(z,r+v*(time-first),(n+e)/48)))
  const band=valid?Math.min(...depths).toFixed(2)+'–'+Math.max(...depths).toFixed(2)+' m below surface':'No finite fit at these settings'
  set('oceanTitle','3D · Surface echo hypothesis')
  set('oceanStatus',((fixed&&valid)?'Stationary source also fits':'Motion unresolved')+' · '+band)
  set('oceanEvidence',pts.length+'/'+q.total+' clicks · '+(lo/48).toFixed(3)+'–'+(hi/48).toFixed(3)+' ms · correlation '+Math.min(...corr).toFixed(2)+' to '+Math.max(...corr).toFixed(2)+' · shifted matches '+q.controls.join(' / ')+(q.bands?' · '+q.bands+'/4 filter bands':''))
  set('oceanLimit','If these are surface returns, each ring fits every bearing at one range. Gold shows one example. Depth spread tests ±1 sample at the chosen settings. Internal pulses, ringing or boat motion could explain the signal. No caller assigned.')
  set('shortPlay',playing==='group'?'Ⅱ Pause':'▶ Replay')
  return {pts,first,last,live,z,r,v,valid,lo,hi}
 }
 function paintOcean(t){
  if(!site||el('ocean').hidden)return
  const valid=line&&choices.length,inside=!!valid&&trackTime(line,t),p=valid?choices[line.picked]:null,u=valid?t-line.mid:0
  const seek=el('oceanSeek')
  seek.disabled=el('oceanPlay').disabled=!valid
  if(valid){seek.min=trackStart(line);seek.max=trackEnd(line);seek.value=t}
  set('oceanTime',t.toFixed(2)+' s')
  set('oceanPlay',playing==='trajectory'?'Ⅱ Pause':pausedKind==='trajectory'&&inside?'▶ Resume':'▶ Track')
  const regional=!site.receiver
  el('oceanControls').hidden=!valid
  el('oceanFocus').hidden=!valid
  el('oceanModel').hidden=!valid
  set('oceanTitle',regional?'3D · Regional seabed':valid?'3D · Possible movement':'3D · Recorder site')
  set('oceanLimit',regional?'Regional relief only · No verified receiver geometry. Drag to rotate or pinch to zoom.':valid?'Dots show alternatives for one source. Heading is illustrative.':'No supported source path in this window.')
  set('oceanStatus',regional?current.location+' · '+(site.step/10)+' km across':inside?'Depth '+depthAt(p,u).toFixed(1)+' m · alternatives '+extent(choices.map(q=>depthAt(q,u)),0)+' m · '+p.az+'° bearing':'Recorder '+site.receiver+' m · logged bottom '+site.bottom+' m')
  if(inside){
   const gap=Math.min(...line.points.map(([x])=>Math.abs(x-u)))
   const shift=depthAt(p,u)-p.depths[0]
   set('oceanEvidence',Math.round(p.r+p.v*u)+' m range · '+Math.abs(shift).toFixed(1)+' m '+(shift>=0?'deeper':'shallower')+' since start · nearest pair '+gap.toFixed(1)+' s away')
  }else set('oceanEvidence','')
  const relative=relativeState(t)
  el('shortScrub').hidden=el('shortHelp').hidden=el('shortSettings').hidden=!relative
  if(relative)el('oceanModel').hidden=el('oceanControls').hidden=el('oceanFocus').hidden=true
  sea({relative,site,recording:data.name,size:valid&&lanes.includes('Group B')?laneSize('B').ip:null,length,paths:choices,p,t,u,inside,voices:lanes,groups:data.display,depthAt,colors,start,span})
 }
 el('oceanWide').onclick=()=>{
  const wide=el('ecPair').classList.toggle('wide')
  set('oceanWide',wide?'Split view':'Expand');render()
 }
 el('oceanPlay').onclick=playTrack
 el('oceanSeek').oninput=e=>cue(+e.target.value)
 el('oceanSeek').onchange=commitCue
 el('seaScene').onkeydown=stage.onkeydown
 el('ecReplay').onclick=playTrack
 el('ecScrub').oninput=e=>cue(+e.target.value)
 function commitCue(){
  const resume=resumeScrub
  resumeScrub=false
  if(!line)return
  if(resume&&playhead<trackEnd(line)-.05)play('trajectory')
  else trackControls()
 }
 el('ecScrub').onchange=commitCue
 el('ecDelay').onclick=e=>{cue(trackStart(line)+clamp((e.offsetX-48)/(e.target.clientWidth-62),0,1)*(trackEnd(line)-trackStart(line)));commitCue()}
 let minDepth=0,maxDepth=0
 function depthAt(p,u){
  const k=u<0?0:2
  return p.depths[1]+(p.depths[k]-p.depths[1])*u/p.times[k]
 }
 const relative=()=>el('ecMode').value==='change'
 const ordinate=(p,z)=>relative()?z-p.depths[0]:z
 el('ecMode').onchange=pathInfo
 function pathInfo(){
  const index=+el('ecPathSlider').value,q=choices[index]
  line.picked=index
  const [g,w,h]=canvas('ecPath'),D=choices.flatMap(p=>p.depths.map(z=>ordinate(p,z))),lo=Math.min(...D),hi=Math.max(lo+1,...D)
  const X=t=>48+(w-62)*(t-q.times[0])/(q.times[2]-q.times[0]),Y=d=>12+(h-42)*(d-lo)/Math.max(1,hi-lo)
  if(relative())stroke(g,X(q.times[0]),Y(0),X(q.times[2]),Y(0),dim)
  for(const d of [lo,(lo+hi)/2,hi])textAt(g,d.toFixed(relative()?1:0)+' m',2,Y(d)+4)
  const seen=new Set()
  for(const p of [...choices,q]){
   const key=p.r+','+p.v
   if(seen.has(key)&&p!==q)continue
   seen.add(key)
   for(let i=0;i<2;i++)stroke(g,X(p.times[i]),Y(ordinate(p,p.depths[i])),X(p.times[i+1]),Y(ordinate(p,p.depths[i+1])),p===q?blue:'#276070',p===q?3:1)
  }
  for(let i of [0,2])textAt(g,stamp(line.mid+q.times[i]),X(q.times[i]),h-6,dim,i?'right':'left')
  minDepth=lo;maxDepth=hi;trackControls()
  set('ecParams',q.r+' m range · '+q.az+'° · '+q.v+' m/s radial · depth '+q.depths.map(x=>Math.round(x)).join(' → ')+' m')
  set('ecBottom','Bottom delay '+q.lag.map(x=>x.toFixed(2)).join(' → ')+' ms')
 }
 function render(){
  if(!active||!data||el('ecBody').hidden||el('detail').hidden)return
  const local=data.display.filter(inWindow),known=local.filter(a=>a.trust==='likely').length
  lanes=[...new Set(local.map(a=>a.lane).filter(Boolean))].sort()
  const labels=[...new Set(local.map(a=>a.callerName).filter(Boolean))]
  const n=lanes.length-labels.length
  set('ecCallers',[labels.length?(current.rhythm==='Plot peaks only'?'Source attribution · ':'Caller labels · ')+labels.join(' / '):'No caller labels',
   n?n+' possible sound group'+(n===1?'':'s')+' · Individuals, species and echoes can sound alike.':!labels.length?'No reliable acoustic grouping in view.':labels.includes('Non-wearer')?'Non-wearer can include several individuals.':''].filter(Boolean).join('   ·   '))
  const experts=local.filter(a=>a.trust==='labelled').length
  set('ecHeadline',data.local?[experts?experts+' expert labels':'',known?known+' likely':'',local.length-experts-known?(local.length-experts-known)+' other groups':''].filter(Boolean).join(' · ')||'No groups in view':lanes.length+' sound '+(lanes.length===1?'lane':'lanes')+' · '+known+' likely '+(known===1?'coda':'codas')+' · '+(local.length-known)+' other groups')
  set('ecNote',data.local?(data.reason?'Only documented click times are shown.':data.altered?'Altered clip · playback and marks only.':data.sr<40000?'Limited bandwidth · exploratory sound matches only. No head pulse or caller inference.':'Window analysis · lanes indicate acoustic similarity only.'):group?.overlap||'Lanes group similar sounds. The number of whales and their positions remain unknown.')
  const mark=local.find(a=>a.uid===active)
  if(mark&&current.priority[2].includes('20 ms grid fit')&&data.scope?.length){
   const t=mark.times[0],end=mark.times.at(-1)
   const outside=data.peaks.filter(([x])=>(x<t-.02||x>end+.02)&&Math.abs(x-t)<=30)
   const aligned=outside.filter(([x])=>Math.abs((x-t)*50-Math.round((x-t)*50))<=.110001)
   if(outside.length)set('ecCallers',el('ecCallers').textContent+'  '+aligned.length+' of '+outside.length+' strong peaks outside this call also fit the grid (±2.2 ms). Chance matches are possible.')
  }
  if(scene?.channels>1)el('ecNote').textContent+=' Catalogue marks stay fixed across channels.'
  viewLabel();spectrum()
  el('ecBack').disabled=start===0;el('ecNext').disabled=start>=data.duration-span
  if(!playing)set('ecClock',playhead!=null&&visible(playhead)?playhead.toFixed(3)+' s':start.toFixed(3)+' s')
  el('ocean').hidden=!site
  el('ecGeometryInfo').hidden=!site?.receiver
  el('ecAnalyze').hidden=(!data.shortScope&&!data.scope?.length)||data.duration<=60
  set('ecCoverage',data.shortScope?'Full recording · short echo check '+data.shortScope.map(t=>t.toFixed(1)).join('–')+' s':data.scope?.length?'Analysed '+data.scope.map(t=>t.toFixed(1)).join('–')+' s · other times show catalogue marks':data.reason?(scene?.reason?'Catalogue timeline · audio unavailable':data.reason):data.altered?'Recorded excerpt':'Full recording')
  shortSetup();overview();lanesPlot();groupInfo();echoInfo()
 }
 function windowAt(from,a=null,l=null){
  stop();playhead=null;pausedKind=null;trajectoryTime=null;hover=null;resumeScrub=false;clearTimeout(settle);set('ecPlay','▶ Play window')
  span=Math.min(span,data.duration);start=clamp(from,0,data.duration-span)
  group=a||data.display.find(inWindow)
  line=l||data.lines.filter(intersects).sort((u,v)=>Math.abs(start+span/2-u.mid)-Math.abs(start+span/2-v.mid))[0]
  render()
 }
 function selectGroup(a){
  if(!a)return
  if(a.times.at(-1)-a.times[0]>span*.7)span=Math.min(60,(a.times.at(-1)-a.times[0])*1.7)
  windowAt(inWindow(a)&&visible(a.times[0])&&visible(a.times.at(-1))?start:a.times[0]-span*.28,a)
 }
 function home(){
  const a=data.groups.find(g=>g.uid===active)
  if(a){
   const t=a.times[0]
   const local=data.lines.filter(q=>trackTime(q,t)).sort((l,r)=>Math.abs(l.mid-t)-Math.abs(r.mid-t))
   windowAt(t-span*.18,a,local[0])
  }
 }
 function selectLine(l){
  if(l)windowAt(intersects(l)?start:l.mid-span/2,intersects(l)?group:null,l)
 }
 function close(){
  wave.hide();set('ecCallers','');stop();generation++;active=null;clearTimeout(settle);clearTimeout(pending);requested=null
  el('encounter').hidden=el('ecMissing').hidden=el('ecAnchor').hidden=true
 }
 el('ecExample').onclick=e=>{e.preventDefault();choose(rows.find(r=>r.id==='coda-83af60bf0d'))}
 async function open(r,keep,at=null){
  const ticket=++generation
  const previousStart=start,previousSpan=span
  const missing=reason=>{set('ecReason',reason);el('ecMissing').hidden=false}
  try{
   const url='/library/encounter?id='+encodeURIComponent(r.id)+'&ch='+scene.channel
   const read=async suffix=>{
    const res=await fetch(url+suffix)
    if(!res.ok)throw Error('Encounter unavailable')
    return res.json()
   }
   let loaded
   try{
    loaded=!data?.local&&data?.name===r.rec&&data.anchor===r.id&&at==null&&data.at==null?data:await read(scene.reason?'&marks=1':at==null?'':'&at='+at)
   }catch(err){
    if(ticket!==generation)return
    if(!r.archive||scene.reason)throw err
    loaded=await read('&marks=1')
    loaded.reason='NOAA encounter unavailable. The short clip is still playable.'
   }
   if(ticket!==generation||current!==r||!scene)return
   if(!loaded||loaded.name!==r.rec||!loaded.groups.some(q=>q.uid===r.id))return missing('No full 3D encounter analysis for this entry yet.')
   set('ecAnchor','Library entry · '+r.start.toFixed(3)+' s · '+r.id)
   el('ecAnchor').hidden=false
   set('ecStation',loaded.local?scene.recorder:r.rec.split('_20')[0].toUpperCase().replace('_',' · '))
   set('ecFormat',loaded.reason?'Marks only':(scene.archive?'NOAA · ':'')+(scene.native>scene.sr?scene.native/1000+' → ':'')+scene.sr/1000+' kHz · Ch '+(+scene.channel+1))
   set('ecInstructions',loaded.reason?'Pinch to zoom · Swipe to pan · Select a group':'Pinch to zoom · Swipe to pan · Click sound to play · Space to pause · Waveform at 2 s or closer')
   spec.style.height=loaded.reason?'86px':''
   spec.setAttribute('aria-label',loaded.reason?'Catalogue click marks':'Recording spectrogram')
   for(const key of ['ecPlay','ecSpeed','ecHear'])el(key).hidden=!!loaded.reason
   if(loaded!==data){
    data=loaded;data.anchor=r.id;data.at=at;spec.dataset.ready='false'
    // Keep raw detector output for the audit, but avoid playing two caller
    // lights for a detector subset of the same catalogue click train.
    for(const ref of data.groups.filter(q=>q.missed||q.catalogue)){
     const part=data.groups.find(q=>!q.uid&&!q.subset&&q.times.length<ref.times.length&&
      q.times.every(t=>ref.times.some(x=>Math.abs(x-t)<=.006)))
     if(part){
      part.subset=ref.uid
      ref.overlap=(part.voice?'Lane '+part.voice:'The detector')+' matches '+part.times.length+' of '+ref.times.length+' marked clicks. The caller remains uncertain.'
     }
    }
    data.display=data.groups.filter(q=>!q.subset)
    const palette=['#68e4c9','#e9a6fd','#83dcff','#ffb788','#e9da88','#ffa2ba','#a1e4a0']
    const assigned=new Set()
    for(const a of data.display){
     a.lane=a.callerName||(a.soundGroup?'Group '+a.soundGroup:a.voice&&!a.echo?'Group '+a.voice:null)
     if(a.lane&&!assigned.has(a.lane)){
      colors[a.lane]=palette[assigned.size%palette.length]
      assigned.add(a.lane)
     }
    }
    layers=[];line=group=null;choices=[];span=30;playhead=null
    el('ecGroups').replaceChildren();el('ecLines').replaceChildren()
    delete el('ecImage').dataset.group
   el('ecGroups').add(new Option('Choose a group…',''))
    data.groups.forEach((a,i)=>!a.subset&&el('ecGroups').add(new Option(a.times[0].toFixed(3)+' s · '+(a.lane||'—')+' · '+(a.trust==='labelled'?'Expert':a.trust==='likely'?'Likely':a.trust==='lead'?'Unreviewed':a.uid?'Weak':'Candidate'),i)))
    el('ecLines').add(new Option('Choose an echo window…',''))
    data.lines.forEach((l,i)=>el('ecLines').add(new Option(stamp(l.mid)+' · '+l.ms.toFixed(2)+' ms · '+l.points.length+' pairs',i)))
    const found=data.groups.filter(a=>!a.missed),hits=found.filter(a=>a.uid).length
    if(data.local){
     set('ecTotals',data.groups.filter(g=>g.uid).length+' catalogue entries · '+data.peaks.length+' measured peaks · '+data.lines.length+' delay fits')
     set('ecCheck',data.reason?'No waveform available.':data.altered?'Excluded from automated analysis.':'Peaks and fits cover the analysed interval only. Times are offsets in the sound file.')
    }else{
    set('ecTotals','Full hour · '+data.peaks.length.toLocaleString('en-US')+' peaks · '+found.length+' detector groups · '+data.lines.length+' echo windows')
    set('ecCheck',hits+' groups matched library entries. '+(data.groups.length-found.length)+' library entries were missed. '+(found.length-hits)+' detector groups need review. Eight timing jitters gave '+extent(data.jitter,0)+' groups. These are diagnostics on one recording, not accuracy estimates.')
   }
   }
   el('hearCoda').hidden=!!loaded.reason
   el('encounter').hidden=false;active=r.id;showContext(r)
   if(at!=null||keep&&data.local){span=previousSpan;windowAt(previousStart)}
   else if(!keep){span=30;home()}else render()
  }catch(e){if(ticket!==generation)return;console.error(e);el('encounter').hidden=true;missing('Could not load the encounter. Please reload the page.')}
 }
 el('ecAnalyze').onclick=async()=>{
  stop();el('ecAnalyze').disabled=true
  try{await open(current,false,start+span/2)}finally{el('ecAnalyze').disabled=false}
 }
 el('ecToggle').onclick=()=>{
  stop();const hidden=el('ecBody').hidden=!el('ecBody').hidden
  el('ecToggle').setAttribute('aria-expanded',!hidden);set('ecToggle',hidden?'Show encounter ↓':'Hide encounter ↑');render()
 }
 el('hourStrip').onclick=e=>windowAt(e.offsetX/e.target.clientWidth*data.duration-span/2)
 el('lanePlot').onclick=e=>{
  const dist=p=>Math.hypot(p.x-e.offsetX,p.y-e.offsetY)
  const item=clickTargets.sort((a,b)=>dist(a)-dist(b))[0]
  if(!item||dist(item)>25)return seekPlay(localX(e))
  if(item.short)el('shortMode').value='relative'
  if(item.a)selectGroup(item.a);else selectLine(item.l)
 }
 el('ecBack').onclick=()=>windowAt(start-span*.85)
 el('ecNext').onclick=()=>windowAt(start+span*.85)
 el('ecHome').onclick=()=>{span=30;home()}
 el('ecSpan').onchange=e=>{
  const mid=playhead!=null&&visible(playhead)?playhead:group&&span>group.times.at(-1)-group.times[0]?(group.times[0]+group.times.at(-1))/2:start+span/2
  span=+e.target.value;windowAt(mid-span*.5,group)
 }
 el('hearCoda').onclick=()=>{
  if(playing==='coda')return stop()
  if(!visible(scene.times[0])||!visible(scene.times.at(-1))){span=Math.max(2,scene.times.at(-1)-scene.times[0]+1);home()}
  play('coda')
 }
 el('ecPlay').onclick=()=>playing?stop():pausedKind==='trajectory'&&line&&trajectoryLine===line?playTrack():play('window')
 el('ecHear').onclick=()=>play('group')
 el('ecSpeed').onchange=e=>player.playbackRate=+e.target.value
 el('ecGroups').onchange=e=>{if(e.target.value!=='')selectGroup(data.groups[+e.target.value])}
 el('ecLines').onchange=e=>{if(e.target.value!=='')selectLine(data.lines[+e.target.value])}
 el('ecPrevGroup').onclick=()=>selectGroup(group?data.display[data.display.indexOf(group)-1]:data.display.filter(a=>a.times[0]<start).at(-1))
 el('ecNextGroup').onclick=()=>selectGroup(group?data.display[data.display.indexOf(group)+1]:data.display.find(a=>a.times[0]>start+span))
 el('ecEntry').onclick=async()=>{
  const r=rows.find(x=>x.id===group.uid)
  if(!r)return
  if(!filtered.includes(r))clearFilters()
  if(r!==current)await choose(r)
  el('answers').scrollIntoView({block:'start'})
 }
 el('ecPathSlider').oninput=pathInfo
 el('ecPath').onclick=e=>{
  const z=minDepth+(maxDepth-minDepth)*(e.offsetY-12)/(e.target.clientHeight-42)
  const distance=q=>{
   const t=q.times[0]+(q.times[2]-q.times[0])*(e.offsetX-48)/(e.target.clientWidth-62)
   return Math.abs(ordinate(q,depthAt(q,t))-z)
  }
  el('ecPathSlider').value=choices.reduce((j,q,i)=>distance(q)<distance(choices[j])?i:j,0)
  pathInfo()
 }
 el('ecMap').onclick=()=>{
  const q=choices[line.picked]
  const u=trackTime(line,playhead)?playhead-line.mid:0
  const r=Math.round((q.r+q.v*u)/10)*10
  el('bearing').value=q.az;el('distance').value=r;el('sourceZ').value=surfaceDepth(site.receiver,r,line.ms+u*line.slope)
  drawTerrain();el('seabed').scrollIntoView({block:'start'})
 }
 function fitGroup(seq){
  if(!active||!seq.every(r=>r.rec===data.name))return
  const ids=new Set(seq.map(r=>r.id)),members=data.groups.filter(g=>ids.has(g.uid))
  if(!members.length)return
  const first=members[0].times[0],last=Math.max(...members.map(g=>g.times.at(-1)))
  span=clamp(last-first+1.4,2,60)
  windowAt(first-.7,members.find(g=>g.uid===active))
  stage.focus({preventScroll:true})
 }
 new ResizeObserver(()=>{if(active&&data&&scene&&!el('ecBody').hidden&&spec.clientWidth)spectrum()}).observe(spec)
 return {open,stop,close,fitGroup,focusMark(t,seconds=.12){
  if(!active||!data)return
  span=Math.min(Number.isFinite(seconds)&&seconds>0?clamp(seconds,.06,60):.12,data.duration);windowAt(t-span/2,data.display.find(a=>a.uid===active))
  hover=t;pointer();stage.focus({preventScroll:true});spec.scrollIntoView({block:"center"})
 },toggle:()=>el("ecPlay").click(),resize:render,terrain:d=>{
  set('ecReceiver',d?.receiver??'unknown')
  if(d!==site){site=d;if(active)render()}
 }}
})()

// Orthographic, depth-positive-down coordinates in metres. The cached mesh
// uses the same station offset as profileDelay. Only one source is modelled.
// Projection in local metres. No DEM origin or geographical bearing implied.
function drawRelative(g,w,h,s,yaw,tilt,zoom,label,dot,segment){
 const {pts,first,last,live,z,r,v,valid,lo,hi}=s.relative
 const t=live?s.t:first
 const gold='#ffda55',mint='#70ead9',blue='#8dc7ff'
 const grad=g.createLinearGradient(0,0,0,h)
 grad.addColorStop(0,'#104457');grad.addColorStop(1,'#031821')
 g.fillStyle=grad;g.fillRect(0,0,w,h)
 label(live?'● '+t.toFixed(3)+' s':'Preview · '+first.toFixed(3)+' s',12,20,gold)
 label('Bearing unknown',w-12,20,mint,'right')
 const mean=(lo+hi)/2
 const depth=(range,n)=>surfaceDepth(z,range,n/48)
 const rMax=r+Math.max(0,v)*(last-first)
 const maxD=valid?Math.max(z,depth(rMax,hi+1)):z
 const scale=zoom*Math.min((w-40)/(2.5*rMax),(h-160)/(2.45*rMax*Math.sin(tilt)+maxD*Math.cos(tilt)))
 const P=(range,angle,d)=>[w/2+scale*range*Math.cos(angle+yaw),(h-104)/2+scale*(range*Math.sin(angle+yaw)*Math.sin(tilt)+(d-maxD/2)*Math.cos(tilt))]
 function ring(radius,d,col,width=1){
  g.beginPath()
  for(let j=0;j<=96;j++)g.lineTo(...P(radius,j*Math.PI/48,d))
  g.strokeStyle=col;g.lineWidth=width;g.stroke()
 }
 const rec=P(0,0,z)
 for(let i=1;i<=5;i++)ring(rMax*i/5,0,'#87dff333')
 for(let i=0;i<16;i++)segment(g,P(0,0,0),P(rMax,i*Math.PI/8,0),'#87dff31c')
 segment(g,P(0,0,0),rec,'#fff9')
 dot(rec,4,'white');label('Mic',rec[0]+7,rec[1]+14,'white')
 if(valid){
  const j=Math.max(1,pts.findIndex(p=>p[0]>=t)),a=pts[j-1],b=pts[j]
  const n=a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
  const R=r+v*(t-first),D=depth(R,n),pos=P(R,0,D)
  for(let i=1;i<=4;i++)ring(R*i/4,depth(R*i/4,n),'#66e9da44')
  for(const e of [-1,1])ring(R,depth(R,n+e),'#80cbff75',2)
  ring(R,D,mint,1.4)
  for(let i=0;i<24;i++)dot(P(R,i*Math.PI/12,D),2,mint)
  const bounce=P(R*z/(z+D),0,0)
  segment(g,rec,pos,'#ffdf8599',1.5)
  g.setLineDash([4,4]);segment(g,rec,bounce,blue);segment(g,bounce,pos,blue);g.setLineDash([])
  for(const [time,k] of pts){
   const d=r+v*(time-first)
   dot(P(d,0,depth(d,k)),2.5,gold)
  }
  dot(pos,live?13:9,'#ffda5533');dot(pos,5,gold)
  label(R.toFixed(1)+' m range',12,h-123,mint)
 }else label('Try a deeper mic or larger range',w/2,h*.42,gold,'center')
 const X=time=>62+(w-84)*(time-first)/(last-first)
 const Y=n=>h-83-(n-mean)*40/(hi-lo+2)
 g.fillStyle='#031e28';g.fillRect(0,h-113,w,64)
 label('Lag · ms',7,h-96)
 label((mean/48).toFixed(3),7,h-75,mint)
 for(const [i,[time,n]] of pts.entries()){
  if(i)segment(g,[X(pts[i-1][0]),Y(pts[i-1][1])],[X(time),Y(n)],mint,1.5)
  segment(g,[X(time),Y(n-1)],[X(time),Y(n+1)],blue,2)
  dot([X(time),Y(n)],3,gold)
 }
 if(live)segment(g,[X(t),h-113],[X(t),h-50],'white')
 label(first.toFixed(3)+' s',56,h-52);label(last.toFixed(3)+' s',w-8,h-52,'#afccce','right')
}

function createOceanView(el,select,replay){
 const c=el('seaScene'),bed=document.createElement('canvas')
 let yaw=.55,tilt=.48,zoom=1,follow=false,cache='',drag,targets=[],buttons=[],state,frame
 let render3d,loading=false,make3d,previousSite,previousSize
 const scenes=new WeakMap()
 const size=el('oceanScale')
 size.onchange=()=>{
  reset()
  if(+size.value){follow=true;tilt=.37;yaw=1.22;el('oceanFocus').textContent='Overview'}
 }
 function load3d(){
  loading=true
  if(typeof WebGL2RenderingContext==='undefined')return
  import('/library/ocean3d.js').then(({makeScene})=>{
   make3d=makeScene
   refresh()
  }).catch(e=>console.warn('Using canvas seabed',e))
 }
 const cos=Math.cos,sin=Math.sin,rad=Math.PI/180
 const xyz=(p,r,z)=>[r*sin(p.az*rad),r*cos(p.az*rad),z]
 function refresh(){
  if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(state&&!el('ocean').hidden)draw(state)})
 }
 function reset(){
  yaw=.55;tilt=.48;zoom=1;follow=false;el('oceanFocus').textContent='Follow';refresh()
 }
 el('oceanReset').onclick=reset
 el('oceanFocus').onclick=()=>{
  if(follow)return reset()
  follow=true;zoom=render3d?1:24;tilt=render3d?.85:1.54;el('oceanFocus').textContent='Overview';refresh()
 }
 trackpad(c,(_,f,dx)=>{zoom=clamp(zoom*f,.65,35);yaw+=dx*.005;refresh()})
 c.onpointerdown=e=>{
  c.setPointerCapture(e.pointerId)
  drag={x:e.clientX,y:e.clientY,yaw,tilt}
 }
 c.onpointermove=e=>{
  if(!drag)return
  const x=e.clientX-drag.x,y=e.clientY-drag.y
  if(Math.hypot(x,y)>3)drag.moved=true
  if(drag.moved){yaw=drag.yaw+x*.008;tilt=clamp(drag.tilt+y*.005,.29,Math.PI/2);refresh()}
 }
 c.onpointercancel=()=>drag=null
 c.onpointerup=e=>{
  if(drag&&!drag.moved){
   if(e.offsetY>=c.clientHeight-49){
    const button=buttons.find(v=>e.offsetX>=v.x&&e.offsetX<v.end)
    if(button?.group)replay(button.group)
    drag=null;return
   }
   const hit=targets.map(([x,y,i])=>[Math.hypot(x-e.offsetX,y-e.offsetY),i]).sort((a,b)=>a[0]-b[0])[0]
   if(hit&&hit[0]<10)select(hit[1])
  }
  drag=null
 }
 function draw(s){
  if(state?.recording!==s.recording){cache='';reset()}
  state=s
  const {site,paths,p,t,u,inside,voices,groups,depthAt}=s
  if(!p&&follow)reset()
  const [g,w,h]=canvas('seaScene')
  if(!w||!h)return
  const regional=!site.receiver
  const extent=site.step*141.42
  const scale=zoom*Math.min((w-22)/extent,(h-86)/(extent*sin(tilt)+(regional?extent*.18:3100)*cos(tilt)))
  const vertical=regional?Math.max(2,Math.round(site.step/120)):2,center=follow&&p?xyz(p,p.r,p.depths[1]):[0,0,regional?1500:site.bottom*.53]
  const a=cos(yaw),b=sin(yaw),v=sin(tilt),k=cos(tilt)
  function project([x,y,z]){
   x-=center[0];y-=center[1];z-=center[2]
   return [w/2+scale*(a*x+b*y),h*.48+scale*((b*x-a*y)*v+z*vertical*k)]
  }
  function segment(ctx,P,Q,color,width=1){
   ctx.beginPath();ctx.moveTo(...P);ctx.lineTo(...Q);ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke()
  }
  function dot(P,r,color){
   g.beginPath();g.arc(...P,r,0,Math.PI*2);g.fillStyle=color;g.fill()
  }
  function label(str,x,y,color='#b4cfce',align='left',font='11px system-ui'){
   g.fillStyle=color;g.font=font;g.textAlign=align;g.fillText(str,x,y)
  }
  if(!loading)load3d()
  targets=[]
  if(make3d&&site!==previousSite){
   previousSite=site
   try{
    if(!scenes.has(site))scenes.set(site,make3d(site))
    render3d=scenes.get(site)
   }catch(err){render3d=null;console.warn('Using canvas seabed',err)}
  }
  if(s.size!==previousSize){
   previousSize=s.size;size.options.length=1;size.value='0'
   if(s.size)for(const d of [0,-.15,.15]){
    const m=s.length(s.size+d)
    size.add(new Option('True scale · B '+m.toFixed(1)+' m'+(d?(d<0?' low':' high'):''),m))
   }
  }
  el('oceanScaleRow').hidden=!render3d||!s.size
  if(s.relative){
   el('oceanScaleRow').hidden=true
   c.dataset.renderer='relative'
   drawRelative(g,w,h,s,yaw,tilt,zoom,label,dot,segment)
  }else{
  if(render3d){
   try{
    if(!render3d(s,g,w,h,yaw,tilt,zoom,follow,+size.value,targets,label,dot))throw Error('Context lost')
   }catch(err){console.warn(err);render3d=null;el('oceanScaleRow').hidden=true;reset()}
  }
  c.dataset.renderer=render3d?'perspective':'canvas'
  el('oceanSize').textContent=+size.value?'If internal · timing only · no caller link':'Illustrative size'
  if(!render3d){
  const key=[w,h,zoom,yaw,tilt,...center].join('/')
  if(cache!==key){
   cache=key
   bed.width=c.width;bed.height=c.height
   const ctx=bed.getContext('2d');ctx.scale(2,2)
   const gradient=ctx.createLinearGradient(0,0,0,h)
   gradient.addColorStop(0,'#0d3642');gradient.addColorStop(1,'#02141f')
   ctx.fillStyle=gradient;ctx.fillRect(0,0,w,h)
   const Z=site.z,delta=regional?0:site.bottom-Z[50][50],step=site.step
   const grid=Z.map((row,j)=>row.map((z,i)=>project([(i-50)*step,(50-j)*step,z+delta])))
   const stride=zoom>2?1:2
   for(let y=0;y<100;y+=stride)for(let x=0;x<100;x+=stride){
    const i=b>=0?x:100-stride-x,j=a>=0?y:100-stride-y
    const A=grid[j][i],B=grid[j][i+stride],C=grid[j+stride][i+stride],D=grid[j+stride][i]
    if(A[0]<-step*scale*4||A[0]>w+step*scale*4||A[1]<-step*scale*4||A[1]>h+step*scale*4)continue
    const z=Z[j][i],light=regional?clamp(.85-z/7500,0,1):clamp((site.bottom+115-z)/250+(Z[j+stride][i]+Z[j][i+stride]-2*z)/(45*stride),0,1)
    ctx.fillStyle=ctx.strokeStyle='rgb('+[14+light*52,55+light*135,87+light*94].map(Math.round)+')'
    ctx.beginPath();ctx.moveTo(...A);ctx.lineTo(...B);ctx.lineTo(...C);ctx.lineTo(...D);ctx.closePath()
    ctx.fill();ctx.lineWidth=.8;ctx.stroke()
    if(i%10===0)segment(ctx,A,D,'#b0ffff30',.65)
    if(j%10===0)segment(ctx,A,B,'#b0ffff30',.65)
   }
   const m=step*50
   for(let i=-5;i<=5;i++){
    const col=Math.abs(i)===5?'#8bdfdf55':'#80c8cf18'
    segment(ctx,project([-m,i*m/5,0]),project([m,i*m/5,0]),col)
    segment(ctx,project([i*m/5,-m,0]),project([i*m/5,m,0]),col)
   }
   for(const x of [-m,m])for(const y of [-m,m])segment(ctx,project([x,y,0]),project([x,y,Z[y>0?0:100][x>0?0:100]+delta]),'#94dfee33')
  }
  g.drawImage(bed,0,0,w,h)
  const rec=project([0,0,site.receiver||0])
  targets=[]
  let pos
  if(inside){
   const at=(q,time)=>project(xyz(q,q.r+q.v*time,depthAt(q,time)))
   paths.forEach((q,i)=>{
    const pt=at(q,u)
    if(pt[0]<0||pt[0]>w||pt[1]<0||pt[1]>h-50)return
    dot(pt,1.65,'#a4d9ff68');targets.push([...pt,i])
   })
   pos=at(p,u)
   const [x,y,z]=xyz(p,p.r+p.v*u,depthAt(p,u))
   const bounce=project([x*site.receiver/(z+site.receiver),y*site.receiver/(z+site.receiver),0])
   g.setLineDash([4,4]);segment(g,pos,bounce,'#9fdcff');segment(g,bounce,rec,'#9fdcff99');g.setLineDash([])
   segment(g,rec,pos,'#ffe49d99')
   dot(bounce,3,'#aceaff')
   for(const q of paths)if(q.r===p.r&&q.az===p.az){
    for(let j=0;j<2;j++)segment(g,at(q,q.times[j]),at(q,q.times[j+1]),q===p?'#fff0ac':'#abdaff88',q===p?2:1)
   }
   const [cx,cy]=pos
   dot(pos,15,'#ffe27622')
   // Symbol only. No body length, heading or swim cycle is inferred.
   g.save();g.translate(cx,cy)
   g.fillStyle='#ffda55'
   g.fill(new Path2D('M-10 1 Q-17 2 -18 -5 Q-13 -5 -10 -1 Q-6 -4 0 -4 L2 -6 L4 -4 Q14 -5 15 -3 L15 2 Q13 5 8 4 L3 4 Q-2 9 -3 6 L-1 3 Q-6 3 -10 1 Q-14 6 -18 5 Q-16 1 -10 1Z'))
   g.restore()
  }
  if(!regional){dot(rec,6,'#092536');dot(rec,3.6,'#fff')}
  if(!regional&&rec[1]<h-65&&rec[0]>0&&rec[0]<w-70)label('Recorder',rec[0]+8,rec[1]+4,'white')
  const bar=regional?site.step*10:scale>.5?100:scale>.09?500:1000
  segment(g,[11,h-60],[11+bar*scale,h-60],'white',2)
  label(bar+' m',11,h-66,'white')
  segment(g,[w-29,60],[w-29+15*b,60-15*a],'#bce1e0',2)
  label('N',w-29+22*b,64-22*a,'white','center')
  }
  g.fillStyle='#031f29e8';g.fillRect(0,0,w,29);g.fillRect(0,h-49,w,49)
  label(regional?'Regional relief':inside?'One possible source':'No position at this time',10,19,'#ffda55','left','600 12px system-ui')
  label('NOAA DEM · depth ×'+(render3d&&+size.value?1:vertical),w-10,19,'#b9d4d7','right')
  }
  const named=[...new Set([...voices,...groups.filter(q=>q.times[0]<=t&&t<=q.times.at(-1)+.65).map(q=>q.lane).filter(Boolean)]),null]
  buttons=[]
  const cell=(w-16)/named.length
  named.forEach((name,i)=>{
   const matches=groups.filter(q=>(q.lane||null)===name&&q.times[0]<=t&&t<=q.times.at(-1)+.65)
   const q=matches.at(-1),x=8+cell*i,col=s.colors[name]||'#a6c0c4'
   const near=groups.filter(v=>(v.lane||null)===name&&v.times.at(-1)>=s.start&&v.times[0]<=s.start+s.span)
   buttons.push({x,end:x+cell,group:q||near.sort((a,b)=>Math.abs(a.times[0]-t)-Math.abs(b.times[0]-t))[0]})
   const count=q?q.times.filter(time=>time<=t).length:0
   const age=q?t-q.times[count-1]:1
   const pulse=Math.max(0,1-age/.15)
   if(q){g.fillStyle=col+'24';g.fillRect(x,h-47,cell-3,44)}
   dot([x+10,h-33],3+pulse*5,q?col:'#41616a')
   g.font='11px system-ui';g.textAlign='left';g.fillStyle=col;g.fillText(name||'Unassigned',x+19,h-29,Math.max(1,cell-22))
   g.save();g.beginPath();g.rect(x,h-22,cell-2,22);g.clip()
   label(q?(q.trust==='labelled'?'Expert':q.trust==='likely'?'Likely':q.trust==='lead'?'Unreviewed':q.uid?'Weak':'Candidate')+' '+count+'/'+q.times.length:near.length?'▶ Replay':'—',x+6,h-11,q?'#fff':'#76949b');g.restore()
  })
 }
 return draw
}
