"""
Verificador do Monitor da Reforma Tributária.

Roda a cada hora pelo GitHub Actions. Lê as fontes de configuracao.py,
compara com o que já tinha visto (estado.json) e grava os documentos
novos em dados.json, que o painel (index.html) mostra.

Na primeira vez que uma fonte é verificada, tudo o que existe nela é só
registrado. Os avisos começam a partir da verificação seguinte.
"""
import hashlib
import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urldefrag

import requests
from bs4 import BeautifulSoup

import configuracao as cfg

RAIZ = Path(__file__).parent
ARQ_ESTADO = RAIZ / "estado.json"
ARQ_DADOS = RAIZ / "dados.json"
FUSO = timezone(timedelta(hours=-3))  # horário de Brasília
MAX_VISTOS_POR_FONTE = 6000

SESSAO = requests.Session()
SESSAO.headers.update({
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9",
})

IGNORAR_LINK = re.compile(
    r"^(javascript:|mailto:|tel:|#)|"
    r"(facebook|twitter|x\.com|instagram|linkedin|youtube|whatsapp|flickr|spotify)\.",
    re.I,
)
ANOTACAO = re.compile(
    r"\((?:Reda[cç][aã]o dada|Inclu[ií]d[oa]|Revogad[oa]|Vide|Vig[eê]ncia|Produ[cç][aã]o de efeitos)[^()]{0,250}\)",
    re.I,
)


def agora():
    return datetime.now(FUSO)


def normalizar(texto):
    texto = unicodedata.normalize("NFC", texto or "")
    return re.sub(r"\s+", " ", texto).strip()


def contem(texto, termos):
    t = texto.lower()
    achados = []
    for termo in termos:
        termo_l = termo.lower()
        if len(termo_l) <= 4:  # siglas curtas (IBS, CBS, IPI): palavra inteira
            if re.search(r"(?<![\wÀ-ÿ])" + re.escape(termo_l) + r"(?![\wÀ-ÿ])", t):
                achados.append(termo)
        elif termo_l in t:
            achados.append(termo)
    return achados


def setores_de(texto):
    return [nome for nome, termos in cfg.SETORES.items() if contem(texto, termos)]


def _via_requests(url):
    resp = SESSAO.get(url, timeout=45)
    resp.raise_for_status()
    if not resp.encoding or resp.encoding.lower() == "iso-8859-1":
        resp.encoding = resp.apparent_encoding
    return resp.text


def _via_chrome(url):
    """Mesma visita, mas com a 'assinatura' de conexão do navegador Chrome."""
    from curl_cffi import requests as cr
    resp = cr.get(url, impersonate="chrome", timeout=45,
                  headers={"Accept-Language": "pt-BR,pt;q=0.9"})
    resp.raise_for_status()
    return resp.text


def _via_leitor(url):
    """Serviço de leitura público (r.jina.ai), que busca a página por outro caminho."""
    resp = requests.get("https://r.jina.ai/" + url, timeout=90,
                        headers={"X-Return-Format": "html", "User-Agent": SESSAO.headers["User-Agent"]})
    resp.raise_for_status()
    if len(resp.text) < 200:
        raise ValueError("resposta vazia do leitor")
    return resp.text


CAMINHOS = [("acesso direto", _via_requests), ("como navegador", _via_chrome), ("leitor público", _via_leitor)]
CAMINHO_POR_SITE = {}  # lembra o caminho que funcionou para cada site nesta execução


def baixar(url):
    """Tenta os caminhos em ordem; devolve (html, caminho usado)."""
    site = url.split("/")[2]
    ordem = CAMINHOS
    if site in CAMINHO_POR_SITE:
        ordem = [c for c in CAMINHOS if c[0] == CAMINHO_POR_SITE[site]] + [c for c in CAMINHOS if c[0] != CAMINHO_POR_SITE[site]]
    erros = []
    for nome, funcao in ordem:
        try:
            html = funcao(url)
            CAMINHO_POR_SITE[site] = nome
            return html, nome
        except Exception as erro:  # noqa: BLE001
            erros.append(f"{nome}: {type(erro).__name__}")
    raise ConnectionError("todos os caminhos falharam (" + "; ".join(erros) + ")")


# ------------------------------------------------------------ coletores
def coletar_links(fonte):
    """Devolve {chave: {titulo, link}} com todos os links da página."""
    html, via = baixar(fonte["url"])
    fonte["_via"] = via
    sopa = BeautifulSoup(html, "html.parser")
    for lixo in sopa(["script", "style", "noscript"]):
        lixo.decompose()
    itens = {}
    for a in sopa.find_all("a", href=True):
        href = a["href"].strip()
        if not href or IGNORAR_LINK.search(href):
            continue
        link, _ = urldefrag(urljoin(fonte["url"], href))
        if not link.startswith("http"):
            continue
        titulo = normalizar(a.get_text(" ")) or normalizar(a.get("title", "")) or link.rsplit("/", 1)[-1]
        if len(titulo) < 3:
            continue
        itens.setdefault(link, {"titulo": titulo[:300], "link": link})
    return itens


def coletar_texto(fonte):
    """Lei compilada: cada anotação de alteração é um item."""
    html, via = baixar(fonte["url"])
    fonte["_via"] = via
    texto = normalizar(BeautifulSoup(html, "html.parser").get_text(" "))
    itens = {}
    for m in ANOTACAO.finditer(texto):
        anot = m.group(0)
        chave = hashlib.sha1(anot.encode()).hexdigest()[:16]
        itens.setdefault(chave, {
            "titulo": f"{fonte['nome']}: nova anotação {anot[:220]}",
            "link": fonte["url"],
        })
    return itens


def coletar_camara(fonte):
    fonte["_via"] = "acesso direto"
    inicio = (agora() - timedelta(days=60)).strftime("%Y-%m-%d")
    itens = {}
    for palavra in cfg.PALAVRAS_CAMARA:
        params = {"keywords": palavra, "dataApresentacaoInicio": inicio,
                  "ordem": "DESC", "ordenarPor": "id", "itens": 100}
        resp = SESSAO.get(fonte["url"], params=params, timeout=45,
                          headers={"Accept": "application/json"})
        resp.raise_for_status()
        for p in resp.json().get("dados", []):
            chave = str(p["id"])
            itens.setdefault(chave, {
                "titulo": f"{p.get('siglaTipo')} {p.get('numero')}/{p.get('ano')}: {normalizar(p.get('ementa'))[:260]}",
                "link": f"https://www.camara.leg.br/proposicoesWeb/fichadetramitacao?idProposicao={chave}",
            })
    return itens


COLETORES = {"indice": coletar_links, "noticias": coletar_links,
             "texto": coletar_texto, "camara": coletar_camara}


def classificar(fonte, titulo):
    """Devolve a lista de etiquetas, ou None se o item não deve entrar."""
    setores = setores_de(titulo)
    if fonte["tipo"] != "noticias":
        return setores  # fonte dedicada à Reforma: tudo entra
    if not contem(titulo, cfg.TERMOS_REFORMA):
        return None
    if setores:
        return setores
    if contem(titulo, cfg.TERMOS_GERAIS):
        return ["Todos os setores"]
    return None


# ------------------------------------------------------------ principal
def ler_json(caminho, padrao):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return padrao


def main():
    estado = ler_json(ARQ_ESTADO, {})
    dados = ler_json(ARQ_DADOS, {"avisos": []})
    avisos = dados.get("avisos", [])
    status_fontes = []
    momento = agora().isoformat(timespec="seconds")

    for fonte in cfg.FONTES:
        registro = {k: fonte[k] for k in ("id", "nome", "orgao", "url", "tipo")}
        if not fonte.get("ativo") or not fonte.get("url"):
            registro.update(status="pendente", mensagem="Endereço a confirmar; fonte desligada.")
            status_fontes.append(registro)
            continue
        try:
            itens = COLETORES[fonte["tipo"]](fonte)
        except Exception as erro:  # noqa: BLE001 - qualquer falha vira status vermelho
            registro.update(status="erro", mensagem=f"{type(erro).__name__}: {str(erro)[:200]}",
                            verificado_em=momento)
            status_fontes.append(registro)
            print(f"[ERRO] {fonte['id']}: {erro}")
            continue

        anterior = estado.get(fonte["id"])
        vistos = set(anterior["vistos"]) if anterior else set()
        novos = 0
        if anterior is not None:
            for chave, item in itens.items():
                if chave in vistos:
                    continue
                etiquetas = classificar(fonte, item["titulo"])
                if etiquetas is None:
                    continue
                novos += 1
                avisos.append({
                    "id": hashlib.sha1(f"{fonte['id']}|{chave}".encode()).hexdigest()[:12],
                    "data": momento,
                    "fonte_id": fonte["id"],
                    "fonte": fonte["nome"],
                    "orgao": fonte["orgao"],
                    "titulo": item["titulo"],
                    "link": item["link"],
                    "setores": etiquetas,
                })
        todos = list(vistos | set(itens))
        estado[fonte["id"]] = {"vistos": todos[-MAX_VISTOS_POR_FONTE:]}
        aviso_via = "" if fonte.get("_via") == "acesso direto" else f"Lida pelo caminho: {fonte.get('_via')}. "
        registro.update(
            status="ok", verificado_em=momento, novos=novos, itens=len(itens), via=fonte.get("_via"),
            mensagem=aviso_via + ("Primeira verificação: itens registrados, avisos a partir da próxima." if anterior is None else ""),
        )
        status_fontes.append(registro)
        print(f"[OK] {fonte['id']} ({fonte.get('_via')}): {len(itens)} itens, {novos} novos")

    avisos.sort(key=lambda a: a["data"], reverse=True)
    dados = {"atualizado_em": momento, "fontes": status_fontes,
             "avisos": avisos[: cfg.MAXIMO_AVISOS]}
    ARQ_ESTADO.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    ARQ_DADOS.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
