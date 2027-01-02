// Local straight-ray diagnostic. Depth positive down, range in metres.
function profileDelay(d,deg,r,z){
 const angle=deg*Math.PI/180,dx=Math.sin(angle)/d.step,dy=-Math.cos(angle)/d.step
 const offset=d.bottom-d.z[50][50],rec=d.receiver
 function depth(x){
  const u=50+x*dx,v=50+x*dy,i=Math.min(99,Math.floor(u)),j=Math.min(99,Math.floor(v))
  const row=k=>d.z[k][i]+(u-i)*(d.z[k][i+1]-d.z[k][i])
  return offset+row(j)+(v-j)*(row(j+1)-row(j))
 }
 // A gridded profile is interpolated at 5 m for numerical integration only.
 const bed=Array.from({length:r/5+1},(_,i)=>depth(i*5))
 if(bed.some((b,i)=>b<=rec+(z-rec)*i*5/r))return null
 const visible=new Set()
 let slope=Infinity
 for(let i=bed.length-2;i>0;i--){
  const s=(bed[i]-z)/(r-i*5)
  if(s<slope){visible.add(i);slope=s}
 }
 let length=Infinity
 slope=Infinity
 for(let i=1;i<bed.length-1;i++){
  const x=i*5,s=(bed[i]-rec)/x
  if(s<slope&&visible.has(i)){
   length=Math.min(length,Math.hypot(x,bed[i]-rec)+Math.hypot(r-x,bed[i]-z))
  }
  slope=Math.min(s,slope)
 }
 if(!Number.isFinite(length))return null
 const lag=len=>(len-Math.hypot(r,z-rec))/1.5
 return {delay:lag(length),flat:z<d.bottom?lag(Math.hypot(r,2*d.bottom-rec-z)):null}
}

// Sparse sensitivity check only. The scenarios carry no probability weights.
function bottomRange(d){
 const delays=[]
 for(let a=0;a<360;a+=45)for(let r of [500,1500,2500,3500,4500])
  for(let z of (d.bottom<200?[.1,.3,.5,.7,.9].map(q=>d.bottom*q):[100,300,500,700,900,1100,1300].filter(z=>z<d.bottom))){
   const q=profileDelay(d,a,r,z)
   if(q)delays.push(q.delay)
  }
 return delays
}
let terrainData={},terrainSite,terrainImage,floorLag=null
function reliefImage(d){
 const img=document.createElement('canvas')
 img.width=img.height=101
 const g=img.getContext('2d'),water=d.z.flat().filter(z=>z>0)
 const lo=Math.min(...water),hi=Math.max(...water)
 write('shallow',Math.round(lo)+' m');write('deep',Math.round(hi)+' m')
 const colors=[[166,236,198],[32,150,157],[14,65,104],[16,30,64]]
 for(let j=0;j<=100;j++)for(let i=0;i<=100;i++){
  const z=d.z[j][i],t=clamp((z-lo)/(hi-lo)*3,0,3),k=Math.min(2,Math.floor(t))
  const slope=(z*2-d.z[j][Math.max(0,i-1)]-d.z[Math.max(0,j-1)][i])/d.step
  const light=1-.32*Math.tanh(slope*6)
  const rgb=colors[k].map((v,c)=>Math.round(light*(v+(colors[k+1][c]-v)*(t-k))))
  g.fillStyle=z<=0?'#9b987a':'rgb('+rgb.join(',')+')'
  g.fillRect(i,j,1,1)
 }
 return img
}
function showTerrain(area){
 const station=current.station||current.rec.match(/^SanctSound_PM\d+_\d+/)?.[0].toLowerCase()
 const d=terrainData[station]||terrainData[current.rec.split(/_20\d{6}T/)[0]]||terrainData[area]||terrainData[area.split(' (')[0]]
 $('seabed').hidden=!d
 if(!d){terrainSite=null;floorLag=null;pulsePlot();return}
 if(d!==terrainSite){
  terrainSite=d;terrainImage=reliefImage(d)
  $('scenario').hidden=!d.receiver||d.bottom<=d.receiver
  write('gridInfo','North up · '+d.step/10+' km across · '+d.step+' m sample spacing')
  if(d.receiver){
   d.delays=d.bottom>d.receiver?bottomRange(d):[]
   $('deployment').href=d.url
   let base=d.z[50][50],difference=Math.abs(base-d.bottom)
   write('demCheck','Station DEM '+base+' m · logged bottom '+d.bottom+' m · recorder '+d.receiver+' m. '+(difference>20?'Depth conflict. Relative relief only. No size inference.':''))
   write('assume',d.bottom<=d.receiver?'Sensor height above bottom is unresolved.':'Profile shifted to the logged bottom at the recorder. Straight rays at 1,500 m/s. Source position unknown.')
  }else write('demCheck','Regional terrain only. No verified station geometry for a bottom path.')
  resetFloor()
 }
 drawTerrain()
 return d.receiver?d:null
}
function resetFloor(){
 $('bearing').value=45;$('distance').value=2500;$('sourceZ').max=Math.max(1,terrainSite?.bottom-1||1500);$('sourceZ').value=Math.min(300,+$('sourceZ').max*.5)
 write('inspect','Move over the map to read depth')
 drawTerrain()
}
function drawTerrain(){
 const d=terrainSite
 if(!d||!scene)return
 const [g,w,h]=canvas('relief')
 g.drawImage(terrainImage,0,0,w,h)
 g.fillStyle='#042129dd';g.fillRect(8,8,40,23);g.fillStyle='white';g.fillText('N ↑',18,24)
 floorLag=null
 if(!d.receiver||d.bottom<=d.receiver){pulsePlot();return}
 const deg=+$('bearing').value,r=+$('distance').value,z=+$('sourceZ').value,a=deg*Math.PI/180
 const x=w*(.5+Math.sin(a)*r/(101*d.step)),y=h*(.5-Math.cos(a)*r/(101*d.step))
 g.beginPath();g.moveTo(w/2,h/2);g.lineTo(x,y);g.strokeStyle='white';g.setLineDash([4,3]);g.stroke();g.setLineDash([])
 for(let [u,v,col] of [[w/2,h/2,'#ffd02e'],[x,y,'white']]){
  g.beginPath();g.arc(u,v,5,0,2*Math.PI);g.fillStyle=col;g.fill();g.strokeStyle='#05262d';g.stroke()
 }
 g.fillStyle='#042129dd';g.fillRect(8,h-30,202,22);g.fillStyle='#ffd02e';g.fillText('● Recorder',15,h-15);g.fillStyle='white';g.fillText('● Test source',107,h-15)
 write('degrees',deg+'°');write('metres',r+' m');write('below',z+' m')
 const result=profileDelay(d,deg,r,z),ipi=scene.head?.ipi
 floorLag=result?.delay??null
 pulsePlot()
 const ds=d.delays
 const near=ipi&&ds.some(t=>Math.abs(t-ipi)<=.15)
 write('floorScan',ds.length?'Across '+ds.length+' unobstructed test paths, delays span '+Math.min(...ds).toFixed(1)+'–'+Math.max(...ds).toFixed(1)+' ms.'+(ipi?(near?' A bottom return fits within 0.15 ms of the pulse spacing.':' No match within 0.15 ms in this sample. Other paths remain possible.'):''):'')
 write('floorResult',result?'Bottom echo +'+result.delay.toFixed(2)+' ms'+(result.flat==null?'':' · flat +'+result.flat.toFixed(2)+' ms'):'No clear path in this terrain profile')
 write('floorCompare',result&&ipi?'Difference from pulse spacing · '+Math.abs(result.delay-ipi).toFixed(2)+' ms':'')
}
if(typeof document!=='undefined'){
 const el=document.getElementById('relief')
 for(let key of ['bearing','distance','sourceZ'])document.getElementById(key).oninput=drawTerrain
 document.getElementById('resetFloor').onclick=resetFloor
 el.onpointermove=el.onclick=e=>{
  let d=terrainSite
  if(!d)return
  const rect=el.getBoundingClientRect(),x=clamp((e.clientX-rect.left)/rect.width*101,0,100.99),y=clamp((e.clientY-rect.top)/rect.height*101,0,100.99)
  const h=d.z[Math.floor(y)][Math.floor(x)]
  write('inspect',h>0?h+' m below sea level':'Land · '+(-h)+' m')
  if(e.type==='click'&&d.receiver&&d.bottom>d.receiver){
   $('bearing').value=Math.round(Math.atan2(x-50.5,50.5-y)*180/Math.PI+360)%360
   $('distance').value=clamp(Math.hypot(x-50.5,y-50.5)*d.step,100,5000)
   drawTerrain()
  }
 }
 window.addEventListener('DOMContentLoaded',()=>fetch('/library/dem').then(r=>r.json()).then(data=>{
  terrainData=data;drawMap()
 }).catch(()=>{document.getElementById('seabed').hidden=true}))
}
