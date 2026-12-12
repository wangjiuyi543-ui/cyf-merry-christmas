precision mediump float;
uniform mediump float trace;
varying vec3 tint;varying float opacity,flare,isStar,beacon;varying mediump float spritePixels;
void main(){
  vec2 p=gl_PointCoord*2.-1.;float r=length(p);
  if(r>=1.)discard;
  if(trace<-.5){
    // Add only the light scattered by a bright fibre. The grain itself
    // was already resolved at native resolution in the first pass.
    float halo=exp(-10.*r*r)+.17*exp(-3.*r*r);
    vec2 q=abs(vec2(p.x+.18*p.y,p.y-.18*p.x));
    float blade=min(89.,1.3*spritePixels);
    float glint=(exp(-blade*q.x)+exp(-blade*q.y))*exp(-4.1*r)+.42*exp(-r*r*105.);
    vec3 flareTint=mix(tint,vec3(.56,.78,1.),smoothstep(.10,.64,r)*.58);
    vec3 light=opacity*(tint*halo+flareTint*5.2*flare*glint)*(1.-smoothstep(.74,1.,r));
    gl_FragColor=vec4(light,1.);
    return;
  }
  // One framebuffer pixel of edge filtering, with a distinct core for larger grains.
  // Subpixel points keep their integrated soft profile to avoid flicker as they move.
  float edge=clamp(1./max(spritePixels,1.),.012,.46);
  float pin=1.-smoothstep(.246-edge,.246+edge,r);
  float core=mix(exp(-7.*r*r),pin,smoothstep(2.,5.,spritePixels));
  float glow=.24*exp(-4.95*r*r);
  float rays=exp(-min(abs(p.x),abs(p.y))*19.-2.85*r);
  float a=mix(core+glow,exp(-21.*r*r)+.84*rays+.18*exp(-3.*r*r),max(.74*flare,isStar));
  vec3 color=mix(tint,vec3(.99,.98,1.),.295*exp(-r*r*38.));
  // At macro magnification a grain resolves into a polished pearl with a
  // crescent reflection. Below eight pixels a filtered pin is more stable.
  if(spritePixels>8. && beacon<.01){
    float closeup=smoothstep(8.,24.,spritePixels);
    vec2 highlight=p+vec2(.087,.11);
    float enamel=exp(-dot(highlight,highlight)*253.);
    float crescent=exp(-abs(r-.202)*50.)*smoothstep(-.08,.3,p.x+p.y);
    vec3 pearl=color*(.90-.71*(p.x+p.y))+.55*enamel+vec3(.34,.44,.52)*crescent;
    color=mix(color,pearl,closeup*core);
  }
  if(beacon>.001){
    float rays2=(exp(-58.*abs(p.y))+exp(-49.*abs(p.x)))*exp(-2.44*r);
    float diagonal=exp(-48.*abs(abs(p.x)-abs(p.y)))*exp(-4.8*r);
    float bloom=.28*exp(-4.2*r*r)+1.1*exp(-126.*r*r)+1.16*rays2+.62*diagonal;
    color=mix(color,mix(tint,vec3(1.,.98,1.),exp(-48.*r*r)),beacon);
    a=mix(a,bloom,beacon);
  }
  gl_FragColor=vec4(color,(1.-smoothstep(.81,1.,r))*opacity*a);
}
