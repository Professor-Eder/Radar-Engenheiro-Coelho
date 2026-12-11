import json
import re
from datetime import datetime
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.camaraengenheirocoelho.sp.gov.br"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36"
}


def classificar_proposta(texto: str) -> str:
    t = texto.lower()
    if any(p in t for p in ["indicação", "indicacao", "tapa-buraco", "asfalto", "iluminação", "limpeza", "manutenção", "sinalização", "lombada"]):
        return "Pedidos de melhoria"
    if any(p in t for p in ["requerimento", "informação", "informacao", "esclarecimento", "fiscalização", "convocação"]):
        return "Perguntas e cobranças"
    if any(p in t for p in ["moção", "mocao", "pesar", "aplausos", "parabeniza", "homenagem", "cidadão"]):
        return "Homenagens"
    if any(p in t for p in ["projeto de lei", "projeto de decreto", "projeto de resolução", "emenda", "plc", "pl "]):
        return "Propostas de lei"
    return "Outros"


def coletar_vereadores():
    url = f"{BASE_URL}/camara/membros/exercicio/0"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    vereadores = []
    vistos = set()

    for link in soup.find_all("a", href=True):
        href = link["href"]
        if "/camara/membros/" in href and "exercicio" not in href and "legislaturas" not in href:
            nome = " ".join(link.get_text(" ", strip=True).split())
            if not nome or len(nome) < 4 or nome in vistos:
                continue
            vistos.add(nome)

            bloco = link.find_parent(["div", "li", "article"])
            texto_bloco = bloco.get_text(" | ", strip=True) if bloco else ""
            partido_match = re.search(
                r"\b(MDB|PL|PP|PSD|PSDB|PT|PODEMOS|Podemos|Republicanos|REPUBLICANOS|PMB|UNIÃO|União|PDT|PSB|PV|CIDADANIA)\b",
                texto_bloco,
            )
            img = bloco.find("img") if bloco else None
            foto = urljoin(BASE_URL, img["src"]) if img and img.get("src") else ""

            vereadores.append({
                "nome": nome,
                "partido": partido_match.group(1).upper() if partido_match else "S/P",
                "foto": foto,
                "url": urljoin(BASE_URL, href),
            })

    return vereadores


def coletar_tramitacoes(paginas: int = 5):
    propostas = []
    vistos = set()

    for pagina in range(paginas):
        offset = pagina * 25
        url = f"{BASE_URL}/tramitacoes" if offset == 0 else f"{BASE_URL}/tramitacoes/0/0/{offset}"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        itens = soup.select("a[href*='/tramitacao/'], a[href*='/proposicao/'], .list-group-item, article")

        novos_na_pagina = 0
        for item in itens:
            texto = " ".join(item.get_text(" ", strip=True).split())
            if len(texto) < 20 or texto in vistos:
                continue
            if not any(k in texto.lower() for k in ["projeto", "indicação", "requerimento", "moção", "emenda", "plc", "comunicação"]):
                continue

            vistos.add(texto)
            novos_na_pagina += 1

            link_tag = item if item.name == "a" else item.find("a", href=True)
            href = urljoin(BASE_URL, link_tag["href"]) if link_tag and link_tag.get("href") else f"{BASE_URL}/tramitacoes"

            data_match = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto)
            propostas.append({
                "titulo": texto[:180],
                "descricao": texto,
                "categoria": classificar_proposta(texto),
                "data": data_match.group(1) if data_match else "",
                "url": href,
            })

        if novos_na_pagina == 0:
            break

    return propostas


def main():
    vereadores = coletar_vereadores()
    propostas = coletar_tramitacoes(paginas=6)

    resumo_categorias = {}
    for p in propostas:
        cat = p["categoria"]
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

    print(f"Coleta concluída: {len(vereadores)} vereadores e {len(propostas)} propostas.")


if __name__ == "__main__":
    main()
