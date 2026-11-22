uniform mediump vec3 particleColor;
// Remap the authored mist-purple midtone while preserving its shadows and silver highlights.
vec3 dyeParticle(vec3 original){
  const vec3 mist=vec3(176.,156.,195.)/255.;
  vec3 dark=particleColor*original/mist;
  vec3 light=particleColor+(1.-particleColor)*(original-mist)/(1.-mist);
  return mix(dark,light,step(mist,original));
}
// Return the position on one grain's persistent cloud-to-seat path. Both controls
// and timing live in world space, so orbiting the camera reveals the paths in depth.
vec3 flight(vec3 cloudPos,vec3 seat,vec2 grain,float clock,out float joined,out float moving){
  moving=0.;
  if(clock<=0.){joined=0.;return cloudPos;}
  if(clock>=1.){joined=1.;return seat;}
  vec3 span=seat-cloudPos;
  float reach=length(span), reachRatio=clamp(reach/3.3,0.,1.);
  float start=.19*smoothstep(.10,.94,.64*reachRatio+.36*grain.x);
  float end=.64+.36*smoothstep(.15,.80,.64*reachRatio+.43*grain.y);
  float u=clamp((clock-start)/(end-start),0.,1.);
  float s=u*u*(3.-2.*u), t=1.-s;
  joined=s;
  // Follow the local winding direction, then steer into the target from its flank.
  vec2 radial=seat.xz+.19*cloudPos.xz;
  vec2 side=vec2(-radial.y,radial.x)/max(.12,length(radial));
  float lane=sin(1.24*seat.y+1.75*side.x-.83*side.y);
  float bend=min(1.28,.64*reach), fan=.20*(2.*grain.x-1.);
  vec3 sideways=vec3(side.x,0.,side.y);
  vec3 c1=cloudPos+.22*span+bend*(sideways*(.92*lane+fan)+vec3(0.,.30+.35*grain.y,0.));
  vec3 c2=seat-.13*span-bend*(sideways*(.64*lane-fan)+vec3(0.,.23*(grain.y-.35),0.));
  c1.y=max(.11,c1.y);c2.y=max(.11,c2.y);
  vec3 tangent=3.*(t*t*(c1-cloudPos)+2.*s*t*(c2-c1)+s*s*(seat-c2));
  moving=smoothstep(.55,2.85,length(tangent)*6.*u*(1.-u)/(end-start));
  return t*t*t*cloudPos+3.*t*t*s*c1+3.*t*s*s*c2+s*s*s*seat;
}
vec3 cloudDrift(vec3 rest,float phase,float time){
  return vec3(sin(time*.63+phase+rest.y),cos(time*.49+phase),sin(time*.48+phase+rest.x))*.065;
}
vec3 seatDrift(vec3 rest,float phase,float time){
  return vec3(sin(.6*time+phase+rest.y),cos(.47*time+phase),sin(.49*time+phase+rest.x))*.008;
}
