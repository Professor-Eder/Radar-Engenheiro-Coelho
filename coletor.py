import json
import re
from datetime import datetime
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.camaraengenheirocoelho.sp.gov.br"
PARTIDOS_REGEX = r"\b(MDB|PL|PP|PSD|PSDB|PT|PODEMOS|Podemos|Republicanos|REPUBLICANOS|PMB|UNIÃO|União|PDT|PSB|PV|CIDADANIA|SOLIDARIEDADE|AVANTE|PRD)\b"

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
        if len(texto) < 30 or len(texto) > 1600:
            continue
        if not any(k in texto.lower() for k in ["indicação", "requerimento", "moção", "projeto de lei", "projeto de decreto", "projeto de resolução", "emenda", "plc", "comunicação", "veto"]):
            continue

        data_match = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto)
        if not data_match:
            continue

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

def clicar_proxima_pagina(page, num_proxima: int) -> bool:
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(800)

    # Procura dentro de qualquer elemento de paginação que contenha '«' ou '»'
    candidatos = [
        f"nav a:text-is('{num_proxima}')",
        f".pagination a:text-is('{num_proxima}')",
        f"ul a:text-is('{num_proxima}')",
        f"div a:text-is('{num_proxima}')",
        "a:text-is('»')",
        "a:text-is('›')",
        "button:text-is('»')",
    ]
    for sel in candidatos:
        els = page.locator(sel)
        total = els.count()
        for idx in range(total):
            el = els.nth(idx)
            try:
                if el.is_visible():
                    # Garante que está na metade inferior da página (onde fica a paginação)
                    box = el.bounding_box()
                    if box and box["y"] > 300:
                        el.click(timeout=5000)
                        page.wait_for_load_state("networkidle", timeout=15000)
                        page.wait_for_timeout(1800)
                        return True
            except Exception:
                continue
    return False

def main():
    vereadores = []
    propostas = []
    vistos = set()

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
        page.wait_for_timeout(2500)
        vereadores = extrair_vereadores(page.content(), url_ver)

        # 2. Abre /tramitacoes e avança clicando na barra « 1 2 3 4 5 6 7 »
        url_tram = f"{BASE_URL}/tramitacoes"
        page.goto(url_tram, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)

        for pag in range(1, 20):
            novas = extrair_propostas(page.content(), page.url, vistos)
            propostas.extend(novas)
            print(f"Página {pag} ({page.url}): +{len(novas)} itens (Total: {len(propostas)})")
            if pag > 1 and len(novas) == 0:
                break
            if not clicar_proxima_pagina(page, pag + 1):
                print("Fim da paginação encontrado.")
                break

        browser.close()

    if len(vereadores) == 0 and len(propostas) == 0:
        print("Coleta vazia ignorada para proteger dados existentes.")
        return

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

    print(f"Coleta finalizada: {len(vereadores)} vereadores e {len(propostas)} propostas.")

if __name__ == "__main__":
    main()
