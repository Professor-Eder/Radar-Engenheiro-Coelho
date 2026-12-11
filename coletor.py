import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.camaraengenheirocoelho.sp.gov.br"
URL_TRAMITACOES = f"{BASE_URL}/tramitacoes"
URL_VEREADORES = f"{BASE_URL}/camara/membros/legislaturas"


def limpar_texto(texto: str) -> str:
    return re.sub(r"\s+", " ", (texto or "")).strip()


def classificar_categoria(titulo: str, descricao: str) -> str:
    txt = f"{titulo} {descricao}".lower()
    if any(k in txt for k in ["moção", "mocao", "pesar", "aplauso", "congratula", "homenag", "título de cidad"]):
        return "Homenagens"
    if any(k in txt for k in ["requerimento", "pedido de informa", "fiscaliza", "esclarec", "cobran"]):
        return "Perguntas e cobranças"
    if any(k in txt for k in ["indicação", "indicacao", "manutenção", "manutencao", "tapa-buraco", "iluminação", "limpeza", "asfalto", "saúde", "escola", "creche", "trânsito"]):
        return "Pedidos de melhoria"
    if any(k in txt for k in ["projeto de lei", "plc", "emenda", "decreto legislativo", "resolução", "resolucao"]):
        return "Propostas de lei"
    return "Outros"


def extrair_vereadores(page) -> list:
    vereadores = []
    try:
        page.goto(URL_VEREADORES, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        soup = BeautifulSoup(page.content(), "html.parser")

        vistos = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/camara/membros/" not in href or "legislaturas" in href:
                continue

            card = a.find_parent(["div", "article", "li"]) or a
            texto_card = limpar_texto(card.get_text(" ", strip=True))
            if not texto_card or any(x in texto_card.lower() for x in ["afastado", "mandato extinto", "08ª legislatura"]):
                continue

            nome_el = card.find(["h2", "h3", "h4", "strong", "b"]) or a
            nome = limpar_texto(nome_el.get_text(" ", strip=True))
            if not nome or len(nome) < 4 or nome in vistos:
                continue

            partido = "S/P"
            m_partido = re.search(
                r"\b(REPUBLICANOS|PL|PSD|PP|MDB|PT|PSDB|UNIÃO|UNIAO|PODEMOS|PRD|AVANTE|SOLIDARIEDADE|PDT|PSB|CIDADANIA|NOVO|DC|MOBILIZA|AGIR|PMB)\b",
                texto_card.upper(),
            )
            if m_partido:
                partido = m_partido.group(1)

            foto = ""
            img = card.find("img")
            if img and img.get("src"):
                src = img["src"]
                foto = src if src.startswith("http") else f"{BASE_URL}{src if src.startswith('/') else '/' + src}"

            link = href if href.startswith("http") else f"{BASE_URL}{href if href.startswith('/') else '/' + href}"
            vistos.add(nome)
            vereadores.append({
                "nome": nome,
                "partido": partido,
                "foto": foto,
                "url": link,
            })
    except Exception as e:
        print(f"Aviso ao coletar vereadores: {e}")

    return vereadores


def extrair_proposicoes(page, max_paginas: int = 8) -> list:
    propostas = []
    vistos = set()

    try:
        page.goto(URL_TRAMITACOES, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)

        for pagina in range(1, max_paginas + 1):
            soup = BeautifulSoup(page.content(), "html.parser")
            blocos = soup.select("article, .card, .list-group-item, tr, .item, .resultado-item")
            if not blocos:
                blocos = [a.parent for a in soup.find_all("a", href=True) if "/proposicoes/" in a["href"] or "/tramitacoes/" in a["href"]]

            novos_na_pagina = 0
            for b in blocos:
                link_el = b.find("a", href=True)
                if not link_el:
                    continue

                href = link_el["href"]
                if not any(seg in href for seg in ["/proposicoes/", "/tramitacoes/"]):
                    continue

                url = href if href.startswith("http") else f"{BASE_URL}{href if href.startswith('/') else '/' + href}"
                if url in vistos:
                    continue

                texto_bloco = limpar_texto(b.get_text(" ", strip=True))
                if len(texto_bloco) < 20:
                    continue

                titulo = limpar_texto(link_el.get_text(" ", strip=True))
                data_match = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto_bloco)
                data = data_match.group(1) if data_match else ""

                autor = ""
                autor_match = re.search(r"Autor(?:ia)?:\s*([^|•\n]+?)(?:\s+Situação|\s+Data|\s+\d{2}/\d{2}/\d{4}|$)", texto_bloco, re.I)
                if autor_match:
                    autor = limpar_texto(autor_match.group(1)).split(";")[0].strip()

                descricao = texto_bloco
                if titulo and descricao.startswith(titulo) and len(descricao) > len(titulo) + 15:
                    descricao = limpar_texto(descricao[len(titulo):])
                if not descricao:
                    descricao = titulo

                categoria = classificar_categoria(titulo, descricao)
                vistos.add(url)
                propostas.append({
                    "titulo": titulo,
                    "categoria": categoria,
                    "data": data,
                    "autor": autor,
                    "descricao": f"{titulo} — {descricao}" if titulo and titulo not in descricao else descricao,
                    "url": url,
                })
                novos_na_pagina += 1

            print(f"Página {pagina}: {novos_na_pagina} propostas coletadas (total: {len(propostas)})")
            if novos_na_pagina == 0:
                break

            prox = page.locator("a:has-text('Próxima'), a:has-text('»'), a[rel='next'], button:has-text('Próxima')").first
            if prox.count() > 0 and prox.is_visible():
                prox.click()
                page.wait_for_timeout(2000)
            else:
                break

    except Exception as e:
        print(f"Aviso ao coletar proposições: {e}")

    return propostas


def main():
    agora = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        vereadores = extrair_vereadores(page)
        propostas = extrair_proposicoes(page, max_paginas=8)

        browser.close()

    por_categoria = {
        "Pedidos de melhoria": 0,
        "Perguntas e cobranças": 0,
        "Propostas de lei": 0,
        "Homenagens": 0,
        "Outros": 0,
    }
    for prop in propostas:
        cat = prop.get("categoria", "Outros")
        por_categoria[cat] = por_categoria.get(cat, 0) + 1

    dados = {
        "atualizado_em": agora,
        "totais": {
            "propostas": len(propostas),
            "vereadores": len(vereadores),
            "por_categoria": por_categoria,
        },
        "vereadores": vereadores,
        "propostas": propostas,
    }

    with open("dados.json", "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

    print(f"Concluído: {len(propostas)} propostas e {len(vereadores)} vereadores salvos em dados.json.")


if __name__ == "__main__":
    main()
