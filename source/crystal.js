/* Project the 27 blocks into a single canvas. Coordinates are in scene units,
   with positive Z towards the camera. The page never needs a GPU context. */
(() => {
  const canvas = document.getElementById('crystal');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const stage = canvas.parentElement, toggle = document.getElementById('motion');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const {sin, cos, PI} = Math, tau = 2 * PI;
  let seed = 4187;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const stars = Array.from({length:340}, () =>
    [(random() - .5) * 880, (random() - .5) * 438, random() ** 4, random() * tau]);
  const corners = Array.from({length:8}, (_, i) => [(i & 1) ? 1 : -1, (i & 2) ? 1 : -1, (i & 4) ? 1 : -1]);
  const sides = [[0,1,3,2],[5,4,6,7],[4,0,2,6],[1,5,7,3],[4,5,1,0],[2,3,7,6]];
  const blocks = [];
  for (let x=-1; x<=1; x++) for (let y=-1; y<=1; y++) for (let z=-1; z<=1; z++) blocks.push([x,y,z]);

  function rotation(yaw, pitch, roll) {
    const a=cos(yaw), b=sin(yaw), c=cos(pitch), d=sin(pitch), e=cos(roll), f=sin(roll);
    return ([x,y,z]) => {
      const u=a*x+b*z, v=a*z-b*x, w=c*y+d*v;
      return [u*e-w*f, u*f+w*e, c*v-d*y];
    };
  }
  function project([x,y,z]) {
    const k = 930 / (930-z);
    return [x*k, y*k];
  }
  function glow(x,y,r,color,alpha=1) {
    const grad=ctx.createRadialGradient(x,y,0,x,y,r);
    grad.addColorStop(0,color);
    grad.addColorStop(1,color+'00');
    ctx.globalAlpha=alpha;
    ctx.fillStyle=grad;
    ctx.fillRect(x-r,y-r,2*r,2*r);
    ctx.globalAlpha=1;
  }
  function sparkle(x,y,r,color) {
    glow(x,y,r*5,color,.65);
    ctx.fillStyle='#fff';
    ctx.beginPath();
    ctx.moveTo(x-r*2,y);
    for (const [u,v] of [[0,-r],[2*r,0],[0,r],[-2*r,0]]) ctx.quadraticCurveTo(x,y,x+u,y+v);
    ctx.fill();
  }

  // Daylight uses enamel tiles. The six colours follow the physical
  // orientation of each face through turns, including edge-on angles.
  const enamel = [
    ['#a1efff','#308bf4'],['#e3ff88','#a1f023'],['#a475ff','#5d26ed'],
    ['#ff9dda','#ed4fa5'],['#ffffff','#d2c2ff'],['#74e9ff','#1fa1f6']
  ];
  function plastic(pts,index,center) {
    const [a,b,c,d]=pts;
    const [hi,lo]=enamel[index];
    const ink='#1b1240';
    ctx.lineJoin='round';
    ctx.fillStyle=ink;
    ctx.lineWidth=4.5;
    ctx.strokeStyle=ink;
    ctx.fill();
    ctx.stroke();
    const paint=ctx.createLinearGradient(a[0],a[1],c[0],c[1]);
    paint.addColorStop(0,hi);
    paint.addColorStop(.87,lo);
    paint.addColorStop(1,hi);
    ctx.fillStyle=paint;
    ctx.fill();
    ctx.lineWidth=1.3;
    ctx.strokeStyle='#ffffff75';
    ctx.stroke();
    // A little four-point registration star on each centre tile.
    if(!center.badge) return;
    ctx.save();
    ctx.transform((b[0]-a[0])/2,(b[1]-a[1])/2,(d[0]-a[0])/2,(d[1]-a[1])/2,
      (a[0]+b[0]+c[0]+d[0])/4,(a[1]+b[1]+c[1]+d[1])/4);
    ctx.beginPath();ctx.moveTo(-.64,0);
    for (const [u,v] of [[0,-.72],[.64,0],[0,.72],[-.64,0]]) ctx.quadraticCurveTo(0,0,u,v);
    ctx.fillStyle=index===2 ? '#fdfbff' : ink;
    ctx.fill();ctx.restore();
  }

  // A face has a translucent body, a bevel and a narrow reflected strip.
  function cube(center, offsets, hue, time, small=false) {
    const vertices=offsets.map(([x,y,z])=>project([x+center[0],y+center[1],z+center[2]]));
    for (const face of sides) {
      const [a,b,c,d]=face.map(i=>vertices[i]);
      if ((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>=0) continue;
      const x=(a[0]+b[0]+c[0]+d[0])/4, y=(a[1]+b[1]+c[1]+d[1])/4;
      const top = y < project(center)[1]- (small ? 3 : 15);
      const light = top ? 14 : x < project(center)[0] ? 3 : -8;
      const h=hue + x*.20;
      const body=ctx.createLinearGradient(a[0],a[1],c[0],c[1]);
      const tint=(l,alpha)=>'hsla('+h+',100%,'+l+'%,'+alpha+')';
      body.addColorStop(0,tint(76+light,.98));
      body.addColorStop(.16,tint(54+light,.87));
      body.addColorStop(.61,tint(32+light,.90));
      body.addColorStop(.92,tint(54+light,.88));
      body.addColorStop(1,tint(82+light,.95));
      ctx.beginPath();
      const pts=[a,b,c,d];
      ctx.moveTo((a[0]+d[0])/2,(a[1]+d[1])/2);
      for(let i=0;i<4;i++) {
        const p=pts[i], q=pts[(i+1)%4];
        const prev=pts[(i+3)%4], k=.08;
        ctx.lineTo(p[0]+k*(prev[0]-p[0]),p[1]+k*(prev[1]-p[1]));
        ctx.quadraticCurveTo(p[0],p[1],p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1]));
      }
      ctx.closePath();
      if (day) {
        plastic(pts,sides.indexOf(face),center);
        continue;
      }
      ctx.fillStyle=body;
      ctx.fill();
      ctx.strokeStyle=tint(78,.63);
      ctx.lineWidth=small?1.6:4;
      ctx.stroke();
      const shine=ctx.createLinearGradient(b[0],b[1],d[0],d[1]);
      const band=.5+.32*sin(time*.82+x*.013+y*.006);
      shine.addColorStop(0,'#fff9');
      shine.addColorStop(.08,'#fff1');
      shine.addColorStop(band-.08,'#ffffff00');
      shine.addColorStop(band,top?'#ffffff60':'#ffffff2b');
      shine.addColorStop(band+.02,'#ffffff06');
      shine.addColorStop(1,'#92faff88');
      ctx.fillStyle=shine;
      ctx.fill();
      ctx.strokeStyle=top?'#ffffffeb':'#d7eaffbc';
      ctx.lineWidth=small ? .65 : 1.15;
      ctx.stroke();
    }
  }
  function orbit(rx,ry,angle,phase,front,color) {
    ctx.save();
    ctx.rotate(angle);
    const start = front ? 0 : PI;
    const streak=ctx.createLinearGradient(-rx,0,rx,0);
    streak.addColorStop(0,color+'c0');
    streak.addColorStop(.35,color+'26');
    streak.addColorStop(.72,color+'44');
    streak.addColorStop(1,color+'aa');
    ctx.beginPath();
    ctx.ellipse(0,0,rx,ry,0,start,start+PI);
    ctx.strokeStyle=day ? color : streak;
    ctx.lineWidth=day ? 1.65 : .85;
    ctx.stroke();
    for (let i=0;i<2;i++) {
      const t=phase+i*PI;
      if ((sin(t)>0)!==front) continue;
      const x=rx*cos(t), y=ry*sin(t);
      ctx.beginPath();
      ctx.ellipse(0,0,rx,ry,0,t-.58,t);
      const trail=ctx.createLinearGradient(rx*cos(t-.58),ry*sin(t-.58),x,y);
      trail.addColorStop(0,color+'00');
      trail.addColorStop(1,'white');
      ctx.strokeStyle=trail; ctx.lineWidth=1.6; ctx.stroke();
      if (day) {
        ctx.beginPath();ctx.arc(x,y,i?4:6,0,tau);ctx.fillStyle=color;ctx.fill();
        ctx.strokeStyle='#1b1240';ctx.lineWidth=1.5;ctx.stroke();
        continue;
      }
      glow(x,y,16,color);
      ctx.beginPath();ctx.arc(x,y,i?2:3.2,0,tau);ctx.fillStyle='white';ctx.fill();
    }
    ctx.restore();
  }

  let clock=0, last=0, raf=0, visible=false, paused=motion.matches;
  let yaw=0, pitch=0, velocity=0, drag=null, mx=0, my=0, dx=0, dy=0, spread=0;
  let day = true, travel = 0;
  canvas.addEventListener('scrub',e => { travel=e.detail; });
  function draw() {
    day=document.documentElement.dataset.theme!=='dark';
    const scale=Math.min(canvas.width/655,canvas.height/456);
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.setTransform(scale,0,0,scale,canvas.width/2,canvas.height/2);
    const t=clock;
    if(!day) for(const [x,y,r,phase] of stars) {
      const px=x+dx*14*r+sin(phase+t*.2)*6, py=y+dy*10*r+6*cos(t*.3+phase);
      ctx.globalAlpha=(.56+.38*sin(phase+t)) * Math.min(1,(215-Math.abs(y))/40);
      ctx.fillStyle=phase>3?'#c4b2ff':'#abddff';
      ctx.beginPath();ctx.arc(px,py,.44+r,0,tau);ctx.fill();
    }
    ctx.globalAlpha=1;
    ctx.translate(dx*8,-5+dy*9+sin(t*1.22)*5);
    if(!day) {
      glow(-60,1,206,'#354dff',.54);
      glow(70,0,202,'#8f37ff',.64);
    }
    function rings(front) {
      orbit(294,68,-.32+.045*sin(.33*t),t*.57+2.5+travel*5,front,day?'#673cda':'#9973ff');
      orbit(248,78,.41+.035*cos(.39*t),t*.41+.8+travel*5,front,day?'#7aa716':'#66cfff');
    }
    ctx.scale(1-.18*travel,1-.18*travel);
    rings(false);
    const turn=rotation(.75+.33*sin(t*.43)+yaw+dx*.17+travel*3.15, .53+pitch+dy*.15+travel*.62+.075*sin(t*.69),-.14+.075*sin(.5*t));
    // Turn the upper slice a quarter revolution, lifting it clear of the
    // other layers first. A completed turn returns an identical arrangement.
    const progress=Math.min(1,Math.max(0,(t%8-3.3)/1.9));
    const lift=sin(PI*progress)**2;
    const twist=rotation(PI/2*(Math.floor(t/8)+progress*progress*(3-2*progress)),0,0);
    const gap=(day?60:64)+2*sin(t*1.5)+spread*14+travel*44;
    const offsets=corners.map(v=>turn(v.map(i=>i*27.4)));
    const spun=corners.map(v=>turn(twist(v.map(i=>i*27.4))));
    const centers=blocks.map(v=>{
      const upper=v[1]===-1;
      const local=v.map(i=>i*gap);
      if (upper) local[1]-=lift*12;
      const center=turn(upper?twist(local):local);
      center.badge=v.filter(n=>n===0).length===2;
      center.offsets=upper?spun:offsets;
      return center;
    }).sort((a,b)=>a[2]-b[2]);
    for (const p of centers) {
      cube(p,p.offsets,236+p[0]*.15+p[1]*.065,t);
      if (!day && p[0] === 0 && p[1] === 0 && p[2] === 0) glow(0,0,133,'#cafaff',.94);
    }
    if(day) {
      rings(true);
      for(const [x,y,r] of [[-202,-99,12],[198,97,15],[232,-121,7],[-224,139,8]]) {
        ctx.save();ctx.translate(x,y+sin(t+x)*6);ctx.rotate(.18*sin(t));
        ctx.fillStyle='#1b1240';ctx.beginPath();ctx.moveTo(-r,0);
        for (const [u,v] of [[0,-r*1.4],[r,0],[0,r*1.4],[-r,0]]) ctx.quadraticCurveTo(0,0,u,v);
        ctx.fill();ctx.restore();
      }
      return;
    }
    ctx.globalCompositeOperation='lighter';
    for (const p of centers) {
      if(p[2]<54) continue;
      const [x,y]=project(p);
      glow(x*.73,y*.73,50,x<0?'#61eaff':'#ad6bff',.23);
    }
    glow(-23,-10,82,'#8cffff',.46);
    glow(26,10,74,'#f0baff',.45);
    ctx.globalCompositeOperation='source-over';
    for (const i of [0,3,5,6]) {
      const p=centers[26], s=p.offsets[i];
      const [x,y]=project(p.map((n,j)=>n+s[j]));
      sparkle(x,y,3+3*sin(t*2+i),'#a5eeff');
    }
    rings(true);
    for(const [x,y,size,h] of [[-218,-80,9,214],[182,-121,13,261],[220,84,8,185],[-179,124,12,253],[-274,18,4,258],[266,-34,5,217]]) {
      const spin=rotation(t*.48+x,.57,t*.17+y);
      const p=[x+cos(t*.47+y)*9,y+sin(t+x)*8,0];
      glow(p[0],p[1],size*3.2,'#9566ff',.38);
      cube(p,corners.map(v=>spin(v.map(n=>n*size))),h-x*.18,t,true);
    }
  }
  function frame(now) {
    raf=0;
    const dt=last ? Math.min(.05,(now-last)/1000) : 0;
    last=now;
    if(!paused) {
      clock+=dt;
      const smooth=1-Math.exp(-7*dt);
      dx+=(mx-dx)*smooth; dy+=(my-dy)*smooth;
      spread+=((drag?1:0)-spread)*smooth;
      if(!drag) { yaw+=velocity*dt; velocity*=Math.exp(-4*dt); }
    }
    draw();
    if(!paused && visible && !document.hidden) raf=requestAnimationFrame(frame);
  }
  function refresh() {
    cancelAnimationFrame(raf);
    last=0;
    if (visible && !document.hidden) raf=requestAnimationFrame(frame);
  }
  function resize() {
    const ratio=Math.min(2,window.devicePixelRatio);
    canvas.width=Math.round(canvas.clientWidth*ratio);
    canvas.height=Math.round(canvas.clientHeight*ratio);
    refresh();
  }
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;refresh()}).observe(stage);
  new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  document.addEventListener('visibilitychange',refresh);
  function setPaused(value) {
    paused=value;
    const label=paused?'Play animation':'Pause animation';
    toggle.setAttribute('aria-label',label);
    toggle.title=label;
    toggle.classList.toggle('paused',paused);
    if(paused) velocity=0;
    refresh();
  }
  setPaused(paused);
  toggle.addEventListener('click',()=>setPaused(!paused));
  motion.addEventListener('change', e=>setPaused(e.matches));
  canvas.onpointerdown=e=>{
    if(!e.isPrimary) return;
    canvas.setPointerCapture(e.pointerId);
    drag=e; velocity=0;
  };
  canvas.onpointermove=e=>{
    if(!e.isPrimary) return;
    if(drag) {
      const delta=(e.clientX-drag.clientX)*.009;
      yaw+=delta;
      pitch=Math.max(-1.6,Math.min(1.6,pitch+(e.clientY-drag.clientY)*.006));
      velocity=Math.max(-4,Math.min(4,1000*delta/Math.max(8,e.timeStamp-drag.timeStamp)));
      drag=e;
      if(paused) refresh();
    } else {
      mx=e.offsetX/canvas.clientWidth*2-1;
      my=e.offsetY/canvas.clientHeight*2-1;
    }
  };
  canvas.onlostpointercapture=()=>{drag=null};
  canvas.onpointerleave=()=>{mx=my=0};
})();
