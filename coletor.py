<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Radar Engenheiro Coelho — Dados Oficiais da Câmara</title>
  <style>
    :root {
      --bg: #ffffff;
      --surface: #f8fafc;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #475569;
      --red: #dc2626;
      --red-soft: #fef2f2;
      --blue: #1d4ed8;
      --blue-soft: #eff6ff;
      --green: #15803d;
      --green-soft: #f0fdf4;
      --amber: #b45309;
      --amber-soft: #fffbeb;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { background: var(--bg); color: var(--text); line-height: 1.55; padding-bottom: 64px; }
    .container { max-width: 920px; margin: 0 auto; padding: 0 18px; }

    header { border-bottom: 2px solid var(--text); padding: 28px 0 22px; margin-bottom: 28px; }
    .logo { font-size: 26px; font-weight: 900; letter-spacing: -0.8px; text-transform: uppercase; display: flex; align-items: center; gap: 8px; }
    .logo-icon { color: var(--red); font-weight: 900; }
    .lead { font-size: 16px; color: var(--muted); margin-top: 8px; max-width: 680px; }
    .meta-bar { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: 14px; font-size: 13px; color: var(--muted); }
    .pill-live { background: var(--green-soft); color: var(--green); font-weight: 700; padding: 3px 10px; border-radius: 999px; border: 1px solid #bbf7d0; }

    h2 { font-size: 20px; font-weight: 800; margin: 36px 0 6px; letter-spacing: -0.3px; }
    .sec-desc { font-size: 14px; color: var(--muted); margin-bottom: 16px; }

    .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 12px; }
    .stat-card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }
    .stat-num { font-size: 30px; font-weight: 900; color: var(--text); line-height: 1.1; }
    .stat-card.highlight .stat-num { color: var(--red); }
    .stat-label { font-size: 13px; font-weight: 700; color: var(--muted); margin-top: 6px; }

    .regra-box { background: var(--surface); border-left: 4px solid var(--text); padding: 14px 16px; font-size: 13px; color: var(--muted); margin-top: 14px; border-radius: 0 8px 8px 0; }

    /* Problemas que não somem */
    .recorrentes-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 12px; }
    .rec-card { background: var(--red-soft); border: 1px solid #fecaca; border-radius: 10px; padding: 14px; }
    .rec-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
    .rec-local { font-weight: 800; font-size: 15px; color: var(--text); }
    .rec-count { background: var(--red); color: #fff; font-size: 12px; font-weight: 800; padding: 2px 8px; border-radius: 999px; }
    .rec-dates { font-size: 12px; color: var(--muted); }
    .rec-btn { margin-top: 8px; background: none; border: none; color: var(--red); font-weight: 700; font-size: 13px; cursor: pointer; text-decoration: underline; padding: 0; }

    /* Vereadores */
    .ver-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(155px, 1fr)); gap: 12px; }
    .ver-card { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px 10px; text-align: center; text-decoration: none; color: inherit; transition: 0.15s; }
    .ver-card:hover { border-color: var(--text); background: var(--surface); }
    .ver-foto { width: 64px; height: 64px; border-radius: 50%; object-fit: cover; border: 2px solid var(--border); margin-bottom: 8px; background: var(--surface); }
    .ver-nome { font-size: 14px; font-weight: 700; line-height: 1.25; }
    .ver-partido { font-size: 12px; font-weight: 800; color: var(--blue); margin-top: 4px; }
    .ver-link-tag { display: inline-block; font-size: 11px; color: var(--muted); margin-top: 6px; text-decoration: underline; }

    /* Busca e Propostas */
    .search-panel { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px; margin-bottom: 16px; }
    input[type="text"] { width: 100%; padding: 12px 14px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 15px; background: #fff; color: var(--text); }
    input[type="text"]:focus { outline: 2px solid var(--text); border-color: var(--text); }
    .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .filter-btn { background: #fff; border: 1px solid var(--border); color: var(--text); padding: 6px 12px; border-radius: 999px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .filter-btn.active { background: var(--text); color: #fff; border-color: var(--text); }

    .prop-list { display: flex; flex-direction: column; gap: 12px; }
    .prop-card { border: 1px solid var(--border); border-radius: 10px; padding: 16px; background: #fff; }
    .prop-header { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
    .tag { font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 6px; }
    .tag-melhoria { background: var(--amber-soft); color: var(--amber); }
    .tag-cobranca { background: var(--red-soft); color: var(--red); }
    .tag-lei { background: var(--blue-soft); color: var(--blue); }
    .tag-homenagem { background: #f3e8ff; color: #7e22ce; }
    .tag-outros { background: var(--surface); color: var(--muted); }
    .prop-date { font-size: 12px; color: var(--muted); font-weight: 600; }
    .prop-desc { font-size: 14px; color: var(--text); margin-bottom: 10px; }
    .prop-footer { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; font-size: 13px; }
    .prop-autor { color: var(--muted); font-weight: 600; }
    .fonte-link { color: var(--blue); font-weight: 700; text-decoration: none; }
    .fonte-link:hover { text-decoration: underline; }

    footer { margin-top: 48px; padding-top: 24px; border-top: 1px solid var(--border); font-size: 13px; color: var(--muted); }
    footer ul { margin: 10px 0 16px 18px; display: flex; flex-direction: column; gap: 6px; }
  </style>
</head>
<body>
  <header>
    <div class="container">
      <div class="logo"><span class="logo-icon">((•))</span> RADAR ENGENHEIRO COELHO</div>
      <p class="lead">O que os vereadores de Engenheiro Coelho (SP) realmente pedem, cobram e propõem — organizado em linguagem simples, só com dados oficiais.</p>
      <div class="meta-bar">
        <span class="pill-live" id="atualizado">Carregando dados oficiais...</span>
        <a class="fonte-link" href="https://camaraengenheirocoelho.sp.gov.br" target="_blank" rel="noopener">Fonte oficial: Câmara Municipal ↗</a>
      </div>
    </div>
  </header>

  <main class="container">
    <h2>1. Trabalho vs. Homenagem</h2>
    <p class="sec-desc">Câmara tem muito tipo de documento. Aqui separamos o que é pedido de melhoria nos bairros, cobrança, proposta de lei e homenagem.</p>
    <div class="stats-grid" id="stats"></div>
    <div class="regra-box">
      <strong>Como classificamos:</strong> Indicações de manutenção, asfalto, iluminação e limpeza entram em <em>Pedidos de melhoria</em>; Requerimentos de fiscalização entram em <em>Perguntas e cobranças</em>; Projetos de Lei/Decreto entram em <em>Propostas de lei</em>; Moções e títulos entram em <em>Homenagens</em>.
    </div>

    <h2>2. Problemas que não somem (Pedidos repetidos por rua ou bairro)</h2>
    <p class="sec-desc">Cruzamos os pedidos para mostrar quando o mesmo endereço volta várias vezes nas solicitações dos vereadores.</p>
    <div class="recorrentes-list" id="recorrentes"></div>
    <div class="regra-box">
      <strong>Nota importante:</strong> Pedido repetido na Câmara não prova por si só que a Prefeitura ignorou o local — pode indicar demanda contínua, nova etapa de obra ou pedidos simultâneos de vereadores diferentes.
    </div>

    <h2>3. Vereadores em exercício</h2>
    <p class="sec-desc">Mesma régua para todos, de todos os partidos. Clique no nome para abrir a ficha oficial na Câmara.</p>
    <div class="ver-grid" id="vereadores"></div>

    <h2>4. Busca por bairro, rua, vereador ou tema</h2>
    <p class="sec-desc">Digite o nome da sua rua ou bairro para ver tudo o que já foi pedido para lá e por quem.</p>
    <div class="search-panel">
      <input type="text" id="busca" placeholder="Ex: Rua..., Jardim..., asfalto, iluminação, saúde..." />
      <div class="filters" id="filtros"></div>
    </div>
    <div class="prop-list" id="propostas"></div>

    <footer>
      <strong>Compromissos de transparência deste painel:</strong>
      <ul>
        <li><strong>Só dado oficial:</strong> Nenhuma informação vem de print, boato ou reportagem — tudo é coletado automaticamente do portal público da Câmara.</li>
        <li><strong>Sem nota nem opinião:</strong> Este site não dá nota nem classifica vereador como "bom" ou "ruim"; apenas exibe os registros oficiais com link para a fonte.</li>
        <li><strong>Porta aberta para correção:</strong> Encontrou algum número divergente ou erro de classificação? <a class="fonte-link" href="https://github.com" target="_blank" rel="noopener">Avise por aqui para corrigirmos rápido ↗</a>.</li>
      </ul>
    </footer>
  </main>

  <script>
    let todasPropostas = [];
    let categoriaAtiva = "Todas";

    function classeTag(cat) {
      if (cat === "Pedidos de melhoria") return "tag-melhoria";
      if (cat === "Perguntas e cobranças") return "tag-cobranca";
      if (cat === "Propostas de lei") return "tag-lei";
      if (cat === "Homenagens") return "tag-homenagem";
      return "tag-outros";
    }

    function detectarLocaisRepetidos(propostas) {
      const mapa = {};
