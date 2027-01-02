// East, up, south in metres. The source is a hypothesis on a surface-delay
// locus, never an identity assignment. All artwork is procedural.
import * as T from './three.module.min.js'

function whaleModel(){
 const animal=new T.Group()
 const skin=new T.MeshStandardMaterial({color:0x50677b,roughness:.54,side:T.DoubleSide})
 skin.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 body;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n body=position;')
  shader.fragmentShader='varying vec3 body;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float folds = sin(body.x*39.+body.y*3.+sin(body.y*10.+body.x*4.));
   diffuseColor.rgb *= .92 + .08*folds*(1.-smoothstep(.6,2.4,body.x));
   diffuseColor.rgb += vec3(.08,.08,.065)*(1.-smoothstep(-.66,-.43,body.y));`)
 }
 const pale=new T.MeshStandardMaterial({color:0x9baab0,roughness:.7,side:T.DoubleSide})
 const dark=new T.MeshStandardMaterial({color:0x102335})
 function ellipsoid(x,y,z,rx,ry,rz,material){
  const part=new T.Mesh(new T.SphereGeometry(1,24,16),material)
  part.scale.set(rx,ry,rz);part.position.set(x,y,z);animal.add(part)
  return part
 }
 // Cross sections along a nominal ten-unit body. Broad squared head,
 // recessed lower jaw, arched back, tapering peduncle and swept flukes.
 const stations=[[-4.55,.02,.05,.08],[-4.25,.03,.13,.09],[-3.5,.13,.24,.17],[-2.6,.12,.38,.34],[-1.5,.06,.64,.56],[-.1,.02,.85,.72],[1.1,.05,.93,.83],[2,.12,.93,.82],[2.9,.27,.83,.79],[4.2,.32,.77,.72],[4.8,.31,.7,.6],[4.98,.32,.46,.4],[5,.31,0,0]]
 function surface(rows,cols,vertex,mat){
  const pos=[],idx=[]
  for(let i=0;i<=rows;i++)for(let j=0;j<=cols;j++){
   pos.push(...vertex(i/rows,j/cols))
   if(i&&j){const k=i*(cols+1)+j;idx.push(k-cols-2,k-cols-1,k,k-cols-2,k,k-1)}
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setIndex(idx);geo.computeVertexNormals()
  const mesh=new T.Mesh(geo,mat);animal.add(mesh)
 }
 const curve=new T.CatmullRomCurve3(stations.map(([x,y,r])=>new T.Vector3(x,y,r)))
 const widths=new T.CatmullRomCurve3(stations.map(([x,y,r,w])=>new T.Vector3(x,y,w)))
 surface(100,48,(u,v)=>{
  const {x,y,z:r}=curve.getPoint(u),w=widths.getPoint(u).z,a=v*Math.PI*2
  return [x,y+r*Math.cos(a),w*Math.sin(a)]
 },skin)
 ellipsoid(3.03,-.494,0,1.55,.19,.39,pale).rotation.z=.093
 for(const side of [-1,1]){
  ellipsoid(1.91,-.202,.77*side,.079,.063,.046,dark)
  ellipsoid(1.925,-.185,.813*side,.016,.012,.005,pale)
  ellipsoid(3.37,-.414,.235*side,1.23,.024,.061,dark).rotation.z=.039
  surface(28,12,(u,v)=>{
   const chord=(.69+.5*Math.sin(u*Math.PI))*(1-u**4)
   return [-4.3-.7*u*u+chord*(v-.52),.04+.16*u*u+.085*Math.sin(v*Math.PI),side*u*1.42]
  },skin)
  ellipsoid(.56,-.66,side*.86,.77,.103,.255,skin).rotation.set(0,side*.47,.37)
 }
 for(let i=0;i<5;i++)ellipsoid(-1.96-i*.38,.63-i*.061,0,.36-i*.04,.22/(1+i*.7),.17-i*.022,skin)
 const box=new T.Box3().setFromObject(animal)
 animal.userData.length=box.max.x-box.min.x
 return animal
}

let sharedRenderer
export function makeScene(site){
 const renderer=sharedRenderer??=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'})
 renderer.setClearColor(0,0)
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(40,1,1,60000)
 const V=(x,y,z)=>new T.Vector3(x,y,z)
 const key=new T.DirectionalLight(0xfff4d6,2.5);key.position.set(-4,6,3)
 const rim=new T.DirectionalLight(0x67dfff,2.9);rim.position.set(3,2,-4)
 scene.add(key,rim,new T.HemisphereLight(0xc4efff,0x557c8b,1.65))
 const regional=!site.receiver,unit=site.step/100
 const terrain=new T.Group(),step=site.step,Z=site.z,offset=regional?0:site.bottom-Z[50][50]
 scene.add(terrain)
 const mesh=new T.PlaneGeometry(100*step,100*step,100,100)
 mesh.rotateX(-Math.PI/2)
 const attr=mesh.attributes.position,colors=[]
 const shallowest=Math.min(...Z.flat()),relief=Math.max(...Z.flat())-shallowest
 const shallow=new T.Color(0x54dbba),deep=new T.Color(0x07204b),mid=new T.Color(0x0b7086)
 for(let j=0;j<=100;j++)for(let i=0;i<=100;i++){
  const z=Z[j][i]+offset
  attr.setY(j*101+i,-z)
  const a=T.MathUtils.clamp((z-offset-shallowest)/relief,0,1)
  colors.push(...(a<.5?shallow.clone().lerp(mid,2*a):mid.clone().lerp(deep,2*a-1)).toArray())
 }
 mesh.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 mesh.computeVertexNormals()
 const seabed=new T.MeshStandardMaterial({vertexColors:true,roughness:.95,side:T.DoubleSide})
 seabed.onBeforeCompile=shader=>{
  shader.vertexShader='varying float floorDepth;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n floorDepth=-position.y;')
  shader.fragmentShader='varying float floorDepth;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  float d = abs(fract(floorDepth/${regional?"500.":"20."}+.5)-.5);
  float f = max(fwidth(floorDepth/${regional?"500.":"20."}),.001);
  diffuseColor.rgb *= 1.-.28*(1.-smoothstep(0.,.9*f,d))*(1.-smoothstep(.15,.55,f));`)
 }
 terrain.add(new T.Mesh(mesh,seabed))
 // Close the edges of the relief block at a display datum below all cells.
 const wall=[],tint=[]
 for(const edge of [i=>i,i=>101*i+100,i=>10200-i,i=>101*(100-i)]){
  for(let i=0;i<100;i++){
   const A=V().fromBufferAttribute(attr,edge(i)),B=V().fromBufferAttribute(attr,edge(i+1))
   for(const [pt,base] of [[A,0],[B,0],[B,1],[B,1],[A,1],[A,0]]){
    wall.push(pt.x,base?-(shallowest+relief+offset+180):pt.y,pt.z)
    tint.push(...new T.Color(base?0x04172e:0x15516a).toArray())
   }
  }
 }
 const sides=new T.BufferGeometry()
 sides.setAttribute('position',new T.Float32BufferAttribute(wall,3))
 sides.setAttribute('color',new T.Float32BufferAttribute(tint,3))
 terrain.add(new T.Mesh(sides,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide})))
 const corners=[]
 for(const i of [0,100,10100,10200]){
  const bottom=V().fromBufferAttribute(attr,i)
  corners.push(bottom,V(bottom.x,0,bottom.z))
 }
 terrain.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(corners),new T.LineBasicMaterial({color:0x6fbccc,opacity:.35,transparent:true})))
 const surface=new T.GridHelper(10000*unit,10,0x66ccdf,0x60c9dc)
 surface.material.transparent=true;surface.material.opacity=.15;scene.add(surface)
 const animal=whaleModel();scene.add(animal)
 const rec=V(0,-(site.receiver||0),0)
 const dots=new T.Points(new T.BufferGeometry(),new T.PointsMaterial({size:3.8,sizeAttenuation:false,color:0xb2e3ff,transparent:true,opacity:.55,depthWrite:false}))
 dots.geometry.setAttribute('position',new T.BufferAttribute(new Float32Array(480*3),3))
 dots.frustumCulled=false;scene.add(dots)
 const lines=[]
 function line(i,pts,color,dash=false){
  let l=lines[i]
  if(!l){
   const material=dash?new T.LineDashedMaterial({color,dashSize:75,gapSize:52}):new T.LineBasicMaterial({color})
   l=lines[i]=new T.Line(new T.BufferGeometry().setFromPoints(pts),material)
   l.frustumCulled=false;scene.add(l)
  }
  const a=l.geometry.attributes.position
  pts.forEach((p,j)=>a.setXYZ(j,p.x,p.y,p.z))
  a.needsUpdate=true
  if(dash)l.computeLineDistances()
  l.visible=true
 }
 const canvas=renderer.domElement
 return function render(s,g,w,h,yaw,tilt,zoom,follow,metres,targets,label,dot){
  if(canvas.width!==w*2||canvas.height!==h*2)renderer.setSize(2*w,2*h,false)
  const {inside,paths,p,u,depthAt}=s
  const close=!!metres&&inside&&follow
  const exaggerate=regional?Math.max(2,Math.round(site.step/120)):metres?1:2
  terrain.scale.y=exaggerate
  const at=(q,t)=>{
   const r=q.r+q.v*t,az=q.az*Math.PI/180
   return V(r*Math.sin(az),-exaggerate*depthAt(q,t),-r*Math.cos(az))
  }
  const pos=inside?at(p,u):null
  const target=inside&&follow?(close?pos:at(p,0)):V(0,-(regional?1500:site.bottom*.74)*exaggerate,0)
  const radius=(follow&&inside?(close?24:245):19700*unit*Math.max(1,h/w))/zoom
  camera.far=60000*unit;camera.aspect=w/h;camera.near=Math.min(5,radius*.005);camera.updateProjectionMatrix()
  const a=Math.cos(tilt)
  camera.position.copy(target).addScaledVector(V(Math.sin(yaw)*a,Math.sin(tilt),Math.cos(yaw)*a),radius)
  camera.lookAt(target);camera.updateMatrixWorld()
  const project=point=>{
   const v=point.clone().project(camera)
   return v.z>1||v.z< -1?[-999,-999]:[(v.x+1)*w/2,(1-v.y)*h/2]
  }
  const px=h/(2*radius*Math.tan(20*Math.PI/180))
  rec.y=-(site.receiver||0)*exaggerate
  lines.forEach(l=>l.visible=false)
  animal.visible=dots.visible=inside
  if(inside){
   animal.position.copy(pos)
   animal.rotation.y=Math.PI/2-p.az*Math.PI/180+(p.v<0?Math.PI:0)
   animal.scale.setScalar((metres||Math.min(1550,50/px))/animal.userData.length)
   const pts=dots.geometry.attributes.position
   paths.forEach((q,i)=>{
    const v=at(q,u)
    pts.setXYZ(i,v.x,v.y,v.z);targets.push([...project(v),i])
   })
   pts.needsUpdate=true;dots.geometry.setDrawRange(0,paths.length)
   const bounce=pos.clone().multiplyScalar(rec.y/(rec.y+pos.y));bounce.y=0
   line(0,[pos,rec],0xffdf7f)
   line(1,[pos,bounce,rec],0x9acff9,true)
   let i=2
   for(const q of paths)if(q.r===p.r&&q.az===p.az)line(i++,q.times.map(t=>at(q,t)),p===q?0xffce44:0x86bace)
   if(follow&&p.v){
    // A fixed ruler offset below the path. Marks refer to horizontal
    // displacement from the first observed pair, independent of the camera.
    const pad=close?2:15,inc=close?5:10
    const ruler=t=>at(p,t).add(V(0,-pad,0))
    line(5,p.times.map(ruler),0xdcc48b)
    const d=V(Math.cos(p.az*Math.PI/180),0,Math.sin(p.az*Math.PI/180))
    for(let n=0;n*inc<=Math.abs(p.v)*(p.times[2]-p.times[0]);n++){
     const point=ruler(p.times[0]+n*inc/Math.abs(p.v))
     const l=(n%2?.12:.26)*inc
     line(6+n,[point.clone().addScaledVector(d,-l),point.clone().addScaledVector(d,l)],0xffda81)
    }
   }
  }
  const bg=g.createLinearGradient(0,0,0,h)
  bg.addColorStop(0,'#14596b');bg.addColorStop(.55,'#072d41');bg.addColorStop(1,'#041725')
  g.fillStyle=bg;g.fillRect(0,0,w,h)
  renderer.render(scene,camera)
  g.drawImage(canvas,0,0,w,h)
  if(inside&&follow){
   const delta=Math.abs((u-p.times[0])*p.v)
   label(delta.toFixed(1)+' m horizontal travel'+(p.v?' · '+(close?5:10)+' m ticks':''),11,48,'#ffeaa3')
  }
  if(inside&&!follow){
   const [x,y]=project(pos)
   if(x>0&&x<w&&y>30&&y<h-60){
    const side=x>w*.62?-1:1
    g.strokeStyle='#ffda81';g.beginPath();g.moveTo(x,y-8);g.lineTo(x+side*16,y-24);g.stroke()
    label(depthAt(p,u).toFixed(1)+' m',x+side*19,y-22,'#ffeaa3',side<0?'right':'left')
   }
  }
  const R=project(rec)
  if(!regional&&R[0]>=0&&R[0]<w&&R[1]<h-52){dot(R,6,'#092536');dot(R,3.6,'white');label('Recorder',R[0]+8,R[1]+4,'white')}
  if(inside&&metres&&!close){
   const [x,y]=project(pos)
   g.beginPath();g.arc(x,y,8,0,Math.PI*2);g.strokeStyle='#ffd958';g.lineWidth=2;g.stroke()
  }
  const bar=[100000,50000,20000,10000,5000,2000,1000,500,200,100,50,20,10,5,2,1,.5].find(x=>x*px<85)||.25
  g.fillStyle='white';g.fillRect(11,h-61,bar*px,2)
  label(bar+' m at focus',11,h-67,'white')
  g.strokeStyle='#a5d7df';g.beginPath();g.moveTo(w-30,54);g.lineTo(w-30+13*Math.sin(yaw),54-13*Math.cos(yaw));g.stroke()
  label('N',w-30+21*Math.sin(yaw),58-21*Math.cos(yaw),'white','center')
  return !canvas.getContext('webgl2')?.isContextLost()
 }
}
