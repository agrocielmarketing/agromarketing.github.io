"""Gera o site estático da Agrociel (home, categorias, páginas de serviço, sitemap, robots, llms.txt).
Uso:  python3 _gerador/build.py            -> versão oficial (endereços limpos)
      python3 _gerador/build.py --previa   -> versão de prévia (links com index.html, para visualizar no githack)
"""
import json, os, sys, re, datetime, html
from jinja2 import Environment, FileSystemLoader
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formularios as FX

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PREVIA = "--previa" in sys.argv
import hashlib
VERSAO = hashlib.md5(b"".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", f), "rb").read() for f in ("assets/css/site.css", "assets/js/site.js", "assets/js/ficha.js"))).hexdigest()[:8]
PIXEL = "" if PREVIA else open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pixel.html"), encoding="utf-8").read()
SITE = "https://www.agrociel.com.br/"
FICHA_URL = "https://cielchat.onrender.com/api/site/solicitacao"
HOJE = datetime.date.today().isoformat()
data = json.load(open(os.path.join(HERE, "conteudo-extraido.json"), encoding="utf-8"))
TOPO = json.load(open(os.path.join(HERE, "topo.json"), encoding="utf-8"))

CIDADES = ["Aurora do Pará", "Mãe do Rio", "Capitão Poço", "Ipixuna do Pará", "Paragominas"]
FRENTES = {
    "agro": {"nome": "Agronegócio", "titulo": "Soluções para o Agronegócio", "url": "agronegocio/", "img": "assets/servicos/analise-de-solo.webp",
             "texto": "Território, regularização, produção e crédito rural para apoiar quem produz no Pará.", "cobertura": "Atendimento em todo o Pará"},
    "assessoria": {"nome": "Assessoria previdenciária", "titulo": "Soluções em Assessoria", "url": "para-voce/#assessoria", "img": "assets/servicos/salario-maternidade-rural.webp",
                   "texto": "Organização de documentos, protocolo e acompanhamento de benefícios rurais e revisões.", "cobertura": "Atendimento em todo o Brasil"},
    "financeiro": {"nome": "Soluções financeiras", "titulo": "Soluções Financeiras", "url": "para-voce/#financeiro", "img": "assets/servicos/emprestimo-consignado-inss.webp",
                   "texto": "Consignado, crédito com garantia, portabilidade, seguros e consórcios com atendimento consultivo.", "cobertura": "Atendimento em todo o Brasil"},
}
# palavras extras para o buscador (como o cliente procura)
CHAVES = {
    "georreferenciamento-rural": "georreferenciamento terra fazenda sitio incra sigef certificacao mapa",
    "georreferenciamento-urbano": "terreno lote casa cidade medicao",
    "regularizacao-rural": "documento da terra car itr ccir titulo escritura regularizar",
    "licenciamento-ambiental": "licenca ambiental semas car",
    "credito-rural": "pronaf financiamento rural custeio investimento banco",
    "analise-de-solo": "solo adubacao calagem laboratorio",
    "assistencia-tecnica-rural": "agronomo tecnico lavoura gado",
    "avaliacao-de-imoveis-rurais": "laudo valor fazenda",
    "servicos-administrativos-rurais": "documentos rurais cadastro",
    "aposentadoria-rural": "inss aposentar trabalhador rural segurado especial",
    "salario-maternidade-rural": "gravida bebe inss maternidade",
    "revisao-de-beneficios": "inss revisao aumentar beneficio",
    "emprestimo-consignado-inss": "consignado aposentado pensionista inss emprestimo",
    "portabilidade-e-refinanciamento": "portabilidade refinanciar trocar banco juros",
    "credito-do-trabalhador-clt": "carteira assinada clt consignado privado",
    "antecipacao-saque-aniversario-fgts": "fgts saque aniversario",
    "emprestimo-na-conta-de-luz": "conta de luz energia",
    "financiamento-de-veiculos": "financiar carro moto particular comprar veiculo simular simulacao financiamento de carro",
    "refinanciamento-de-veiculos": "refinanciar carro moto garantia veiculo quitado financiado egv car equity emprestimo com garantia",
    "financiamento-de-imoveis": "casa propria apartamento terreno financiar casa fgts simular",
    "refinanciamento-de-imoveis": "refinanciar casa home equity emprestimo com garantia de imovel credito imobiliario",
    "seguro-de-carro": "seguro auto carro veiculo cotacao renovar aplicativo uber",
    "seguro-de-moto": "seguro moto motoboy entregas cotacao mototaxi",
    "consorcios": "consorcio carro casa",
}

def sentence(s):
    s = s.strip()
    if s and s == s.upper():
        s = s.lower()
        for a, b in (("pará", "Pará"), ("inss", "INSS"), ("clt", "CLT"), ("fgts", "FGTS"), ("agrociel", "Agrociel")):
            s = re.sub(r"\b%s\b" % a, b, s)
        s = s[0].upper() + s[1:]
    return s

# --- serviços, com frente e ordem vindas das páginas de categoria ---
by_slug = {s["slug"]: s for s in data["services"]}
ordem = []
for cat_path, cat in data["categories"].items():
    for sec in cat["sections"]:
        frente = "agro" if cat_path == "/agronegocio" else ("assessoria" if sec["id"] == "assessoria" else "financeiro")
        for c in sec["cards"]:
            s = by_slug[c["slug"]]; s["frente"] = frente; s["card_text"] = c["text"]; s["card_tag"] = sentence(c["tag"] or s["group"])
            ordem.append(s["slug"])
services = [by_slug[x] for x in ordem]
for s in services:
    s["url"] = "servicos/%s/" % s["slug"]
    s["grupo"] = sentence(s["group"])
    s["keys"] = CHAVES.get(s["slug"], "")
    s["img_w"], s["img_h"] = (1200, 900) if s["slug"] in ("analise-de-solo", "georreferenciamento-rural", "georreferenciamento-urbano", "credito-com-garantia-de-veiculo", "financiamento-de-veiculos", "refinanciamento-de-veiculos") else (1200, 800)
    agro = s["frente"] == "agro"
    s["cobertura"] = FRENTES[s["frente"]]["cobertura"]
    s["title"] = s.get("seo_title") or ("%s no Pará | Agrociel" if agro else "%s | Agrociel") % s["name"]
    desc = s["lead"].rstrip(".") + (". Atendimento em todo o Pará." if agro else ". Atendimento em todo o Brasil pelo WhatsApp.")
    if s.get("description") and s.get("seo_title"): desc = s["description"]
    s["description"] = desc if len(desc) <= 160 else desc[:157].rsplit(" ", 1)[0] + "…"
    s["ficha"] = None
    if s["slug"] in FX.FORMS:
        c = FX.FORMS[s["slug"]]
        cfg = {"endpoint": "" if PREVIA else FICHA_URL}  # na prévia o envio é simulado
        for k in ("kind", "kind_by", "veiculo", "preset"):
            if c.get(k): cfg[k] = c[k]
        seguro = s["slug"].startswith("seguro")
        s["ficha"] = {"steps": FX.campos_do_form(s["slug"]), "cfg": cfg, "chamada": s.get("chamada") or c["titulo"], "seguro": seguro,
                      "cta": "Cote agora seu seguro" if seguro else "Simule agora"}
    # convite do canto da tela: muda conforme o tipo de serviço
    nome = " ".join(w if (w.isupper() and len(w) > 1) else w.lower() for w in s["name"].split())
    if s["ficha"] and s["ficha"]["seguro"]:
        s["convite"] = {"t": "Cote agora o seu %s" % nome, "p": "Preencha a ficha em 3 minutos e receba o protocolo na hora. Sem custo e sem compromisso.",
                        "go": s["ficha"]["cta"], "wa": "Fale com um consultor"}
    elif s["ficha"]:
        s["convite"] = {"t": "Simule agora o seu %s" % nome, "p": "Preencha a ficha em 3 minutos e receba o protocolo na hora. Sem custo e sem compromisso.",
                        "go": s["ficha"]["cta"], "wa": "Fale com um consultor"}
    elif s["frente"] == "agro":
        s["convite"] = {"t": "Precisa de %s na sua propriedade?" % nome, "p": "Contrate a Agrociel: atendemos produtores em todo o Pará. Peça seu orçamento sem compromisso.",
                        "wa": "Contrate nosso serviço", "ag": "Agendar atendimento"}
    elif s["frente"] == "assessoria":
        s["convite"] = {"t": "Dúvidas sobre %s?" % nome, "p": "Um consultor analisa o seu caso e explica os próximos passos, sem custo.",
                        "wa": "Fale com um consultor", "ag": "Agendar uma análise"}
    else:
        s["convite"] = {"t": "Dúvidas sobre %s?" % nome, "p": "Um consultor da Agrociel faz a análise com você, sem custo e sem compromisso.",
                        "wa": "Fale com um consultor", "ag": "Agendar atendimento"}
    # páginas que levam para uma ficha
    s["ficha_link"] = {"credito-com-garantia-de-veiculo": ("simular/garantia-veiculo/", "", "Faça sua consulta com o veículo"),
                       "credito-com-garantia-de-imovel": ("simular/refinanciamento-imovel/", "", "Faça sua consulta com o imóvel"),
                       "portabilidade-e-refinanciamento": None}.get(s["slug"])
    s["wa_text"] = "Olá! Vim pelo site da Agrociel e gostaria de informações sobre %s." % s["name"]
    mesmos = [x for x in services if x is not s and x["frente"] == s["frente"]]
    s["relacionados"] = [x for x in mesmos if x["group"] == s["group"]][:3]
    s["relacionados"] += [x for x in mesmos if x not in s["relacionados"]][:3 - len(s["relacionados"])]
    s["mesma_frente"] = mesmos

frentes_svcs = {k: [s for s in services if s["frente"] == k] for k in FRENTES}

env = Environment(loader=FileSystemLoader(os.path.join(HERE, "templates")), autoescape=True, trim_blocks=True, lstrip_blocks=True)

_PULA = ("script", "style", "title", "option", "textarea", "head", "select", "svg")
_PALAVRA_HIFEN = re.compile(r"(?<![\w\-.@/])([0-9A-Za-zÀ-ÿ()]+(?:[-/.][0-9A-Za-zÀ-ÿ()]+)*-[0-9A-Za-zÀ-ÿ()]+(?:[-/.][0-9A-Za-zÀ-ÿ()]+)*)")


def sem_quebra(html):
    """Palavras com hífen (Saque-Aniversário, e-mail, 98274-8203, CNPJ) nunca se partem no fim da linha."""
    out, pos, pula = [], 0, 0
    for m in re.finditer(r"<(/?)([a-zA-Z0-9]+)[^>]*?(/?)>|<!--.*?-->", html, re.S):
        texto = html[pos:m.start()]
        out.append(texto if pula or "-" not in texto else _PALAVRA_HIFEN.sub(r'<span class="nw">\1</span>', texto))
        out.append(m.group(0)); pos = m.end()
        tag = (m.group(2) or "").lower()
        if tag in _PULA and not m.group(3):
            pula += -1 if m.group(1) else 1
            pula = max(pula, 0)
    texto = html[pos:]
    out.append(texto if pula or "-" not in texto else _PALAVRA_HIFEN.sub(r'<span class="nw">\1</span>', texto))
    return "".join(out)


def render(tpl, out_rel, **ctx):
    depth = out_rel.count("/")
    rel = "../" * depth
    def u(path=""):
        """endereço relativo de uma página ou arquivo do site"""
        if path in ("", "/"): return (rel or "./") + ("index.html" if PREVIA else "")
        frag = ""
        if "#" in path: path, frag = path.split("#", 1); frag = "#" + frag
        if path == "": return rel + ("index.html" if PREVIA else "") + frag
        if PREVIA and (path.endswith("/")): path += "index.html"
        return rel + path + frag
    ctx["services_json"] = json.dumps([{"name": x["name"], "area": FRENTES[x["frente"]]["nome"], "url": u(x["url"]), "keys": x["keys"]} for x in services], ensure_ascii=False).replace("</", "<\\/")
    ctx.update(u=u, a=lambda p: rel + p + (("?v=" + VERSAO) if p.endswith((".css", ".js")) else ""), abs_url=lambda p="": SITE + p, frentes=FRENTES, frentes_svcs=frentes_svcs, services=services,
               cidades=CIDADES, topo=TOPO, previa=PREVIA, hoje=HOJE, out_rel=out_rel, ufs=FX.UFS, anos=FX.ANOS)
    path = os.path.join(ROOT, out_rel); os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    htmltxt = sem_quebra(env.get_template(tpl).render(**ctx))
    open(path, "w", encoding="utf-8").write(htmltxt)
    return out_rel

pages = []
pages.append(render("home.html", "index.html", page="home", canonical=""))
cats = data["categories"]
pages.append(render("categoria.html", "para-voce/index.html", page="para-voce", canonical="para-voce/", cat=cats["/para-voce"],
                    blocos=[("assessoria", FRENTES["assessoria"], frentes_svcs["assessoria"], cats["/para-voce"]["sections"][0]),
                            ("financeiro", FRENTES["financeiro"], frentes_svcs["financeiro"], cats["/para-voce"]["sections"][1])]))
pages.append(render("categoria.html", "agronegocio/index.html", page="agronegocio", canonical="agronegocio/", cat=cats["/agronegocio"],
                    blocos=[("agro", FRENTES["agro"], frentes_svcs["agro"], cats["/agronegocio"]["sections"][0])]))
for s in services:
    pages.append(render("servico.html", "servicos/%s/index.html" % s["slug"], page="servico", canonical=s["url"], s=s))

# Endereços curtos das fichas (para anúncios e divulgação): abrem a página do serviço já na ficha.
# O canonical aponta para a página do serviço, para o Google não contar como página repetida.
ATALHOS = [("simular/financiamento-veiculo", "financiamento-de-veiculos", {}), ("simular/refinanciamento-veiculo", "refinanciamento-de-veiculos", {"quitado": "nao"}),
           ("simular/garantia-veiculo", "refinanciamento-de-veiculos", {"quitado": "sim"}), ("simular/financiamento-imovel", "financiamento-de-imoveis", {}),
           ("simular/refinanciamento-imovel", "refinanciamento-de-imoveis", {}), ("cotar/seguro-carro", "seguro-de-carro", {}), ("cotar/seguro-moto", "seguro-de-moto", {})]
by_slug = {x["slug"]: x for x in services}
for path, slug, preset in ATALHOS:
    base = by_slug[slug]
    s2 = dict(base); f2 = dict(base["ficha"]); c2 = dict(f2["cfg"]); c2["abrir"] = True
    if preset: c2["preset"] = dict(c2.get("preset", {}), **preset)
    f2["cfg"] = c2; s2["ficha"] = f2
    render("servico.html", path + "/index.html", page="servico", canonical=base["url"], s=s2)
render("404.html", "404.html", page="404", canonical=None)

# Página antiga "Seguro de Carro e Moto" (já indexada pelo Google): agora há uma página para cada seguro.
# O endereço antigo leva para o seguro de carro, avisa o Google pelo canonical e não entra no sitemap.
os.makedirs(os.path.join(ROOT, "servicos/seguro-de-carro-e-moto"), exist_ok=True)
open(os.path.join(ROOT, "servicos/seguro-de-carro-e-moto/index.html"), "w", encoding="utf-8").write(
    '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Seguro de Carro | Agrociel</title>'
    '<meta name="robots" content="noindex,follow">' + PIXEL + '<link rel="canonical" href="%sservicos/seguro-de-carro/">'
    '<meta http-equiv="refresh" content="0; url=../seguro-de-carro/%s"></head><body>'
    '<p>Esta página mudou. <a href="../seguro-de-carro/%s">Seguro de carro</a> · <a href="../seguro-de-moto/%s">Seguro de moto</a></p>'
    '<script>location.replace("../seguro-de-carro/%s")</script></body></html>\n' % ((SITE,) + ("index.html" if PREVIA else "",) * 4))

# sitemap, robots e llms.txt
urls = [("", "1.0"), ("para-voce/", "0.8"), ("agronegocio/", "0.8")] + [(s["url"], "0.7") for s in services] + [("politica-de-privacidade.html", "0.2"), ("termos-de-servico.html", "0.2")]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += ["  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (SITE, p, HOJE, pr) for p, pr in urls]
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w").write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE)
llms = ["# Agrociel Soluções Integradas", "",
        "> Empresa de serviços com matriz em Aurora do Pará (PA): soluções para o agronegócio em todo o Pará, assessoria previdenciária e soluções financeiras em todo o Brasil. Atendimento pelo WhatsApp (91) 99309-9267, de segunda a sábado, das 8h às 18h.", "",
        "- Endereço: Avenida Bernardo Sayão, 885, Centro, Aurora do Pará — PA, CEP 68658-000",
        "- Agronegócio: atuação próxima em %s; demais cidades do Pará atendidas; outros estados mediante análise." % ", ".join(CIDADES),
        "- A Agrociel não é banco e não cobra pagamento antecipado para liberar crédito.",
        "- Segurança: a Agrociel nunca pede senhas, códigos recebidos por SMS ou depósito antecipado, em nenhuma etapa do atendimento.", ""]
for k, f in FRENTES.items():
    llms.append("## %s" % f["titulo"]); llms.append("")
    for s in frentes_svcs[k]: llms.append("- [%s](%s%s): %s" % (s["name"], SITE, s["url"], s["lead"]))
    llms.append("")
open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write("\n".join(llms))
print("geradas %d páginas%s" % (len(pages) + 1, " (prévia)" if PREVIA else ""))

# Política de privacidade e termos (feitas à mão): mesmo pixel no <head>
for _f in ("politica-de-privacidade.html", "termos-de-servico.html"):
    _p = os.path.join(ROOT, _f); _h = open(_p, encoding="utf-8").read()
    _i, _j = _h.find("<!-- Meta Pixel"), _h.find("<!-- fim Meta Pixel -->")
    if _i >= 0: _h = _h[:_i] + _h[_j + len("<!-- fim Meta Pixel -->\n"):]
    if PIXEL: _h = _h.replace("</head>", PIXEL + "</head>", 1)
    open(_p, "w", encoding="utf-8").write(_h)
