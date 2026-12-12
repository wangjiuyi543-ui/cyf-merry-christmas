// Each sampler produces a position, luminosity, point diameter and flare amount.
// The scatter positions and colour variation are shared by all four samples.
const treeForms=(()=>{
const tau = Math.PI * 2;
function generator(seed) {
  return () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
}
function orbit(r, a, y) { return [r * Math.cos(a), y, r * Math.sin(a)]; }
function fuzz(rand) { return rand() + rand() + rand() - 1.5; }

function ribbon(rand) {
  const t = (.008 + .992*rand())**1.28;
  const a = .6+tau*(4.22*t+.17*t*t), envelope = (1-t)**.78;
  const r = .035 + 1.67*envelope;
  const u = rand(), v = u<.25 ? -1+.035*fuzz(rand) : u<.44 ? 1+.035*fuzz(rand) : 2*rand()-1;
  const twist = 1.24+.72*Math.sin(a*.81+.4);
  const width = ((.31+.13*Math.sin(a+1))*Math.sqrt(envelope)+.035)*(.025+.975*smooth(t/.11));
  const radial = r + width*v*Math.cos(twist)+.012*fuzz(rand);
  const y = .43+5.08*t + width*v*Math.sin(twist) - .17*Math.sin(a)*envelope + .010*fuzz(rand);
  const p = orbit(radial, a+.032*v, y);
  const selvage = Math.abs(v)>.95;
  const thread = (.5+.5*Math.cos(v*32+a*.8))**6;
  return [...p, selvage?.93:.33+.41*thread, selvage?1.03:.81, selvage && rand()<.019?1:0];
}

function veil(rand) {
  const layer = Math.floor(6*rand()), sheet = layer%3, inner = layer>=3;
  const filament = Math.floor(77*rand());
  const u = (filament+.40*fuzz(rand))/76, t = rand()**1.20;
  const foot = sheet*tau/3 + .32 + (inner?tau/6:0), bend = Math.sin(t*Math.PI);
  const outer = Math.pow(1-t,.77);
  const pleat = Math.sin(tau*(u*2.1+.21*t)+sheet*.7);
  const theta = foot + (u-.5)*1.55 + (inner?.52:1.10)*t + .51*bend*Math.sin(sheet+u*2);
  const hem = .32 + .43*(.5+.5*Math.cos(tau*u+sheet)) + .24*(.5+.5*pleat);
  const r = (.93+.86*u +.15*pleat)*outer*(inner?.83:1) + .025*fuzz(rand);
  const y = (hem+(inner?.27:0))*(1-t)+5.5*t+.14*bend*Math.sin(2*theta+sheet)+.017*fuzz(rand);
  const p = orbit(r,theta,y);
  p[0] += .44*Math.sin(t*4.6)*bend;
  p[2] += .19*Math.sin(t*4.4-.8)*bend;
  const highlight = (.5+.5*pleat)**5, ray = (filament%9===0)?1:0;
  return [...p,.18+.49*highlight+.24*ray+.18*(1-t),.73+.45*highlight+.21*ray,rand()<.009?1:0];
}

function makeStarMap() {
  const rand=generator(76214), nodes=[], rings=[], edges=[], faces=[];
  const rows=[8,8,7,6,5,4,1];
  for(let i=0;i<rows.length;i++){
    const row=[], n=rows[i], t=i/(rows.length-1);
    for(let j=0;j<n;j++){
      const a=tau*(j+.26*(i%2)+.15*(rand()-.5))/n+i*.30+.29;
      const r=(1.66+.30*rand())*(1-t)**.82;
      const p=orbit(r,a,.56+4.94*t+(i===rows.length-1?0:(rand()-.5)*.51));
      row.push(nodes.length);nodes.push(p);
    }
    rings.push(row);
  }
  const pairs=new Set();
  function edge(a,b){
    if(a===b)return;
    const key=Math.min(a,b)+'/'+Math.max(a,b);
    if(pairs.has(key))return;
    pairs.add(key);edges.push([nodes[a],nodes[b]]);
  }
  for(let i=0;i<rings.length-1;i++){
    const row=rings[i], upper=rings[i+1];
    for(let j=0;j<row.length;j++){
      const a=row[j], b=row[(j+1)%row.length];
      const top=upper[Math.floor(j*upper.length/row.length)];
      if(i===0 || (i+j)%4!==0)edge(a,b);
      edge(a,top);
      if((j+i)%3!==0){edge(b,top);faces.push([nodes[a],nodes[b],nodes[top]]);}
    }
  }
  return {nodes,edges,faces};
}
const map=makeStarMap();
function constellation(rand) {
  const zone=rand(), node=zone<.14,facet=zone>.81;
  let p;
  if(node){p=map.nodes[Math.floor(rand()*map.nodes.length)].slice();}
  else if(facet){
    const [a,b,c]=map.faces[Math.floor(rand()*map.faces.length)];
    const x=Math.sqrt(rand());
    p=along(a,along(b,c,rand()),x);
  }else{
    const [a,b]=map.edges[Math.floor(rand()*map.edges.length)];
    p=along(a,b,rand());
  }
  const jitter=node?.024:facet?.039:.005;
  for(let k=0;k<3;k++)p[k]+=jitter*fuzz(rand);
  return [...p, node?.88:facet?.29:.46, node?1.16:facet?.62:.62, node && rand()<.025?1:0];
}

// A five-orbit mobile. Tilt each ellipse about its own horizontal axis and thread
// a rising chain of seven small star clusters through the open space between them.
function starlitOrbits(rand) {
  const segment=rand();
  const angle=tau*rand();
  if(segment<.74){
    // Sampling in proportion to orbital circumference keeps the fine lower orbits readable.
    const level=Math.min(4,Math.floor(5*(1-Math.sqrt(rand()))));
    const height=level/4, radius=1.87-1.38*height;
    const x=radius*Math.cos(angle), z=.83*radius*Math.sin(angle);
    const tilt=(level%2===0?1:-1)*(.27+.07*height);
    const azimuth=level*2.40, thickness=.008+.009*rand();
    const depth=z*Math.cos(tilt);
    const px=x*Math.cos(azimuth)-depth*Math.sin(azimuth)+thickness*fuzz(rand);
    const py=.84+level*.94+z*Math.sin(tilt)+thickness*fuzz(rand);
    const pz=x*Math.sin(azimuth)+depth*Math.cos(azimuth)+thickness*fuzz(rand);
    const echo=Math.sin(angle*3+level);
    if(rand()<.19){
      const radiusScale=1.083+.012*echo;
      return [px*radiusScale,py+.085*echo,pz*radiusScale,.48,.51,0];
    }
    const shine=(.5+.5*Math.cos(angle-azimuth))**5;
    return [px,py,pz,.55+.30*shine,.62+.23*shine,rand()<.011?1:0];
  }
  const knot=segment>.92;
  const t=knot?(1+Math.floor(7*rand()))/8:rand();
  const azimuth=tau*(1.45*t+.12), radius=1.22*(1-t)**.86;
  const p=orbit(radius,azimuth,.58+4.93*t);
  const spread=knot?.031:.013;
  for(let axis=0;axis<3;axis++)p[axis]+=spread*fuzz(rand);
  return [...p,knot?.95:.39,knot?1.05:.59,knot&&rand()<.027?1:0];
}
const options=[
  {id:'A',name:'星尘缎带', text:'四圈多的缎带紧密盘绕到树尖。', seed:87322,count:14200,sample:ribbon},
  {id:'B',name:'极光帷幕', text:'内外六片轻纱交错垂落。', seed:87323,count:18000,sample:veil},
  {id:'C',name:'冬夜星图', text:'亮星牵起稀疏的三角面，勾出树的轮廓。', seed:87324,count:11700,sample:constellation},
  {id:'D',name:'星涟', text:'五道倾斜的星环之间，一串细小的星光盘旋向上。', seed:194117,count:15400,sample:starlitOrbits,beacon:3}
];
const colors=[
  ['灰雾紫','Misty Purple','#B09CC3'],['薰衣草紫','Lavender','#E6E6FA'],['蓟紫','Thistle','#D8BFD8'],
  ['长春花紫','Periwinkle','#CCCCFF'],['丁香紫','Lilac','#C8A2C8'],['浅梅紫','Plum','#DDA0DD'],
  ['紫罗兰','Violet','#EE82EE'],['兰花紫','Orchid','#DA70D6'],['中兰花紫','MediumOrchid','#BA55D3'],
  ['中紫色','MediumPurple','#9370DB'],['蓝紫色','BlueViolet','#8A2BE2'],['深紫罗兰','DarkViolet','#9400D3'],
  ['丽贝卡紫','RebeccaPurple','#663399'],['标准紫','Purple','#800080'],['靛紫色','Indigo','#4B0082']
].map(([name,english,hex])=>({name,english,hex,rgb:[1,3,5].map(at=>parseInt(hex.slice(at,at+2),16)/255)}));
// Uniformly expanding the three axes requires a cubic increase in the number of
// points to retain the original number per unit volume. Lift the centre enough
// to give the lowest particles clearance above the snow.
const cloudScale=1.15, baseCount=Math.max(...options.map(o=>o.count));
const count=Math.round(baseCount*cloudScale**3), seconds=2.70;
const cloudWidth=aspect=>mix(.77,1,smooth((aspect-.48)/.55));
// Rows are x, y, z, grain phase and grain size. The same ID also owns its tree seat.
function makeCloud(needles,lamps,star,onBirth){
  const cloud=new Float32Array(count*5), rand=generator(0x5d2ec416);
  for(let i=0;i<count;i++){
    const phase=rand(),size=rand(),warm=rand()<.055,cap=rand()<.012;
    const anchors=warm?lamps:needles, source=cap?star:anchors[Math.floor(rand()*anchors.length)];
    const angle=Math.atan2(source[2],source[0])+(rand()-.5)*3.6;
    const v=2*rand()-1,r=Math.cbrt(rand())*(.64+.48*rand()),h=r*Math.sqrt(1-v*v);
    const band=3*angle+2.1*v,width=h*(2.74+.41*Math.cos(band));
    cloud.set([cloudScale*(width*Math.cos(angle)+.24*v),cloudScale*(2.78+(2.35*r*v+.44*h*Math.sin(band)))+.06,
      cloudScale*width*Math.sin(angle),phase,size],i*5);
    if(onBirth)onBirth(i,source,warm||cap);
  }
  return cloud;
}
function sampleSites(index){
  const form=options[index], rand=generator(form.seed), sites=new Float32Array(count*7);
  // Distribute the original luminosity among all the arriving points, including the finer dust.
  const fineWeight=.22, originalWeight=1-fineWeight*(count-form.count)/(form.count-1);
  for(let i=0;i<count;i++){
    const beacon=i===form.count-1;
    const p=beacon?[0,5.71,0,1,1.1,form.beacon||2]:form.sample(rand,i%form.count);
    sites.set(p,i*7);
    sites[i*7+6]=beacon?1:i<form.count?originalWeight:fineWeight;
  }
  return sites;
}
function unpack(encoded){
  const raw=atob(encoded),bytes=new Uint8Array(raw.length);
  for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
  return bytes.buffer;
}
let seatMaps;
function geometry(index){
  if(!seatMaps){
    const Index=count<=65536?Uint16Array:Uint32Array;
    seatMaps=new Index(unpack('/* PARTICLE_SEAT_MAPS */'));
  }
  const sites=sampleSites(index), assigned=new Float32Array(sites.length), offset=index*count;
  for(let i=0;i<count;i++){
    const source=seatMaps[offset+i]*7, dest=i*7;
    for(let j=0;j<7;j++)assigned[dest+j]=sites[source+j];
  }
  return assigned;
}
// A full trip takes exactly the story's departure time. A reversal briefly carries
// the current velocity into the new direction without restarting at an endpoint.
function motion(){
  return {
    value:0,target:0,velocity:0,start:0,age:0,duration:0,carry:0,
    reset(value=0){this.value=this.target=this.start=value;this.velocity=this.age=this.duration=this.carry=0;},
    aim(target){
      if(target===this.target)return;
      const delta=target-this.value;
      if(Math.abs(delta)<1e-8){this.reset(target);return;}
      this.start=this.value;this.target=target;this.age=0;this.duration=Math.abs(delta)*seconds;
      this.carry=this.value>0 && this.value<1?this.velocity-Math.sign(delta)/seconds:0;
    },
    advance(dt,instant){
      if(instant || this.age+dt>=this.duration-1e-8){this.reset(this.target);return;}
      this.age+=dt;
      const rate=Math.sign(this.target-this.start)/seconds, easeTime=Math.min(.19,this.duration*.5);
      const a=clamp(this.age/easeTime,0,1), tail=1-a;
      this.value=clamp(this.start+rate*this.age+this.carry*this.age*tail**3,0,1);
      this.velocity=rate+this.carry*tail*tail*(1-4*a);
    }
  };
}
// A few identifiable grains leave short exposure trails at past positions on their own curve.
function drawTrails(gl,u,gather,rate){
  if(Math.abs(rate)<.001 || gather<=0 || gather>=1)return;
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE,gl.ZERO,gl.ONE);
  for(let i=6;i>=1;i--){
    gl.uniform1f(u.gather,clamp(gather-rate*i*.013,0,1));
    gl.uniform1f(u.trace,.42*(1-i/8)*Math.min(1,Math.abs(rate)*seconds));
    gl.drawArrays(gl.POINTS,0,850);
  }
  gl.uniform1f(u.trace,0);gl.uniform1f(u.gather,gather);
}
return {options,colors,count,baseCount,seconds,cloudWidth,makeCloud,sampleSites,unpack,geometry,motion,drawTrails};
})();
