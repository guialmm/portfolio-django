// Hero "Topografia": curvas de nível de um campo de ruído (fbm com distorção de domínio),
// desenhadas num fragment shader escrito à mão. A cada 5 curvas, uma curva mestra na cor
// de destaque, mais forte perto do cursor.
//
// Desempenho e acessibilidade:
// - sem WebGL, não faz nada (o hero já tem fundo liso e o texto não depende do canvas);
// - com "reduzir movimento", desenha um único quadro estático;
// - só renderiza com o canvas visível e a aba em primeiro plano;
// - densidade de pixels limitada a 1,5.
(function () {
  const canvas = document.getElementById('topo');
  if (!canvas) return;
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
  if (!gl || !gl.getExtension('OES_standard_derivatives')) return;

  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const FRAG = [
    '#extension GL_OES_standard_derivatives : enable',
    'precision highp float;',
    'uniform vec2 r; uniform float t; uniform vec2 m;',
    'uniform vec3 bg; uniform vec3 ink; uniform vec3 acc;',
    // hash sem seno (Dave Hoskins): estável em GPU de celular, onde sin() perde precisão
    'float h(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}',
    'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);',
    '  return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}',
    'float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p=p*2.03+7.1;a*=.5;}return v;}',
    'float contour(float k,float wid){float g=abs(fract(k-.5)-.5)/fwidth(k);return 1.-min(g/wid,1.);}',
    'void main(){',
    '  vec2 uv=(gl_FragCoord.xy-.5*r)/r.y;',
    '  vec2 q=uv*2.2+vec2(t*.015,t*.01);',
    '  float d=length(uv-m);',
    '  float e=fbm(q+fbm(q*1.3+t*.02))+.35*exp(-d*d*6.);',
    '  float k=e*22.;',
    '  float minor=contour(k,1.);',
    '  float major=contour(k/5.,1.6);',
    '  vec3 col=mix(bg,ink,minor*.28);',
    '  col=mix(col,acc,major*(.3+.6*smoothstep(1.1,.05,d)));',
    '  gl_FragColor=vec4(col,1.);',
    '}',
  ].join('\n');

  function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
  }
  const vs = compile(gl.VERTEX_SHADER, VERT);
  const fs = compile(gl.FRAGMENT_SHADER, FRAG);
  if (!vs || !fs) return;
  const prog = gl.createProgram();
  gl.attachShader(prog, vs);
  gl.attachShader(prog, fs);
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
  gl.useProgram(prog);

  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

  const u = {};
  ['r', 't', 'm', 'bg', 'ink', 'acc'].forEach(function (name) { u[name] = gl.getUniformLocation(prog, name); });

  // Cores vêm do próprio <canvas> (data-bg, data-ink, data-accent), iguais aos tokens do base.css.
  // Não lemos as variáveis CSS aqui: num refresh com cache frio o CSS pode ainda não ter sido
  // aplicado quando este script roda, e var(--bg) viraria preto, deixando o shader todo preto.
  function hex(value, fallback) {
    const m = /^#([0-9a-f]{6})$/i.exec(value || '') || /^#([0-9a-f]{6})$/i.exec(fallback);
    const n = parseInt(m[1], 16);
    return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255];
  }
  gl.uniform3fv(u.bg, hex(canvas.dataset.bg, '#1C1714'));
  gl.uniform3fv(u.ink, hex(canvas.dataset.ink, '#ADA49A'));
  gl.uniform3fv(u.acc, hex(canvas.dataset.accent, '#D9774F'));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(canvas.clientWidth * dpr);
    canvas.height = Math.round(canvas.clientHeight * dpr);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform2f(u.r, canvas.width, canvas.height);
  }

  let mx = 0.35, my = 0.1, tx = mx, ty = my;
  let onScreen = true, raf = 0;
  const t0 = performance.now();

  function draw(now) {
    mx += (tx - mx) * 0.04;
    my += (ty - my) * 0.04;
    gl.uniform1f(u.t, still ? 0 : (now - t0) / 1000);
    gl.uniform2f(u.m, mx, my);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function loop(now) {
    raf = 0;
    if (!onScreen || document.hidden) return;
    draw(now);
    raf = requestAnimationFrame(loop);
  }
  function start() { if (!still && !raf) raf = requestAnimationFrame(loop); }

  resize();
  draw(performance.now());
  // Remede sempre que o tamanho do canvas mudar, não só a janela: se o CSS chegar depois
  // deste script, o canvas muda de tamanho sem disparar 'resize' e o desenho ficaria esticado.
  const onResize = function () { resize(); if (still) draw(performance.now()); };
  if ('ResizeObserver' in window) new ResizeObserver(onResize).observe(canvas);
  else window.addEventListener('resize', onResize);
  if (still) return;

  // Só mouse move o foco. No toque, cada rolagem dispararia pointermove e o foco pularia para o dedo.
  if (window.matchMedia('(pointer: fine)').matches) window.addEventListener('pointermove', function (e) {
    const s = window.innerHeight;
    tx = (e.clientX - window.innerWidth / 2) / s;
    ty = -(e.clientY - window.innerHeight / 2) / s;
  }, { passive: true });
  new IntersectionObserver(function (entries) {
    onScreen = entries[0].isIntersecting;
    if (onScreen) start();
  }).observe(canvas);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) start(); });
  start();
})();
