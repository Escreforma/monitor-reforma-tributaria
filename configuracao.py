"""
Configuração do Monitor da Reforma Tributária.

Este arquivo diz ao agente QUAIS páginas oficiais verificar e COMO filtrar.
Para incluir uma fonte: copie um bloco de FONTES, troque os dados e salve.
Para desligar uma fonte sem apagar: troque "ativo": True por "ativo": False.

Tipos de fonte:
  "indice"   -> página com lista de links (legislação, manuais, notas técnicas).
                Cada link novo que aparecer vira um aviso.
  "noticias" -> página de notícias geral. Só entra o que for da Reforma
                Tributária e tocar um setor filtrado (ou valer para todos).
  "texto"    -> lei compilada no Planalto. Cada nova anotação de alteração
                ("Redação dada", "Incluído", "Revogado"...) vira um aviso.
  "camara"   -> API de dados abertos da Câmara (proposições novas).
"""

# ---------------------------------------------------------------- FONTES
FONTES = [
    # Receita Federal
    {"id": "rfb-programa", "nome": "Programa da Reforma Tributária do Consumo", "orgao": "Receita Federal", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo"},
    {"id": "rfb-legislacao", "nome": "Legislação da Reforma", "orgao": "Receita Federal", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/legislacao"},
    {"id": "rfb-orientacoes-2026", "nome": "Orientações 2026 (comunicados RFB/CGIBS)", "orgao": "Receita Federal", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/programas-e-atividades/reforma-consumo/orientacoes-2026"},
    {"id": "rfb-dfe", "nome": "Documentos fiscais eletrônicos (DF-e)", "orgao": "Receita Federal", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/assuntos/empresas-e-negocios/dfe"},
    {"id": "rfb-manuais", "nome": "Manuais da Reforma", "orgao": "Receita Federal", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/manuais/reforma-tributaria-do-consumo"},
    {"id": "rfb-noticias", "nome": "Notícias da Receita", "orgao": "Receita Federal", "tipo": "noticias", "ativo": True,
     "url": "https://www.gov.br/receitafederal/pt-br/assuntos/noticias"},

    # Ministério da Fazenda
    {"id": "mf-regulamentacao", "nome": "Regulamentação da Reforma", "orgao": "Ministério da Fazenda", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/fazenda/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria/regulamentacao-da-reforma-tributaria"},
    {"id": "mf-noticias", "nome": "Notícias da Fazenda", "orgao": "Ministério da Fazenda", "tipo": "noticias", "ativo": True,
     "url": "https://www.gov.br/fazenda/pt-br/assuntos/noticias"},

    # Comitê Gestor do IBS
    {"id": "cgibs-legislacoes", "nome": "CGIBS: legislações (leis, resoluções, regulamentos, portarias, atos)", "orgao": "Comitê Gestor do IBS", "tipo": "indice", "ativo": True,
     "url": "https://www.cgibs.gov.br/legislacoes"},
    {"id": "cgibs-conteudo", "nome": "CGIBS: central de conteúdo (documentos técnicos, guias, comunicados)", "orgao": "Comitê Gestor do IBS", "tipo": "indice", "ativo": True,
     "url": "https://www.cgibs.gov.br/central-de-conteudo"},
    {"id": "cgibs-mapa", "nome": "CGIBS: mapa do site", "orgao": "Comitê Gestor do IBS", "tipo": "indice", "ativo": True,
     "url": "https://www.cgibs.gov.br/mapa-do-site"},

    # Planalto (textos compilados)
    {"id": "planalto-lc214", "nome": "LC 214/2025 compilada", "orgao": "Planalto", "tipo": "texto", "ativo": True,
     "url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm"},
    {"id": "planalto-ec132", "nome": "EC 132/2023", "orgao": "Planalto", "tipo": "texto", "ativo": True,
     "url": "https://www.planalto.gov.br/ccivil_03/Constituicao/Emendas/Emc/emc132.htm"},

    # Câmara dos Deputados
    {"id": "camara-proposicoes", "nome": "Dados abertos da Câmara: proposições", "orgao": "Câmara dos Deputados", "tipo": "camara", "ativo": True,
     "url": "https://dadosabertos.camara.leg.br/api/v2/proposicoes"},

    # Documentos fiscais eletrônicos
    {"id": "nfe-notas-tecnicas", "nome": "Notas técnicas NF-e/NFC-e", "orgao": "Portal NF-e", "tipo": "indice", "ativo": True,
     "url": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=04BIflQt1aY="},
    {"id": "cte-notas-tecnicas", "nome": "Notas técnicas CT-e e BP-e", "orgao": "Portal CT-e", "tipo": "indice", "ativo": True,
     "url": "https://www.cte.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=Y0nErnoZpsg="},
    {"id": "svrs-nfce", "nome": "Documentos NF-e/NFC-e na SVRS", "orgao": "SVRS", "tipo": "indice", "ativo": True,
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfce/Documentos"},
    {"id": "nfse-doc-tecnica", "nome": "Documentação técnica NFS-e", "orgao": "NFS-e Nacional", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica"},
    {"id": "nfse-rtc", "nome": "NFS-e: documentação da Reforma (RTC)", "orgao": "NFS-e Nacional", "tipo": "indice", "ativo": True,
     "url": "https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc"},

    # Simples Nacional
    {"id": "simples-nacional", "nome": "Simples Nacional", "orgao": "Simples Nacional", "tipo": "noticias", "ativo": True,
     "url": "https://www8.receita.fazenda.gov.br/SimplesNacional/"},

    # ------------------------------------------------------------------
    # A CONFIRMAR: fontes do catálogo cujo endereço ainda não foi conferido.
    # Preencha "url" com o endereço da página de índice e troque "ativo" para True.
    {"id": "planalto-lc227", "nome": "LC 227/2026 compilada", "orgao": "Planalto", "tipo": "texto", "ativo": False, "url": ""},
    {"id": "planalto-dec12955", "nome": "Decreto 12.955/2026 (Regulamento da CBS)", "orgao": "Planalto", "tipo": "texto", "ativo": False, "url": ""},
    {"id": "planalto-indice", "nome": "Legislação federal compilada (índice)", "orgao": "Planalto", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "dou-busca", "nome": "Busca do Diário Oficial da União", "orgao": "Imprensa Nacional", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "nfe-documentos-xsd", "nome": "Documentos e esquemas XML (XSD) da NF-e", "orgao": "Portal NF-e", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "svrs-portal", "nome": "Portal geral de DF-e da SVRS", "orgao": "SVRS", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "svrs-nfcom-nf3e-cte", "nome": "Documentos NFCom, NF3e e CT-e na SVRS", "orgao": "SVRS", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "nfse-doc-atual", "nome": "Documentação técnica atual da NFS-e (API, ADN, CNC, XSD)", "orgao": "NFS-e Nacional", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "sped-dere", "nome": "DeRE: atos conjuntos", "orgao": "SPED", "tipo": "indice", "ativo": False, "url": ""},
    {"id": "confaz-ajustes", "nome": "Ajustes SINIEF e Convênios ICMS 2026", "orgao": "CONFAZ", "tipo": "noticias", "ativo": False, "url": ""},
]

# ------------------------------------------------- PALAVRAS DA REFORMA
# Usadas nas fontes de notícias: só entra o que citar ao menos uma delas.
TERMOS_REFORMA = [
    "reforma tributária", "reforma tributaria", "ibs", "cbs", "imposto seletivo",
    "cgibs", "comitê gestor", "comite gestor", "split payment", "lc 214",
    "lei complementar 214", "lei complementar nº 214", "lc 227", "ec 132",
    "emenda constitucional 132", "dere", "cclasstrib", "reforma do consumo",
]

# Regras gerais que valem para todos os setores (etiqueta "Todos os setores").
TERMOS_GERAIS = [
    "alíquota", "aliquota", "split payment", "documento fiscal", "documentos fiscais",
    "nota técnica", "nota tecnica", "cronograma", "simples nacional", "dere",
    "nf-e", "nfc-e", "nfs-e", "ct-e", "obrigação acessória", "obrigações acessórias",
]

# -------------------------------------------------------- SETORES
SETORES = {
    "Saúde (clínicas médicas)": ["clínica", "clinica", "serviços de saúde", "servicos de saude", "médico", "medico", "consultório", "hospital", "laboratório"],
    "Locação de imóveis": ["locação", "locacao", "aluguel", "bens imóveis", "bens imoveis", "imobiliária", "imobiliaria", "arrendamento"],
    "Arquitetura e engenharia": ["arquitetura", "engenharia", "engenheiro", "urbanismo", "agronomia"],
    "Advocacia": ["advocacia", "advogado", "serviços jurídicos", "servicos juridicos"],
    "Contabilidade": ["contabilidade", "contador", "contabilista"],
    "Profissões intelectuais (geral)": ["profissões intelectuais", "profissionais liberais", "sociedade uniprofissional"],
    "Indústria de transformação": ["indústria", "industria", "industrial", "ipi", "insumos", "bens de capital", "fabricação", "zona franca"],
    "Combustíveis e postos": ["combustíveis", "combustiveis", "postos revendedores", "gasolina", "diesel", "etanol", "glp", "monofásico", "monofasico"],
    "Hotéis e motéis": ["hotel", "motel", "hotelaria", "hospedagem"],
    "Cosméticos e higiene pessoal": ["cosméticos", "cosmeticos", "higiene pessoal", "perfumaria", "maquiagem"],
}

# Palavras-chave usadas na busca de proposições da Câmara.
PALAVRAS_CAMARA = ["CBS", "IBS", "Imposto Seletivo", "Lei Complementar 214", "Comitê Gestor"]

# Quantos avisos o painel guarda (os mais antigos saem).
MAXIMO_AVISOS = 1500
