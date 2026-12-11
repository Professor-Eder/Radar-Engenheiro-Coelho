<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Radar Engenheiro Coelho</title>
  <style>
    :root {
      --bg: #ffffff;
      --surface: #f1f5f9;
      --border: #94a3b8;
      --text: #020617;
      --muted: #334155;
      --red: #b91c1c;
      --red-bg: #fef2f2;
      --blue: #1e40af;
      --blue-bg: #eff6ff;
      --amber: #b45309;
      --amber-bg: #fffbeb;
      --purple: #6b21a8;
      --purple-bg: #faf5ff;
      --green: #15803d;
      --green-bg: #dcfce7;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
    body { background: var(--bg); color: var(--text); line-height: 1.5; padding-bottom: 64px; }
    .wrap { max-width: 920px; margin: 0 auto; padding: 0 16px; }

    header { border-bottom: 3px solid var(--text); padding: 24px 0 20px; margin-bottom: 24px; background: #fff; }
    .brand { font-size: 25px; font-weight: 900; text-transform: uppercase; letter-spacing: -0.5px; }
    .brand span { color: var(--red); }
    .sub { color: var(--muted); font-size: 15px; margin-top: 6px; font-weight: 500; }
    .status { display: inline-block; margin-top: 12px; font-size: 13px; font-weight: 800; color: var(--green); background: var(--green-bg); border: 1px solid #86efac; padding: 4px 12px; border-radius: 999px; }

    h2 { font-size: 20px; font-weight: 900; margin: 34px 0 6px; color: var(--text); }
    .desc { font-size: 14px; color: var(--muted); margin-bottom: 14px; }

    /* KPIs com borda de alto contraste */
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; }
    .card { background: #fff; border: 2px solid #cbd5e1; border-radius: 10px; padding: 14px; }
    .card.destaque { border-color: var(--red); background: var(--red-bg); }
    .num { font-size: 30px; font-weight: 900; color: var(--text); line-height: 1.1; }
    .num.red { color: var(--red); }
    .lbl { font-size: 13px; font-weight: 800; color: var(--muted); margin-top: 6px; }

    /* Gráficos de Barras Horizontais (Alto Contraste) */
    .chart-box { background: #fff; border: 2px solid #cbd5e1; border-radius: 10px; padding: 16px; margin-top: 14px; }
    .chart-title { font-size: 14px; font-weight: 800; margin-bottom: 12px; text-transform: uppercase; color: var(--muted); }
    .bar-row { margin-bottom: 12px; }
    .bar-row:last-child { margin-bottom: 0; }
    .bar-meta { display: flex; justify-content: space-between; font-size: 13px; font-weight: 800; margin-bottom: 4px; }
    .bar-track { width: 100%; height: 14px; background: #e2e8f0; border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; border-radius: 999px; transition: width 0.4s ease; }

    /* Ruas e bairros repetidos */
    .rep-card { background: var(--red-bg); border: 2px solid #f87171; border-radius: 10px; padding: 14px; cursor: pointer; }
    .rep-card:hover { background: #fee2e2; }
    .rep-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .rep-badge { background: var(--red); color: #fff; font-size: 12px; font-weight: 900; padding: 2px 8px; border-radius: 999px; }
    .rep-name { font-size: 14px; font-weight: 900; color: var(--text); margin-top: 6px; }
    .rep-hint { font-size: 12px; font-weight: 700; color: var(--red); margin-top: 6px; text-decoration: underline; }

    /* Vereadores */
    .ver-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
    .ver { background: #fff; border: 2px solid #cbd5e1; border-radius: 10px; padding: 12px; text-align: center; text-decoration: none; color: inherit; }
    .ver:hover { border-color: var(--text); background: var(--surface); }
    .ver img { width: 64px; height: 64px; border-radius: 50%; object-fit: cover; border: 2px solid var(--text); margin-bottom: 8px; }
    .ver-n { font-size: 14px; font-weight: 800; color: var(--text); }
    .ver-p { display: inline-block; font-size: 11px; font-weight: 900; color: #fff; background: var(--blue); padding: 2px 8px; border-radius: 4px; margin-top: 6px; }

    /* Busca e Lista */
    .box { background: var(--surface); border: 2px solid #cbd5e1; border-radius: 10px; padding: 14px; margin-bottom: 14px; }
    input { width: 100%; padding: 12px; border: 2px solid #64748b; border-radius: 8px; font-size: 15px; font-weight: 600; background: #fff; color: var(--text); }
    .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
    .tab { background: #fff; border: 2px solid #94a3b8; color: var(--text); padding: 6px 12px; border-radius: 999px; font-size: 13px; font-weight: 800; cursor: pointer; }
    .tab.on { background: var(--text); color: #fff; border-color: var(--text); }

    .item { border: 2px solid #cbd5e1; border-radius: 10px; padding: 14px; margin-bottom: 10px; background: #fff; }
    .item-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
    .pill { font-size: 12px; font-weight: 800; padding: 3px 9px; border-radius: 6px; }
    .p-melhoria { background: var(--amber-bg); color: var(--amber); border: 1px solid #fcd34d; }
    .p-cobranca { background: var(--red-bg); color: var(--red); border: 1px solid #fca5a5; }
    .p-lei { background: var(--blue-bg); color: var(--blue); border: 1px solid #93c5fd; }
    .p-homenagem { background: var(--purple-bg); color: var(--purple); border: 1px solid #d8b4fe; }
    .p-outros { background: var(--surface); color: var(--muted); border: 1px solid #cbd5e1; }
    .item-date { font-size: 12px; font-weight: 700; color: var(--muted); }
    .item p { font-size: 14px; color: var(--text); margin-bottom: 10px; }
    .lnk { color: var(--blue); font-size: 13px; font-weight: 800; text-decoration: underline; }
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div class="brand"><span>((•))</span> Radar Engenheiro Coelho</div>
      <p class="sub">Dados oficiais da Câmara Municipal organizados em linguagem simples.</p>
      <div class="status" id="st">Carregando dados oficiais...</div>
    </div>
  </header>

  <main class="wrap">
    <h2>1. Trabalho vs. Homenagem</h2>
    <p class="desc">Proporção entre pedidos nos bairros, cobranças, leis e homenagens na Câmara.</p>
    <div class="grid" id="kpis"></div>
    <div class="chart-box" id="chart-cats"></div>

    <h2>2. Problemas que não somem</h2>
    <p class="desc">Ruas, avenidas e bairros que aparecem em 2 ou mais pedidos dos vereadores (toque para filtrar).</p>
    <div class="grid" id="rep"></div>

    <h2>3. Vereadores em exercício</h2>
    <p class="desc">Toque no crachá para abrir a ficha oficial na Câmara Municipal.</p>
    <div class="ver-grid" id="vers"></div>
    <div class="chart-box" id="chart-vers"></div>

    <h2>4. Busca por rua, bairro ou vereador</h2>
    <div class="box">
      <input type="text" id="q" placeholder="Digite rua, bairro, tema ou vereador..." />
      <div class="tabs" id="tabs"></div>
    </div>
    <div id="lista"></div>
  </main>

  <script>
    var itens = [];
    var catAtual = "Todas";

    function corPill(cat) {
      if (cat === "Pedidos de melhoria") return "p-melhoria";
      if (cat === "Perguntas e cobranças") return "p-cobranca";
      if (cat === "Propostas de lei") return "p-lei";
      if (cat === "Homenagens") return "p-homenagem";
      return "p-outros";
    }

    function normalizarLocal(str) {
      return str
        .replace(/\s+/g, " ")
        .replace(/^(RUA|AVENIDA|AV\.?|JARDIM|JD\.?|PARQUE|VILA|BAIRRO|RESIDENCIAL|ESTRADA|PRAÇA|VICINAL)\s+/i, function(m) {
          var p = m.trim().toUpperCase();
          if (p.indexOf("AV") === 0) return "Avenida ";
          if (p.indexOf("JD") === 0) return "Jardim ";
          return p.charAt(0) + p.slice(1).toLowerCase() + " ";
        })
        .split(/[,.;\-\n\)\("]/)[0]
        .replace(/\b(NO|NA|DO|DA|DOS|DAS|EM|COM|PARA|PROXIMO|PRÓXIMO|ENTRE)\b.*$/i, "")
        .trim();
    }

    function filtrarLocal(nome) {
      var input = document.getElementById("q");
      input.value = nome;
      desenhar();
      input.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    function desenhar() {
      var termo = document.getElementById("q").value.toLowerCase().trim();
      var filtrados = itens.filter(function(p) {
        var okCat = catAtual === "Todas" || p.categoria === catAtual;
        var okTxt = !termo || ((p.descricao || "") + " " + (p.autor || "")).toLowerCase().indexOf(termo) !== -1;
        return okCat && okTxt;
      });
      var box = document.getElementById("lista");
      if (!filtrados.length) {
        box.innerHTML = "<div class='box'>Nenhuma proposta encontrada para esta busca.</div>";
        return;
      }
      box.innerHTML = filtrados.slice(0, 120).map(function(p) {
        return "<div class='item'><div class='item-top'><span class='pill " + corPill(p.categoria) + "'>" + p.categoria + "</span><span class='item-date'>" + (p.data || "") + "</span></div><p>" + p.descricao + "</p><a class='lnk' href='" + p.url + "' target='_blank'>Conferir na fonte oficial ↗</a></div>";
      }).join("");
    }

    fetch("./dados.json?v=" + Date.now())
      .then(function(r) { return r.json(); })
      .then(function(d) {
        document.getElementById("st").textContent = "Atualizado em " + d.atualizado_em;
        var total = d.totais.propostas || 1;
        var c = d.totais.por_categoria || {};

        var kpis = [
          { n: d.totais.propostas || 0, l: "Propostas analisadas", r: true },
          { n: c["Pedidos de melhoria"] || 0, l: "Pedidos de melhoria" },
          { n: c["Perguntas e cobranças"] || 0, l: "Perguntas e cobranças" },
          { n: c["Propostas de lei"] || 0, l: "Propostas de lei" },
          { n: c["Homenagens"] || 0, l: "Homenagens" },
          { n: d.totais.vereadores || 0, l: "Vereadores ativos" }
        ];
