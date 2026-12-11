import json
import re
from datetime import datetime
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.camaraengenheirocoelho.sp.gov.br"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36"
}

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

def coletar_vereadores():
    url = f"{BASE_URL}/camara/membros/exercicio/0"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    vereadores = []
    vistos = set()

    # Procura cards ou blocos que contenham o nome e a sigla do partido logo abaixo
    for tag in soup.find_all(["div", "article", "li", "a"]):
        linhas = [l.strip() for l in tag.get_text("\n", strip=True).split("\n") if l.strip()]
        if 2 <= len(linhas) <= 4:
            nome, partido_cand = linhas[0], linhas[1]
            if re.fullmatch(PARTIDOS_REGEX, partido_cand, re.IGNORECASE) and 4 <= len(nome) <= 60:
                if nome in vistos or any(p in nome.lower() for p in ["legislatura", "outros", "comissões", "exercício"]):
                    continue
                vistos.add(nome)

                link = tag if tag.name == "a" else tag.find("a", href=True)
                if not link:
                    pai = tag.find_parent("a", href=True)
                    link = pai
                href = urljoin(BASE_URL, link["href"]) if link and link.get("href") else url

                img = tag.find("img")
                if not img and tag.parent:
                    img = tag.parent.find("img")
                foto = urljoin(BASE_URL, img["src"]) if img and img.get("src") else ""

                vereadores.append({
                    "nome": nome,
                    "partido": partido_cand.upper(),
                    "foto": foto,
                    "url": href,
                })

    return vereadores

def coletar_tramitacoes(paginas: int = 8):
    propostas = []
    vistos = set()

    for pagina in range(paginas):
        offset = pagina * 25
        url = f"{BASE_URL}/tramitacoes" if offset == 0 else f"{BASE_URL}/tramitacoes/0/0/{offset}"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        novos = 0

        # Cada item de tramitação contém "Autoria:" ou "Situação:" e data no formato DD/MM/AAAA
        for bloco in soup.find_all(["div", "article", "li"]):
            texto = " ".join(bloco.get_text(" ", strip=True).split())
            if "Situação:" not in texto or len(texto) < 35 or len(texto) > 1500:
                continue

            data_match = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto)
            if not data_match:
                continue

            # Evita capturar containers grandes que englobam várias proposições de uma vez
            if texto.count("Situação:") > 1:
                continue

            chave = texto[:140]
            if chave in vistos:
                continue
            vistos.add(chave)
            novos += 1

            autor_match = re.search(r"Autoria:\s*(.*?)(?=Situação:|$)", texto)
            autor = autor_match.group(1).strip() if autor_match else ""

            link = bloco.find("a", href=True)
            href = urljoin(BASE_URL, link["href"]) if link and link.get("href") else url

            propostas.append({
                "titulo": texto[:160],
                "descricao": texto,
                "autor": autor,
                "categoria": classificar_proposta(texto),
                "data": data_match.group(1),
                "url": href,
            })

        if novos == 0:
            break

    return propostas

def main():
    vereadores = coletar_vereadores()
    propostas = coletar_tramitacoes(paginas=8)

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
