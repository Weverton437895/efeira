/* ============================================================
   é Feira! – lógica do protótipo
   Fluxo: escolher dia → escolher feira → ver mapa/buscar → ver barraca
   ============================================================ */

const estado = {
  dia: DIAS[new Date().getDay()].id, // começa no dia de hoje
  feira: null,
  busca: "",
  categoria: "todas"
};

const $ = (id) => document.getElementById(id);
const real = (v) => v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

/* Remove acentos para a busca funcionar com "maca" ou "maçã" */
const normalizar = (t) => t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");

/* ---------- TELA 1: PAINEL SEMANAL ---------- */
function renderDias() {
  const hoje = DIAS[new Date().getDay()].id;
  $("lista-dias").innerHTML = DIAS.map((d) => {
    const qtd = FEIRAS.filter((f) => f.dia === d.id).length;
    const ativo = d.id === estado.dia;
    return `
      <button type="button" class="dia${ativo ? " dia--ativo" : ""}${qtd ? "" : " dia--vazio"}"
              data-dia="${d.id}" aria-pressed="${ativo}">
        <span class="dia__nome">${d.curto}</span>
        <span class="dia__qtd">${qtd ? qtd + (qtd > 1 ? " feiras" : " feira") : "sem feira"}</span>
        ${d.id === hoje ? '<span class="dia__hoje">hoje</span>' : ""}
        <span class="sr-only">${d.nome}</span>
      </button>`;
  }).join("");
}

function renderFeiras() {
  const dia = DIAS.find((d) => d.id === estado.dia);
  const lista = FEIRAS.filter((f) => f.dia === estado.dia);

  $("titulo-feiras").textContent = lista.length
    ? `${dia.nome}: ${lista.length} ${lista.length > 1 ? "feiras encontradas" : "feira encontrada"}`
    : `${dia.nome}: nenhuma feira`;

  if (!lista.length) {
    $("lista-feiras").innerHTML = `
      <li class="vazio">
        <span aria-hidden="true">😕</span>
        <p>Não há feira em Praia Grande neste dia.<br>Escolha outro dia acima.</p>
      </li>`;
    return;
  }

  $("lista-feiras").innerHTML = lista.map((f) => {
    const mapa = "https://www.google.com/maps/search/?api=1&query=" +
      encodeURIComponent(`${f.bairro}, Praia Grande - SP`);
    return `
      <li class="cartao">
        <h4 class="cartao__titulo">Feira do ${f.bairro}</h4>
        <p class="cartao__linha"><span aria-hidden="true">📍</span> ${f.rua}</p>
        <p class="cartao__linha"><span aria-hidden="true">🕕</span> ${f.horario}</p>
        <p class="cartao__linha"><span aria-hidden="true">🏕️</span> ${f.barracas.length} barracas</p>
        <div class="cartao__acoes">
          <button type="button" class="botao" data-feira="${f.id}">Ver barracas</button>
          <a class="botao botao--secundario" href="${mapa}" target="_blank" rel="noopener">
            Como chegar <span class="sr-only">(abre o Google Maps em nova aba)</span>
          </a>
        </div>
      </li>`;
  }).join("");
}

/* ---------- TELA 2: MAPA DE BARRACAS ---------- */
function abrirFeira(id) {
  estado.feira = FEIRAS.find((f) => f.id === id);
  estado.busca = "";
  estado.categoria = "todas";
  $("campo-busca").value = "";

  const f = estado.feira;
  const dia = DIAS.find((d) => d.id === f.dia);
  $("titulo-feira").textContent = `Feira do ${f.bairro}`;
  $("feira-endereco").innerHTML = `<span aria-hidden="true">📍</span> ${f.rua}`;
  $("feira-horario").innerHTML = `<span aria-hidden="true">🕕</span> ${dia.nome}, ${f.horario}`;
  $("mapa-inicio").textContent = `▲ Início da feira – ${f.inicio}`;
  $("mapa-fim").textContent = `▼ Fim da feira – ${f.fim}`;

  renderFiltros();
  renderMapa();
  mostrarTela("tela-feira");
  $("titulo-feira").focus();
}

function renderFiltros() {
  const cats = [...new Set(estado.feira.barracas.map((b) => BARRACAS[b].categoria))];
  const botoes = [["todas", "Todas", "🧺"], ...cats.map((c) => [c, CATEGORIAS[c].nome, CATEGORIAS[c].icone])];
  $("lista-filtros").innerHTML = botoes.map(([id, nome, icone]) => `
    <button type="button" class="filtro${estado.categoria === id ? " filtro--ativo" : ""}"
            data-cat="${id}" aria-pressed="${estado.categoria === id}">
      <span aria-hidden="true">${icone}</span> ${nome}
    </button>`).join("");
}

function combina(b) {
  const okCat = estado.categoria === "todas" || b.categoria === estado.categoria;
  if (!okCat) return false;
  if (!estado.busca) return true;
  const termo = normalizar(estado.busca);
  const texto = normalizar([b.nome, CATEGORIAS[b.categoria].nome, ...b.produtos.map((p) => p[0])].join(" "));
  return texto.includes(termo);
}

function renderMapa() {
  const ids = estado.feira.barracas;
  let encontradas = 0;

  const html = ids.map((id, i) => {
    const b = BARRACAS[id];
    const ok = combina(b);
    if (ok) encontradas++;
    const cat = CATEGORIAS[b.categoria];
    return {
      lado: i % 2 === 0 ? "a" : "b",
      html: `
        <li>
          <button type="button" class="barraca barraca--${b.categoria}${ok ? "" : " barraca--apagada"}"
                  data-barraca="${id}" data-num="${i + 1}">
            <span class="barraca__num">${i + 1}</span>
            <span class="barraca__icone" aria-hidden="true">${cat.icone}</span>
            <span class="barraca__nome">${b.nome}</span>
            <span class="barraca__cat">${cat.nome}</span>
          </button>
        </li>`
    };
  });

  $("lado-a").innerHTML = html.filter((h) => h.lado === "a").map((h) => h.html).join("");
  $("lado-b").innerHTML = html.filter((h) => h.lado === "b").map((h) => h.html).join("");

  const filtrando = estado.busca || estado.categoria !== "todas";
  $("resultado-busca").textContent = !filtrando ? "" :
    encontradas ? `${encontradas} ${encontradas > 1 ? "barracas destacadas" : "barraca destacada"} no mapa.`
                : "Nenhuma barraca encontrada. Tente outra palavra ou escolha “Todas”.";
  $("resultado-busca").classList.toggle("resultado--vazio", filtrando && !encontradas);
}

/* ---------- TELA 3: DETALHES DA BARRACA ---------- */
let ultimoFoco = null;

function abrirBarraca(id, num) {
  const b = BARRACAS[id];
  ultimoFoco = document.activeElement;
  $("barraca-numero").textContent = `Barraca nº ${num} · ${CATEGORIAS[b.categoria].nome}`;
  $("barraca-nome").textContent = b.nome;
  $("barraca-feirante").textContent = `Feirante: ${b.feirante}`;

  const termo = normalizar(estado.busca);
  $("barraca-produtos").innerHTML = b.produtos.map(([nome, preco]) => {
    const destaque = termo && normalizar(nome).includes(termo);
    return `<tr${destaque ? ' class="tabela__destaque"' : ""}>
              <td>${nome}</td><td class="tabela__preco">${real(preco)}</td></tr>`;
  }).join("");

  const todas = ["Dinheiro", "Pix", "Débito", "Crédito"];
  $("barraca-pagamentos").innerHTML = todas.map((p) => {
    const aceita = b.pagamentos.includes(p);
    return `<li class="pagamento ${aceita ? "pagamento--sim" : "pagamento--nao"}">
              <span aria-hidden="true">${aceita ? "✔" : "✕"}</span> ${p}
              <span class="sr-only">${aceita ? "aceita" : "não aceita"}</span></li>`;
  }).join("");

  $("janela-barraca").showModal();
}

function fecharBarraca() {
  $("janela-barraca").close();
}

/* ---------- NAVEGAÇÃO ---------- */
function mostrarTela(id) {
  document.querySelectorAll(".tela").forEach((t) => (t.hidden = t.id !== id));
  window.scrollTo({ top: 0 });
}

function voltar() {
  mostrarTela("tela-semana");
  const btn = document.querySelector(`[data-feira="${estado.feira?.id}"]`);
  (btn || $("titulo-semana")).focus();
}

/* ---------- EVENTOS ---------- */
$("lista-dias").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-dia]");
  if (!btn) return;
  estado.dia = btn.dataset.dia;
  renderDias();
  renderFeiras();
  document.querySelector(`[data-dia="${estado.dia}"]`).focus();
});

$("lista-feiras").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-feira]");
  if (btn) abrirFeira(btn.dataset.feira);
});

$("btn-voltar").addEventListener("click", voltar);

$("campo-busca").addEventListener("input", (e) => {
  estado.busca = e.target.value.trim();
  renderMapa();
});

$("lista-filtros").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-cat]");
  if (!btn) return;
  estado.categoria = btn.dataset.cat;
  renderFiltros();
  renderMapa();
  document.querySelector(`[data-cat="${estado.categoria}"]`).focus();
});

$("mapa").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-barraca]");
  if (btn) abrirBarraca(btn.dataset.barraca, btn.dataset.num);
});

$("btn-fechar").addEventListener("click", fecharBarraca);
$("btn-fechar-2").addEventListener("click", fecharBarraca);
$("janela-barraca").addEventListener("close", () => ultimoFoco && ultimoFoco.focus());
$("janela-barraca").addEventListener("click", (e) => {
  if (e.target === e.currentTarget) fecharBarraca(); // clique fora fecha
});

/* ---------- INÍCIO ---------- */
renderDias();
renderFeiras();
