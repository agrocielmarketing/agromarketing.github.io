"""Fichas de solicitação (financiamentos, refinanciamentos e seguros) que vão direto para a central (CielChat).
Os nomes dos campos e as opções precisam bater com src/lib/site/solicitacao.ts da CielChat.
"""
import datetime

ANO = datetime.date.today().year
SN = [("sim", "Sim"), ("nao", "Não")]
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
MARCAS_CARRO = "Chevrolet Fiat Volkswagen Ford Toyota Hyundai Renault Honda Jeep Nissan Peugeot Citroën Mitsubishi Kia BYD Caoa Chery".split()
MARCAS_MOTO = "Honda Yamaha Suzuki Shineray Haojue Dafra Kawasaki BMW Royal Enfield Triumph Mottu".split()

# tipo: text | email | tel | cpf | date | cep | money | int | uf | year | plate | select | radio | textarea | check
F = {
    "nome": dict(label="Nome completo", t="text", ac="name", ph="Como está no documento"),
    "cpf": dict(label="CPF", t="cpf", ph="000.000.000-00"),
    "rg": dict(label="RG", t="text", ph="Número do RG", half=True),
    "nascimento": dict(label="Data de nascimento", t="date", ac="bday", ph="dd/mm/aaaa", half=True),
    "mae": dict(label="Nome da mãe", t="text", ph="Nome completo da mãe"),
    "estadoCivil": dict(label="Estado civil", t="select", half=True, opts=[("solteiro", "Solteiro(a)"), ("casado", "Casado(a)"), ("uniao_estavel", "União estável"), ("divorciado", "Divorciado(a)"), ("viuvo", "Viúvo(a)")]),
    "telefone": dict(label="WhatsApp com DDD", t="tel", ac="tel-national", ph="(91) 99999-9999", half=True),
    "email": dict(label="E-mail", t="email", ac="email", ph="voce@email.com", half=True),
    "cep": dict(label="CEP", t="cep", ac="postal-code", ph="00000-000", half=True, hint="Preenchemos o endereço para você."),
    "endereco": dict(label="Rua / avenida", t="text", ac="address-line1"),
    "numero": dict(label="Número", t="text", half=True, ph="Nº ou S/N"),
    "complemento": dict(label="Complemento", t="text", half=True, req=False, ph="Opcional"),
    "bairro": dict(label="Bairro", t="text", half=True),
    "cidade": dict(label="Cidade", t="text", ac="address-level2", half=True),
    "uf": dict(label="Estado", t="uf", ac="address-level1", half=True),
    "profissao": dict(label="Profissão", t="text", half=True, ph="Ex.: professora, autônomo, aposentado"),
    "empresa": dict(label="Empresa onde trabalha", t="text", half=True, req=False, ph="Opcional para autônomos"),
    "renda": dict(label="Renda mensal", t="money", half=True),
    "matricula": dict(label="Matrícula do benefício", t="text", half=True, req=False, ph="Só para aposentados e pensionistas"),
    "tipoVeiculo": dict(label="Tipo de veículo", t="radio", opts=[("carro", "Carro"), ("moto", "Moto"), ("utilitario", "Utilitário")]),
    "marca": dict(label="Marca", t="text", half=True, ph="Ex.: Fiat", list="carro"),
    "modelo": dict(label="Modelo e versão", t="text", half=True, ph="Ex.: Argo 1.0 Drive"),
    "ano": dict(label="Ano do modelo", t="year", half=True),
    "placa": dict(label="Placa", t="plate", half=True, ph="ABC1D23"),
    "valorVeiculo": dict(label="Valor do veículo", t="money", half=True),
    "entrada": dict(label="Valor de entrada", t="money", half=True, hint="Quanto você pode dar de entrada."),
    "compraParticular": dict(label="Confirmo que vou comprar o veículo direto de um particular (pessoa física), e não de garagem, revenda ou concessionária.", t="check", value="sim"),
    "emNome": dict(label="O veículo está no seu nome?", t="radio", opts=SN, must="sim", must_msg="Para esta consulta o veículo precisa estar registrado no seu nome. Se quiser, fale com a Agrociel para conhecer outras opções."),
    "quitado": dict(label="O veículo já está quitado?", t="radio", opts=[("sim", "Sim, está quitado"), ("nao", "Não, ainda estou pagando")]),
    "fipe": dict(label="Valor na tabela FIPE", t="money", half=True, hint="Se não souber o exato, informe um valor aproximado."),
    "saldoDevedor": dict(label="Quanto ainda falta pagar", t="money", half=True, req=False, hint="Opcional. Ajuda na análise."),
    "valorDesejado": dict(label="Quanto você precisa", t="money", half=True),
    "prazo": dict(label="Prazo desejado", t="select", half=True, req=False, opts=[(str(m), "%d meses" % m) for m in (12, 24, 36, 48, 60)]),
    "tipoImovel": dict(label="Tipo de imóvel", t="radio", opts=[("casa", "Casa"), ("apartamento", "Apartamento"), ("terreno", "Terreno"), ("comercial", "Comercial")]),
    "imovelNovo": dict(label="O imóvel é", t="radio", opts=[("novo", "Novo"), ("usado", "Usado"), ("na_planta", "Na planta"), ("construcao", "Construção")]),
    "cidadeImovel": dict(label="Cidade do imóvel", t="text", half=True),
    "ufImovel": dict(label="Estado do imóvel", t="uf", half=True),
    "valorImovel": dict(label="Valor do imóvel", t="money", half=True),
    "fgts": dict(label="Pretende usar o FGTS?", t="radio", opts=SN),
    "imovelEmNome": dict(label="O imóvel está no seu nome?", t="radio", opts=SN, must="sim", must_msg="Para esta consulta o imóvel precisa estar registrado no seu nome. Se quiser, fale com a Agrociel para conhecer outras opções."),
    "imovelQuitado": dict(label="O imóvel já está quitado?", t="radio", opts=[("sim", "Sim, está quitado"), ("nao", "Não, ainda está financiado")]),
    "escritura": dict(label="O imóvel tem escritura e matrícula em cartório?", t="radio", opts=SN),
    "usoVeiculo": dict(label="Como o veículo é usado?", t="radio", opts=[("particular", "Particular"), ("trabalho", "Trabalho"), ("aplicativo", "Aplicativo / táxi")]),
    "garagem": dict(label="Onde o veículo fica guardado?", t="radio", opts=[("casa_e_trabalho", "Em garagem em casa e no trabalho"), ("so_casa", "Em garagem só em casa"), ("nao", "Sem garagem")]),
    "condutorPrincipal": dict(label="Você é o principal condutor?", t="radio", opts=SN),
    "condutorJovem": dict(label="Alguém de 18 a 25 anos dirige o carro?", t="radio", opts=SN),
    "seguroAtual": dict(label="O veículo já tem seguro?", t="radio", opts=[("sim", "Sim, quero renovar ou trocar"), ("nao", "Não")]),
    "vencimentoSeguro": dict(label="Vencimento do seguro atual", t="date", half=True, req=False, ph="dd/mm/aaaa", show="seguroAtual=sim"),
    "interesseSeguro": dict(label="Quer aproveitar e cotar o seguro do veículo?", t="radio", opts=SN, req=False),
    "observacao": dict(label="Quer contar mais alguma coisa?", t="textarea", req=False, ph="Opcional"),
    # crédito imobiliário (igual à ficha de indicação dos parceiros)
    "pai": dict(label="Nome do pai", t="text", req=False, ph="Se constar no documento"),
    "telefone2": dict(label="Outro telefone", t="tel", half=True, req=False, ph="(91) 99999-9999"),
    "rendaConjuge": dict(label="Renda do cônjuge", t="money", half=True, req=False, show="estadoCivil=casado|uniao_estavel"),
    "nascimentoConjuge": dict(label="Nascimento do cônjuge", t="date", half=True, req=False, ph="dd/mm/aaaa", show="estadoCivil=casado|uniao_estavel"),
    "produto": dict(label="O que você precisa?", t="radio", col=True, opts=[("aquisicao", "Comprar um imóvel (financiamento)"), ("cgi", "Crédito com meu imóvel quitado como garantia"), ("iq", "Crédito com meu imóvel ainda financiado"), ("iq_portabilidade", "Levar meu financiamento para outro banco (portabilidade)")]),
    "finalidade": dict(label="Para que vai usar o crédito?", t="text", req=False, ph="Ex.: quitar dívidas, reforma, capital de giro", show="produto=cgi"),
    "instituicaoDevedora": dict(label="Com qual banco é a dívida?", t="text", half=True, ph="Ex.: Caixa", show="produto=iq|iq_portabilidade"),
    "banco": dict(label="Em qual banco você tem conta?", t="select", half=True, req=False, opts=[("bb", "Banco do Brasil"), ("caixa", "Caixa"), ("itau", "Itaú"), ("bradesco", "Bradesco"), ("santander", "Santander"), ("nubank", "Nubank"), ("inter", "Inter"), ("sicoob", "Sicoob"), ("sicredi", "Sicredi"), ("basa", "Banco da Amazônia"), ("banpara", "Banpará"), ("outro", "Outro")]),
    # seguro veicular (igual à ficha de indicação dos parceiros)
    "tipoSeguro": dict(label="O seguro que você quer contratar é", t="radio", opts=[("novo", "Contrato novo"), ("renovacao", "Renovação de seguro")], note="renovacao=Se for renovação, deixe a apólice ou a cotação atual à mão. O consultor vai combinar com você uma forma segura de enviar."),
    "anoFab": dict(label="Ano de fabricação", t="year", half=True),
    "financiado": dict(label="O veículo é financiado?", t="radio", opts=SN),
    "usoTipo": dict(label="Tipo de uso do veículo", t="radio", opts=[("particular", "Particular"), ("comercial", "Comercial")]),
    "aplicativo": dict(label="Usa para aplicativos (Uber, 99 etc.)?", t="radio", opts=SN),
    "kmMes": dict(label="Média de quilômetros rodados por mês", t="int", half=True, ph="Ex.: 1000"),
    "garagemCasa": dict(label="O veículo fica guardado em garagem coberta na residência?", t="radio", opts=SN),
    "estacionaTrabalho": dict(label="No local de trabalho, onde o veículo fica estacionado?", t="radio", col=True, opts=[("coberta", "Garagem coberta"), ("descoberta", "Garagem descoberta"), ("fechado", "Estacionamento fechado"), ("via_publica", "Via pública"), ("nao_usa", "Não uso para ir ao trabalho")]),
    "faculdade": dict(label="Usa o veículo para ir à faculdade?", t="radio", opts=SN),
    "estacionaFaculdade": dict(label="Na faculdade, onde o veículo fica estacionado?", t="radio", col=True, req=True, show="faculdade=sim", opts=[("coberta", "Garagem coberta"), ("descoberta", "Garagem descoberta"), ("fechado", "Estacionamento fechado"), ("via_publica", "Via pública")]),
    "tipoContaItau": dict(label="Qual o tipo da sua conta Itaú?", t="radio", req=False, opts=[("personnalite", "Personnalité"), ("uniclass2", "Uniclass"), ("outra", "Outra")], show="banco=itau"),
}

def step(titulo, *campos):
    return {"titulo": titulo, "campos": list(campos)}

PESSOA = step("Seus dados", "nome", "cpf", "rg", "nascimento", "mae", "estadoCivil", "telefone", "email")
ENDERECO = step("Endereço", "cep", "endereco", "numero", "complemento", "bairro", "cidade", "uf")
RENDA = step("Trabalho e renda", "profissao", "empresa", "renda", "matricula")
PESSOA_SEGURO = step("Seus dados", "nome", "cpf", "nascimento", "estadoCivil", "telefone", "email", "cep", "cidade", "uf")

# Mesma ficha nas duas páginas de imóvel, na ordem da ficha de indicação: cliente, endereço do imóvel, renda, imóvel.
IMOVEL_KIND = {"campo": "produto", "aquisicao": "imovel_financiamento", "cgi": "imovel_refin", "iq": "imovel_refin", "iq_portabilidade": "imovel_refin"}
IMOVEL_STEPS = [
    step("Seus dados", "nome", "cpf", "rg", "nascimento", "pai", "mae", "telefone", "telefone2", "email"),
    step("Endereço do imóvel", "cep", "endereco", "numero", "complemento", "bairro", "cidade", "uf"),
    step("Trabalho e renda", "profissao", "renda", "empresa", "estadoCivil", "rendaConjuge", "nascimentoConjuge"),
    step("Dados do imóvel", "produto", "tipoImovel", "valorImovel", "valorDesejado", "finalidade", "saldoDevedor", "instituicaoDevedora", "banco", "tipoContaItau"),
]
IMOVEL_ROT = {"cep": ("CEP do imóvel", "Preenchemos o endereço do imóvel para você."), "renda": ("Renda comprovada", None), "tipoImovel": ("Tipo de imóvel", None),
              "valorDesejado": ("Valor do financiamento ou crédito", "Quanto você quer pedir."), "saldoDevedor": ("Valor da dívida do imóvel", None),
              "empresa": ("Empresa onde trabalha", None)}

# Seguro veicular, na ordem da ficha de indicação: tipo de seguro, cliente, veículo, utilização.
SEGURO_STEPS = [
    step("Tipo de seguro", "tipoSeguro"),
    step("Seus dados", "nome", "cpf", "rg", "nascimento", "estadoCivil", "email", "telefone", "cep", "endereco", "numero", "complemento", "bairro", "cidade", "uf", "profissao", "renda", "empresa"),
    step("Dados do veículo", "placa", "marca", "modelo", "anoFab", "ano", "financiado"),
    step("Utilização do veículo", "usoTipo", "aplicativo", "kmMes", "garagemCasa", "estacionaTrabalho", "faculdade", "estacionaFaculdade", "condutorJovem"),
]
SEGURO_ROT = {"renda": ("Renda comprovada", None), "modelo": ("Modelo completo", None), "condutorJovem": ("Há condutores entre 18 e 25 anos que usam o veículo?", None)}

FORMS = {
    "financiamento-de-veiculos": {"kind": "veiculo_financiamento", "titulo": "Financiamento de veículo", "steps": [
        step("Seu veículo", "tipoVeiculo", "marca", "modelo", "ano", "placa", "valorVeiculo", "entrada", "prazo", "compraParticular"),
        PESSOA, ENDERECO, dict(RENDA, campos=RENDA["campos"] + ["interesseSeguro", "observacao"])],
        "opcionais": ["placa"]},
    "refinanciamento-de-veiculos": {"kind_by": {"campo": "quitado", "sim": "veiculo_egv", "nao": "veiculo_refin"}, "titulo": "Refinanciamento ou garantia de veículo", "steps": [
        step("Seu veículo", "quitado", "emNome", "tipoVeiculo", "marca", "modelo", "ano", "placa", "fipe", "saldoDevedor", "valorDesejado", "prazo"),
        PESSOA, ENDERECO, dict(RENDA, campos=RENDA["campos"] + ["interesseSeguro", "observacao"])],
        "mostrar": {"saldoDevedor": "quitado=nao"}},
    "financiamento-de-imoveis": {"kind_by": IMOVEL_KIND, "titulo": "Crédito imobiliário", "preset": {"produto": "aquisicao"}, "steps": IMOVEL_STEPS, "rotulos": IMOVEL_ROT},
    "refinanciamento-de-imoveis": {"kind_by": IMOVEL_KIND, "titulo": "Crédito imobiliário", "preset": {"produto": "cgi"}, "steps": IMOVEL_STEPS, "rotulos": IMOVEL_ROT},
    "seguro-de-carro": {"kind": "seguro_auto", "titulo": "Cotação de seguro de carro", "veiculo": "carro", "steps": SEGURO_STEPS, "rotulos": SEGURO_ROT},
    "seguro-de-moto": {"kind": "seguro_moto", "titulo": "Cotação de seguro de moto", "veiculo": "moto", "steps": SEGURO_STEPS, "rotulos": SEGURO_ROT},
}


def campos_do_form(slug):
    """Lista de campos prontos para o template, já com as regras de cada página."""
    cfg = FORMS[slug]
    out = []
    for i, st in enumerate(cfg["steps"]):
        cs = []
        for k in st["campos"]:
            f = dict(F[k]); f["k"] = k; f.setdefault("req", True); f.setdefault("half", False)
            if k in cfg.get("opcionais", []): f["req"] = False; f["ph"] = (f.get("ph", "") + " (opcional)").strip()
            if k in cfg.get("mostrar", {}): f["show"] = cfg["mostrar"][k]
            if k in cfg.get("rotulos", {}):
                lab, hint = cfg["rotulos"][k]; f["label"] = lab
                if hint is not None: f["hint"] = hint
            if k == "saldoDevedor" and cfg.get("kind_by") is IMOVEL_KIND: f.update(req=True, hint=None, show="produto=iq|iq_portabilidade")
            if k == "tipoImovel" and cfg.get("kind_by") is IMOVEL_KIND: f["half"] = False
            if k == "estadoCivil" and cfg.get("steps") is SEGURO_STEPS: f.update(t="radio", half=False, opts=[("solteiro", "Solteiro(a)"), ("casado", "Casado(a) ou união estável")])
            if cfg.get("veiculo") == "moto" and k in ("garagemCasa", "estacionaTrabalho", "faculdade", "estacionaFaculdade", "financiado"):
                f["label"] = f["label"].replace("O veículo", "A moto").replace("o veículo", "a moto")
            if cfg.get("veiculo") == "moto" and k == "condutorJovem": f["label"] = "Há pilotos entre 18 e 25 anos que usam a moto?"
            if k == "prazo" and cfg.get("prazos"): f["opts"] = [(str(m), "%d meses (%d anos)" % (m, m // 12)) for m in cfg["prazos"]]
            if k == "marca": f["list"] = cfg.get("veiculo", "carro")
            if k == "garagem" and cfg.get("veiculo") == "moto": f["label"] = "Onde a moto fica guardada?"
            if k == "condutorPrincipal" and cfg.get("veiculo") == "moto": f["label"] = "Você é o principal piloto?"
            if k == "usoVeiculo" and cfg.get("veiculo") == "moto": f["opts"] = [("particular", "Particular"), ("trabalho", "Trabalho / entregas"), ("aplicativo", "Aplicativo / mototáxi")]
            cs.append(f)
        out.append({"titulo": st["titulo"], "campos": cs, "n": i + 1})
    return out


ANOS = list(range(ANO + 1, 1989, -1))
