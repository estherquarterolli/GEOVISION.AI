/* GeoVision · Quiz do totem — 100% offline, sem dependências */
'use strict';

/* =====================================================================
   CONFIGURAÇÃO (ajuste aqui)
   ===================================================================== */
const CONFIG = {
  perguntasPorRodada: 4,
  ociosoSegundos: 90,        // volta ao início se ninguém tocar na tela
  retornoPremioSegundos: 30, // tela do prêmio volta ao início sozinha

  // Peso-base de cada brinde (quanto maior, mais fácil de sair).
  // Garrafa ≈ 21%, chaveiro ≈ 79% numa rodada média (sem brinde "difícil" nesta edição).
  pesos: { garrafa: 20, chaveiro: 76 },

  // Ajuste por dificuldade escolhida (só mexe na garrafa).
  multDificuldade: { facil: 0.6, medio: 1.0, dificil: 1.5 },
  // Ajuste pelo desempenho: 0 acertos = 0.7 ... 4 acertos = 1.1
  multAcerto: (acertos) => 0.7 + 0.1 * acertos,

  // Estoque inicial de cada brinde (null = ilimitado). Reduz a cada sorteio; use o botão Reset do painel para repor.
  // Quando acaba, o brinde sai do sorteio automaticamente.
  estoque: { garrafa: 10, chaveiro: 15 },
};

const PREMIOS = {
  garrafa:  { nome: 'Garrafa dobrável', icone: '#i-garrafa',  cor: '#f2811d', rotulo: 'GARRAFA' },
  chaveiro: { nome: 'Chaveiro globo',   icone: '#i-chaveiro', cor: '#0e5c82', rotulo: 'CHAVEIRO' },
};
// Ordem visual da roleta (3 fatias de cada → parece justa, o sorteio é que decide)
const FATIAS = ['chaveiro', 'garrafa', 'chaveiro', 'garrafa', 'chaveiro', 'garrafa'];

/* =====================================================================
   PERGUNTAS  (q = pergunta, o = opções, c = índice correto, e = explicação)
   ===================================================================== */
const PERGUNTAS = window.PERGUNTAS_DATA;

const NOMES_DIF = { facil: 'Fácil', medio: 'Médio', dificil: 'Difícil' };

/* =====================================================================
   UTILIDADES
   ===================================================================== */
const $ = (s) => document.querySelector(s);
const rnd = () => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] / 4294967296; };
const embaralhar = (arr) => { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

const store = {
  get(k, d) { try { const v = localStorage.getItem('gv_' + k); return v ? JSON.parse(v) : d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem('gv_' + k, JSON.stringify(v)); } catch {} },
};

/* ---- escala do palco 1080x1920 para qualquer tela ---- */
const stage = $('#stage');
function ajustar() {
  const s = Math.min(innerWidth / 1080, innerHeight / 1920);
  stage.style.transform = `translate(-50%, -50%) scale(${s})`;
}
addEventListener('resize', ajustar); ajustar();
addEventListener('contextmenu', (e) => e.preventDefault());

/* ---- fundo: curvas de nível (inspirado no logo) ---- */
(function desenharFundo() {
  const svg = $('#bg'); let html = '';
  const blob = (cx, cy, r0, k) => {
    let d = '';
    for (let i = 0; i <= 72; i++) {
      const t = (i / 72) * Math.PI * 2;
      const r = r0 * (1 + 0.14 * Math.sin(3 * t + k * 0.5) + 0.07 * Math.sin(5 * t + 1 + k * 0.3));
      d += (i ? 'L' : 'M') + (cx + r * Math.cos(t) * 1.25).toFixed(1) + ' ' + (cy + r * Math.sin(t)).toFixed(1);
    }
    return d + 'Z';
  };
  [[120, 260, 0], [980, 1680, 3]].forEach(([cx, cy, off]) => {
    for (let k = 0; k < 11; k++) {
      html += `<path d="${blob(cx, cy, 90 + k * 62, k + off)}" fill="none" stroke="${k % 3 === 0 ? '#f2811d' : '#ffffff'}" stroke-opacity="${k % 3 === 0 ? 0.16 : 0.06}" stroke-width="${k % 3 === 0 ? 5 : 3}"/>`;
    }
  });
  svg.innerHTML = html;
})();

/* ---- fitas coloridas na capa (remetem ao Jovens Cientistas Cariocas) ---- */
(function desenharFitas() {
  const cores = ['#5b52c9', '#f77ac4', '#ffa400', '#d43f0a', '#00c4a0'];
  const faixa = (d, dy) => cores.map((c, k) => `<path d="${d}" transform="translate(0 ${k * dy})" fill="none" stroke="${c}" stroke-width="20" stroke-linecap="round"/>`).join('');
  $('#ribbons-home').innerHTML =
    faixa('M-120 -20 C 160 -100, 330 40, 640 -20 S 980 -100, 1220 -30', 22) +
    faixa('M-120 1560 C 200 1420, 420 1760, 700 1560 S 1000 1400, 1220 1520', 30);
})();

/* =====================================================================
   NAVEGAÇÃO / OCIOSIDADE
   ===================================================================== */
let telaAtual = 'home', timerOcioso = null, timerPremio = null, girando = false;

function ir(nome) {
  document.querySelectorAll('.screen').forEach((s) => s.classList.remove('active'));
  $('#s-' + nome).classList.add('active');
  telaAtual = nome;
  clearInterval(timerPremio);
  reiniciarOcioso();
}
function reiniciarOcioso() {
  clearTimeout(timerOcioso);
  if (telaAtual === 'home') return;
  timerOcioso = setTimeout(() => { if (!girando && telaAtual !== 'prize') reiniciar(); }, CONFIG.ociosoSegundos * 1000);
}
addEventListener('pointerdown', reiniciarOcioso);

function reiniciar() {
  girando = false;
  resetarRoleta();
  ir('home');
}

document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => ir(b.dataset.go)));

/* =====================================================================
   QUIZ
   ===================================================================== */
const estado = { dif: 'facil', perguntas: [], i: 0, acertos: 0 };

document.querySelectorAll('[data-diff]').forEach((b) => b.addEventListener('click', () => iniciarQuiz(b.dataset.diff)));

/* Baralho sem repetição: só repete perguntas depois de usar todas do nível */
function sortearPerguntas(dif) {
  const n = CONFIG.perguntasPorRodada, total = PERGUNTAS[dif].length;
  let baralho = store.get('baralho_' + dif, []).filter((i) => i < total);
  if (baralho.length < n) {
    const novo = embaralhar([...Array(total).keys()]).filter((i) => !baralho.includes(i));
    baralho = baralho.concat(novo);
  }
  const ids = baralho.splice(0, n);
  store.set('baralho_' + dif, baralho);
  return embaralhar(ids).map((i) => PERGUNTAS[dif][i]);
}

function iniciarQuiz(dif) {
  estado.dif = dif; estado.i = 0; estado.acertos = 0;
  estado.perguntas = sortearPerguntas(dif);
  const chip = $('#q-diff'); chip.textContent = NOMES_DIF[dif]; chip.className = 'chip ' + dif;
  ir('quiz'); mostrarPergunta();
}

function mostrarPergunta() {
  const p = estado.perguntas[estado.i];
  $('#q-count').textContent = `Pergunta ${estado.i + 1} de ${estado.perguntas.length}`;
  $('#q-bar').style.width = ((estado.i + 1) / estado.perguntas.length * 100) + '%';
  $('#q-text').textContent = p.q;
  $('#feedback').hidden = true;
  const box = $('#answers'); box.classList.remove('locked'); box.innerHTML = '';
  embaralhar(p.o.map((txt, idx) => ({ txt, idx }))).forEach((op, n) => {
    const b = document.createElement('button');
    b.className = 'ans'; b.dataset.idx = op.idx;
    b.innerHTML = `<span class="letter">${'ABCD'[n]}</span><span>${op.txt}</span>`;
    b.addEventListener('click', () => responder(op.idx));
    box.appendChild(b);
  });
}

function responder(idx) {
  const p = estado.perguntas[estado.i], ok = idx === p.c;
  if (ok) estado.acertos++;
  const box = $('#answers'); box.classList.add('locked');
  box.querySelectorAll('.ans').forEach((b) => {
    const i = Number(b.dataset.idx);
    if (i === p.c) b.classList.add('correct');
    else if (i === idx) b.classList.add('wrong');
    else b.classList.add('dim');
  });
  $('#fb-head').className = 'fb-head ' + (ok ? 'ok' : 'no');
  $('#fb-head').textContent = ok ? '✔ Isso mesmo!' : '✖ Não foi dessa vez';
  $('#fb-text').textContent = p.e;
  $('#btn-next').textContent = estado.i === estado.perguntas.length - 1 ? 'Ver resultado →' : 'Próxima pergunta →';
  $('#feedback').hidden = false;
}

$('#btn-next').addEventListener('click', () => {
  if (estado.i < estado.perguntas.length - 1) { estado.i++; mostrarPergunta(); } else mostrarResultado();
});

function mostrarResultado() {
  const a = estado.acertos;
  $('#score-num').textContent = Math.round(a / estado.perguntas.length * 100) + '%';
  const msgs = {
    4: ['Perfeito! 🏆', 'Você domina o assunto. Agora é hora de testar a sorte!'],
    3: ['Muito bem!', 'Você já sabe como agir diante de uma rachadura.'],
    2: ['Quase lá!', 'Metade do caminho: agora você sabe um pouco mais sobre rachaduras.'],
    1: ['Você aprendeu algo novo!', 'Conhecimento salva vidas. Vamos girar a roleta?'],
    0: ['Você aprendeu algo novo!', 'Conhecimento salva vidas. Vamos girar a roleta?'],
  };
  $('#result-title').textContent = msgs[a][0];
  $('#result-msg').textContent = msgs[a][1];
  ir('result');
  confete();
}

/* =====================================================================
   SORTEIO PONDERADO
   ===================================================================== */
function contagens() { return store.get('contagem', { garrafa: 0, chaveiro: 0 }); }

function sortearPremio(dif, acertos) {
  const usados = contagens();
  const m = CONFIG.multDificuldade[dif] * CONFIG.multAcerto(acertos);
  const pesos = {
    garrafa: CONFIG.pesos.garrafa * m,
    chaveiro: CONFIG.pesos.chaveiro,
  };
  // remove brindes sem estoque
  Object.keys(pesos).forEach((k) => {
    const lim = CONFIG.estoque[k];
    if (lim !== null && usados[k] >= lim) pesos[k] = 0;
  });
  let total = Object.values(pesos).reduce((a, b) => a + b, 0);
  if (total === 0) return null; // tudo esgotado
  let r = rnd() * total;
  for (const k of Object.keys(pesos)) { if ((r -= pesos[k]) < 0) return k; }
  return null;
}

/* =====================================================================
   ROLETA
   ===================================================================== */
const wheel = $('#wheel');
let rotacao = 0, premioSorteado = null;

(function montarRoleta() {
  const n = FATIAS.length, ang = 360 / n, R = 380, C = 400;
  const pt = (deg, r) => [C + r * Math.sin(deg * Math.PI / 180), C - r * Math.cos(deg * Math.PI / 180)];
  let h = `<circle cx="${C}" cy="${C}" r="396" fill="#fff"/>`;
  FATIAS.forEach((key, i) => {
    const a0 = i * ang, a1 = (i + 1) * ang, p0 = pt(a0, R), p1 = pt(a1, R), mid = a0 + ang / 2;
    h += `<path d="M${C} ${C}L${p0[0].toFixed(1)} ${p0[1].toFixed(1)}A${R} ${R} 0 0 1 ${p1[0].toFixed(1)} ${p1[1].toFixed(1)}Z" fill="${PREMIOS[key].cor}" stroke="#fff" stroke-width="5"/>`;
    h += `<g transform="rotate(${mid} ${C} ${C})">
            <circle cx="${C}" cy="${C - 215}" r="72" fill="#fff"/>
            <use href="${PREMIOS[key].icone}" x="${C - 54}" y="${C - 269}" width="108" height="108"/>
            <text x="${C}" y="${C - 310}" text-anchor="middle" font-size="42" font-weight="800" fill="#fff" font-family="Segoe UI, Arial, sans-serif" letter-spacing="2">${PREMIOS[key].rotulo}</text>
          </g>`;
  });
  for (let i = 0; i < 24; i++) { const p = pt(i * 15, 388); h += `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="5" fill="${i % 2 ? '#f2811d' : '#fff'}"/>`; }
  wheel.innerHTML = h;
})();

function resetarRoleta() {
  wheel.style.transition = 'none'; rotacao = 0; wheel.style.transform = 'rotate(0deg)';
  void wheel.getBoundingClientRect();
  wheel.style.transition = '';
  $('#btn-spin').disabled = false;
  $('#wheel-hint').innerHTML = 'Toque em <b>GIRAR</b>';
}

function restantes() {
  const u = contagens();
  return Object.keys(PREMIOS).reduce((t, k) => t + (CONFIG.estoque[k] === null ? 1e9 : Math.max(CONFIG.estoque[k] - u[k], 0)), 0);
}

$('#btn-roleta').addEventListener('click', () => {
  if (restantes() <= 0) { premioSorteado = null; mostrarPremio(); return; } // brindes esgotados
  resetarRoleta(); ir('wheel');
});

$('#btn-spin').addEventListener('click', () => {
  if (girando) return;
  girando = true; $('#btn-spin').disabled = true;
  $('#wheel-hint').textContent = 'Boa sorte...';

  premioSorteado = sortearPremio(estado.dif, estado.acertos);
  // contabiliza já no sorteio (evita perder contagem se alguém sair da tela)
  const c = contagens(); c[premioSorteado]++; store.set('contagem', c);

  const candidatas = FATIAS.map((k, i) => (k === premioSorteado ? i : -1)).filter((i) => i >= 0);
  const fatia = candidatas[Math.floor(rnd() * candidatas.length)];
  const centro = fatia * 60 + 30;
  const folga = (rnd() - 0.5) * 36; // cai em qualquer ponto da fatia, longe das bordas
  const base = rotacao - (rotacao % 360);
  rotacao = base + 360 * 6 + (360 - centro) + folga;
  wheel.style.transform = `rotate(${rotacao}deg)`;
  setTimeout(fimDoGiro, 7200); // garantia caso o navegador não dispare transitionend
});

function fimDoGiro() {
  if (!girando || !premioSorteado) return;
  girando = false;
  setTimeout(mostrarPremio, 700);
}
wheel.addEventListener('transitionend', fimDoGiro);

/* =====================================================================
   PRÊMIO + CONFETE
   ===================================================================== */
function mostrarPremio() {
  const p = PREMIOS[premioSorteado];
  document.querySelector('#s-prize .prize-badge').style.display = p ? '' : 'none';
  document.querySelector('#s-prize .hero-kicker').textContent = p ? 'Parabéns!' : 'Obrigado!';
  document.querySelector('#s-prize .title').textContent = p ? 'Você ganhou' : 'Os brindes acabaram';
  $('#prize-name').textContent = p ? p.nome : 'Obrigado por participar!';
  if (p) $('#prize-icon').innerHTML = `<use href="${p.icone}"/>`;
  ir('prize');
  confete();
  let s = CONFIG.retornoPremioSegundos;
  const msg = $('#auto-msg'); msg.textContent = `Voltando ao início em ${s}s`;
  timerPremio = setInterval(() => {
    s--; msg.textContent = `Voltando ao início em ${s}s`;
    if (s <= 0) { clearInterval(timerPremio); reiniciar(); }
  }, 1000);
}
$('#btn-finish').addEventListener('click', reiniciar);

function confete() {
  const cv = document.querySelector('.screen.active .confetti'), ctx = cv.getContext('2d'), tela = telaAtual;
  const cores = ['#f2811d', '#0e5c82', '#ffffff', '#fbbf24', '#38bdf8'];
  const ps = Array.from({ length: 140 }, () => ({
    x: rnd() * 1080, y: -rnd() * 900, w: 14 + rnd() * 18, h: 22 + rnd() * 24, vy: 5 + rnd() * 8,
    vx: (rnd() - 0.5) * 5, r: rnd() * 6, vr: (rnd() - 0.5) * 0.3, c: cores[Math.floor(rnd() * cores.length)],
  }));
  const fim = performance.now() + 5000;
  (function frame(t) {
    ctx.clearRect(0, 0, 1080, 1920);
    ps.forEach((p) => {
      p.x += p.vx; p.y += p.vy; p.r += p.vr;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c; ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); ctx.restore();
    });
    if (t < fim && telaAtual === tela) requestAnimationFrame(frame); else ctx.clearRect(0, 0, 1080, 1920);
  })(performance.now());
}

/* =====================================================================
   PAINEL ADMIN (toque 5x no canto superior esquerdo)
   ===================================================================== */
let toques = 0, timerToques = null;
$('#admin-hotspot').addEventListener('click', () => {
  toques++; clearTimeout(timerToques); timerToques = setTimeout(() => (toques = 0), 3000);
  if (toques >= 5) { toques = 0; abrirAdmin(); }
});
function abrirAdmin() {
  const c = contagens();
  let h = '<tr><th>Brinde</th><th>Sorteados</th><th>Estoque</th></tr>';
  Object.keys(PREMIOS).forEach((k) => {
    const lim = CONFIG.estoque[k];
    h += `<tr><td>${PREMIOS[k].nome}</td><td>${c[k]}</td><td>${lim === null ? 'ilimitado' : Math.max(lim - c[k], 0) + ' restantes'}</td></tr>`;
  });
  h += `<tr><td><b>Total</b></td><td colspan="2"><b>${c.garrafa + c.chaveiro}</b></td></tr>`;
  $('#admin-table').innerHTML = h;
  $('#admin').hidden = false;
}
$('#admin-close').addEventListener('click', () => ($('#admin').hidden = true));
$('#admin-reset').addEventListener('click', () => {
  if (confirm('Repor o estoque (15 chaveiros e 10 garrafas) e zerar a contagem?')) { store.set('contagem', { garrafa: 0, chaveiro: 0 }); abrirAdmin(); }
});
