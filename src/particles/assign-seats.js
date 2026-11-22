// Build-time one-to-one assignment for the four procedural trees.
const directions=[[.43,.82,.38],[-.68,.25,.66],[.42,-.35,.85],[.88,.14,-.45]];
function projectedOrder(points,stride,axis){
  const count=points.length/stride;
  const projection=new Float32Array(count),ids=Array.from({length:count},(_,i)=>i);
  for(let i=0;i<count;i++){
    const j=i*stride;projection[i]=axis[0]*points[j]+axis[1]*points[j+1]+axis[2]*points[j+2];
  }
  return ids.sort((a,b)=>projection[a]-projection[b]);
}
function prepareCloud(cloud){
  const count=cloud.length/5, guide=new Float32Array(3*count);
  for(let i=0;i<count;i++){
    const j=i*5,x=cloud[j],y=cloud[j+1],z=cloud[j+2];
    const angle=.64*Math.sin(1.26*y+.34*x-.25*z)+.24*(cloud[j+3]-.5);
    const c=Math.cos(angle),s=Math.sin(angle);
    guide[i*3]=c*x-s*z;guide[i*3+1]=y;guide[i*3+2]=s*x+c*z;
  }
  return {guide,orders:directions.map(axis=>projectedOrder(guide,3,axis))};
}
// Each accepted exchange reduces the sum of squared distances to the gently
// twisted guide positions. The permutation gives every grain its own seat.
function matchSites(sites,{guide,orders}){
  const count=sites.length/7, seats=projectedOrder(sites,7,directions[0]), match=new Uint32Array(count);
  let seed=62237;
  for(let i=0;i<count;i++)match[orders[0][i]]=seats[i];
  for(let pass=0;pass<32;pass++){
    const order=orders[pass%directions.length], range=pass<6?count:pass<18?2100:480;
    for(let k=0;k<count;k++){
      const lo=Math.max(0,k-range),hi=Math.min(count,k+range+1);
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      const i=order[k],j=order[lo+Math.floor(seed/4294967296*(hi-lo))],a=match[i],b=match[j];
      const p=i*3,q=j*3,u=a*7,v=b*7;
      const dot=(guide[p]-guide[q])*(sites[u]-sites[v])+(guide[p+1]-guide[q+1])*(sites[u+1]-sites[v+1])
        +(guide[p+2]-guide[q+2])*(sites[u+2]-sites[v+2]);
      if(dot<0){match[i]=b;match[j]=a;}
    }
  }
  return match;
}
function assignSeatMaps(forms,cloud){
  const transport=prepareCloud(cloud), Index=forms.count<=65536?Uint16Array:Uint32Array;
  const maps=new Index(forms.count*forms.options.length);
  forms.options.forEach((_,i)=>maps.set(matchSites(forms.sampleSites(i),transport),i*forms.count));
  return maps;
}
