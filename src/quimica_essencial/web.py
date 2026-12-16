"""web.py — UI do ARA 138: bancada verde-escura de vidro, neon
lima, molécula desenhada como herói. Monte moléculas clicando nos
elementos e balanceie reações simples na hora."""

PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 138 · Química Essencial</title>
<style>
  :root{--lima:#a3e635;--lima2:#65a30d;--texto:#f2fbe4;--muted:#a7c49a;--vidro:rgba(163,230,53,.07);--borda:rgba(190,242,100,.22)}
  *{box-sizing:border-box} body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--texto);
    background:radial-gradient(900px 520px at 90% -10%,rgba(101,163,13,.38),transparent 60%),
               radial-gradient(700px 520px at -10% 110%,rgba(163,230,53,.16),transparent 60%),
               linear-gradient(160deg,#061206,#0c2410 55%,#051005);min-height:100vh}
  .wrap{max-width:1120px;margin:0 auto;padding:28px 20px 48px}
  header{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
  .marca{display:flex;gap:14px;align-items:center}
  .logo{width:54px;height:54px;border-radius:50%;background:linear-gradient(145deg,#a3e635,#3f6212);
    display:grid;place-items:center;font-weight:800;font-size:19px;color:#122b02;box-shadow:0 0 28px rgba(163,230,53,.45)}
  h1{margin:0;font-size:28px;letter-spacing:-.02em}.sub{color:var(--muted);margin-top:2px}
  nav{display:flex;gap:8px;flex-wrap:wrap}
  .pilula{border:1px solid var(--borda);background:var(--vidro);color:var(--texto);padding:8px 16px;
    border-radius:999px;cursor:pointer;font-size:14px;backdrop-filter:blur(8px)}
  .pilula.ativa{background:linear-gradient(90deg,#65a30d,#a3e635);color:#122b02;font-weight:700;border-color:transparent}
  .heroi{margin-top:22px;border:1px solid var(--borda);border-radius:26px;padding:22px;
    background:linear-gradient(150deg,rgba(163,230,53,.10),rgba(5,16,5,.55));backdrop-filter:blur(14px);
    box-shadow:0 24px 60px rgba(0,0,0,.45);display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:center}
  @media(max-width:820px){.heroi{grid-template-columns:1fr}}
  .heroi h2{margin:0 0 6px;font-size:24px}.heroi p{margin:0;color:var(--muted);line-height:1.55}
  .formula-grande{font-size:52px;font-weight:800;letter-spacing:-.02em;margin:14px 0 2px}
  .formula-grande sub{font-size:26px;color:var(--lima)}
  svg{width:100%;height:auto;display:block}
  .grade{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px}
  @media(max-width:820px){.grade{grid-template-columns:1fr}}
  .cartao{border:1px solid var(--borda);border-radius:22px;padding:20px;background:var(--vidro);backdrop-filter:blur(12px)}
  .cartao h3{margin:0 0 6px;font-size:16px;color:#d9f99d;text-transform:uppercase;letter-spacing:.08em}
  .cartao p{color:var(--muted);line-height:1.55}
  .elementos{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
  .atomo{width:52px;height:52px;border-radius:50%;border:1px solid var(--borda);cursor:pointer;
    background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.35),transparent 45%),var(--cor,#365314);
    color:#f7fee7;font-weight:800;font-size:16px;position:relative}
  .atomo small{display:block;font-size:9px;font-weight:600;opacity:.85}
  .atomo:hover{transform:scale(1.08)} .atomo{transition:transform .12s}
  .acoes{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
  .botao{border:1px solid var(--borda);background:rgba(5,16,5,.5);color:var(--texto);
    padding:9px 16px;border-radius:999px;cursor:pointer;font-size:14px}
  .botao.forte{background:linear-gradient(90deg,#65a30d,#a3e635);color:#122b02;font-weight:700;border-color:transparent}
  .numeros{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}
  .num{border:1px solid var(--borda);border-radius:18px;padding:14px;background:rgba(5,16,5,.45)}
  .num .v{font-size:30px;font-weight:800;letter-spacing:-.03em}
  .num .v span{font-size:14px;color:var(--lima)}
  .num .r{color:var(--muted);font-size:13px;margin-top:2px}
  input[type=text]{width:100%;padding:13px 16px;border-radius:14px;border:1px solid var(--borda);
    background:rgba(5,16,5,.55);color:var(--texto);font-size:17px;margin:10px 0}
  .resultado{font-size:24px;font-weight:800;margin-top:12px;min-height:34px}
  .resultado.erro{color:#fca5a5;font-size:16px;font-weight:600}
  .exemplos{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
  .nota{color:var(--muted);font-size:13px;line-height:1.55;margin-top:16px}
  table{width:100%;border-collapse:collapse;margin-top:10px;font-size:14px}
  td,th{padding:7px 6px;border-bottom:1px solid rgba(190,242,100,.14);text-align:left}
  th{color:#d9f99d;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="marca"><div class="logo">138</div>
      <div><h1>Química Essencial</h1><div class="sub">átomos, moléculas e reações sem decoreba · local e privado</div></div>
    </div>
    <nav>
      <button class="pilula ativa" data-preset="H2O">Água</button>
      <button class="pilula" data-preset="CO2">Gás carbônico</button>
      <button class="pilula" data-preset="C6H12O6">Glicose</button>
      <button class="pilula" data-preset="Ca(OH)2">Cal hidratada</button>
    </nav>
  </header>

  <section class="heroi">
    <div>
      <h2 id="nome-molecula">A molécula da água</h2>
      <p>Dois hidrogênios abraçados num oxigênio, num ângulo de 104,5°. É esse
      formato torto que faz a água dissolver quase tudo e o gelo flutuar.</p>
      <div class="formula-grande" id="formula-grande">H<sub>2</sub>O</div>
      <p id="resumo-molecula">3 átomos · massa molar 18,02 g/mol</p>
    </div>
    <svg id="molecula" viewBox="0 0 460 320" role="img" aria-label="Molécula desenhada"></svg>
  </section>

  <div class="grade">
    <section class="cartao">
      <h3>Monte sua molécula</h3>
      <p>Clique num elemento para adicionar um átomo. A fórmula, a massa molar e a
      composição se atualizam na hora — o desenho mostra os átomos ligados em leque.</p>
      <div class="elementos" id="elementos"></div>
      <div class="acoes">
        <button class="botao" id="desfazer">Desfazer último</button>
        <button class="botao" id="limpar">Limpar</button>
        <button class="botao forte" id="exemplo-sal">Montar sal de cozinha (NaCl)</button>
      </div>
      <div class="numeros">
        <div class="num"><div class="v" id="n-massa">–</div><div class="r">massa molar</div></div>
        <div class="num"><div class="v" id="n-atomos">–</div><div class="r">átomos na molécula</div></div>
      </div>
      <table id="composicao"><thead><tr><th>Elemento</th><th>Átomos</th><th>% da massa</th></tr></thead><tbody></tbody></table>
    </section>

    <section class="cartao">
      <h3>Balanceie a reação</h3>
      <p>Na natureza nada se cria: os átomos de cada lado precisam empatar.
      Escreva a reação com <b>-&gt;</b> e veja os coeficientes mínimos.</p>
      <input type="text" id="equacao" value="H2 + O2 -> H2O" aria-label="Equação química">
      <div class="acoes"><button class="botao forte" id="balancear">Balancear</button></div>
      <div class="resultado" id="resultado-reacao"></div>
      <div class="exemplos">
        <button class="botao exemplo" data-eq="CH4 + O2 -> CO2 + H2O">queima do metano</button>
        <button class="botao exemplo" data-eq="Fe + O2 -> Fe2O3">ferrugem</button>
        <button class="botao exemplo" data-eq="C6H12O6 + O2 -> CO2 + H2O">respiração</button>
      </div>
      <p class="nota">Balancear é resolver um sisteminha: cada elemento vira uma equação
      e os coeficientes são a menor solução inteira positiva. O núcleo faz isso com
      frações exatas, sem chute.</p>
      <div class="numeros">
        <div class="num"><div class="v">6,02×10²³</div><div class="r">moléculas em 1 mol (Avogadro)</div></div>
        <div class="num"><div class="v">18 g</div><div class="r">de água = 1 mol = um copo pequeno cheio de moléculas</div></div>
      </div>
    </section>
  </div>
  <p class="nota">ARA 138 roda só na sua máquina (127.0.0.1:1380), sem rede externa e sem telemetria.
  Massas atômicas médias dos elementos mais comuns do cotidiano; o desenho da molécula é esquemático,
  não é a geometria real de cada ligação.</p>
</div>
<script>
const ELEMENTOS = {
  H:{nome:"hidrogênio",massa:1.008,cor:"#e7e5e4",raio:26},
  C:{nome:"carbono",massa:12.011,cor:"#44403c",raio:36},
  N:{nome:"nitrogênio",massa:14.007,cor:"#2563eb",raio:34},
  O:{nome:"oxigênio",massa:15.999,cor:"#dc2626",raio:36},
  Na:{nome:"sódio",massa:22.990,cor:"#7c3aed",raio:40},
  Mg:{nome:"magnésio",massa:24.305,cor:"#16a34a",raio:40},
  P:{nome:"fósforo",massa:30.974,cor:"#ea580c",raio:38},
  S:{nome:"enxofre",massa:32.06,cor:"#eab308",raio:40},
  Cl:{nome:"cloro",massa:35.45,cor:"#22c55e",raio:42},
  K:{nome:"potássio",massa:39.098,cor:"#9333ea",raio:44},
  Ca:{nome:"cálcio",massa:40.078,cor:"#0d9488",raio:44},
  Fe:{nome:"ferro",massa:55.845,cor:"#b45309",raio:42}
};
const $ = (id) => document.getElementById(id);
const fmt = (v,c=2) => v.toLocaleString("pt-BR",{minimumFractionDigits:c,maximumFractionDigits:c});
let atomos = ["O","H","H"];

function formulaDe(lista){
  const conta = {};
  lista.forEach(s => conta[s] = (conta[s]||0)+1);
  const ordem = Object.keys(conta).sort((a,b)=>{
    if(a==="C") return -1; if(b==="C") return 1;
    if(a==="H") return -1; if(b==="H") return 1;
    return a.localeCompare(b);});
  return ordem.map(s => s + (conta[s]>1 ? conta[s] : "")).join("");
}
function formulaHtml(f){ return f.replace(/(\\d+)/g, "<sub>$1</sub>"); }

function desenhar(){
  const svg = $("molecula");
  if(!atomos.length){ svg.innerHTML = '<text x="230" y="165" fill="#a7c49a" font-size="18" text-anchor="middle">clique num elemento para começar</text>'; return; }
  const cx=230, cy=160;
  const pos = atomos.map((s,i)=>{
    if(i===0) return [cx,cy];
    const ang = (Math.PI*2*(i-1))/Math.max(atomos.length-1,1) - Math.PI/2;
    const dist = atomos.length<=3 ? 105 : 118;
    return [cx+dist*Math.cos(ang), cy+dist*Math.sin(ang)*0.82];
  });
  let s = "";
  pos.forEach((p,i)=>{ if(i>0) s += '<line x1="'+pos[0][0]+'" y1="'+pos[0][1]+'" x2="'+p[0]+'" y2="'+p[1]+'" stroke="rgba(217,249,157,.55)" stroke-width="7" stroke-linecap="round"/>'; });
  // desenha os periféricos primeiro, o central por cima
  const ordem = pos.map((_,i)=>i).sort((a,b)=> (a===0?1:0)-(b===0?1:0));
  ordem.forEach(i=>{
    const el = ELEMENTOS[atomos[i]];
    s += '<circle cx="'+pos[i][0]+'" cy="'+pos[i][1]+'" r="'+el.raio+'" fill="'+el.cor+'" stroke="rgba(247,254,231,.65)" stroke-width="2" style="filter:drop-shadow(0 6px 14px rgba(0,0,0,.5))"/>';
    s += '<text x="'+pos[i][0]+'" y="'+(pos[i][1]+6)+'" fill="#f7fee7" font-size="19" font-weight="800" text-anchor="middle">'+atomos[i]+'</text>';
  });
  svg.innerHTML = s;
}
function atualizar(nome){
  desenhar();
  const f = formulaDe(atomos);
  $("formula-grande").innerHTML = f ? formulaHtml(f) : "—";
  if(nome) $("nome-molecula").textContent = nome;
  const massa = atomos.reduce((t,s)=>t+ELEMENTOS[s].massa,0);
  $("resumo-molecula").textContent = atomos.length
    ? atomos.length + " átomos · massa molar " + fmt(massa) + " g/mol" : "nenhum átomo ainda";
  $("n-massa").innerHTML = atomos.length ? fmt(massa) + " <span>g/mol</span>" : "–";
  $("n-atomos").textContent = atomos.length || "–";
  const conta = {};
  atomos.forEach(s => conta[s]=(conta[s]||0)+1);
  const corpo = Object.keys(conta).map(s=>{
    const pct = massa ? 100*ELEMENTOS[s].massa*conta[s]/massa : 0;
    return "<tr><td><b>"+s+"</b> "+ELEMENTOS[s].nome+"</td><td>"+conta[s]+"</td><td>"+fmt(pct,1)+"%</td></tr>";
  }).join("");
  document.querySelector("#composicao tbody").innerHTML = corpo;
}
const caixa = $("elementos");
Object.keys(ELEMENTOS).forEach(simbolo=>{
  const b = document.createElement("button");
  b.className = "atomo"; b.style.setProperty("--cor", ELEMENTOS[simbolo].cor);
  b.innerHTML = simbolo + "<small>" + ELEMENTOS[simbolo].nome + "</small>";
  b.title = "adicionar " + ELEMENTOS[simbolo].nome;
  b.addEventListener("click", ()=>{ if(atomos.length<14){ atomos.push(simbolo); atualizar("Sua molécula"); } });
  caixa.appendChild(b);
});
$("desfazer").addEventListener("click", ()=>{ atomos.pop(); atualizar("Sua molécula"); });
$("limpar").addEventListener("click", ()=>{ atomos=[]; atualizar("Molécula vazia"); });
$("exemplo-sal").addEventListener("click", ()=>{ atomos=["Na","Cl"]; atualizar("Sal de cozinha"); });
const PRESETS = {
  "H2O":{atomos:["O","H","H"], nome:"A molécula da água"},
  "CO2":{atomos:["C","O","O"], nome:"Gás carbônico"},
  "C6H12O6":{atomos:["C","C","C","C","C","C","H","H","O","O"], nome:"Glicose (esquema)"},
  "Ca(OH)2":{atomos:["Ca","O","O","H","H"], nome:"Cal hidratada"}
};
document.querySelectorAll("[data-preset]").forEach(b=>b.addEventListener("click",()=>{
  document.querySelectorAll("[data-preset]").forEach(x=>x.classList.remove("ativa"));
  b.classList.add("ativa");
  const p = PRESETS[b.dataset.preset];
  atomos = p.atomos.slice(); atualizar(p.nome);
}));
async function balancear(){
  const saida = $("resultado-reacao");
  try{
    const r = await fetch("/api/balancear",{method:"POST",headers:{"content-type":"application/json"},
      body:JSON.stringify({equacao:$("equacao").value})});
    const d = await r.json();
    if(d.ok){ saida.className="resultado"; saida.textContent = d.resultado.balanceada; }
    else { saida.className="resultado erro"; saida.textContent = d.erro; }
  }catch(e){ saida.className="resultado erro"; saida.textContent = "servidor local não respondeu"; }
}
$("balancear").addEventListener("click", balancear);
document.querySelectorAll(".exemplo").forEach(b=>b.addEventListener("click",()=>{
  $("equacao").value = b.dataset.eq; balancear();
}));
atualizar("A molécula da água");
balancear();
</script>
</body>
</html>
"""


def pagina_html():
    return PAGINA
