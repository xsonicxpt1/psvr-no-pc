"use strict";

const GUIAS = {
  psvr: [
    {
      id: "modelo-certo",
      titulo: "Confirma que os óculos são o PSVR da PS4",
      html: "O PSVR da PS4 (PSVR original) é o que vem com uma <strong>caixa de processamento</strong> entre o PC e o visor. A caixa é obrigatória: o visor sozinho não funciona no PC. O adaptador oficial do PSVR2 <strong>não serve</strong> para estes óculos. A Sony não dá suporte oficial ao PSVR da PS4 no PC.",
    },
    {
      id: "instalar-steam",
      titulo: "Instala o Steam e o SteamVR",
      html: "O SteamVR é a plataforma que corre os jogos VR do PC. Precisa do <strong>Steam</strong> e do <strong>SteamVR</strong> (gratuito).",
      acoes: [
        { chave: "steam-install", rotulo: "Obter o Steam" },
        { chave: "steamvr-store", rotulo: "Instalar SteamVR" },
      ],
    },
    {
      id: "instalar-driver",
      titulo: "Instala o iVRy (versão PSVR) ou o Trinus PSVR",
      html: "O <strong>iVRy PSVR</strong> é a opção mais usada: há uma versão Lite (gratuita, com limitações) e a Premium (paga) com suporte PSVR completo. O <strong>Trinus PSVR</strong> é a alternativa. Nenhum destes programas é da Sony.",
      acoes: [
        { chave: "ivry-store", rotulo: "iVRy PSVR (Steam)" },
        { chave: "ivry-lite", rotulo: "iVRy Lite / Demo (Steam)" },
        { chave: "trinus", rotulo: "Trinus PSVR" },
      ],
    },
    {
      id: "ligar-caixa",
      titulo: "Liga a caixa de processamento ao PC",
      html: "<strong>HDMI:</strong> da saída HDMI da placa gráfica do PC para a entrada da caixa marcada <strong>«HDMI PS4»</strong> (HDMI IN), sem adaptadores. <strong>USB:</strong> da caixa diretamente a uma porta USB do PC (sem hub). <strong>Visor:</strong> à caixa (ficha do visor). <strong>Alimentação:</strong> a caixa à corrente e liga o visor pelo comando do cabo. <strong>Monitor/TV:</strong> diretamente ao PC, nunca pela saída «HDMI TV» da caixa.",
      acoes: [{ chave: "display", rotulo: "Definições de ecrã" }],
    },
    {
      id: "primeira-execucao",
      titulo: "Faz a primeira execução pelo Steam",
      html: "No Steam, abre o iVRy e clica em <strong>«Jogar» (Launch)</strong>: assim os drivers e serviços necessários são instalados. Antes de arrancar, põe o visor numa superfície <strong>plana</strong> e virado para a frente. Espera que os LEDs parem de piscar e não o mexas durante a calibração (se o visor estiver inclinado, a imagem fica a rodar).",
      acoes: [{ chave: "steam", rotulo: "Abrir Steam" }],
    },
    {
      id: "ecra-som",
      titulo: "Ajusta o ecrã do PSVR e a saída de som",
      html: "No Windows, o PSVR aparece como um <strong>segundo ecrã</strong> (nas placas NVIDIA pode chamar-se «SIE HMD»). Em «Definições de ecrã» escolhe <strong>Estender</strong>, 1920×1080 e a frequência mais alta que a placa permitir (por exemplo 90 Hz). O monitor normal fica como ecrã principal. Para ouvir nos fones do visor, escolhe nas <strong>Definições de som</strong> o dispositivo de saída USB da caixa de processamento.",
      acoes: [
        { chave: "display", rotulo: "Definições de ecrã" },
        { chave: "sound", rotulo: "Definições de som" },
      ],
    },
    {
      id: "configurar-steamvr",
      titulo: "Inicia o SteamVR e configura a área",
      html: "Abre o SteamVR e clica em <strong>«Configuração da área»</strong> para abrir a janela de configuração da área do SteamVR. Escolhe <strong>«Só de pé» (Standing Only)</strong>. O PSVR da PS4 só dá orientação (3DoF): a cabeça roda, mas o jogo não segue os teus passos. Se olhares para o lado errado, usa «Recentrar posição» (Reset Seated Position).",
      acoes: [
        { chave: "steamvr", rotulo: "Iniciar SteamVR" },
        { chave: "config-area-steamvr", rotulo: "Configuração da área" },
      ],
    },
    {
      id: "jogar",
      titulo: "Liga um comando e escolhe um jogo",
      html: "Para começar, usa um <strong>comando (gamepad)</strong> em jogos compatíveis. Muitos jogos VR pedem controladores com rastreio; o PSVR original não os dá nativamente. Para isso, precisas de software extra (por exemplo, Driver4VR) e uma câmara PlayStation, ou controladores próprios de PC VR.",
    },
    {
      id: "controladores-rastreio",
      titulo: "Usa controladores com rastreio (opcional)",
      html: "O PSVR da PS4 não dá controladores rastreados no PC. Para jogar jogos que pedem apontar, agarrar ou andar, tens duas opções: <strong>Driver4VR</strong>, um software pago que cria controladores virtuais no SteamVR e usa os <strong>controladores Move</strong> com uma <strong>câmara PlayStation</strong> (PS Camera) ligada ao PC por um adaptador USB; ou <strong>controladores de PC VR</strong> (por exemplo, Valve Index ou HTC Vive), que funcionam com o SteamVR mas precisam das estações base (lighthouses) e são caros. Sem isto, usa um comando nos jogos compatíveis, como no passo anterior.",
    },
    {
      id: "jogos-gratuitos",
      titulo: "Testa um jogo ou demo gratuita",
      html: "Para experimentar o PSVR, começa por títulos gratuitos e simples. Todos funcionam com <strong>comando (gamepad)</strong>:<ul class=\"lista-jogos\"><li><strong>Senza Peso</strong> - viagem curta de vídeo em 360°.</li><li><strong>Allumette</strong> - história curta com música.</li><li><strong>INVASION!</strong> - curta de animação em VR.</li><li><strong>VRChat</strong> - mundos e salas com outras pessoas; usa o comando para andar e olhar em volta.</li><li><strong>War Thunder</strong> - simulação de combate; entra no modo VR nas opções do jogo.</li><li><strong>Colosse</strong> - história curta em VR sobre um caçador.</li><li><strong>Buzz Aldrin: Cycling Pathways to Mars</strong> - viagem educativa a Marte.</li><li><strong>Poly Runner VR</strong> - jogo simples de obstáculos.</li><li><strong>VR Flush</strong> - comédia curta num disco voador.</li><li><strong>DeoVR</strong> - leitor de vídeos em VR, incluindo vídeos em 360°.</li></ul>",
      acoes: [
        { chave: "jogo-senza-peso", rotulo: "Senza Peso (Steam)" },
        { chave: "jogo-allumette", rotulo: "Allumette (Steam)" },
        { chave: "jogo-invasion", rotulo: "INVASION! (Steam)" },
        { chave: "jogo-vrchat", rotulo: "VRChat (Steam)" },
        { chave: "jogo-warthunder", rotulo: "War Thunder (Steam)" },
        { chave: "jogo-colosse", rotulo: "Colosse (Steam)" },
        { chave: "jogo-buzz-aldrin", rotulo: "Buzz Aldrin (Steam)" },
        { chave: "jogo-poly-runner", rotulo: "Poly Runner VR (Steam)" },
        { chave: "jogo-vr-flush", rotulo: "VR Flush (Steam)" },
        { chave: "jogo-deovr", rotulo: "DeoVR (Steam)" },
      ],
    },
    {
      id: "desempenho",
      titulo: "Melhora o desempenho",
      html: "Se a imagem saltar ou o jogo ficar lento: fecha programas em segundo plano (browsers, outros jogos, gravações); no SteamVR, abre as <strong>Definições</strong> e deixa a resolução de renderização em <strong>100%</strong> (sobe só se o PC aguentar); usa o ecrã do PSVR a <strong>90 Hz</strong> nas definições de ecrã do Windows; liga o HDMI da caixa <strong>direto à placa gráfica</strong> (sem hubs nem adaptadores) e atualiza o driver da placa. Mantém também a janela do jogo em primeiro plano (<strong>Alt+Tab</strong>).",
    },
  ],
  psvr2: [
    {
      id: "requisitos",
      titulo: "Confirma os requisitos do PC",
      html: "Windows 10/11 de 64 bits, Intel Core i5-7600 ou AMD Ryzen 3 3100 (ou melhor), 8 GB de RAM, NVIDIA GTX 1650 ou AMD RX 5500 XT (ou melhor), porta DisplayPort 1.4, USB 3.0 e Bluetooth 4.0 ou mais recente.",
      acoes: [{ vista: "verificar", rotulo: "Verificar o meu PC" }],
    },
    {
      id: "comprar-adaptador",
      titulo: "Arranja o adaptador oficial e um cabo DisplayPort 1.4",
      html: "O <strong>adaptador PlayStation VR2 para PC</strong> custa cerca de 60 € e inclui o cabo USB e a fonte de alimentação. O <strong>cabo DisplayPort 1.4</strong> vende-se à parte. A disponibilidade pode variar.",
      acoes: [{ chave: "psvr2-adapter", rotulo: "Página do adaptador" }],
    },
    {
      id: "ligar-adaptador",
      titulo: "Liga tudo ao PC",
      html: "Liga o cabo USB do adaptador <strong>diretamente a uma porta USB 3.0</strong> do PC, sem hub nem extensão. Liga o cabo DisplayPort 1.4 do adaptador à saída DisplayPort da placa gráfica. Liga a alimentação e o headset ao adaptador, como mostra o manual.",
    },
    {
      id: "instalar-apps",
      titulo: "Instala as apps na Steam",
      html: "Instala o <strong>SteamVR</strong> e a app gratuita <strong>PlayStation VR2 App</strong>, que prepara o headset no PC.",
      acoes: [
        { chave: "psvr2-store", rotulo: "PlayStation VR2 App (Steam)" },
        { chave: "steamvr-store", rotulo: "SteamVR (Steam)" },
      ],
    },
    {
      id: "configurar-headset",
      titulo: "Configura o headset e os controladores",
      html: "Abre a app <strong>PlayStation VR2</strong> para atualizar o firmware e definir a área de jogo. Liga os dois controladores <strong>Sense</strong> por Bluetooth.",
      acoes: [
        { chave: "psvr2-app", rotulo: "Abrir app PSVR2" },
        { chave: "bluetooth", rotulo: "Definições de Bluetooth" },
      ],
    },
    {
      id: "jogar-psvr2",
      titulo: "Abre o SteamVR e joga",
      html: "Inicia o SteamVR e abre os teus jogos VR da Steam. No PC, o PSVR2 não tem HDR, seguimento dos olhos, vibração do headset nem gatilhos adaptativos.",
      acoes: [
        { chave: "steamvr", rotulo: "Iniciar SteamVR" },
        { chave: "psvr2-support", rotulo: "Ajuda da Sony" },
      ],
    },
  ],
};

let estado = { psvr: [], psvr2: [] };

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

/* ---------- Toast ---------- */
let toastTimer = null;
function toast(mensagem) {
  const el = $("#toast");
  el.textContent = mensagem;
  el.classList.add("visivel");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("visivel"), 3200);
}

/* ---------- API ---------- */
async function api(caminho, opcoes = {}) {
  const headers = Object.assign({}, opcoes.headers || {});
  if (opcoes.body) headers["Content-Type"] = "application/json";
  if (opcoes.metodo === "POST" && (caminho === "/api/abrir" || caminho === "/api/atualizar")) headers["X-PSVR-No-PC"] = "1";
  const resp = await fetch(caminho, { method: opcoes.metodo || "GET", headers, body: opcoes.body });
  let dados = null;
  try { dados = await resp.json(); } catch { dados = null; }
  if (!resp.ok) {
    throw new Error((dados && (dados.erro || dados.mensagem)) || "O pedido falhou.");
  }
  return dados;
}

async function abrir(chave) {
  try {
    const r = await api("/api/abrir", { metodo: "POST", body: JSON.stringify({ chave }) });
    if (!r.ok) toast(r.mensagem || "Não foi possível abrir.");
    else if (r.mensagem) toast(r.mensagem);
  } catch (erro) {
    toast(erro.message || "Não foi possível abrir.");
  }
}

/* ---------- Atualização ---------- */
async function atualizarApp() {
  const botao = $("#btn-atualizar");
  const estadoEl = $("#estado-atualizacao");
  const definirEstado = (texto, classe = "") => {
    estadoEl.textContent = texto;
    estadoEl.className = "estado-atualizacao" + (classe ? " " + classe : "");
  };
  const terminar = () => {
    botao.disabled = false;
    botao.textContent = "Atualizar app";
  };
  botao.disabled = true;
  botao.textContent = "A verificar…";
  definirEstado("");
  try {
    const info = await api("/api/atualizacao");
    if (info.erro) throw new Error(info.erro);
    if (!info.disponivel) {
      definirEstado(`Já tens a versão mais recente (v${info.versao_atual}).`);
      toast("Já tens a versão mais recente.");
      terminar();
      return;
    }
    botao.textContent = "A transferir…";
    definirEstado(`A transferir a versão ${info.versao_nova}…`, "ok");
    const r = await api("/api/atualizar", { metodo: "POST", body: JSON.stringify({ versao: info.versao_nova }) });
    if (!r.ok) throw new Error(r.mensagem || "Não foi possível atualizar a app.");
    botao.textContent = "A instalar…";
    definirEstado(r.mensagem || `A instalar a versão ${info.versao_nova}… A app vai fechar e abrir de novo.`, "ok");
    toast("A app vai fechar e abrir de novo já atualizada.");
    setTimeout(() => {
      try { window.close(); } catch { /* ignora */ }
    }, 1500);
  } catch (erro) {
    const mensagem = erro.message || "Não foi possível atualizar a app.";
    definirEstado(mensagem, "erro");
    toast(mensagem);
    terminar();
  }
}

/* ---------- Guias ---------- */
function renderizarGuia(nome) {
  const contentor = $("#lista-" + nome);
  const passos = GUIAS[nome];
  const feitos = new Set(estado[nome] || []);
  contentor.replaceChildren();

  passos.forEach((passo, indice) => {
    const feito = feitos.has(passo.id);
    const artigo = document.createElement("article");
    artigo.className = "passo" + (feito ? " feito" : "");
    artigo.dataset.id = passo.id;

    const botao = document.createElement("button");
    botao.type = "button";
    botao.className = "passo-check";
    botao.setAttribute("aria-pressed", String(feito));
    botao.setAttribute("aria-label", (feito ? "Desmarcar: " : "Marcar como feito: ") + passo.titulo);
    botao.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
    botao.addEventListener("click", () => alternarPasso(nome, passo.id));

    const corpo = document.createElement("div");
    corpo.className = "passo-corpo";

    const titulo = document.createElement("h3");
    titulo.textContent = `${indice + 1}. ${passo.titulo}`;

    const texto = document.createElement("p");
    texto.innerHTML = passo.html;

    corpo.append(titulo, texto);

    if (passo.acoes && passo.acoes.length) {
      const acoes = document.createElement("div");
      acoes.className = "passo-acoes";
      passo.acoes.forEach((acao) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "botao";
        b.textContent = acao.rotulo;
        if (acao.vista) {
          b.addEventListener("click", () => mudarVista(acao.vista));
        } else {
          b.addEventListener("click", () => abrir(acao.chave));
        }
        acoes.append(b);
      });
      corpo.append(acoes);
    }

    artigo.append(botao, corpo);
    contentor.append(artigo);
  });

  const total = passos.length;
  const concluidos = passos.filter((p) => feitos.has(p.id)).length;
  $("#prog-" + nome).textContent = `${concluidos} de ${total}`;
  $("#barra-" + nome).style.width = total ? `${(concluidos / total) * 100}%` : "0%";
  const naBarra = $("#nav-prog-" + nome);
  if (naBarra) {
    naBarra.textContent = total ? `${concluidos}/${total}` : "";
    naBarra.classList.toggle("completo", total > 0 && concluidos === total);
  }
}

async function alternarPasso(nome, id) {
  const atual = new Set(estado[nome] || []);
  if (atual.has(id)) atual.delete(id);
  else atual.add(id);
  estado[nome] = Array.from(atual);
  renderizarGuia(nome);
  try {
    await api("/api/estado", { metodo: "POST", body: JSON.stringify(estado) });
  } catch (erro) {
    toast(erro.message || "Não foi possível guardar o progresso.");
  }
}

/* ---------- Navegação ---------- */
function mudarVista(nome) {
  $$(".vista").forEach((v) => v.classList.toggle("ativa", v.id === "vista-" + nome));
  $$(".nav").forEach((b) => b.classList.toggle("ativo", b.dataset.vista === nome));
  window.scrollTo({ top: 0, behavior: "instant" in window ? "instant" : "auto" });
}

/* ---------- Verificação ---------- */
const ROTULO_ESTADO = { ok: "OK", aviso: "Aviso", falha: "Falha", info: "Info" };
let ultimaVerificacao = null;

function gerarRelatorio(dados, quando) {
  const linhas = [];
  linhas.push("PSVR no PC - Relatório de verificação");
  linhas.push("Data: " + quando.toLocaleString("pt-PT"));
  linhas.push("Plataforma: " + (dados.plataforma || "desconhecida") + (dados.windows ? "" : " (verificação completa só no Windows)"));
  if (dados.resumo) {
    linhas.push(
      "Resumo: " +
        ["ok", "aviso", "falha", "info"]
          .map((chave) => `${(dados.resumo[chave] || 0)} ${(ROTULO_ESTADO[chave] || chave).toLowerCase()}`)
          .join(", ")
    );
  }
  if (dados.sugestoes && dados.sugestoes.length) {
    linhas.push("Próximos passos: " + dados.sugestoes.map((s) => s.rotulo).join(", "));
  }
  (dados.grupos || []).forEach((grupo) => {
    linhas.push("");
    linhas.push("[" + grupo.nome + "]");
    grupo.itens.forEach((item) => {
      linhas.push(`- ${item.titulo}: ${ROTULO_ESTADO[item.estado] || item.estado} - ${item.valor}`);
      if (item.dica) linhas.push(`  ${item.dica}`);
    });
  });
  return linhas.join("\n");
}

async function copiarTexto(texto) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(texto);
      return true;
    } catch {
      // continua para o método alternativo
    }
  }
  try {
    const area = document.createElement("textarea");
    area.value = texto;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.append(area);
    area.select();
    const ok = document.execCommand("copy");
    area.remove();
    return ok;
  } catch {
    return false;
  }
}

async function copiarRelatorio() {
  if (!ultimaVerificacao) {
    toast("Faz primeiro uma verificação.");
    return;
  }
  const texto = gerarRelatorio(ultimaVerificacao.dados, ultimaVerificacao.quando);
  const ok = await copiarTexto(texto);
  toast(ok ? "Relatório copiado para a área de transferência." : "Não foi possível copiar o relatório.");
}

function reportarProblema() {
  if (!ultimaVerificacao) {
    toast("Faz primeiro uma verificação.");
    return;
  }
  const { dados, quando } = ultimaVerificacao;
  const versaoEl = document.querySelector(".rodape span");
  const versao = versaoEl ? versaoEl.textContent.trim() : "";
  const titulo = "Problema com o PSVR no PC" + (versao ? ` (${versao})` : "");

  const base = "https://github.com/xsonicxpt1/psvr-no-pc/issues/new";
  const construirUrl = (textoRelatorio) => {
    const corpo = [
      "**O que aconteceu:**",
      "(escreve aqui o que aconteceu)",
      "",
      "**Relatório da verificação** (esta issue é pública: revê o texto antes de enviar)",
      textoRelatorio,
    ].join("\n");
    return (
      base +
      "?title=" + encodeURIComponent(titulo) +
      "&body=" + encodeURIComponent(corpo.replace(/\r?\n/g, "\r\n"))
    );
  };

  // O GitHub não aceita URLs muito longos: se for preciso, corta o relatório
  // e diz para colar o texto completo com o botão «Copiar relatório».
  const relatorio = gerarRelatorio(dados, quando);
  const limiteUrl = 7000;
  let textoRelatorio = relatorio;
  let url = construirUrl(textoRelatorio);
  if (url.length > limiteUrl) {
    const nota = "\n… (relatório cortado para caber no link; usa «Copiar relatório» e cola o texto completo aqui)";
    let melhor = nota;
    let baixo = 0;
    let alto = relatorio.length;
    while (baixo <= alto) {
      const meio = Math.floor((baixo + alto) / 2);
      const tentativa = relatorio.slice(0, meio).trimEnd() + nota;
      if (construirUrl(tentativa).length <= limiteUrl) {
        melhor = tentativa;
        baixo = meio + 1;
      } else {
        alto = meio - 1;
      }
    }
    textoRelatorio = melhor;
    url = construirUrl(textoRelatorio);
  }

  const janela = window.open(url, "_blank");
  if (!janela) {
    toast("O navegador bloqueou a janela nova. Permite janelas novas e tenta outra vez.");
    return;
  }
  try { janela.opener = null; } catch { /* ignora */ }
  toast("Issue aberta no navegador. Revê o texto e clica em «Submit new issue».");
}

function mostrarVerificacao(dados) {
  const resumo = $("#resumo-verificacao");
  resumo.hidden = false;
  resumo.replaceChildren();
  const ROTULO_CHIP = {
    ok: ["OK", "OK"],
    aviso: ["aviso", "avisos"],
    falha: ["falha", "falhas"],
    info: ["informação", "informações"],
  };
  ["ok", "aviso", "falha", "info"].forEach((chave) => {
    const n = (dados.resumo && dados.resumo[chave]) || 0;
    if (!n) return;
    const chip = document.createElement("span");
    chip.className = "chip " + chave;
    const [singular, plural] = ROTULO_CHIP[chave];
    chip.textContent = `${n} ${n === 1 ? singular : plural}`;
    resumo.append(chip);
  });

  const sugestoesEl = $("#sugestoes-verificacao");
  sugestoesEl.replaceChildren();
  const sugestoes = dados.sugestoes || [];
  sugestoesEl.hidden = !sugestoes.length;
  if (sugestoes.length) {
    const tituloSug = document.createElement("strong");
    tituloSug.textContent = "Próximos passos";
    const listaSug = document.createElement("div");
    listaSug.className = "sugestoes-acoes";
    sugestoes.forEach((s) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "botao";
      b.textContent = s.rotulo;
      b.addEventListener("click", () => abrir(s.chave));
      listaSug.append(b);
    });
    sugestoesEl.append(tituloSug, listaSug);
  }

  const contentor = $("#resultado-verificacao");
  contentor.replaceChildren();
  (dados.grupos || []).forEach((grupo) => {
    const secao = document.createElement("section");
    const h = document.createElement("h2");
    h.className = "grupo-titulo";
    h.textContent = grupo.nome;
    secao.append(h);

    grupo.itens.forEach((item) => {
      const bloco = document.createElement("div");
      bloco.className = "verificacao " + item.estado;

      const ponto = document.createElement("span");
      ponto.className = "ponto";
      ponto.setAttribute("aria-hidden", "true");

      const corpo = document.createElement("div");
      corpo.className = "verificacao-corpo";

      const topo = document.createElement("div");
      topo.className = "verificacao-topo";
      const titulo = document.createElement("strong");
      titulo.textContent = item.titulo;
      const estadoTxt = document.createElement("span");
      estadoTxt.className = "estado-txt";
      estadoTxt.textContent = ROTULO_ESTADO[item.estado] || item.estado;
      topo.append(titulo, estadoTxt);

      const valor = document.createElement("div");
      valor.className = "verificacao-valor";
      valor.textContent = item.valor;

      corpo.append(topo, valor);
      if (item.dica) {
        const dica = document.createElement("div");
        dica.className = "verificacao-dica";
        dica.textContent = item.dica;
        corpo.append(dica);
      }

      bloco.append(ponto, corpo);
      secao.append(bloco);
    });

    contentor.append(secao);
  });
}

async function verificar() {
  const botao = $("#btn-verificar");
  botao.disabled = true;
  botao.textContent = "A verificar…";
  try {
    const dados = await api("/api/verificar");
    mostrarVerificacao(dados);
    const agora = new Date();
    ultimaVerificacao = { dados, quando: agora };
    $("#btn-copiar").disabled = false;
    $("#btn-reportar").disabled = false;
    $("#quando-verificado").textContent =
      "Última verificação às " +
      agora.toLocaleTimeString("pt-PT", { hour: "2-digit", minute: "2-digit" }) +
      (dados.windows ? "" : " · verificação completa só no Windows");
  } catch (erro) {
    toast(erro.message || "Não foi possível verificar o PC.");
  } finally {
    botao.disabled = false;
    botao.textContent = "Verificar agora";
  }
}

/* ---------- Log do SteamVR ---------- */
function mostrarLogSteamvr(dados) {
  const contentor = $("#resultado-log-steamvr");
  contentor.replaceChildren();
  contentor.hidden = false;

  if (!dados || !dados.encontrado) {
    const aviso = document.createElement("p");
    aviso.className = "log-aviso";
    aviso.textContent = (dados && dados.mensagem) || "Não foi possível ler o log do SteamVR.";
    contentor.append(aviso);
    return;
  }

  const meta = document.createElement("p");
  meta.className = "log-meta";
  meta.textContent = `${dados.ficheiro} · ${dados.quando} · ${dados.linhas} linhas · ${dados.caminho}`;
  contentor.append(meta);

  const itens = dados.itens || [];
  if (!itens.length) {
    const ok = document.createElement("div");
    ok.className = "diagnostico-item ok";
    const titulo = document.createElement("strong");
    titulo.textContent = "Não encontrei erros no log do SteamVR";
    const texto = document.createElement("p");
    texto.className = "diagnostico-linha";
    texto.textContent = "O log existe e não tem erros conhecidos. Se o problema continuar, vê as perguntas frequentes ou copia o relatório da verificação.";
    ok.append(titulo, texto);
    contentor.append(ok);
    return;
  }

  itens.forEach((item) => {
    const bloco = document.createElement("div");
    bloco.className = "diagnostico-item";

    const titulo = document.createElement("strong");
    titulo.textContent = item.titulo;

    const causa = document.createElement("p");
    causa.className = "diagnostico-linha";
    const causaRotulo = document.createElement("span");
    causaRotulo.className = "diagnostico-rotulo";
    causaRotulo.textContent = "Causa provável: ";
    causa.append(causaRotulo, document.createTextNode(item.causa));

    const solucao = document.createElement("p");
    solucao.className = "diagnostico-linha";
    const solucaoRotulo = document.createElement("span");
    solucaoRotulo.className = "diagnostico-rotulo";
    solucaoRotulo.textContent = "Solução: ";
    solucao.append(solucaoRotulo, document.createTextNode(item.solucao));

    bloco.append(titulo, causa, solucao);

    if (item.trecho) {
      const trecho = document.createElement("p");
      trecho.className = "diagnostico-trecho";
      const code = document.createElement("code");
      code.textContent = item.trecho;
      trecho.append("No log: ", code);
      bloco.append(trecho);
    }

    if (item.chave) {
      const acoes = document.createElement("div");
      acoes.className = "passo-acoes";
      const b = document.createElement("button");
      b.type = "button";
      b.className = "botao";
      b.textContent = item.rotulo || "Abrir";
      b.addEventListener("click", () => abrir(item.chave));
      acoes.append(b);
      bloco.append(acoes);
    }

    contentor.append(bloco);
  });
}

async function lerLogSteamvr() {
  const botao = $("#btn-log-steamvr");
  botao.disabled = true;
  botao.textContent = "A ler…";
  try {
    const dados = await api("/api/steamvr-log");
    mostrarLogSteamvr(dados);
  } catch (erro) {
    toast(erro.message || "Não foi possível ler o log do SteamVR.");
  } finally {
    botao.disabled = false;
    botao.textContent = "Ler log do SteamVR";
  }
}

/* ---------- Arranque ---------- */
function ligarEventos() {
  $$(".nav").forEach((b) => b.addEventListener("click", () => mudarVista(b.dataset.vista)));
  $("#btn-verificar").addEventListener("click", verificar);
  $("#btn-copiar").addEventListener("click", copiarRelatorio);
  $("#btn-reportar").addEventListener("click", reportarProblema);
  $("#btn-atualizar").addEventListener("click", atualizarApp);
  $("#btn-log-steamvr").addEventListener("click", lerLogSteamvr);
  $$("[data-abrir]").forEach((b) => b.addEventListener("click", () => abrir(b.dataset.abrir)));
}

async function iniciar() {
  ligarEventos();
  try {
    const guardado = await api("/api/estado");
    estado = { psvr: guardado.psvr || [], psvr2: guardado.psvr2 || [] };
  } catch {
    estado = { psvr: [], psvr2: [] };
  }
  renderizarGuia("psvr");
  renderizarGuia("psvr2");
}

iniciar();
