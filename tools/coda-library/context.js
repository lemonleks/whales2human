// One direct-to-surface delay specifies a range/depth curve. Enumerate examples
// along it without using the short pulse spacing to choose a position.
function surfaceDepth(receiver,range,delay){
 const half=delay*.75
 if(half<=0||half>=receiver)return NaN
 return half*Math.sqrt(1+range*range/(receiver*receiver-half*half))
}
function paths(site,line){
 const first=line.points[0][0],last=line.points.at(-1)[0],result=[]
 for(let r=250;r<=5000;r+=250)for(let v of [-3,0,3]){
  const times=[first,0,last],ranges=times.map(t=>Math.round((r+t*v)/5)*5)
  if(ranges.some(x=>x<100||x>5000))continue
  const depths=times.map((t,i)=>surfaceDepth(site.receiver,ranges[i],line.ms+t*line.slope))
  if(depths.some(x=>!Number.isFinite(x))||[0,2].some(i=>Math.hypot(v,(depths[i]-depths[1])/times[i])>5))continue
  for(let az=0;az<360;az+=45){
   const lag=ranges.map((x,i)=>profileDelay(site,az,x,depths[i])?.delay)
   if(lag.every(Number.isFinite))result.push({r,v,az,depths,lag,times,ranges})
  }
 }
 return result
}
function extent(a,n=1){
 return Math.min(...a).toFixed(n)+'–'+Math.max(...a).toFixed(n)
}
function sensitivity(obj){
 return obj.bounds.map(v=>v.toFixed(1)).join('–')+' m'
}
function assessment(c,h,site){
 const track=c.track
 if(track&&site&&!c.paths)c.paths=paths(site,track)
 const tested=c.paths||[]
 const delays=tested.map(q=>q.lag[1])
 const conflict=site&&Math.abs(site.bottom-site.z[50][50])>20
 const matched=delays.some(ms=>Math.abs(ms-h.ipi)<=.15)
 const agree=c.agree>=Math.max(3,.6*c.marked.length)
 // Do not relax the library threshold for ambiguous geometry or unlinked calls.
 const clean=agree&&track?.linked&&delays.length&&!conflict&&!matched&&
   !delays.some(ms=>Math.abs(ms-h.ipi)<.4)&&!h.length&&
   c.marked.filter(v=>v!=null).every(v=>Math.abs(v-h.ipi)<=.15)
 return {delays,matched,clean:!!clean,conflict}
}
function contextView(site){
 const c=scene.context,h=scene.head
 $('surround').hidden=!c
 $('voiceLink').hidden=true
 $('pulseEvidence').hidden=!c
 $('modelNote').hidden=true
 if(!c)return
 voiceSummary(c)
 const tr=c.track,cluster=c.cluster,stat=assessment(c,h,site)
 const {delays,matched,clean}=stat
 const mixed=current.trust==='weak'||current.mixed==='1'||/mixed/i.test(scene.note)||scene.research?.possible_duplicate_of
 const provisional=clean&&!mixed&&h.reason==='Seabed reflections can mimic a head pulse here.'
 const bounds=c.sensitivity
 if((h.length||provisional)&&bounds){
  finding('size','≈ '+(h.length||bounds.m).toFixed(1)+' m · provisional',
   sensitivity(bounds)+' for ±0.15 ms timing. '+c.agree+' of '+c.marked.length+' clicks pass the waveform check. Calibration adds uncertainty.',
   'signal','headPanel')
 }else if(bounds&&site){
  finding('size','Caller size unresolved',c.agree+' of '+c.marked.length+' clicks repeat the waveform at '+h.ipi.toFixed(2)+' ms. '+(tr&&!tr.linked?'The nearby echo track does not link to this call.':h.reason),'caution','surround')
 }
 write('trackCount',c.before+' before · '+c.after+' after')
 write('contextTitle','Nearby clicks · '+Math.round(c.span[1]-c.span[0])+' s')
 write('pulseEvidence',bounds?c.agree+' of '+c.marked.length+' marked clicks show three waveform repeats at '+h.ipi.toFixed(2)+' ms. '+(h.length||provisional?'Changing the interval by ±0.15 ms gives '+sensitivity(bounds)+'.':'This spacing alone cannot establish length.'):'No marked interval passed the initial pulse screen.')
 write('clusterTitle',cluster?'≈ '+cluster.m.toFixed(1)+' m if these are head pulses':'No stable nearby pulse series')
 write('clusterBody',cluster?cluster.n+' nearby events share a '+cluster.ipi.toFixed(2)+' ms interval. Varying it by ±0.15 ms gives '+sensitivity(cluster)+'. The caller is unknown.':'The surrounding audio provides no separate size estimate.')
 $('stackBox').hidden=!cluster?.curve
 if(cluster?.curve)stackPlot(cluster)
 write('trackTitle',tr?tr.ms.toFixed(2)+' ms · '+(tr.linked?'possible match':'not linked to this call'):site?'No supported delay track':'No station geometry')
 write('trackBody',tr?tr.points.length+' nearby pairs · '+tr.hits.length+' of '+scene.times.length+' marked clicks match. '+(tr.linked?'The surface origin remains uncertain.':'This may belong to a different source.'):site?'No delay passed the checks on both sides of the call.':'Nearby pulses can still be compared. A surface path requires a known receiver depth.')
 $('modelBox').hidden=!delays.length
 $('trackStats').hidden=!tr
 if(tr){
  write('trackStats','Delay changes by '+tr.slope.toFixed(3)+' ms/s · RMS residual '+tr.residual.toFixed(2)+' ms. Shifted matches '+tr.shifted.join(' / ')+'.')
 }
 if(delays.length){
  write('modelRange','If the track is a surface return, sampled paths predict '+extent(delays,2)+' ms bottom delays at call time.'+
   (h.ipi?' '+(matched?'Some fit':'None fit')+' the '+h.ipi.toFixed(2)+' ms spacing within 0.15 ms.':'')+
   (tr.linked?'':' This cannot exclude a bottom echo for the marked caller.'))
  if(tr.linked&&h.ipi)finding('bed',matched?'Bottom echo possible':'No match on sampled paths',
    extent(delays,2)+' ms if this is a surface return. '+(stat.conflict?'The mapped depth conflicts with the log.':'Other paths remain possible.'),'caution','surround')
  $('pathIndex').max=c.paths.length-1
  if(c.choice==null)c.choice=Math.floor(c.paths.length/2)
  $('pathIndex').value=c.choice
  pathRead()
 }
 if(c.selected==null){
  const i=c.events.findIndex(e=>e[2]&&cluster&&Math.abs(e[2]-cluster.ipi)<=.06)
  c.selected=i>=0?i:0
 }
 eventRead()
 write('checked',c.checked+' of '+c.events.length+' surrounding peaks checked for repeats. Peaks can include echoes, other species and equipment noise.')
 $('modelNote').hidden=!provisional
 if(provisional)write('modelNote','Exploratory estimate from the linked delay and waveform checks. The catalogue keeps the original exclusion.')
}
function pathRead(){
 const c=scene.context,q=c.paths[c.choice]
 trajectoryPlot(c,q)
 write('pathText',q.az+'° · '+q.r+' m range · '+q.depths[1].toFixed(0)+' m deep at call time · '+q.v+' m/s radial speed')
 write('bottomPath','Predicted bottom delay '+q.lag.map(v=>v.toFixed(2)).join(' → ')+' ms')
 write('depthPath','Model depth '+q.depths.map(v=>v.toFixed(1)).join(' → ')+' m')
}
function eventRead(){
 const c=scene.context,e=c.events[c.selected]
 for(const id of ['hearNeighbor','previousEvent','nextEvent'])$(id).disabled=!e
 $('previousEvent').disabled=c.selected<=0
 $('nextEvent').disabled=c.selected>=c.events.length-1
 write('eventRead',e?(e[0]>=0?'+':'')+e[0].toFixed(3)+' s · '+e[1].toFixed(1)+' dB above median'+(e[2]?' · '+e[2].toFixed(3)+' ms pulse interval':''):'No surrounding peak above threshold')
 contextPlot()
}
function contextPlot(){
 const c=scene?.context
 if(!c)return
 const tr=c.track,[g,w,h]=canvas('timeline'),x=t=>40+(t-c.span[0])/(c.span[1]-c.span[0])*(w-55)
 const text=(s,a,b,color='#a3c1bc')=>{g.fillStyle=color;g.fillText(s,a,b)}
 const line=(a,b,u,v,color)=>{g.beginPath();g.moveTo(a,b);g.lineTo(u,v);g.strokeStyle=color;g.stroke()}
 const base=tr?80:h-28
 const group=c.voices?.groups[c.group]
 if(group&&!$('compareGroup').hidden){
  g.fillStyle='#ffd02e33'
  g.fillRect(x(group.start)-3,21,x(group.end)-x(group.start)+6,base-21)
 }
 line(40,base,w-15,base,'#29575b')
 text('Peaks',5,16);text('call',x(0)-9,16,'#ffd02e')
 line(x(0),20,x(0),h-23,'#ffd02e')
 const peak=Math.max(40,...c.events.map(e=>e[1]))
 c.events.forEach(([t,db,p],i)=>{
  const top=base-5-(db-25)/(peak-25)*(base-36)
  line(x(t),top,x(t),base,i===c.selected?'white':p?'#64e1ca':'#53878d')
  if(p||i===c.selected){
   g.fillStyle=i===c.selected?'white':'#64e1ca';g.beginPath();g.arc(x(t),top,i===c.selected?4:2.5,0,Math.PI*2);g.fill()
  }
 })
 if(tr){
  const d=Math.max(2,...tr.points.map(e=>Math.abs(e[1]-tr.ms)))
  const y=ms=>137-(ms-tr.ms)*29/d
  text('ms',5,93)
  for(let k of [-1,1])text((tr.ms+k*d).toFixed(1),4,y(tr.ms+k*d)+4)
  for(const [t,lag] of tr.points){
   g.fillStyle='#96d5ff';g.beginPath();g.arc(x(t),y(lag),3,0,Math.PI*2);g.fill()
  }
  const a=tr.points[0][0],b=tr.points.at(-1)[0]
  line(x(a),y(tr.ms+a*tr.slope),x(b),y(tr.ms+b*tr.slope),'#96d5ff')
 }
 for(let n=0;n<=4;n++){
  const t=c.span[0]+n*(c.span[1]-c.span[0])/4
  text(Math.round(t)+' s',x(t)-13,h-7)
 }
}
if(typeof document!=='undefined'){
 const get=id=>document.getElementById(id)
 const sample=new Audio()
 get('speed').addEventListener('change',e=>sample.playbackRate=+e.target.value)
 function stop(){
  sample.pause()
  get('hearNeighbor').textContent='▶ Hear click'
  get('playGroup').textContent='▶ Comparison'
  get('playReference').textContent='▶ This call'
  sample.dataset.target=''
 }
 window.stopNeighbor=stop
 get('voiceLink').onclick=()=>$('voicesBox').scrollIntoView({block:'center'})
 get('groupFilter').onchange=()=>{stop();groupList(scene.context);contextPlot()}
 window.playComparison=async i=>{
  if(!sample.paused&&sample.dataset.target===(i<0?'playReference':'playGroup'))return stop()
  encounter.stop();audio.pause();stop()
  const target=i<0?'playReference':'playGroup'
  sample.src='/library/neighbor?id='+current.id+'&group='+i
  sample.playbackRate=+get("speed").value;sample.preservesPitch=false
  try{await sample.play();write(target,'■ Stop');sample.dataset.target=target}
  catch(e){if(e.name!=='AbortError')write(target,'Audio unavailable')}
 }
 sample.onended=stop
 function chooseEvent(i){stop();scene.context.selected=i;eventRead()}
 get('previousEvent').onclick=()=>chooseEvent(scene.context.selected-1)
 get('nextEvent').onclick=()=>chooseEvent(scene.context.selected+1)
 get('timeline').onclick=e=>{
  const c=scene.context
  if(!c.events.length)return
  const t=c.span[0]+(e.offsetX-40)/(e.target.clientWidth-55)*(c.span[1]-c.span[0])
  chooseEvent(c.events.reduce((j,v,i)=>Math.abs(v[0]-t)<Math.abs(c.events[j][0]-t)?i:j,0))
 }
 get('hearNeighbor').onclick=async()=>{
  if(!sample.paused)return stop()
  encounter.stop();audio.pause();stop()
  sample.src='/library/neighbor?id='+current.id+'&event='+scene.context.selected
  sample.preservesPitch=false;sample.playbackRate=+get("speed").value
  try{await sample.play();write('hearNeighbor','Ⅱ Pause')}catch(e){if(e.name!=='AbortError')write('hearNeighbor','Audio unavailable')}
 }
 get('trajectory').onclick=e=>{
  const c=scene.context,rect=e.currentTarget.getBoundingClientRect()
  const d=c.paths.flatMap(q=>q.depths),z=Math.min(...d)+(e.offsetY-26)/(rect.height-64)*(Math.max(...d)-Math.min(...d))
  const t=(e.offsetX-49)/(rect.width-63)
  const distance=q=>{
   const u=q.times[0]+(q.times[2]-q.times[0])*t
   const k=u<0?0:2
   return Math.abs(q.depths[1]+(q.depths[k]-q.depths[1])*u/q.times[k]-z)
  }
  c.choice=c.paths.reduce((j,q,i)=>distance(q)<distance(c.paths[j])?i:j,0)
  $('pathIndex').value=c.choice;pathRead()
 }
 get('pathIndex').oninput=e=>{scene.context.choice=+e.target.value;pathRead()}
 get('applyPath').onclick=()=>{
  const c=scene.context,q=c.paths[c.choice]
  $('bearing').value=q.az;$('distance').value=q.r;$('sourceZ').value=q.depths[1]
  drawTerrain();$('seabed').scrollIntoView({block:'start'})
 }
}

// Time is shared across all three traces. Show absolute uncertainty in depth
// alongside the much smaller variation within one trajectory.
function trajectoryPlot(c,q){
 const [g,w,h]=canvas('trajectory'),left=49,right=w-14
 const x=t=>left+(right-left)*(t-q.times[0])/(q.times[2]-q.times[0])
 const depths=c.paths.flatMap(p=>p.depths),lo=Math.min(...depths),hi=Math.max(...depths)
 const y=z=>26+(h-64)*(z-lo)/Math.max(1,hi-lo)
 g.fillStyle='#a3c1bc'
 for(const v of [lo,(lo+hi)/2,hi]){
  g.fillText(Math.round(v)+' m',3,y(v)+4)
  g.strokeStyle='#17444a';g.beginPath();g.moveTo(left,y(v));g.lineTo(right,y(v));g.stroke()
 }
 const curve=(p,col,width)=>{
  g.strokeStyle=col;g.lineWidth=width;g.beginPath()
  p.times.forEach((t,i)=>g.lineTo(x(t),y(p.depths[i])))
  g.stroke()
 }
 const seen=new Set()
 for(const p of c.paths){
  const key=p.r+','+p.v
  if(!seen.has(key))curve(p,'#326271',1)
  seen.add(key)
 }
 curve(q,'#6de2c9',2.5)
 for(const [i,t] of q.times.entries()){
  g.fillStyle=i===1?'#ffd02e':'#6de2c9'
  g.beginPath();g.arc(x(t),y(q.depths[i]),4,0,2*Math.PI);g.fill()
  g.textAlign=i===0?'left':i===1?'center':'right'
  g.fillText(i===1?'Call':t.toFixed(1)+' s',x(t),h-10)
 }
 g.textAlign='left'
}
function stackPlot(cluster){
 const [g,w,h]=canvas('stack')
 const x=t=>6+(w-16)*t/29,y=db=>5+Math.max(0,Math.min(50,-db))*(h-30)/50
 g.strokeStyle='#6de2c9';g.beginPath()
 cluster.curve.forEach((db,i)=>g.lineTo(x(i/48),y(db)))
 g.stroke()
 for(let j=1;j<=3;j++){
  g.fillStyle='#ffd02e';g.fillRect(x(j*cluster.ipi),4,1,h-25)
 }
 g.fillStyle='#a3c1bc'
 for(let j=0;j<=25;j+=5)g.fillText(j+' ms',x(j),h-5)
}

function voiceSummary(c){
 const groups=c.voices?.groups||[]
 $('voicesBox').hidden=!groups.length
 $('voiceLink').hidden=!groups.length
 if(!groups.length)return
 const catalog=groups.filter(g=>g.uid&&g.verdict==='similar sound')
 const similar=groups.filter(g=>g.verdict==='similar sound')
 const other=groups.filter(g=>g.verdict==='different sound')
 const noun=(n,s)=>n+' '+s+(n===1?'':'s')
 const label=similar.length?noun(similar.length,'similar group'):'No clear sound match'
 write('voiceLink',label+' · '+other.length+' different ↓')
 write('voiceVerdict',label+(other.length?' · '+noun(other.length,'different group'):''))
 write('voiceWhy',(catalog.length?noun(catalog.length,'nearby catalogue entry').replace('entrys','entries')+
  (catalog.length===1?' sounds':' sound')+' similar. ':'')+
  'An acoustic match is a lead for the same caller. A different sound could be another whale, a change of angle or noise.')
 if(c.group==null){
  c.group=groups.indexOf(catalog[0]||similar[0]||other[0]||groups[0])
  $('groupFilter').value='all'
 }
 groupList(c)
}
function groupList(c){
 const groups=c.voices.groups,filter=$('groupFilter').value
 const list=$('groupList')
 list.replaceChildren()
 for(const [i,g] of groups.entries()){
  if(filter==='before'&&g.start>=0||filter==='after'&&g.start<=0||filter==='catalogue'&&!g.uid||
    filter==='clear'&&g.verdict==='uncertain')continue
  const b=button(list,'',()=>{c.group=i;selectGroup(c,true)})
  b.dataset.index=i
  for(const label of [(g.start>0?'+':'')+g.start.toFixed(2)+' s',g.source+' · '+g.count,g.verdict]){
   const span=document.createElement('span')
   span.textContent=label;b.append(span)
  }
  b.className=g.verdict.split(' ')[0]
 }
 const buttons=[...list.children]
 if(!buttons.length){write('groupList','No groups in this view.');$('compareGroup').hidden=true;return}
 if(!buttons.some(b=>+b.dataset.index===c.group))c.group=+buttons[0].dataset.index
 selectGroup(c,false)
}
function selectGroup(c,jump){
 const g=c.voices.groups[c.group]
 $('compareGroup').hidden=false
 const list=$('groupList')
 for(const b of list.children){
  const on=+b.dataset.index===c.group;b.setAttribute('aria-pressed',on)
  if(on&&!jump)list.scrollTop=b.offsetTop-list.offsetTop-40
 }
 const duration=(g.end-g.start).toFixed(2)
 write('groupDetail',g.count+' clicks over '+duration+' s · '+g.verdict)
 write('waveScore','Waveform similarity '+g.similarity.toFixed(2)+' across groups, '+c.voices.reference.toFixed(2)+' within this call and '+g.within.toFixed(2)+' within the comparison.')
 write('bandScore','Spectrum difference '+g.difference.toFixed(1)+' dB across 12 bands.')
 $('openGroup').hidden=!g.uid
 $('openGroup').onclick=()=>{
  const target=rows.find(r=>r.id===g.uid)
  if(!filtered.includes(target))clearFilters()
  choose(target)
 }
 $('playGroup').onclick=()=>playComparison(c.group)
 $('playReference').onclick=()=>playComparison(-1)
 if(jump)stopNeighbor()
 contextPlot()
}
