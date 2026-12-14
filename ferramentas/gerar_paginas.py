"""Gera as páginas HTML do site. Uso: py ferramentas/gerar_paginas.py (requer Pillow)."""
import json
import os
import subprocess
import sys
from html import escape
from PIL import Image

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DOMAIN = 'https://serrabrancahvac.com.br'
PHONE = '5511948553404'
EMAIL = 'diego.serrabrancaar@gmail.com'
WA = f'https://wa.me/{PHONE}?text=Ol%C3%A1%2C%20vim%20pelo%20site%20da%20Serra%20Branca%20e%20gostaria%20de%20solicitar%20um%20or%C3%A7amento.'
HERO = 'hvac-industrial-hero-v2'  # fallback até a homologação: 'hvac-industrial-hero'
GOOGLE = '7tDn2fbYDIyExkpKwB7sJRWCzqsfD7NCMCU3JIiOqaw'  # Search Console: não remover, mantém a propriedade verificada
EXT = 'target="_blank" rel="noopener noreferrer"'

SERV = {
    'dutos': ('/servicos/fabricacao-instalacao-dutos/', 'Fabricação e instalação de dutos'),
    'clima': ('/servicos/climatizacao-comercial-industrial/', 'Ar-condicionado industrial e HVAC'),
    'exaustao': ('/servicos/ventilacao-exaustao/', 'Ventilação e exaustão'),
    'manutencao': ('/servicos/manutencao/', 'Manutenção de climatização'),
}
NAV = [('/servicos/', 'Serviços'), ('/projetos/', 'Obras'), ('/sobre/', 'Sobre'), ('/contato/', 'Contato')]


def img(name, alt, cls='', sizes='', eager=False):
    path = f'/assets/img/{name}.webp'
    w, h = Image.open('.' + path).size
    s = ''
    if name.startswith('hvac'):
        s = f' srcset="/assets/img/{name}-836.webp 836w, {path} {w}w" sizes="{sizes or "100vw"}"'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ''
    return f'<img src="{path}"{s} width="{w}" height="{h}" alt="{escape(alt, quote=True)}"{c} {load} decoding="async">'


def quote(key=''):
    return f'/contato/?servico={key}#orcamento' if key else '/contato/#orcamento'


def faq(items):
    return '<div class="faq">\n' + '\n'.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '\n</div>'


def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


def service_ld(name, desc):
    return {'@context': 'https://schema.org', '@type': 'Service', 'name': name, 'description': desc,
            'areaServed': {'@type': 'City', 'name': 'Curitiba'},
            'provider': {'@type': 'HVACBusiness', 'name': 'Serra Branca Ar Condicionado', 'telephone': '+55 11 94855-3404',
                         'address': {'@type': 'PostalAddress', 'addressLocality': 'Curitiba', 'addressRegion': 'PR', 'addressCountry': 'BR'}}}


def cta(title, text, key=''):
    return f'''<section class="cta on-dark"><div class="wrap">
<div class="copy"><h2>{title}</h2><p>{text}</p></div>
<div class="actions"><a class="btn btn-amber" href="{quote(key)}">Solicitar orçamento</a><a class="btn btn-line" href="{WA}" {EXT}>Chamar no WhatsApp</a></div>
</div></section>'''


def head(title, lead, crumbs, photo=None):
    trail = ''.join(f'<li><a href="{u}">{t}</a></li>' if u else f'<li aria-current="page">{t}</li>' for u, t in crumbs)
    pic = f'<figure class="photo">{photo}</figure>' if photo else ''
    return f'''<section class="page-head on-dark{' with-photo' if photo else ''}"><div class="wrap"><div>
<nav class="crumbs" aria-label="Você está em"><ol><li><a href="/">Início</a></li>{trail}</ol></nav>
<h1>{title}</h1><p class="lead">{lead}</p></div>{pic}</div></section>'''


# Fotos reais do portfólio. Publique só o que a foto mostra ou a empresa confirmou.
# chave: (arquivo, título, descrição, tipo de instalação, texto alternativo)
OBRAS = {
    'plataformas': ('instalacao-plataformas', 'Rede principal em galpão', 'Montagem em altura, com plataformas elevatórias.', 'Rede de dutos', 'Equipe em plataformas elevatórias amarelas instalando duto sob o telhado de um galpão'),
    'galpao': ('duto-galpao', 'Distribuição de ar em atacado', 'Duas linhas de duto sobre a área de estoque.', 'Rede de dutos', 'Duas linhas de dutos no teto de um galpão com pallets e trabalhador em plataforma elevatória'),
    'mezanino': ('duto-mezanino', 'Subida por mezanino', 'Curvas em chapa até o telhado.', 'Rede de dutos', 'Duto metálico com curvas subindo de um mezanino técnico até o telhado'),
    'cozinha': ('coifa-cozinha', 'Cozinha profissional', 'Coifa em inox sobre a linha de cocção.', 'Exaustão', 'Coifa de aço inox sobre fogões e fritadeiras em cozinha profissional'),
    'linha': ('coifa-linha-producao', 'Cozinha industrial', 'Coifa em inox ao longo da linha.', 'Exaustão', 'Coifa contínua de aço inox ao longo de uma cozinha industrial'),
    'hospital': ('centro-cirurgico', 'Sala cirúrgica', 'Instalação em ambiente hospitalar.', 'Climatização', 'Sala cirúrgica com mesa, focos de luz e painéis no teto'),
    'octogonais': ('dutos-octogonais', 'Dutos octogonais', 'Trechos retos e derivações prontos para subir.', 'Fabricação', 'Dutos octogonais metálicos alinhados no piso de uma obra, com uma derivação em primeiro plano'),
    'interior': ('duto-octogonal-interior', 'Interior do duto octogonal', 'Juntas internas entre os painéis.', 'Fabricação', 'Vista interna de duto octogonal mostrando as juntas entre os painéis'),
    'externo': ('duto-externo', 'Duto externo', 'Conjunto na cor da fachada.', 'Trecho externo', 'Duto vermelho com curva instalado no lado externo de um prédio metálico'),
}


def gallery(*keys):
    """Fileira justificada: fotos inteiras, mesma altura, sem ampliar além do tamanho nativo."""
    items, total = [], 0
    for k in keys:
        f, title, text, kind, alt = OBRAS[k]
        w, h = Image.open(f'./assets/img/obras/{f}.webp').size
        r = round(w / h, 3)
        total += r
        items.append(f'<li style="--r:{r}"><figure>{img("obras/" + f, alt, "oct")}<figcaption><span class="kind">{kind}</span><strong>{title}</strong>{text}</figcaption></figure></li>')
    width = min(1200, round(total * 300 + 24 * (len(keys) - 1)))
    return f'<ul class="works" style="--w:{width}px" tabindex="0" aria-label="Fotos de obras">' + ''.join(items) + '</ul>'


# Estudos de caso: preencha apenas com dados confirmados pela empresa e mude 'confirmado' para True.
# Enquanto não houver nenhum confirmado, a seção não aparece no site.
ESTUDOS = [
    {'confirmado': False, 'titulo': '', 'obra': 'plataformas', 'desafio': '', 'solucao': '', 'resultado': ''},
]


def case_studies():
    ready = [e for e in ESTUDOS if e['confirmado']]
    if not ready:
        return ''
    out = ''.join(f'''<article class="case"><figure class="photo">{img("obras/" + OBRAS[e["obra"]][0], OBRAS[e["obra"]][4], "oct")}</figure>
<div><h3>{e["titulo"]}</h3><dl class="rows"><div><dt>Desafio</dt><dd>{e["desafio"]}</dd></div><div><dt>Solução</dt><dd>{e["solucao"]}</dd></div><div><dt>Resultado</dt><dd>{e["resultado"]}</dd></div></dl></div></article>''' for e in ready)
    return f'<section class="section"><div class="wrap"><div class="section-head"><h2>Estudos de caso</h2></div>{out}</div></section>'


SVG = {
    'galv': '<svg viewBox="0 0 150 150" fill="none" aria-hidden="true"><rect x="30" y="38" width="90" height="74" stroke="#c9d8dd" stroke-width="4"/><path d="M18 38h12M120 38h12M18 112h12M120 112h12M30 26v12M120 26v12M30 112v12M120 112v12" stroke="#c9d8dd" stroke-width="4"/><path d="M30 38l90 74M120 38l-90 74" stroke="#4d7482" stroke-width="1.5"/></svg>',
    'preta': '<svg viewBox="0 0 150 150" fill="none" aria-hidden="true"><circle cx="75" cy="75" r="48" stroke="#8aa2ab" stroke-width="12"/><circle cx="75" cy="75" r="54" stroke="#c9d8dd" stroke-width="1.5"/><circle cx="75" cy="75" r="42" stroke="#c9d8dd" stroke-width="1.5"/><path d="M67 17l8 14 8-14z" fill="#f5b50a"/></svg>',
    'inox': '<svg viewBox="0 0 150 150" fill="none" aria-hidden="true"><path d="M46 34h58l28 66v14H18v-14z" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="M54 48h42M49 60h52M44 72h62M39 84h72" stroke="#7fa3b0" stroke-width="1.5"/><path d="M18 100h114" stroke="#fff" stroke-width="2"/><path d="M58 34V16M92 34V16" stroke="#fff" stroke-width="4"/></svg>',
    'mpu': '<svg viewBox="0 0 150 150" aria-hidden="true"><path fill="#f5b50a" fill-rule="evenodd" d="M54 20h42l34 34v42l-34 34H54L20 96V54zM60 34L34 60v30l26 26h30l26-26V60L90 34z"/><path d="M54 20h42l34 34v42l-34 34H54L20 96V54zM60 34L34 60v30l26 26h30l26-26V60L90 34z" fill="none" stroke="#fff" stroke-width="3"/></svg>',
}
MATERIALS = f'''<dl class="materials">
<div>{SVG['galv']}<dt>Chapa galvanizada</dt><dd>Aço com camada de zinco, que protege contra a corrosão. É a chapa mais usada em redes de ar-condicionado e ventilação.</dd></div>
<div>{SVG['preta']}<dt>Chapa preta</dt><dd>Aço carbono sem revestimento, próprio para solda. Usada em exaustão com calor e gordura.</dd></div>
<div>{SVG['inox']}<dt>Aço inox</dt><dd>Resiste à umidade e facilita a limpeza. Indicado para coifas e áreas que lidam com alimentos.</dd></div>
<div>{SVG['mpu']}<dt>Painel MPU</dt><dd>Espuma rígida entre duas faces de alumínio. O duto fica leve e já sai com o isolamento.</dd></div>
</dl>'''


ILU = 'Imagem ilustrativa'


def solution(key, pic, text):
    url, name = SERV[key]
    return f'<li>{pic}<div><h3><a href="{url}">{name}</a></h3><p>{text}</p></div></li>'


SOLUTIONS = f'''<div class="solutions">
<article class="lead-solution"><figure class="photo">{img('hvac-instalacao-industrial', 'Ilustração de equipe instalando sistema de ar-condicionado industrial', 'oct', '(max-width:960px) 100vw, 640px')}<figcaption class="note">{ILU}</figcaption></figure>
<h3><a href="{SERV['clima'][0]}">{SERV['clima'][1]}</a></h3>
<p>Instalação de sistemas centrais para indústrias, galpões e espaços comerciais. Equipamento e rede de dutos são tratados como um conjunto, do insuflamento ao retorno.</p>
<p><a class="btn btn-line" href="{SERV['clima'][0]}">Ver climatização industrial</a></p></article>
<ul class="solution-list">
{solution('dutos', img('obras/dutos-octogonais', 'Dutos octogonais prontos para instalação', 'oct'), 'Chapa galvanizada, chapa preta, inox e MPU, conforme o projeto e montados na obra.')}
{solution('exaustao', img('obras/coifa-cozinha', 'Coifa de inox em cozinha profissional', 'oct'), 'Redes e coifas para retirar calor, fumaça e gordura e renovar o ar.')}
{solution('manutencao', img('obras/duto-galpao', 'Linhas de duto em galpão de atacado', 'oct'), 'Manutenção e reparo de ar-condicionado, refrigeração e ventilação de uso comercial e industrial.')}
</ul></div>'''

APPLICATIONS = '''<dl class="rows">
<div><dt>Indústrias</dt><dd>Calor de máquinas e renovação do ar. Climatização e exaustão precisam trabalhar juntas.</dd></div>
<div><dt>Centros de distribuição</dt><dd>Pé-direito alto e grandes vãos. O ar precisa chegar até onde as pessoas trabalham.</dd></div>
<div><dt>Cozinhas profissionais</dt><dd>Calor, fumaça e gordura. Coifa e duto precisam resistir à temperatura e permitir limpeza.</dd></div>
<div><dt>Ambientes comerciais</dt><dd>Conforto para o público, com a rede de dutos aparente integrada à estrutura do telhado.</dd></div>
<div><dt>Ambientes hospitalares</dt><dd>O ar faz parte do controle do ambiente. A instalação segue o que o projeto define para cada sala.</dd></div>
</dl>'''

FACTS = '''<section class="facts on-dark" aria-label="Diferenciais"><div class="wrap"><ul>
<li><strong>Desde 2018</strong>Empresa de Curitiba, no Paraná</li>
<li><strong>Fabricação de dutos</strong>Galvanizada, chapa preta, inox e MPU</li>
<li><strong>Instalações industriais e comerciais</strong>Galpões, cozinhas e ambiente hospitalar</li>
</ul></div></section>'''

STEPS = '''<ol class="steps">
<li><div><h3>Você descreve a obra</h3><p>Cidade, tipo de ambiente, medidas e prazo. Fotos e desenhos ajudam muito.</p></div></li>
<li><div><h3>Avaliamos a demanda</h3><p>Conferimos as informações e perguntamos o que faltar para definir material e solução.</p></div></li>
<li><div><h3>Você recebe o orçamento</h3><p>Com o serviço descrito, para comparar e aprovar.</p></div></li>
<li><div><h3>Fabricamos e instalamos</h3><p>Fabricamos os dutos e montamos a rede no local.</p></div></li>
</ol>'''

PAGES = {}

# ---------- Início
home_faq = [
    ('A Serra Branca fabrica os dutos ou só instala?', 'Fazemos as duas coisas. Fabricamos dutos em chapa galvanizada, chapa preta, aço inox e painel MPU e fazemos a montagem na obra.'),
    ('Qual material de duto devo escolher?', 'Depende do que vai passar pelo duto e de onde ele fica. Redes de ar-condicionado costumam usar chapa galvanizada ou MPU. Exaustão de cozinha pede chapa preta ou inox. Se você não souber, descreva o ambiente e indicamos a opção adequada.'),
    ('Vocês atendem fora de Curitiba?', 'A empresa fica em Curitiba. Para obras em outras cidades, informe o local no pedido de orçamento e confirmamos o atendimento.'),
    ('O que preciso enviar para receber um orçamento?', 'O tipo de serviço, a cidade e uma descrição do ambiente. Se tiver medidas, projeto, desenhos ou fotos do local, envie junto: isso agiliza a avaliação.'),
    ('Vocês fazem manutenção de sistemas já instalados?', 'Sim. Fazemos manutenção e reparo de equipamentos de refrigeração, ventilação e ar-condicionado para uso comercial e industrial.'),
]
home_ld = {'@context': 'https://schema.org', '@type': 'HVACBusiness', 'name': 'Serra Branca Ar Condicionado',
           'description': 'Fabricação e instalação de dutos, ar-condicionado industrial, ventilação, exaustão e manutenção em Curitiba.',
           'telephone': '+55 11 94855-3404', 'email': EMAIL, 'foundingDate': '2018',
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Curitiba', 'addressRegion': 'PR', 'addressCountry': 'BR'},
           'areaServed': {'@type': 'City', 'name': 'Curitiba'},
           'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Serviços', 'itemListElement': [
               {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n}} for _, n in SERV.values()]}}
PAGES['/'] = dict(
    title='Climatização Industrial e HVAC em Curitiba | Serra Branca',
    desc='Ar-condicionado industrial, ventilação, exaustão e fabricação de dutos para indústrias, galpões e comércio em Curitiba. Veja obras reais e solicite orçamento.',
    ld=[home_ld, faq_ld(home_faq)],
    body=f'''<section class="hero on-dark">
<picture><source media="(max-width:860px)" srcset="/assets/img/{HERO}-836.webp" width="836" height="470">
<img class="hero-img" src="/assets/img/{HERO}.webp" width="1672" height="941" alt="Ilustração de central de climatização industrial com dutos metálicos de grande porte" fetchpriority="high"></picture>
<div class="wrap hero-copy"><h1>Climatização industrial e HVAC. <span>Da fabricação dos dutos à instalação.</span></h1>
<p class="lead">Soluções em ar-condicionado industrial, ventilação, exaustão e fabricação de dutos para indústrias, galpões e ambientes comerciais. Serra Branca, em Curitiba desde 2018.</p>
<div class="actions"><a class="btn btn-amber" href="{quote()}">Solicitar orçamento</a><a class="btn btn-line" href="/projetos/">Conhecer nossas obras</a></div></div>
<span class="note hero-note">{ILU}</span>
</section>
{FACTS}
<section class="section"><div class="wrap">
<div class="section-head"><h2>Um só fornecedor para o sistema inteiro</h2><p class="lead">Fabricamos o duto, instalamos a climatização e a exaustão e cuidamos do sistema depois.</p></div>
{SOLUTIONS}
</div></section>
<section class="section dark on-dark"><div class="wrap">
<div class="section-head wide"><div><h2>Obras reais, do galpão ao centro cirúrgico</h2><p class="lead">Fotos do portfólio da Serra Branca: dutos que fabricamos e instalações que fizemos.</p></div><a class="btn btn-line" href="/projetos/">Ver todas as obras</a></div>
{gallery('octogonais', 'galpao', 'hospital')}
{gallery('externo', 'plataformas', 'cozinha')}
</div></section>
<section class="section mist"><div class="wrap split"><div class="prose stick"><h2>Onde atuamos</h2><p>O mesmo duto não serve para um estoque e para uma fritadeira. Cada ambiente cobra uma coisa do ar.</p></div>{APPLICATIONS}</div></section>
<section class="section petrol on-dark"><div class="wrap">
<div class="section-head"><h2>Quatro materiais, cada um para um tipo de ar</h2><p class="lead">O material muda conforme a temperatura, a umidade e o que o ar carrega. Trabalhamos com os quatro.</p></div>
{MATERIALS}
</div></section>
<section class="section"><div class="wrap">
<div class="section-head"><h2>Como trabalhamos</h2><p class="lead">Quanto mais completa a descrição da obra, mais precisa a resposta.</p></div>
{STEPS}
</div></section>
<section class="section mist"><div class="wrap split"><div class="stick"><h2>Perguntas frequentes</h2></div>{faq(home_faq)}</div></section>
{cta('Tem uma obra ou um sistema parado?', 'Conte o que você precisa. O formulário organiza as informações e abre a conversa.')}''')

# ---------- Serviços
PAGES['/servicos/'] = dict(
    title='Serviços de Climatização, Dutos e Exaustão em Curitiba | Serra Branca',
    desc='Fabricação de dutos, ar-condicionado industrial, ventilação, exaustão e manutenção para empresas em Curitiba. Conheça cada serviço da Serra Branca.',
    body=head('Serviços para o ar da sua operação', 'Fabricamos dutos, instalamos sistemas de climatização e exaustão e fazemos a manutenção. Você pode contratar a obra completa ou só uma etapa.', [(None, 'Serviços')]) + f'''
<section class="section"><div class="wrap"><div class="section-head"><h2>Escolha por onde começar</h2></div>{SOLUTIONS}</div></section>
<section class="section mist"><div class="wrap split"><div class="prose stick"><h2>Cada ambiente cobra uma coisa do ar</h2><p>Veja o que pesa em cada caso antes de definir material e equipamento.</p></div>{APPLICATIONS}</div></section>
{cta('Não sabe qual serviço pedir?', 'Descreva o problema: calor, fumaça, equipamento parado ou obra nova. Nós indicamos o caminho.')}''')


def service(key, title, desc, h1, lead, pic, main, qs, send, final):
    url, name = SERV[key]
    others = ''.join(f'<li><a href="{u}">{n}</a></li>' for k, (u, n) in SERV.items() if k != key)
    PAGES[url] = dict(key=key, title=title, desc=desc, ld=[service_ld(name, desc), faq_ld(qs)], body=head(h1, lead, [('/servicos/', 'Serviços'), (None, name)], pic) + main + f'''
<section class="section petrol on-dark"><div class="wrap split"><div class="prose"><h2>{send[0]}</h2><p>{send[1]}</p><div class="actions"><a class="btn btn-amber" href="{quote(key)}">Solicitar orçamento</a></div></div><ul class="ticks">{''.join(f'<li>{x}</li>' for x in send[2])}</ul></div></section>
<section class="section"><div class="wrap split"><div class="stick"><h2>Dúvidas comuns</h2></div>{faq(qs)}</div></section>
<nav class="section-sm mist" aria-label="Outros serviços"><div class="wrap related"><h2>Outros serviços</h2><ul>{others}</ul></div></nav>
''' + cta(*final, key))


service('dutos', 'Fabricação e Instalação de Dutos em Curitiba | Serra Branca',
        'Dutos em chapa galvanizada, chapa preta, inox e MPU, fabricados e instalados pela Serra Branca em Curitiba. Para ar-condicionado, ventilação e exaustão.',
        'Fabricação e instalação de dutos em Curitiba',
        'Dutos retangulares, octogonais e peças especiais para ar-condicionado, ventilação e exaustão. Fabricamos conforme o projeto e montamos na obra.',
        img('obras/dutos-octogonais', 'Dutos octogonais metálicos prontos para instalação', 'oct', eager=True),
        f'''<section class="section"><div class="wrap split">
<div class="prose"><h2>Quem fabrica também instala</h2></div>
<div class="prose"><p>Em uma rede de dutos, boa parte dos problemas aparece no encontro entre as peças: medida que não fecha, curva que bate na estrutura, junta que vaza. Quando a mesma empresa fabrica e monta, o ajuste é resolvido por quem conhece a peça.</p>
<p>Fazemos trechos retos, curvas e derivações para obras novas, ampliações e substituição de redes existentes.</p>
<ul class="ticks"><li>Redes de ar-condicionado central</li><li>Dutos de ventilação e renovação de ar</li><li>Dutos de exaustão</li><li>Montagem em altura, em galpões e telhados metálicos</li></ul></div>
</div></section>
<section class="section dark on-dark"><div class="wrap"><div class="section-head"><h2>Os materiais e onde cada um funciona melhor</h2></div>{MATERIALS}</div></section>
<section class="section"><div class="wrap"><div class="section-head"><h2>Dutos que já fizemos</h2></div>{gallery('octogonais', 'interior', 'mezanino')}</div></section>''',
        [('Qual a diferença entre duto galvanizado e duto MPU?', 'O duto galvanizado é feito de chapa de aço e, em ar-condicionado, costuma receber isolamento térmico por fora. O MPU é um painel de espuma rígida com alumínio nas duas faces: é mais leve e já traz o isolamento.'),
         ('Por que usar dutos octogonais?', 'O formato se aproxima do redondo, mas é montado com painéis planos. Funciona bem em redes aparentes de galpões e lojas.'),
         ('Vocês fabricam a partir de um projeto pronto?', 'Sim. Envie o projeto ou o desenho com as medidas e o material previsto. Se ainda não houver projeto, descreva o ambiente para avaliarmos.')],
        ('O que informar para orçar dutos', 'Com estes dados definimos material, quantidade e forma de montagem.',
         ['Projeto ou desenho com medidas, se houver', 'O que vai passar pelo duto: ar-condicionado, ventilação ou exaustão', 'Altura de instalação e tipo de telhado ou forro', 'Trechos internos e externos', 'Cidade e prazo da obra']),
        ('Precisa de dutos para a sua obra?', 'Envie o projeto ou descreva o ambiente. Orçamos a fabricação e a instalação.'))

service('clima', 'Ar-Condicionado Industrial em Curitiba: Instalação HVAC | Serra Branca',
        'Instalação de ar-condicionado industrial e sistemas centrais HVAC em Curitiba para indústrias, galpões e comércio, com rede de dutos e manutenção.',
        'Ar-condicionado industrial em Curitiba',
        'Instalamos sistemas centrais de climatização para indústrias, galpões e empreendimentos comerciais, junto com a rede de dutos que leva o ar a cada ponto.',
        img('hvac-instalacao-industrial', 'Ilustração de equipe instalando sistema de climatização industrial', 'oct', '(max-width:960px) 100vw, 440px', True) + f'<figcaption class="note">{ILU}</figcaption>',
        f'''<section class="section"><div class="wrap split">
<div class="prose"><h2>O equipamento é metade do sistema</h2></div>
<div class="prose"><p>Uma máquina potente ligada a uma rede mal distribuída deixa um lado frio e o outro quente. Por isso tratamos equipamento e dutos como um conjunto, do ponto de insuflamento ao retorno.</p>
<p>Como também fabricamos os dutos, adaptamos a rede ao pé-direito, à estrutura do telhado e à posição das áreas de trabalho.</p>
<ul class="ticks"><li>Instalação de sistemas centrais de ar-condicionado</li><li>Fabricação e montagem da rede de dutos</li><li>Integração com ventilação e exaustão</li><li>Manutenção e reparo dos equipamentos</li></ul></div>
</div></section>
<section class="section mist"><div class="wrap"><div class="section-head"><h2>Instalações do nosso portfólio</h2></div>{gallery('galpao', 'plataformas', 'hospital')}</div></section>''',
        [('O que significa HVAC?', 'É a sigla em inglês para aquecimento, ventilação e ar-condicionado. Na prática, o termo cobre todo o sistema que trata e distribui o ar de um ambiente.'),
         ('Dá para climatizar um galpão em funcionamento?', 'Em muitos casos, sim, com a montagem dividida em etapas. Informe os horários e as áreas que não podem parar para planejarmos a execução.'),
         ('Vocês aproveitam dutos ou equipamentos existentes?', 'Depende do estado e da capacidade do que está instalado. Envie fotos e, se possível, os dados das placas dos equipamentos para avaliarmos.')],
        ('O que informar para orçar a climatização', 'Estas informações definem o porte do sistema e evitam surpresa no meio da obra.',
         ['Área e pé-direito do ambiente', 'Quantidade de pessoas e horário de funcionamento', 'Máquinas, fornos ou processos que geram calor', 'Tipo de telhado e incidência de sol', 'Equipamentos e dutos que já existem no local']),
        ('Vai climatizar um galpão ou uma indústria?', 'Descreva o espaço e a operação. Avaliamos equipamento e dutos juntos.'))

service('exaustao', 'Ventilação e Exaustão Industrial em Curitiba | Serra Branca',
        'Exaustão para cozinhas profissionais, áreas de produção e galpões em Curitiba. Coifas, dutos e ventilação com execução da Serra Branca.',
        'Ventilação e exaustão industrial em Curitiba',
        'Retiramos calor, fumaça e gordura e renovamos o ar. Fabricamos e instalamos sistemas de exaustão e ventilação para cozinhas profissionais, áreas de produção e galpões.',
        img('obras/coifa-cozinha', 'Coifa de aço inox sobre a linha de cocção de uma cozinha profissional', 'oct', eager=True),
        f'''<section class="section"><div class="wrap split">
<div class="prose"><h2>Exaustão tira. Ventilação repõe.</h2></div>
<div class="prose"><p>Um exaustor só funciona bem se houver ar entrando para ocupar o lugar do que sai. Sem reposição, a porta fica pesada, a fumaça volta e o equipamento trabalha forçado.</p>
<p>Por isso olhamos os dois lados: por onde o ar ruim sai e por onde o ar novo entra.</p>
<h3>Cozinhas profissionais</h3><p>Coifas em inox e dutos em chapa preta ou inox, para lidar com calor e gordura. A referência técnica nacional para esses sistemas é a ABNT NBR 14518.</p>
<h3>Áreas de produção e galpões</h3><p>Redes para remover ar quente e renovar o ambiente, com dutos internos ou externos conforme o prédio.</p></div>
</div></section>
<section class="section mist"><div class="wrap"><div class="section-head"><h2>Exaustão em obras reais</h2></div>{gallery('linha', 'cozinha', 'externo')}</div></section>
<section class="section"><div class="wrap split">
<figure class="photo">{img('hvac-ventilacao-exaustao', 'Ilustração de central de ventilação e exaustão industrial', 'oct', '(max-width:960px) 100vw, 540px')}<figcaption class="note">{ILU}</figcaption></figure>
<div class="prose"><h2>Sinais de que a exaustão não dá conta</h2><ul class="ticks"><li>Fumaça ou vapor escapando pela lateral da coifa</li><li>Cheiro de gordura no salão ou em salas vizinhas</li><li>Portas difíceis de abrir com o exaustor ligado</li><li>Calor concentrado perto de fornos e máquinas</li><li>Gordura pingando das juntas do duto</li></ul></div>
</div></section>''',
        [('Vocês instalam a coifa também?', 'Sim. Executamos o conjunto de exaustão, com a coifa e a rede de dutos.'),
         ('Que material usar no duto da cozinha?', 'Chapa preta ou aço inox, porque o duto recebe calor e gordura. A escolha depende do tipo de cocção, do trajeto do duto e das exigências do projeto.'),
         ('O duto pode passar por fora do prédio?', 'Pode, e muitas vezes é a melhor saída quando não há espaço interno. Precisamos avaliar a fachada, a fixação e as regras do condomínio ou do município.')],
        ('O que informar para orçar a exaustão', 'Fotos do local ajudam a definir a coifa e o caminho do duto.',
         ['Equipamentos que geram calor, fumaça ou gordura', 'Medidas da linha de cocção ou da área de produção', 'Caminho possível do duto até a saída de ar', 'Se já existe coifa, duto ou exaustor', 'Cidade e prazo da obra']),
        ('Fumaça, calor ou gordura no ambiente?', 'Mande fotos e medidas. Avaliamos a coifa, o duto e a reposição de ar.'))

service('manutencao', 'Manutenção de Ar-Condicionado Industrial em Curitiba | Serra Branca',
        'Manutenção e reparo de ar-condicionado, refrigeração e ventilação de uso comercial e industrial em Curitiba. Fale com a Serra Branca.',
        'Manutenção de ar-condicionado industrial em Curitiba',
        'Manutenção e reparo de máquinas e equipamentos de ar-condicionado, refrigeração e ventilação para uso comercial e industrial.',
        None,
        f'''<section class="section"><div class="wrap split">
<div class="prose"><h2>Antes que o equipamento pare</h2></div>
<div class="prose"><p>Sistemas de climatização raramente falham sem aviso. Perda de rendimento, ruído e consumo alto costumam aparecer antes da parada.</p>
<ul class="ticks"><li>O ambiente demora mais para chegar à temperatura</li><li>O ar sai fraco em alguns pontos</li><li>Há água pingando do equipamento ou do duto</li><li>O ventilador ou o compressor faz ruído novo</li><li>A conta de energia subiu sem mudança na operação</li></ul>
<p style="margin-top:28px">Percebeu algum destes sinais? Envie o modelo do equipamento, fotos e uma descrição do que está acontecendo.</p></div>
</div></section>
<section class="section mist"><div class="wrap split">
<div class="prose"><h2>O que a lei pede</h2></div>
<div class="prose"><p>A <a href="https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13589.htm" {EXT}>Lei nº 13.589/2018</a> determina que edifícios de uso público e coletivo com ambientes climatizados artificialmente tenham um Plano de Manutenção, Operação e Controle, o PMOC.</p>
<p>O objetivo é eliminar ou reduzir riscos à saúde de quem ocupa o prédio. Ambientes de uso restrito, como os hospitalares e os de processo produtivo, seguem também regulamentos próprios.</p></div>
</div></section>''',
        [('Vocês atendem equipamentos instalados por outra empresa?', 'Envie a marca, o modelo e fotos da instalação. Com isso confirmamos se podemos atender.'),
         ('O que é PMOC?', 'É o Plano de Manutenção, Operação e Controle, exigido pela Lei nº 13.589/2018 em edifícios de uso público e coletivo com ar climatizado. Ele organiza as rotinas de manutenção do sistema.'),
         ('O que informar ao pedir manutenção?', 'A cidade, o tipo de equipamento, marca e modelo, o problema percebido e os horários em que a equipe pode acessar o local.')],
        ('O que informar para pedir manutenção', 'Com a identificação do equipamento, a conversa já começa no ponto certo.',
         ['Tipo, marca e modelo do equipamento', 'Fotos da instalação e da placa de identificação', 'O problema percebido e quando começou', 'Horários em que a equipe pode acessar o local', 'Cidade do atendimento']),
        ('Seu sistema perdeu rendimento?', 'Envie o modelo e fotos do equipamento. Confirmamos se podemos atender.'))

# ---------- Obras
PAGES['/projetos/'] = dict(
    title='Obras de Dutos, Climatização e Exaustão em Curitiba | Serra Branca',
    desc='Fotos reais de obras da Serra Branca: dutos octogonais, redes em galpões, coifas em inox e instalação em ambiente hospitalar.',
    body=head('Obras da Serra Branca', 'Fotos reais do nosso portfólio: dutos fabricados por nós, redes em galpões, coifas em inox e instalação em ambiente hospitalar.', [(None, 'Obras')]) + f'''
<section class="section"><div class="wrap"><div class="section-head"><h2>Galpões e atacado</h2><p>Redes de dutos montadas em altura, com a estrutura do telhado aparente.</p></div>
{gallery('plataformas', 'galpao', 'mezanino')}</div></section>
<section class="section dark on-dark"><div class="wrap"><div class="section-head"><h2>Cozinhas e ambiente hospitalar</h2><p>Coifas em inox para cocção e produção, e instalação em sala cirúrgica.</p></div>
{gallery('cozinha', 'linha', 'hospital')}</div></section>
<section class="section"><div class="wrap"><div class="section-head"><h2>Fabricação e trechos externos</h2><p>Dutos octogonais antes da montagem e conjunto instalado fora do prédio.</p></div>
{gallery('octogonais', 'interior', 'externo')}</div></section>
{case_studies()}
{cta('Sua obra se parece com alguma destas?', 'Diga qual delas e conte o que muda no seu caso. É um bom começo para o orçamento.')}''')

# ---------- Sobre
PAGES['/sobre/'] = dict(
    title='Sobre a Serra Branca Ar Condicionado | Curitiba',
    desc='Conheça a Serra Branca Ar Condicionado, empresa de Curitiba que fabrica dutos e instala sistemas de climatização, ventilação e exaustão desde 2018.',
    body=head('Empresa de Curitiba que fabrica o que instala', 'Desde 2018, a Serra Branca trabalha com climatização, refrigeração, ventilação e exaustão para clientes comerciais e industriais.', [(None, 'Sobre')], img('obras/instalacao-plataformas', 'Equipe instalando duto em galpão com plataformas elevatórias', 'oct', eager=True)) + f'''
<section class="section"><div class="wrap split"><h2>Do corte da chapa à montagem em altura</h2>
<div class="prose"><p>A Serra Branca Ar Condicionado foi fundada em Curitiba em 2018. O trabalho se concentra em dutos: fabricar cada peça na medida da obra e montar a rede no lugar.</p>
<p>A partir daí, atendemos o sistema completo, com instalação de ar-condicionado central, ventilação, exaustão e manutenção. No nosso portfólio há galpões, atacados, cozinhas profissionais e ambiente hospitalar.</p></div></div></section>
<section class="section mist"><div class="wrap split"><div class="stick"><h2>O que valorizamos no trabalho</h2></div>
<dl class="rows">
<div><dt>Responsabilidade técnica</dt><dd>O material e a solução são definidos pelo uso do ambiente e pelo que o projeto pede.</dd></div>
<div><dt>Prazo cumprido</dt><dd>Obra tem sequência. Atraso no duto atrasa o forro, a elétrica e a abertura do negócio.</dd></div>
<div><dt>Conversa direta</dt><dd>Você fala com quem conhece o serviço e recebe resposta clara sobre o que dá e o que não dá para fazer.</dd></div>
<div><dt>Relação duradoura</dt><dd>Quem instalou conhece o sistema. Continuamos à disposição para manutenção e ampliação.</dd></div>
</dl></div></section>
{cta('Vamos falar da sua obra?', 'Conte o que precisa ser feito e onde. A conversa começa pelo WhatsApp ou por e-mail.')}''')

# ---------- Contato
opts = ''.join(f'<option data-key="{k}">{n}</option>' for k, (_, n) in SERV.items())
PAGES['/contato/'] = dict(
    title='Orçamento e Contato | Serra Branca Ar Condicionado Curitiba',
    desc='Peça orçamento de dutos, ar-condicionado industrial, exaustão ou manutenção em Curitiba pelo WhatsApp (11) 94855-3404 ou por e-mail.',
    nofloat=True,
    body=head('Peça seu orçamento', 'Preencha o que souber. O formulário organiza as informações e abre o WhatsApp com a mensagem pronta para você revisar e enviar.', [(None, 'Contato')]) + f'''
<section class="section" id="orcamento"><div class="wrap contact-grid">
<form class="form" data-quote data-email="{EMAIL}" action="https://wa.me/{PHONE}" method="get" target="_blank">
<fieldset><legend>Sobre a obra</legend>
<div><label for="servico">Serviço</label><select id="servico" data-label="Serviço" required><option value="">Selecione</option>{opts}<option>Ainda não sei</option></select></div>
<div><label for="ambiente">Tipo de ambiente</label><select id="ambiente" data-label="Ambiente" required><option value="">Selecione</option><option>Indústria</option><option>Galpão ou centro de distribuição</option><option>Cozinha profissional</option><option>Loja ou atacado</option><option>Ambiente hospitalar</option><option>Escritório ou prédio comercial</option><option>Outro</option></select></div>
<div class="full"><label for="detalhes">O que precisa ser feito</label><textarea id="detalhes" name="text" data-label="Detalhes" required aria-describedby="dica-detalhes"></textarea><p class="hint" id="dica-detalhes">Medidas, pé-direito, prazo e se já existe projeto. Ex.: galpão de 800 m², pé-direito de 9 m, rede de dutos nova.</p></div>
</fieldset>
<fieldset><legend>Seus dados</legend>
<div><label for="nome">Nome</label><input id="nome" data-label="Nome" autocomplete="name" required></div>
<div><label for="empresa">Empresa <span class="opt">(opcional)</span></label><input id="empresa" data-label="Empresa" autocomplete="organization"></div>
<div><label for="cidade">Cidade da obra</label><input id="cidade" data-label="Cidade" autocomplete="address-level2" required></div>
<div><label for="telefone">Telefone <span class="opt">(opcional)</span></label><input id="telefone" type="tel" data-label="Telefone" autocomplete="tel"></div>
</fieldset>
<div class="actions"><button class="btn btn-amber" type="submit" value="whatsapp">Abrir no WhatsApp</button><button class="btn btn-line" type="submit" value="email">Abrir no meu e-mail</button></div>
<p class="note">O pedido só chega à Serra Branca depois que você tocar em enviar no WhatsApp ou no e-mail. Fotos e desenhos podem ser anexados na conversa. Este site não guarda seus dados.</p>
</form>
<aside class="stick"><h2>Contato direto</h2><div class="direct">
<div><h3>WhatsApp</h3><a href="{WA}" {EXT}>(11) 94855-3404</a></div>
<div><h3>E-mail</h3><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><h3>Onde estamos</h3><p>Cidade Industrial de Curitiba, Paraná</p></div>
</div></aside>
</div></section>
<section class="section dark on-dark"><div class="wrap"><div class="section-head"><h2>O que acontece depois</h2></div>{STEPS}</div></section>''')

# ---------- 404
PAGES['/404.html'] = dict(title='Página não encontrada | Serra Branca Ar Condicionado', desc='A página que você procura não existe ou mudou de endereço.', noindex=True,
    body=head('Esta página não existe', 'O endereço pode ter mudado. Veja os serviços ou fale com a gente.', [(None, 'Página não encontrada')]) + f'''
<section class="section"><div class="wrap"><div class="actions" style="margin-top:0"><a class="btn" href="/servicos/">Ver serviços</a><a class="btn btn-line" href="/contato/">Falar com a Serra Branca</a></div></div></section>''')


def render(path, p):
    nav = ''.join(f'<a href="{u}"{" aria-current=page" if path.startswith(u) else ""}>{t}</a>' for u, t in NAV).replace('=page', '="page"')
    trail = [('/', 'Início')] + {u: [(u, n)] for u, n in NAV}.get(path, [])
    if p.get('key'):
        trail = [('/', 'Início'), ('/servicos/', 'Serviços'), SERV[p['key']]]
    crumbs = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': DOMAIN + u} for i, (u, n) in enumerate(trail, 1)]}] if len(trail) > 1 else []
    ld = ''.join(f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in p.get('ld', []) + crumbs)
    robots = 'noindex' if p.get('noindex') else 'index,follow,max-image-preview:large'
    google = f'\n<meta name="google-site-verification" content="{GOOGLE}">' if path == '/' else ''
    t, d = escape(p['title'], quote=True), escape(p['desc'], quote=True)
    serv = ''.join(f'<li><a href="{u}">{n}</a></li>' for u, n in SERV.values())
    flt = '' if p.get('nofloat') else f'\n<div class="dock"><a class="dock-quote" href="{quote(p.get("key", ""))}">Solicitar orçamento</a><a class="dock-wa" href="{WA}" {EXT}>WhatsApp</a></div>'
    font = 'https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..700&amp;display=swap'
    logo = img('logo-serra-branca', 'Serra Branca Ar Condicionado').replace('loading="lazy" ', '')
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">{google}
<meta name="theme-color" content="#0D2733">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Serra Branca Ar Condicionado">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="/assets/img/og-serra-branca.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{font}">
<link rel="stylesheet" href="/assets/style.css?v=9">
<script>document.documentElement.classList.add('js')</script>
<script src="/assets/script.js?v=9" defer></script>{ld}
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/" aria-label="Serra Branca, página inicial">{logo}</a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu" data-menu-toggle>Menu</button>
<nav class="nav" id="menu" aria-label="Menu principal" data-menu>{nav}<a class="btn btn-amber" href="{quote()}">Solicitar orçamento</a></nav>
</div></header>
<main id="conteudo" tabindex="-1">
{p['body']}
</main>
<footer class="footer"><div class="wrap">
<div class="footer-grid">
<div><a class="brand" href="/" aria-label="Serra Branca, página inicial">{logo}</a><p>Dutos, climatização industrial, ventilação e exaustão em Curitiba, Paraná.</p></div>
<div><h2>Serviços</h2><ul>{serv}</ul></div>
<div><h2>Empresa</h2><ul><li><a href="/projetos/">Obras</a></li><li><a href="/sobre/">Sobre</a></li><li><a href="/contato/">Contato</a></li></ul></div>
<div><h2>Fale com a gente</h2><ul><li><a href="{WA}" {EXT}>WhatsApp (11) 94855-3404</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
</div>
<small>© 2026 Serra Branca Ar Condicionado. Imagens marcadas como ilustrativas foram geradas digitalmente; as demais são do portfólio da empresa.</small>
</div></footer>{flt}
</body>
</html>
'''


for path, p in PAGES.items():
    f = '.' + path if path.endswith('.html') else '.' + path + 'index.html'
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8', newline='\n').write(render(path, p))
    print(f, len(p['title']), len(p['desc']))

# URLs canônicas, sitemap, robots e imagem de compartilhamento.
subprocess.run([sys.executable, 'configure_domain.py', DOMAIN], check=True)
