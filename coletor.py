import json
import re
import time
from datetime import datetime
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

BASE_URL = "https://camaraengenheirocoelho.sp.gov.br"
PARTIDOS_REGEX = r"\b(MDB|PL|PP|PSD|PSDB|PT|PODEMOS|Podemos|Republicanos|REPUBLICANOS|PMB|UNIÃO|União|PDT|PSB|PV|CIDADANIA|SOLIDARIEDADE|AVANTE|PRD)\b"

MAX_PAGINAS = 100          # trava de segurança
TOTAL_ESPERADO = 389       # apenas informativo (aviso no final)

# Seletores do botão "Próxima", do mais específico ao mais genérico
SELETORES_PROXIMA = [
    "a[rel='next']",
    "li.next:not(.disabled) a",
    ".pagination li.next:not(.disabled) a",
    "a:has-text('Próxima')",
    "a:has-text('Próximo')",
    "button:has-text('Próxima')",
    "button:has-text('Próximo')",
    "a:has-text('›')",
    "a:has-text('»')",
    "a:has-text('>')",
]


def classificar_proposta(texto: str) -> str:
    t = texto.lower()
    if "indicação" in t or "indicacao" in t:
        return "Pedidos de melhoria"
    if "requerimento" in t:
        return "Perguntas e cobranças"
    if "moção" in t or "mocao" in t:
        return "Homenagens"
    if any(p in t for p in ["projeto de lei", "projeto de decreto", "projeto de resolução", "emenda", "plc", "subemenda", "veto"]):
        return "Propostas de lei"
    return "Outros"


def extrair_vereadores(html: str, page_url: str):
    soup = BeautifulSoup(html, "html.parser")
    vereadores = []
    vistos = set()

    for tag in soup.find_all(["div", "article", "li", "a"]):
        linhas = [l.strip() for l in tag.get_text("\n", strip=True).split("\n") if l.strip()]
        if 2 <= len(linhas) <= 5:
            for i in range(len(linhas) - 1):
                nome, partido_cand = linhas[i], linhas[i + 1]
                if re.fullmatch(PARTIDOS_REGEX, partido_cand, re.IGNORECASE) and 4 <= len(nome) <= 60:
                    if nome in vistos or any(p in nome.lower() for p in ["legislatura", "outros", "comissões", "exercício", "mesa"]):
                        continue
                    vistos.add(nome)

                    link = tag if tag.name == "a" else tag.find("a", href=True)
                    if not link:
                        link = tag.find_parent("a", href=True)
                    href = urljoin(BASE_URL, link["href"]) if link and link.get("href") else page_url

                    img = tag.find("img") or (tag.parent.find("img") if tag.parent else None)
                    foto = urljoin(BASE_URL, img["src"]) if img and img.get("src") else ""

                    vereadores.append({
                        "nome": nome,
                        "partido": partido_cand.upper(),
                        "foto": foto,
                        "url": href,
                    })
    return vereadores


def extrair_propostas(html: str, page_url: str, vistos: set):
    soup = BeautifulSoup(html, "html.parser")
    novas = []

    for bloco in soup.find_all(["div", "article", "li", "tr"]):
        texto = " ".join(bloco.get_text(" ", strip=True).split())
        if len(texto) < 35 or len(texto) > 1600:
            continue
        if not any(k in texto.lower() for k in ["indicação", "requerimento", "moção", "projeto de lei", "projeto de decreto", "projeto de resolução", "emenda", "plc"]):
            continue

        data_match = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto)
        if not data_match:
            continue

        # Evita blocos pais que repetem várias datas/proposições juntas
        if len(re.findall(r"\b\d{2}/\d{2}/\d{4}\b", texto)) > 2:
            continue

        chave = texto[:140]
        if chave in vistos:
            continue
        vistos.add(chave)

        autor_match = re.search(r"Autoria:\s*(.*?)(?=Situação:|$)", texto)
        autor = autor_match.group(1).strip() if autor_match else ""

        link = bloco.find("a", href=True)
        href = urljoin(BASE_URL, link["href"]) if link and link.get("href") else page_url

        novas.append({
            "titulo": texto[:160],
            "descricao": texto,
            "autor": autor,
            "categoria": classificar_proposta(texto),
            "data": data_match.group(1),
            "url": href,
        })
    return novas


# ---------------------------------------------------------------------------
# Paginação por clique
# ---------------------------------------------------------------------------

def achar_botao_proxima(page):
    """Retorna o locator do botão 'Próxima' visível e habilitado, ou None."""
    for sel in SELETORES_PROXIMA:
        try:
            candidatos = page.locator(sel)
            for i in range(candidatos.count()):
                el = candidatos.nth(i)
                if not el.is_visible():
                    continue
                if not el.is_enabled():
                    continue
                # ignora botões marcados como desabilitados via classe/aria
                desabilitado = el.evaluate(
                    """e => {
                        const bad = /disabled|inactive/i;
                        return e.getAttribute('aria-disabled') === 'true'
                            || bad.test(e.className || '')
                            || (e.parentElement && bad.test(e.parentElement.className || ''));
                    }"""
                )
                if desabilitado:
                    continue
                return el
        except Exception:
            continue
    return None


def achar_link_numero(page, numero: int):
    """Fallback: procura o link numerado da próxima página (ex.: '2', '3'...)."""
    for sel in [".pagination a", "ul.pager a", "nav a", "a"]:
        try:
            loc = page.locator(sel).filter(has_text=re.compile(rf"^\s*{numero}\s*$"))
            for i in range(loc.count()):
                el = loc.nth(i)
                if el.is_visible() and el.is_enabled():
                    return el
        except Exception:
            continue
    return None


def esperar_novas(page, vistos, tentativas=8, intervalo_ms=1000):
    """Espera o conteúdo mudar após o clique (funciona com AJAX ou navegação)."""
    for _ in range(tentativas):
        page.wait_for_timeout(intervalo_ms)
        try:
            novas = extrair_propostas(page.content(), page.url, vistos)
        except Exception:
            # página no meio de uma navegação
            continue
        if novas:
            return novas
    return []


def coletar_tramitacoes(page):
    url_tram = f"{BASE_URL}/tramitacoes"
    page.goto(url_tram, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)

    vistos = set()
    propostas = []

    # Página 1
    novas = extrair_propostas(page.content(), page.url, vistos)
    propostas.extend(novas)
    print(f"Página 1: {len(novas)} itens (total {len(propostas)})")

    for numero in range(2, MAX_PAGINAS + 1):
        botao = achar_botao_proxima(page)
        if botao is None:
            botao = achar_link_numero(page, numero)
        if botao is None:
            print("Botão de próxima página não encontrado — fim da paginação.")
            break

        try:
            botao.scroll_into_view_if_needed()
            botao.click(timeout=10000)
        except PWTimeout:
            print("Não foi possível clicar na paginação — encerrando.")
            break

        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except PWTimeout:
            pass

        novas = esperar_novas(page, vistos)
        if not novas:
            print(f"Página {numero}: nenhum item novo — fim da paginação.")
            break

        propostas.extend(novas)
        print(f"Página {numero}: {len(novas)} itens (total {len(propostas)})")

        if TOTAL_ESPERADO and len(propostas) >= TOTAL_ESPERADO:
            break

    if TOTAL_ESPERADO and len(propostas) != TOTAL_ESPERADO:
        print(f"Aviso: esperados {TOTAL_ESPERADO} itens, coletados {len(propostas)}.")

    return propostas


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
            locale="pt-BR"
        )
        page = context.new_page()

        # 1. Coleta Vereadores
        url_ver = f"{BASE_URL}/camara/membros/exercicio/0"
        page.goto(url_ver, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)
        vereadores = extrair_vereadores(page.content(), url_ver)

        # 2. Coleta Tramitações (clicando na paginação até o fim)
        propostas = coletar_tramitacoes(page)

        browser.close()

    resumo_categorias = {}
    for item in propostas:
        cat = item["categoria"]
        resumo_categorias[cat] = resumo_categorias.get(cat, 0) + 1

    saida = {
        "municipio": "Engenheiro Coelho - SP",
        "fonte": BASE_URL,
        "atualizado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "totais": {
            "vereadores": len(vereadores),
            "propostas": len(propostas),
            "por_categoria": resumo_categorias,
        },
        "vereadores": vereadores,
        "propostas": propostas,
    }

    with open("dados.json", "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)

    print(f"Coleta Playwright concluída: {len(vereadores)} vereadores e {len(propostas)} propostas.")


if __name__ == "__main__":
    main()
