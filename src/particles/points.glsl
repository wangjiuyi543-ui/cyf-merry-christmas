precision mediump float;
uniform mediump float trace;
varying vec3 tint;varying float opacity,flare,isStar,beacon;varying mediump float spritePixels;
void main(){
  vec2 p=gl_PointCoord*2.-1.;float r=length(p);
  if(r>=1.)discard;
  if(trace<-.5){
    // Add only the light scattered by a bright fibre. The grain itself
    // was already resolved at native resolution in the first pass.
    float halo=exp(-7.*r*r)+.18*exp(-3.*r*r);
    vec2 q=abs(vec2(p.x+.18*p.y,p.y-.18*p.x));
    float glint=(exp(-95.*q.x)+exp(-95.*q.y))*exp(-3.3*r);
    float light=opacity*(halo+6.*flare*glint)*(1.-smoothstep(.74,1.,r));
    gl_FragColor=vec4(tint*light,1.);
    return;
  }
  // One framebuffer pixel of edge filtering, with a distinct core for larger grains.
  // Subpixel points keep their integrated soft profile to avoid flicker as they move.
  float edge=clamp(1./max(spritePixels,1.),.012,.46);
  float pin=1.-smoothstep(.355-edge,.355+edge,r);
  float core=mix(exp(-8.*r*r),pin,smoothstep(2.,5.,spritePixels));
  float glow=.13*exp(-4.8*r*r);
  float rays=pow(max(0.,1.-min(abs(p.x),abs(p.y))*14.),3.)*pow(1.-r,1.7);
  float a=mix(core+glow,.63*exp(-12.*r*r)+.92*rays+.12*exp(-3.*r*r),max(.52*flare,isStar));
  vec3 color=tint+.11*core+.12*isStar;
  if(beacon>.001){
    float rays2=(exp(-38.*abs(p.y))+exp(-42.*abs(p.x)))*exp(-2.6*r);
    float diagonal=exp(-22.*abs(abs(p.x)-abs(p.y)))*exp(-4.1*r);
    float bloom=.29*exp(-4.2*r*r)+.96*exp(-105.*r*r)+.87*rays2+.44*diagonal;
    color=mix(color,mix(tint,vec3(1.,.98,1.),exp(-48.*r*r)),beacon);
    a=mix(a,bloom,beacon);
  }
  gl_FragColor=vec4(color,(1.-smoothstep(.81,1.,r))*opacity*a);
}
