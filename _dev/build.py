#!/usr/bin/env python3
"""
Gera as páginas HTML do site Abracaixilhos a partir de um único sítio.
Editar textos/contactos aqui e correr:  python3 _dev/build.py
(As páginas .html na raiz são reescritas.)
"""
from pathlib import Path
from html import escape
import json

from icons import icon

try:
    from PIL import Image
except ImportError:  # dimensões opcionais
    Image = None

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://abracaixilhos.com"
# Caminho do site no servidor. Com domínio próprio (abracaixilhos.com) é "/".
# Se publicar em https://<utilizador>.github.io/<repositorio>/ sem domínio, use "/<repositorio>/".
BASE_PATH = "/"

# Endereços do site antigo (WordPress) → páginas novas (o GitHub Pages não lê o .htaccess)
REDIRECTS = {
    "empresa": "empresa.html", "servicos": "servicos.html", "galeria": "galeria.html",
    "contactos": "contactos.html", "contacto": "contactos.html", "politica-privacidade": "privacidade.html",
    "blog": "index.html", "quais-sao-as-vantagens-do-pvc": "servicos.html#pvc",
    "pvc-vs-aluminio-o-guia-para-escolher-as-suas-janelas": "index.html#faq",
    "montagem-de-corte-termico": "servicos.html#janelas-aluminio", "montagem-de-pvc": "servicos.html#pvc",
    "montagem-de-portas-de-entrada": "servicos.html#portas-entrada", "montagem-de-claraboias": "servicos.html#claraboias",
    "montagem-de-portadas": "servicos.html#portadas", "montagem-de-estores-termicos-eletricos-ou-manuais": "servicos.html#estores",
    "montagem-de-guardas-de-vidro": "servicos.html#guardas-vidro", "montagem-de-guardas-de-casas-de-banho": "servicos.html",
    "telheiros": "servicos.html#telheiros",
}

# ------------------------------------------------------------------ dados
CO = {
    "nome": "Abracaixilhos – Serralharia Civil, Lda",
    "curto": "Abracaixilhos",
    "morada1": "Rua Nova da Trindade, 3",
    "morada2": "2680-383 Catujal-Unhos, Loures",
    "tel": "219 940 295",
    "tel_href": "+351219940295",
    "tlm": "925 246 085",
    "tlm_href": "+351925246085",
    "wa": "925 246 085",
    "wa_href": "https://wa.me/351925246085",
    "email": "geral@abracaixilhos.com",
    # Formulário (GitHub Pages): FormSubmit reencaminha os pedidos para este email
    "form_endpoint": "https://formsubmit.co/geral@abracaixilhos.com",  # CONFIRMAR o email real
    "facebook": "https://www.facebook.com/AbracaixilhosLda/",
    "instagram": "https://www.instagram.com/abracaixilhos/",
    "map": "https://www.google.com/maps?q=Rua+Nova+da+Trindade+3,+2680-383+Catujal&output=embed",
    "map_link": "https://www.google.com/maps/search/?api=1&query=Rua+Nova+da+Trindade+3+2680-383+Catujal",
    "reviews_link": "https://search.google.com/local/reviews?placeid=ChIJk83C93cuGQ0R1D9E1EDT5AY",
}

SERVICES = [
    {
        "slug": "janelas-aluminio", "nome": "Janelas em Alumínio", "menu": "Janelas Alumínio", "icon": "sliding",
        "fotos": ["janela-correr-aluminio", "janela-panoramica", "porta-correr"],
        "curto": "Janelas e portas de correr ou de batente em alumínio, com ou sem corte térmico, feitas à medida.",
        "texto": [
            "O alumínio é resistente, durável e permite perfis finos e grandes envidraçados. Trabalhamos duas gamas — sem e com corte térmico — para que escolha a que melhor se adapta à sua casa e ao seu orçamento.",
        ],
        "tags": ["Correr e batente", "Cores RAL e imitação madeira", "Vidro duplo"],
        "subs": [
            {
                "id": "aluminio-sem-corte", "nome": "Alumínio sem corte térmico",
                "fotos": ["alu-marquise-panoramica", "alu-cozinha-estores", "alu-marquise-corredor", "alu-janela-alta", "janela-estores"],
                "texto": "Solução robusta e económica, ideal para marquises, cozinhas, lavandarias, arrumos e espaços onde o isolamento térmico não é prioritário. Perfis resistentes, fáceis de manter e com excelente relação qualidade-preço.",
                "tags": ["Mais económico", "Ideal para marquises", "Fácil manutenção"],
            },
            {
                "id": "corte-termico", "nome": "Alumínio com corte térmico",
                "fotos": ["alu-corte-sala", "alu-corte-sala-2", "janela-pvc", "janela-exterior"],
                "texto": "Entre o perfil interior e o exterior aplicamos uma barreira isolante em poliamida que impede a passagem de frio e calor. É a escolha certa para salas, quartos e grandes envidraçados: casas mais quentes no inverno, mais frescas no verão e com menos ruído.",
                "tags": ["Até 40% menos perdas de energia", "Vidro duplo ou triplo", "Conforto acústico"],
            },
        ],
    },
    {
        "slug": "pvc", "nome": "Caixilharia em PVC", "menu": "Janelas PVC", "icon": "layers",
        "fotos": ["pvc-porta-janela", "pvc-cozinha", "pvc-sala", "pvc-preto", "pvc-cozinha-estores", "pvc-quarto",
                  "pvc-extra-1", "pvc-extra-2", "pvc-extra-3", "pvc-extra-4", "pvc-extra-5", "pvc-extra-6",
                  "pvc-extra-7", "pvc-extra-8", "pvc-extra-9", "pvc-extra-10", "pvc-extra-11", "pvc-extra-12"],
        "curto": "Isolamento térmico e acústico de topo, manutenção mínima e excelente relação qualidade-preço.",
        "texto": [
            "As janelas em PVC multicâmara são das mais eficientes do mercado: isolam do frio, do calor e do ruído da rua, não enferrujam e limpam-se apenas com água e sabão.",
            "Fazemos tudo por medida — da janela da cozinha à porta de varanda — com ferragens de qualidade, vedantes duplos e vidros com controlo solar se a orientação da casa o pedir.",
        ],
        "tags": ["Isolamento acústico", "Sem manutenção", "Multicâmara", "Classe energética A+"],
    },
    {
        "slug": "portas-entrada", "nome": "Portas de Entrada", "menu": "Portas de Entrada", "icon": "door",
        "fotos": ["porta-ent-azul", "porta-pre-vermelha", "porta-ent-verde", "porta-pre-caixas", "porta-ent-dupla", "porta-pre-moderna"],
        "curto": "Portas seguras, isoladas e com design à medida, em alumínio ou PVC — para moradias, apartamentos e prédios.",
        "texto": [
            "A porta de entrada é o cartão de visita do edifício. Ajudamos a escolher o modelo, a cor e os acessórios, e tratamos da remoção da porta antiga.",
        ],
        "tags": ["Fecho multiponto", "Alumínio ou PVC", "Cores à escolha"],
        "subs": [
            {
                "id": "portas-moradia", "nome": "Portas de entrada",
                "fotos": ["porta-ent-castanha", "porta-ent-moderna", "porta-ent-branca", "porta-ent-bordeaux", "porta-ent-dupla", "porta-ent-azulejo", "porta-entrada",
                          "porta-ent-extra-1", "porta-ent-extra-2", "porta-ent-extra-3", "porta-ent-extra-4", "porta-ent-extra-5", "porta-ent-extra-6", "porta-ent-extra-7", "porta-ent-extra-8"],
                "texto": "Para moradias e apartamentos: portas com painéis decorativos, vidros foscos ou laminados, fechaduras multiponto e excelente isolamento térmico. Clássicas ou contemporâneas, simples ou duplas.",
                "tags": ["Painéis decorativos", "Simples ou dupla", "Isolamento térmico"],
            },
            {
                "id": "portas-predio", "nome": "Portas de prédio",
                "fotos": ["porta-pre-verde", "porta-pre-branca", "porta-pre-vidro", "porta-pre-cinza", "porta-pre-moderna", "porta-pre-extra-1"],
                "texto": "Portas robustas para entradas de edifícios e condomínios, preparadas para uso intensivo. Integramos caixas de correio, vidros de segurança, molas de fecho e preparação para trinco elétrico.",
                "tags": ["Uso intensivo", "Caixas de correio integradas", "Trinco elétrico"],
            },
        ],
    },
    {
        "slug": "claraboias", "nome": "Clarabóias", "menu": "Clarabóias", "icon": "skylight",
        "fotos": ["claraboia-telhado-1", "claraboia-telhado-2", "claraboia-telhado-3", "claraboia-telhado-4", "claraboia-telhado-5", "claraboia-telhado-6", "claraboia-telhado-7"],
        "curto": "Mais luz natural em escadas, sótãos e casas de banho, sem infiltrações.",
        "texto": [
            "Uma clarabóia bem executada transforma por completo um espaço escuro. Fabricamos e montamos clarabóias fixas ou de abrir, em alumínio, com vidro laminado de segurança ou policarbonato — a espessura pode variar consoante a obra.",
            "Garantimos a impermeabilização total do remate com a cobertura — o ponto onde muitas clarabóias falham.",
        ],
        "tags": ["Fixas ou de abrir", "Vidro laminado de segurança", "Policarbonato", "Impermeabilização garantida"],
    },
    {
        "slug": "estores", "nome": "Estores Térmicos, Elétricos ou Manuais", "menu": "Estores", "icon": "blinds",
        "fotos": ["estore-exterior", "estores-janelas", "estore-moradia", "janela-estores", "pvc-cozinha-estores", "alu-cozinha-estores"],
        "curto": "Estores com lâmina térmica, motorizados ou de fita.",
        "texto": [
            "Instalamos estores exteriores com lâmina de alumínio injetada com espuma térmica, que reforçam o isolamento da janela e a segurança da casa.",
            "Pode optar por comando manual (fita ou manivela) ou motorização com interruptor ou comando à distância.",
        ],
        "tags": ["Motorização", "Lâmina térmica", "Comando à distância"],
    },
    {
        "slug": "portadas", "nome": "Portadas", "menu": "Portadas", "icon": "shutters",
        "fotos": ["portada-cinza", "portada-moradia", "portada-azul", "portada-bordeaux", "portada-amarela", "portada-castanha", "portada-extra-1", "portada-extra-2"],
        "curto": "Portadas em alumínio de lâminas fixas ou orientáveis, clássicas ou contemporâneas.",
        "texto": [
            "As portadas protegem do sol e dão carácter à fachada. Executamos portadas de batente ou de correr em alumínio lacado, com lâminas fixas ou orientáveis.",
            "São a solução ideal para moradias, casas de campo e recuperação de fachadas tradicionais.",
        ],
        "tags": ["Lâminas orientáveis", "Batente ou correr", "Alumínio lacado"],
    },
    {
        "slug": "guardas-vidro", "nome": "Guardas de Vidro", "menu": "Guardas de Vidro", "icon": "glass",
        "fotos": ["guarda-vidro-varanda", "guarda-vidro-terraco", "guarda-vidro-fachada", "guarda-vidro-fachada-2"],
        "curto": "Guarda-corpos em vidro laminado para varandas, escadas e terraços.",
        "texto": [
            "As guardas em vidro deixam a vista livre e dão um ar moderno a varandas, escadas e terraços. Utilizamos vidro laminado de segurança.",
            "Cada projeto é medido e calculado para cumprir as regras de segurança em vigor.",
        ],
        "tags": ["Vidro laminado", "Interior e exterior"],
    },
    {
        "slug": "marquises", "nome": "Marquises e Fechos de Varanda", "menu": "Marquises", "icon": "sunroom",
        "fotos": ["marq-amarela", "marq-rosa", "marquise", "marq-janelas", "marq-laranja", "marq-esquina", "marq-cinza", "alu-marquise-panoramica", "alu-marquise-corredor"],
        "curto": "Ganhe uma divisão extra fechando a varanda com caixilharia eficiente.",
        "texto": [
            "Uma marquise bem isolada aproveita a luz natural e cria uma área útil todo o ano — escritório, lavandaria ou zona de estar.",
        ],
        "tags": ["Com ou sem corte térmico", "Aproveitamento de espaço"],
    },
    {
        "slug": "telheiros", "nome": "Telheiros", "menu": "Telheiros", "icon": "roof",
        "fotos": ["telheiro-1", "telheiro-2", "telheiro-3"],
        "curto": "Coberturas em alumínio e PVC, com chapa sanduíche ou policarbonato.",
        "texto": [
            "Projetamos e montamos telheiros e alpendres com estrutura em alumínio e PVC e cobertura em chapa sanduíche ou policarbonato.",
            "Uma solução leve, durável e sem manutenção para proteger a entrada, o carro ou a zona de refeições exterior.",
        ],
        "tags": ["Alumínio e PVC", "Chapa sanduíche ou policarbonato", "À medida"],
    },
]
for _s in SERVICES:  # foto principal (cartões da página inicial) = 1.ª do carrossel
    _s["img"] = _s["fotos"][0] if _s["fotos"] else None

GALLERY = [
    ("alu-corte-sala", "aluminio", "Janelas de abrir em alumínio com corte térmico"),
    ("porta-ent-azul", "portas", "Porta de entrada azul"),
    ("pvc-porta-janela", "pvc", "Janela em PVC"),
    ("claraboia-telhado-1", "claraboias", "Clarabóia em alumínio com vidro laminado"),
    ("portada-cinza", "portadas", "Portada em alumínio cinza"),
    ("guarda-vidro-varanda", "guardas", "Guarda de vidro em varanda"),
    ("porta-pre-vermelha", "portas", "Porta de prédio bordô com caixas de correio"),
    ("alu-marquise-panoramica", "aluminio", "Marquise em alumínio sem corte térmico"),
    ("pvc-cozinha", "pvc", "Janela em PVC na cozinha"),
    ("portada-azul", "portadas", "Portadas em alumínio azul"),
    ("claraboia-telhado-2", "claraboias", "Clarabóia em alumínio com vidro laminado"),
    ("porta-ent-verde", "portas", "Porta de entrada verde clássica"),
    ("janela-panoramica", "aluminio", "Porta de correr em alumínio com corte térmico"),
    ("guarda-vidro-terraco", "guardas", "Guarda de vidro em terraço"),
    ("pvc-sala", "pvc", "Porta-janela em PVC"),
    ("porta-pre-verde", "portas", "Porta de prédio verde"),
    ("portada-moradia", "portadas", "Portadas em alumínio numa moradia"),
    ("alu-corte-sala-2", "aluminio", "Janela de correr em alumínio com corte térmico"),
    ("claraboia-telhado-3", "claraboias", "Clarabóia de duas águas"),
    ("porta-ent-moderna", "portas", "Porta de entrada moderna"),
    ("pvc-preto", "pvc", "Janela em PVC preto"),
    ("guarda-vidro-fachada", "guardas", "Guardas de vidro fosco"),
    ("porta-pre-caixas", "portas", "Porta de prédio com caixas de correio integradas"),
    ("marquise", "marquises", "Marquise com caixilharia de abrir"),
    ("porta-ent-castanha", "portas", "Porta de entrada castanha"),
    ("janela-correr-aluminio", "aluminio", "Janela de correr em alumínio"),
    ("pvc-cozinha-estores", "pvc", "Janela em PVC na cozinha, com estore"),
    ("porta-pre-branca", "portas", "Porta de prédio branca"),
    ("alu-marquise-corredor", "aluminio", "Marquise em alumínio"),
    ("portada-amarela", "portadas", "Portadas castanhas"),
    ("porta-ent-bordeaux", "portas", "Porta de entrada bordô"),
    ("pvc-quarto", "pvc", "Janela em PVC"),
    ("claraboia-telhado-4", "claraboias", "Clarabóia em policarbonato"),
    ("guarda-vidro-fachada-2", "guardas", "Guardas de vidro fosco"),
    ("porta-pre-moderna", "portas", "Porta de prédio moderna"),
    ("janela-pvc", "aluminio", "Janela em alumínio com corte térmico"),
    ("porta-correr", "aluminio", "Porta de correr em alumínio"),
    ("portada-castanha", "portadas", "Portadas em alumínio castanho"),
    ("porta-ent-dupla", "portas", "Porta de entrada dupla"),
    ("alu-cozinha-estores", "aluminio", "Janelas de alumínio"),
    ("janela-exterior", "aluminio", "Janela nova"),
    ("marq-amarela", "marquises", "Marquise em PVC"),
    ("telheiro-1", "telheiros", "Marquise com telheiro"),
    ("estore-exterior", "estores", "Estore exterior em alumínio"),
    ("marq-rosa", "marquises", "Marquise em moradia"),
    ("telheiro-2", "telheiros", "Telheiro e marquise em moradia"),
    ("estores-janelas", "estores", "Janelas com estores térmicos"),
    ("marq-janelas", "marquises", "Marquise com estores"),
    ("telheiro-3", "telheiros", "Porta com telheiro"),
    ("estore-moradia", "estores", "Estores"),
    ("marq-laranja", "marquises", "Marquise"),
    ("empresa-instalacoes", "equipa", "As nossas instalações no Catujal"),
    ("carrinha-obra", "equipa", "Carrinha da Abracaixilhos em obra"),
]
GALLERY_CATS = [("todos", "Todos"), ("aluminio", "Alumínio"), ("pvc", "PVC"), ("claraboias", "Clarabóias"),
                ("portadas", "Portadas"), ("portas", "Portas"), ("guardas", "Guardas de vidro"), ("marquises", "Marquises"), ("estores", "Estores"), ("telheiros", "Telheiros"), ("equipa", "Equipa")]

RATING = {"nota": "4,7", "pct": 94, "total": 80}  # 4,7 / 5 estrelas · 80+ avaliações no Google

# (nome, texto) — avaliações reais do Google
REVIEWS = [
    ("Mario Santos", "Desde o Mário aos seus empregados que estiveram em minha casa a efetuar a obra, pessoas muito simpáticas e muito profissionais. Apesar da dificuldade por serem janelas antigas, tiveram sempre cuidado para danificar o menos possível as paredes. Além de terem deixado a casa limpa tal como estava. Recomendo."),
    ("Gilberta Lobo", "Estou muito contente e satisfeita, como foi feito este trabalho. Pontuais em tudo. Trabalho limpo e bem feito. Com o chefe sempre a supervisionar. Muito obrigada pelo bom trabalho, qualidade e seriedade. Deus os ajude."),
    ("Tomás Preza", "A Abracaixilhos trocou os vidros da minha casa e fiquei impressionado com o cuidado, os detalhes e o perfeccionismo do trabalho. São mesmo muito detalhistas e cuidadosos! O resultado ficou impecável. Recomendo a 100%!"),
    ("Rafael Costa", "Fizeram a montagem de 4 janelas na minha casa e ficou incrível! Adorei o atendimento e recomendo a qualquer um. Parabéns à equipa pelo profissionalismo!!"),
    ("Jorge Semedo", "A empresa Abracaixilhos desde o início da obra até ao término da mesma, são muito profissionais e atenciosos. Recomendo sem dúvida nenhuma, sérios e de confiança. Superou todas as minhas expectativas."),
    ("Tomas Nunes", "Excelente serviço do início ao fim! A equipa foi pontual, profissional e muito cuidadosa na instalação das janelas, além disso o acabamento ficou impecável!"),
    ("Miguel Antunes", "Muito profissionais e com valores bastante em conta. Recomendo!"),
    ("Patrícia Pereira", "Ótimos profissionais. Tanto na fase de projeto, como de montagem."),
    ("João Geadas", "Pessoal impecável, bom serviço e bons preços."),
]

FAQ = [
    ("Como peço um orçamento?",
     ["Pode pedir pelo formulário deste site, por email, telefone ou WhatsApp. Se possível envie fotografias e medidas aproximadas — ajuda-nos a responder mais depressa. Enviamos o orçamento por email no prazo máximo de 48 horas."]),
    ("Como funciona o pagamento?",
     ["Normalmente, 50% na adjudicação, antes do início do trabalho, e os restantes 50% no final da montagem, podendo variar de obra para obra."]),
    ("Que zonas servem?",
     ["Estamos sediados no Catujal (Loures) e fazemos obras em todo o Portugal continental, de norte a sul. Para obras fora da Grande Lisboa planeamos a deslocação da equipa de forma a cumprir prazos sem custos surpresa."]),
    ("PVC ou alumínio: qual devo escolher?",
     ["Ambos são excelentes. O PVC destaca-se no isolamento térmico e acústico e no preço; o alumínio com corte térmico permite perfis mais finos, vãos maiores e mais opções de cor. Aconselhamos sempre a melhor solução para cada divisão."]),
    ("Qual o horário de funcionamento?",
     ["De segunda a sexta, das 8h30 às 12h30 e das 13h30 às 17h30. Fora deste horário deixe mensagem pelo site ou WhatsApp e respondemos no dia útil seguinte."]),
]

# ------------------------------------------------------------------ util
_dims = {}


def dims(name, sm=False):
    key = (name, sm)
    if key not in _dims:
        p = ROOT / "assets/img/obras" / f"{name}{'-sm' if sm else ''}.webp"
        _dims[key] = Image.open(p).size if Image and p.exists() else (800, 600)
    return _dims[key]


def img(name, alt, sm=True, cls="", lazy=True, sizes=None):
    w, h = dims(name, sm)
    src = f"assets/img/obras/{name}{'-sm' if sm else ''}.webp"
    srcset = ""
    if sm:
        fw, _ = dims(name, False)
        srcset = f' srcset="assets/img/obras/{name}-sm.webp {w}w, assets/img/obras/{name}.webp {fw}w" sizes="{sizes or "(max-width: 700px) 100vw, 50vw"}"'
    c = f' class="{cls}"' if cls else ""
    ld = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img src="{src}"{srcset} width="{w}" height="{h}" alt="{escape(alt)}"{c}{ld}>'


ARROW = icon("arrow-right")


def btn_quote(label="Pedir orçamento grátis", cls="btn btn--primary", slug=None):
    href = "contactos.html" + (f"?servico={slug}" if slug else "") + "#orcamento"
    return f'<a class="{cls}" href="{href}">{escape(label)} {ARROW}</a>'


# ------------------------------------------------------------------ layout
NAV = [("index.html", "Início"), ("servicos.html", "Serviços"), ("empresa.html", "Empresa"),
       ("galeria.html", "Galeria"), ("contactos.html", "Contactos")]


def header(active):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == active else ""
        if href == "servicos.html":
            dd = "".join(
                f'<li><a href="servicos.html#{s["slug"]}"><span class="ico">{icon(s["icon"])}</span>{escape(s["menu"])}</a></li>'
                for s in SERVICES)
            items.append(
                f'<li class="has-dropdown"><button class="nav__link" type="button" aria-expanded="false" aria-haspopup="true"{cur}>Serviços {icon("chevron-down")}</button>'
                f'<ul class="dropdown"><li><a href="servicos.html"><span class="ico">{icon("tools")}</span>Todos os serviços</a></li>{dd}</ul></li>')
        else:
            items.append(f'<li><a class="nav__link" href="{href}"{cur}>{label}</a></li>')
    return f'''
<a class="skip-link" href="#conteudo">Saltar para o conteúdo</a>
<div class="topbar">
  <div class="container">
    <div class="topbar__info">
      <a href="tel:{CO["tel_href"]}">{icon("phone")} {CO["tel"]}</a>
      <a class="topbar__hide-sm" href="mailto:{CO["email"]}">{icon("mail")} {CO["email"]}</a>
      <span class="topbar__hide-sm">{icon("clock")} 2ª a 6ª · 8h30–12h30 · 13h30–17h30</span>
    </div>
    <div class="topbar__social">
      <a href="{CO["facebook"]}" target="_blank" rel="noopener noreferrer" aria-label="Facebook">{icon("facebook")}</a>
      <a href="{CO["instagram"]}" target="_blank" rel="noopener noreferrer" aria-label="Instagram">{icon("instagram")}</a>
      <a href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{icon("whatsapp")}</a>
    </div>
  </div>
</div>
<header class="header">
  <div class="container">
    <a class="logo" href="index.html" aria-label="Abracaixilhos — página inicial">
      <img src="assets/img/logo-abracaixilhos-transparente.webp" width="699" height="202" alt="Abracaixilhos — Serralharia Civil Lda.">
    </a>
    <nav class="nav" id="menu" aria-label="Menu principal">
      <ul class="nav__list">{"".join(items)}</ul>
      <a class="btn btn--primary nav__mobile-cta" href="contactos.html#orcamento">Pedir orçamento grátis {ARROW}</a>
    </nav>
    <div class="header__cta">
      <a class="btn btn--primary btn--sm" href="contactos.html#orcamento">Pedir orçamento {ARROW}</a>
      <button class="menu-toggle" type="button" aria-controls="menu" aria-expanded="false" aria-label="Abrir menu">
        <span data-icon-open>{icon("menu")}</span><span data-icon-close hidden>{icon("close")}</span>
      </button>
    </div>
  </div>
</header>'''


def footer():
    svc = "".join(f'<li><a href="servicos.html#{s["slug"]}">{escape(s["menu"])}</a></li>' for s in SERVICES[:6])
    return f'''
<footer class="footer">
  <div class="container">
    <div class="footer__grid">
      <div>
        <a class="footer__logo" href="index.html"><img src="assets/img/logo-abracaixilhos-transparente.webp" width="699" height="202" alt="Abracaixilhos" loading="lazy"></a>
        <p>Serralharia civil em alumínio e PVC há mais de 25 anos. Mais de 5000 obras feitas — da primeira medição ao último parafuso.</p>
        <div class="social">
          <a href="{CO["facebook"]}" target="_blank" rel="noopener noreferrer" aria-label="Facebook">{icon("facebook")}</a>
          <a href="{CO["instagram"]}" target="_blank" rel="noopener noreferrer" aria-label="Instagram">{icon("instagram")}</a>
          <a href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp">{icon("whatsapp")}</a>
        </div>
      </div>
      <div>
        <h3>Serviços</h3>
        <ul>{svc}<li><a href="servicos.html">Ver todos →</a></li></ul>
      </div>
      <div>
        <h3>Empresa</h3>
        <ul>
          <li><a href="empresa.html">Sobre nós</a></li>
          <li><a href="galeria.html">Galeria de obras</a></li>
          <li><a href="contactos.html#orcamento">Pedir orçamento</a></li>
          <li><a href="index.html#faq">Perguntas frequentes</a></li>
          <li><a href="privacidade.html">Política de privacidade</a></li>
          <li><a href="https://www.livroreclamacoes.pt/" target="_blank" rel="noopener noreferrer">Livro de Reclamações</a></li>
        </ul>
      </div>
      <div>
        <h3>Contactos</h3>
        <ul class="footer__contact">
          <li>{icon("pin")}<span>{CO["morada1"]}<br>{CO["morada2"]}</span></li>
          <li>{icon("phone")}<span><a href="tel:{CO["tel_href"]}">{CO["tel"]}</a> <small>(rede fixa)</small><br><a href="tel:{CO["tlm_href"]}">{CO["tlm"]}</a> <small>(rede móvel)</small></span></li>
          <li>{icon("mail")}<a href="mailto:{CO["email"]}">{CO["email"]}</a></li>
          <li>{icon("clock")}<span>2ª a 6ª: 8h30–12h30 · 13h30–17h30</span></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom">
      <span>© <span data-year>2026</span> {CO["nome"]}. Todos os direitos reservados.</span>
      <ul>
        <li><a href="privacidade.html">Privacidade</a></li>
        <li><a href="privacidade.html#cookies">Cookies</a></li>
        <li><a href="https://www.livroreclamacoes.pt/" target="_blank" rel="noopener noreferrer">Livro de Reclamações</a></li>
      </ul>
    </div>
  </div>
</footer>
<a class="fab-wa" href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer" aria-label="Falar connosco no WhatsApp">{icon("whatsapp")}<span>Podemos ajudar?</span></a>
<nav class="mobile-bar" aria-label="Ações rápidas">
  <a href="tel:{CO["tel_href"]}">{icon("phone")}<span>Ligar</span></a>
  <a href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer">{icon("whatsapp")}<span>WhatsApp</span></a>
  <a class="is-cta" href="contactos.html#orcamento">{icon("calendar")}<span>Pedir orçamento</span></a>
</nav>
<button class="to-top" type="button" aria-label="Voltar ao topo">{icon("arrow-up")}</button>'''


CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; "
       "connect-src 'self'; frame-src https://www.google.com https://maps.google.com; form-action 'self' https://formsubmit.co; "
       "base-uri 'self'; object-src 'none'")

LD = {
    "@context": "https://schema.org",
    "@type": "HomeAndConstructionBusiness",
    "name": CO["nome"],
    "url": SITE + "/",
    "logo": SITE + "/assets/img/logo-abracaixilhos-1.png",
    "image": SITE + "/assets/img/obras/janela-panoramica.webp",
    "telephone": "+351 " + CO["tel"],
    "email": CO["email"],
    "address": {"@type": "PostalAddress", "streetAddress": CO["morada1"], "postalCode": "2680-383",
                "addressLocality": "Catujal-Unhos", "addressRegion": "Loures", "addressCountry": "PT"},
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:30", "closes": "12:30"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "13:30", "closes": "17:30"},
    ],
    "areaServed": {"@type": "Country", "name": "Portugal"},
    "sameAs": [CO["facebook"], CO["instagram"]],
}


def page(filename, title, desc, body, active=None, og_img="janela-panoramica", noindex=False, base=None):
    canonical = SITE + "/" + ("" if filename == "index.html" else filename)
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    ld = f'<script type="application/ld+json">{json.dumps(LD, ensure_ascii=False)}</script>' if filename == "index.html" else ""
    html = f'''<!doctype html>
<html lang="pt-PT" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{f'<base href="{base}">' if base else ""}
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{robots}
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#015CAD">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="Abracaixilhos">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/img/obras/{og_img}.webp">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/style.css">
<script src="assets/js/main.js" defer></script>
{ld}
</head>
<body>
{header(active)}
<main id="conteudo">
{body}
</main>
{footer()}
</body>
</html>
'''
    html = html.replace("<span class='accent'>", '<span class="accent">')
    (ROOT / filename).write_text(html, encoding="utf-8")
    print("✓", filename)


def page_hero(crumb, h1, text, bg):
    return f'''
<section class="page-hero">
  <div class="page-hero__bg">{img(bg, "", sm=False, lazy=False)}</div>
  <div class="container">
    <ol class="breadcrumb"><li><a href="index.html">Início</a></li><li aria-current="page">{escape(crumb)}</li></ol>
    <h1>{h1}</h1>
    <p>{text}</p>
  </div>
</section>'''


def cta_band(title="Tem um projeto em mente?", text="Conte-nos o que precisa. O orçamento é gratuito e sem compromisso — e respondemos em 48 horas."):
    return f'''
<section class="section">
  <div class="container">
    <div class="cta-band reveal">
      <div>
        <h2>{title}</h2>
        <p>{text}</p>
      </div>
      <div class="cta-band__actions">
        {btn_quote()}
        <a class="btn btn--ghost-light" href="tel:{CO["tel_href"]}">{icon("phone")} {CO["tel"]}</a>
      </div>
    </div>
  </div>
</section>'''


def faq_html():
    items = []
    for i, (q, a) in enumerate(FAQ):
        op = " open" if i == 0 else ""
        body = "".join(f"<p>{escape(p)}</p>" for p in a)
        items.append(f'<details{op}><summary>{escape(q)}<span class="pm">{icon("plus")}</span></summary><div class="faq__body">{body}</div></details>')
    return f'''
<section class="section section--soft" id="faq">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Perguntas frequentes</span>
      <h2>Tudo o que precisa de saber</h2>
    </div>
    <div class="faq reveal">{"".join(items)}</div>
  </div>
</section>'''


def rating_stars(pct=None):
    """Estrelas com preenchimento parcial (ex.: 4,7 → 94%)."""
    pct = RATING["pct"] if pct is None else pct
    five = "".join(icon("star") for _ in range(5))
    return (f'<span class="rating-stars" role="img" aria-label="{RATING["nota"]} de 5 estrelas">'
            f'<span class="rating-stars__base">{five}</span><span class="rating-stars__fill w-{pct}">{five}</span></span>')


GOOGLE_G = ('<svg class="g-logo" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            '<path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.6-.2-2.3H12v4.5h6.5a5.6 5.6 0 0 1-2.4 3.6v3h3.9c2.3-2.1 3.5-5.2 3.5-8.8z"/>'
            '<path fill="#34A853" d="M12 24c3.2 0 6-1.1 7.9-2.9l-3.9-3a7.2 7.2 0 0 1-10.7-3.8h-4v3.1A12 12 0 0 0 12 24z"/>'
            '<path fill="#FBBC05" d="M5.3 14.3a7.2 7.2 0 0 1 0-4.6V6.6h-4a12 12 0 0 0 0 10.8z"/>'
            '<path fill="#EA4335" d="M12 4.8c1.8 0 3.3.6 4.6 1.8l3.4-3.4A12 12 0 0 0 1.3 6.6l4 3.1A7.2 7.2 0 0 1 12 4.8z"/></svg>')


def reviews_html():
    cards = []
    for i, (n, t) in enumerate(REVIEWS):
        stars = "".join(icon("star") for _ in range(5))
        cards.append(f'''<article class="review">
  <div class="review__top"><span class="stars" role="img" aria-label="5 de 5 estrelas">{stars}</span>{GOOGLE_G}</div>
  <blockquote>“{escape(t)}”</blockquote>
  <footer><span class="avatar avatar--c{i % 5}" aria-hidden="true">{n[0]}</span><div><strong>{escape(n)}</strong><span>Avaliação Google</span></div></footer>
</article>''')
    return f'''
<section class="section section--soft" data-scroller>
  <div class="container">
    <div class="section-head section-head--row reveal">
      <div>
        <span class="eyebrow">Opiniões de clientes</span>
        <h2>Quem nos conhece, recomenda</h2>
      </div>
      <div class="reviews-head">
        <a class="google-badge" href="{CO["reviews_link"]}" target="_blank" rel="noopener noreferrer" aria-label="Ver as {RATING["total"]}+ avaliações no Google">
          {GOOGLE_G}
          <span class="google-badge__score">{RATING["nota"]}</span>
          <span>{rating_stars()}<small>{RATING["total"]}+ avaliações no Google</small></span>
        </a>
        <div class="scroller-nav">
          <button class="scroller-btn" type="button" data-dir="prev" aria-label="Avaliações anteriores">{icon("arrow-left")}</button>
          <button class="scroller-btn" type="button" data-dir="next" aria-label="Avaliações seguintes">{icon("arrow-right")}</button>
        </div>
      </div>
    </div>
    <div class="scroller reviews-scroller reveal">{"".join(cards)}</div>
    <p class="center reviews-more"><a class="link-arrow" href="{CO["reviews_link"]}" target="_blank" rel="noopener noreferrer">Ler todas as avaliações no Google {ARROW}</a></p>
  </div>
</section>'''


def service_card(s):
    if s["img"]:
        media = img(s["img"], s["nome"], sizes="340px")
        cls = "service-card"
    else:
        media = icon(s["icon"], "big-ico")
        cls = "service-card service-card--plain"
    return f'''<a class="{cls}" href="servicos.html#{s["slug"]}">
  {media}
  <h3>{escape(s["nome"])}</h3>
  <p>{escape(s["curto"])}</p>
  <span class="link-arrow">Saber mais {ARROW}</span>
</a>'''


# ------------------------------------------------------------------ páginas
def build_index():
    strip_imgs = ["alu-corte-sala", "claraboia-telhado-1", "portada-cinza", "pvc-sala", "janela-panoramica", "claraboia-telhado-2", "portada-azul", "porta-pre-vermelha", "guarda-vidro-varanda", "porta-ent-azul", "alu-marquise-panoramica", "pvc-cozinha"]
    strip = "".join(img(n, "", sizes="320px") for n in strip_imgs)
    marquee_words = ["Alumínio", "PVC", "Corte térmico", "Clarabóias", "Estores", "Portas de entrada", "Guardas de vidro", "Marquises"]
    mq = "".join(f'<span class="marquee__item">{w} {icon("sparkle")}</span>' for w in marquee_words)

    values = [
        ("award", "Profissionalismo", "Ao longo de mais de 25 anos, foi esta a palavra com que os nossos clientes mais nos definiram. Rigor em cada medição e em cada montagem."),
        ("heart", "Dedicação", "Cada projeto é tratado como se fosse para a nossa casa — com total transparência e honestidade do orçamento à entrega."),
        ("zap", "Rapidez", "Orçamentos em 48 horas e prazos cumpridos. Sabemos que uma obra parada é um incómodo para si."),
        ("chat", "Atendimento", "Fale connosco como preferir: telefone, WhatsApp, Messenger, email ou pelo site. Há sempre alguém para responder."),
    ]
    vcards = "".join(f'''<article class="card reveal reveal-d{i}">
  <span class="card__num">0{i+1}</span>
  <span class="card__icon">{icon(ic)}</span>
  <h3>{t}</h3><p>{d}</p>
</article>''' for i, (ic, t, d) in enumerate(values))

    scards = "".join(service_card(s) for s in SERVICES)

    steps = [
        ("Contacto", "Fale connosco pelo site, telefone ou WhatsApp e descreva o que precisa."),
        ("Orçamento em 48h", "Recebe por email uma proposta clara e detalhada, sem surpresas."),
        ("Medição e projeto", "Medimos com rigor, ouvimos as suas ideias e aconselhamos a melhor solução."),
        ("Fabrico e montagem", "Produzimos à medida e montamos com limpeza e no prazo combinado."),
    ]
    st = "".join(f'<div class="step reveal reveal-d{i}"><div class="step__n">{i+1}</div><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(steps))

    benefits = [
        ("thermo", "Eficiência energética", "Caixilharia com corte térmico e vidro duplo reduz a fatura de climatização."),
        ("volume", "Conforto acústico", "Menos ruído da rua para dormir e trabalhar com tranquilidade."),
        ("shield", "Segurança", "Fechos multiponto, vidros laminados e estores reforçados."),
        ("ruler", "Feito à medida", "Cada vão é medido por nós e fabricado ao milímetro."),
        ("leaf", "Sustentabilidade", "Materiais recicláveis e duradouros, com menos perdas de energia."),
        ("euro", "Preço justo", "Orçamentos transparentes, sem custos escondidos."),
    ]
    bc = "".join(f'''<article class="card reveal reveal-d{i%3}"><span class="card__icon">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></article>''' for i, (ic, t, d) in enumerate(benefits))

    body = f'''
<section class="hero">
  <div class="container hero__grid">
    <div>
      <span class="hero__greet"><span class="dot" aria-hidden="true"></span><span><span data-greeting>Olá</span>! Estamos à sua disposição.</span></span>
      <h1>Janelas e portas que <span class="rotator" aria-hidden="true"><span class="is-active">isolam.</span><span>protegem.</span><span>valorizam.</span><span>duram.</span></span><span class="visually-hidden">isolam, protegem e valorizam a sua casa.</span></h1>
      <p class="hero__text">Somos a <strong>Abracaixilhos</strong>, serralharia civil especializada em alumínio e PVC. Há mais de 25 anos e mais de 5000 obras a fabricar e montar caixilharia por medida, em todo o Portugal continental.</p>
      <ul class="hero__chips">
        <li>{icon("check")} Orçamento grátis</li>
        <li>{icon("check")} Resposta em 48h</li>
        <li>{icon("check")} Fabrico por medida</li>
      </ul>
      <div class="hero__actions">
        {btn_quote()}
        <a class="btn btn--ghost" href="servicos.html">Ver serviços</a>
      </div>
      <div class="hero__rating">
        {rating_stars()}
        <span><strong>{RATING["nota"]}/5</strong> · {RATING["total"]}+ avaliações no Google</span>
      </div>
    </div>
    <div class="hero__media">
      <figure class="tall">{img("pvc-porta-janela", "Porta-janela em PVC montada pela Abracaixilhos", sm=True, lazy=False, sizes="(max-width: 960px) 50vw, 25vw")}</figure>
      <figure>{img("alu-corte-sala", "Janelas em alumínio com corte térmico", sizes="(max-width: 960px) 50vw, 25vw", lazy=False)}</figure>
      <figure>{img("claraboia-telhado-1", "Clarabóia em alumínio sobre telhado", sizes="(max-width: 960px) 50vw, 25vw", lazy=False)}</figure>
      <div class="hero__badge">
        <span class="ico">{icon("award")}</span>
        <div><strong><span data-count="25">25</span>+</strong><span>anos de experiência</span></div>
      </div>
    </div>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee__track">{mq}{mq}</div></div>

<section class="section">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Os nossos valores</span>
      <h2>Os 4 valores pelos quais nos regemos</h2>
      <p class="lead">Mais do que montar janelas, construímos relações de confiança com cada cliente.</p>
    </div>
    <div class="grid grid--4 m-swipe">{vcards}</div>
  </div>
</section>

<section class="section section--soft" data-scroller>
  <div class="container">
    <div class="section-head section-head--row reveal">
      <div>
        <span class="eyebrow">O que fazemos</span>
        <h2>Soluções em alumínio, PVC e vidro</h2>
        <p class="lead mb-0">Da janela da cozinha à fachada completa — fabricamos e montamos tudo por medida.</p>
      </div>
      <div class="scroller-nav">
        <button class="scroller-btn" type="button" data-dir="prev" aria-label="Anterior">{icon("arrow-left")}</button>
        <button class="scroller-btn" type="button" data-dir="next" aria-label="Seguinte">{icon("arrow-right")}</button>
      </div>
    </div>
    <div class="scroller reveal">{scards}</div>
  </div>
</section>

<section class="section">
  <div class="container split">
    <div class="split__media reveal">
      {img("mario-fundador", "Mário, fundador da Abracaixilhos", sizes="(max-width: 900px) 100vw, 50vw")}
      <div class="stamp"><div><strong>25+</strong><span>anos de<br>ofício</span></div></div>
    </div>
    <div class="reveal reveal-d1">
      <span class="eyebrow">Quem somos</span>
      <h2>Uma serralharia de família, com mãos de quem sabe</h2>
      <p class="lead">O Mário começou a trabalhar com alumínios aos 14 anos. Dessa paixão nasceu a Abracaixilhos — uma empresa que cresceu de boca em boca, obra após obra.</p>
      <p>Hoje somos uma equipa dedicada que acompanha cada projeto do início ao fim: medimos, aconselhamos, fabricamos e montamos. Sem intermediários e sem surpresas.</p>
      <ul class="checklist">
        <li>{icon("check")} Atendimento direto com quem faz a obra</li>
        <li>{icon("check")} Materiais certificados e ferragens de qualidade</li>
        <li>{icon("check")} Limpeza e cuidado dentro da sua casa</li>
      </ul>
      <a class="btn btn--blue" href="empresa.html">Conhecer a empresa {ARROW}</a>
    </div>
  </div>
</section>

<section class="section section--blue">
  <div class="container">
    <div class="stats">
      <div class="stat"><strong><span data-count="25">25</span><span class="plus">+</span></strong><span>Anos de experiência</span></div>
      <div class="stat"><strong><span data-count="5000">5000</span><span class="plus">+</span></strong><span>Obras realizadas</span></div>
      <div class="stat"><strong><span data-count="48">48</span><span class="plus">h</span></strong><span>Para receber orçamento</span></div>
      <div class="stat"><strong><span data-count="80">80</span><span class="plus">+</span></strong><span>Avaliações no Google ({RATING["nota"]}★)</span></div>
    </div>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Como trabalhamos</span>
      <h2>Do primeiro contacto à obra feita, em 4 passos</h2>
    </div>
    <div class="steps">{st}</div>
  </div>
</section>

<section class="photo-strip" aria-label="Algumas das nossas obras">
  <div class="marquee__track">{strip}{strip}</div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Porquê renovar a caixilharia?</span>
      <h2>Mais conforto, menos fatura de energia</h2>
      <p class="lead">Janelas antigas podem ser responsáveis por até 30% das perdas de calor de uma casa. Trocar a caixilharia é dos investimentos com retorno mais rápido.</p>
    </div>
    <div class="grid grid--3 m-swipe">{bc}</div>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Guia rápido</span>
      <h2>PVC ou alumínio?</h2>
      <p class="lead">Não há uma resposta única — depende da divisão, da exposição solar e do estilo da casa. Eis uma comparação simples:</p>
    </div>
    <div class="compare reveal">
      <div class="compare__col">
        <h3>{icon("layers", "")} PVC <span class="pill">Isolamento</span></h3>
        <div class="meter"><div class="meter__label"><span>Isolamento térmico</span><span>Excelente</span></div><div class="meter__bar"><i class="w-95"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Isolamento acústico</span><span>Excelente</span></div><div class="meter__bar"><i class="w-90"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Perfis finos / grandes vãos</span><span>Bom</span></div><div class="meter__bar"><i class="w-60"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Relação qualidade-preço</span><span>Excelente</span></div><div class="meter__bar"><i class="w-95"></i></div></div>
        <a class="link-arrow" href="servicos.html#pvc">Ver janelas PVC {ARROW}</a>
      </div>
      <div class="compare__col">
        <h3>{icon("sliding", "")} Alumínio <span class="pill">Design</span></h3>
        <div class="meter"><div class="meter__label"><span>Isolamento térmico (c/ corte)</span><span>Muito bom</span></div><div class="meter__bar"><i class="w-80"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Isolamento acústico</span><span>Muito bom</span></div><div class="meter__bar"><i class="w-80"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Perfis finos / grandes vãos</span><span>Excelente</span></div><div class="meter__bar"><i class="w-95"></i></div></div>
        <div class="meter"><div class="meter__label"><span>Cores e acabamentos</span><span>Excelente</span></div><div class="meter__bar"><i class="w-95"></i></div></div>
        <a class="link-arrow" href="servicos.html#janelas-aluminio">Ver janelas em alumínio {ARROW}</a>
      </div>
    </div>
  </div>
</section>

{reviews_html()}
{cta_band()}
{faq_html()}
'''
    page("index.html", "Abracaixilhos | Serralharia Civil · Janelas em Alumínio e PVC em Loures",
         "Serralharia civil em Loures há mais de 25 anos e mais de 5000 obras. Janelas em alumínio com corte térmico e PVC, clarabóias, estores, portas e guardas de vidro. Obras em todo o Portugal continental. Orçamento grátis em 48h.",
         body, "index.html")


def build_servicos():
    idx = "".join(f'<a href="#{s["slug"]}">{icon(s["icon"])} {escape(s["menu"])}</a>' for s in SERVICES)
    blocks = []
    for s in SERVICES:
        if s["img"]:
            media = f'<div class="service-block__media reveal">{carousel(s["fotos"], s["nome"], s["slug"])}<span class="card__icon">{icon(s["icon"])}</span></div>'
        else:
            media = f'<div class="service-block__media service-block__media--plain reveal" role="img" aria-label="{escape(s["nome"])}">{icon(s["icon"])}</div>'
        paras = "".join(f"<p>{escape(p)}</p>" for p in s["texto"])
        tags = "".join(f"<li>{escape(t)}</li>" for t in s["tags"])
        extra = ""
        if s.get("subs"):
            subs = "".join(f'''<div class="sub-card reveal" id="{sb["id"]}">
      <div class="sub-card__media">{carousel(sb["fotos"], sb["nome"], sb["id"])}</div>
      <div class="sub-card__body">
        <h3>{escape(sb["nome"])}</h3>
        <p>{escape(sb["texto"])}</p>
        <ul class="tags">{"".join(f"<li>{escape(t)}</li>" for t in sb["tags"])}</ul>
      </div>
    </div>''' for sb in s["subs"])
            extra = f'<div class="sub-grid">{subs}</div>'
        blocks.append(f'''<article class="service-block{" has-extra" if extra else ""}" id="{s["slug"]}">
  {media}
  <div class="reveal reveal-d1">
    <span class="eyebrow">Serviço</span>
    <h2>{escape(s["nome"])}</h2>
    <p class="lead">{escape(s["curto"])}</p>
    {paras}
    <ul class="tags">{tags}</ul>
    {btn_quote("Pedir orçamento", slug=s["slug"])}
  </div>
  {extra}
</article>''')
    body = f'''
{page_hero("Serviços", "Serviços de serralharia civil <span class='accent'>por medida</span>", "Alumínio, PVC e vidro — fabricamos e montamos soluções para todas as divisões da sua casa ou negócio.", "janela-panoramica")}
<section class="section section--soft">
  <div class="container">
    <nav class="service-index" aria-label="Lista de serviços">{idx}</nav>
  </div>
</section>
<section class="section pt-0">
  <div class="container">{"".join(blocks)}</div>
</section>
{cta_band("Não encontrou o que procura?", "Fazemos muitos outros trabalhos de serralharia em alumínio. Descreva-nos o seu projeto e damos-lhe uma solução.")}
'''
    page("servicos.html", "Serviços | Abracaixilhos – Alumínio, PVC, Clarabóias, Estores e Vidro",
         "Janelas em alumínio com e sem corte térmico, janelas PVC, portas de entrada, clarabóias, estores, portadas, guardas de vidro, marquises e telheiros.",
         body.replace("<span class='accent'>", '<span class="accent">'), "servicos.html", og_img="janela-correr-aluminio")


def build_empresa():
    timeline = [
        ("O início", "Aos 14 anos", "O Mário entra numa oficina de serralharia e aprende o ofício a trabalhar o alumínio, peça a peça."),
        ("A fundação", "Abracaixilhos", "Com anos de experiência acumulada, nasce a Abracaixilhos – Serralharia Civil, Lda, no Catujal, Loures."),
        ("Crescimento", "De boca em boca", "A qualidade das montagens traz novos clientes por recomendação. Alargamos a oferta a PVC, clarabóias, estores e vidro."),
        ("Hoje", "Mais de 25 anos", "Uma equipa experiente, equipamento próprio e mais de 5000 obras realizadas de norte a sul do país."),
    ]
    tl = "".join(f'<div class="timeline__item reveal"><span class="year">{escape(a)}</span><h3>{escape(b)}</h3><p>{escape(c)}</p></div>' for a, b, c in timeline)
    body = f'''
{page_hero("Empresa", "Mais de 25 anos a <span class='accent'>abraçar</span> cada projeto", "Somos uma serralharia civil de família, sediada no Catujal (Loures), especializada em alumínio, PVC e vidro.", "empresa-instalacoes")}
<section class="section">
  <div class="container split">
    <div class="split__media reveal">
      {img("mario-fundador", "Mário, fundador da Abracaixilhos, no escritório", sizes="(max-width: 900px) 100vw, 50vw")}
      <div class="stamp"><div><strong>14</strong><span>anos quando<br>começou</span></div></div>
    </div>
    <div class="reveal reveal-d1">
      <span class="eyebrow">A nossa história</span>
      <h2>Feita de ofício, confiança e trabalho bem feito</h2>
      <p class="lead">Desde os 14 anos que o Mário, fundador da Abracaixilhos, trabalha com alumínios. Foi essa experiência de oficina — e o gosto pelo detalhe — que deu origem à empresa.</p>
      <p>A nossa equipa está ao dispor dos clientes há mais de 25 anos e já realizou mais de 5000 obras. Acompanhamos cada obra do início ao fim, sem subcontratar a montagem, e é por isso que podemos garantir o resultado.</p>
      <p>Acreditamos que uma janela bem montada se nota durante décadas: na fatura da luz, no silêncio do quarto, na porta que fecha sempre bem.</p>
    </div>
  </div>
</section>

<section class="section section--navy">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Valores</span>
      <h2>O que nos define</h2>
    </div>
    <div class="grid grid--4 m-swipe">
      <article class="card reveal"><span class="card__num">01</span><span class="card__icon">{icon("award")}</span><h3>Profissionalismo</h3><p>Rigor técnico em cada medição, corte e montagem.</p></article>
      <article class="card reveal reveal-d1"><span class="card__num">02</span><span class="card__icon">{icon("heart")}</span><h3>Dedicação</h3><p>Máxima transparência e honestidade com cada cliente.</p></article>
      <article class="card reveal reveal-d2"><span class="card__num">03</span><span class="card__icon">{icon("zap")}</span><h3>Rapidez</h3><p>Orçamentos em 48 horas e obras concluídas no prazo.</p></article>
      <article class="card reveal reveal-d3"><span class="card__num">04</span><span class="card__icon">{icon("chat")}</span><h3>Atendimento</h3><p>Telefone, WhatsApp, Messenger ou email — como preferir.</p></article>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head section-head--center reveal">
      <span class="eyebrow">Percurso</span>
      <h2>A nossa história em 4 momentos</h2>
    </div>
    <div class="timeline">{tl}</div>
  </div>
</section>

<section class="section section--soft">
  <div class="container split split--reverse">
    <div class="split__media reveal">{img("empresa-instalacoes", "Instalações da Abracaixilhos no Catujal, com as viaturas da empresa", sizes="(max-width: 900px) 100vw, 50vw")}</div>
    <div class="reveal reveal-d1">
      <span class="eyebrow">Compromisso</span>
      <h2>A nossa garantia para si</h2>
      <ul class="checklist">
        <li>{icon("check")} Orçamento sempre gratuito e sem compromisso</li>
        <li>{icon("check")} Proposta escrita e detalhada, sem custos escondidos</li>
        <li>{icon("check")} Pagamento faseado</li>
        <li>{icon("check")} Montagem feita pela nossa própria equipa</li>
        <li>{icon("check")} Limpeza do local e recolha dos materiais antigos</li>
        <li>{icon("check")} Assistência pós-venda e garantia dos trabalhos</li>
      </ul>
      {btn_quote()}
    </div>
  </div>
</section>
{reviews_html()}
{cta_band()}
'''
    page("empresa.html", "Empresa | Abracaixilhos – Serralharia Civil há mais de 25 anos",
         "Conheça a Abracaixilhos: serralharia civil de família no Catujal, Loures, fundada pelo Mário, que trabalha com alumínios desde os 14 anos.",
         body, "empresa.html", og_img="mario-fundador")


LIGHTBOX = f'''<div class="lightbox" role="dialog" aria-modal="true" aria-label="Visualizador de imagens" aria-hidden="true">
  <button class="lightbox__close" type="button" aria-label="Fechar">{icon("close")}</button>
  <button class="lightbox__prev" type="button" aria-label="Imagem anterior">{icon("arrow-left")}</button>
  <img src="data:," alt="">
  <button class="lightbox__next" type="button" aria-label="Imagem seguinte">{icon("arrow-right")}</button>
  <p class="lightbox__caption"></p>
</div>'''


# Fotos que podem ser ampliadas para preencher o carrossel SEM cortar a janela/porta
# (analisadas uma a uma, por carrossel). As restantes aparecem inteiras com fundo desfocado.
COVER = {
    "janelas-aluminio": {"janela-correr-aluminio", "janela-panoramica", "porta-correr"},
    "aluminio-sem-corte": {"alu-marquise-panoramica", "janela-estores"},
    "corte-termico": {"alu-corte-sala", "alu-corte-sala-2", "janela-pvc", "janela-exterior"},
    "pvc": {"pvc-porta-janela", "pvc-cozinha", "pvc-sala", "pvc-preto", "pvc-cozinha-estores", "pvc-quarto",
            "pvc-extra-1", "pvc-extra-2", "pvc-extra-3", "pvc-extra-4", "pvc-extra-6", "pvc-extra-7",
            "pvc-extra-8", "pvc-extra-9", "pvc-extra-10", "pvc-extra-11", "pvc-extra-12"},
    "portas-entrada": set(), "portas-moradia": set(), "portas-predio": set(),
    "claraboias": {"claraboia-telhado-1", "claraboia-telhado-2", "claraboia-telhado-3"},
    "estores": {"estore-exterior", "estores-janelas", "estore-moradia", "janela-estores", "pvc-cozinha-estores"},
    "portadas": {"portada-cinza", "portada-azul", "portada-amarela", "portada-castanha", "portada-extra-1"},
    "guardas-vidro": {"guarda-vidro-varanda", "guarda-vidro-terraco", "guarda-vidro-fachada"},
    "marquises": {"marquise", "marq-amarela", "marq-rosa", "marq-janelas", "marq-esquina"},
    "telheiros": {"telheiro-1", "telheiro-2"},
}


try:
    from crops import CAIXAS as _CAIXAS
    CROPPED_KEYS = set(_CAIXAS)
except ImportError:
    CROPPED_KEYS = set()


def carousel(names, label, key=""):
    """Carrossel de fotos (deslizar / setas / pontos), sem ampliação."""
    names = list(names)
    cover = set(COVER.get(key, ()))
    if key in CROPPED_KEYS:  # enquadramentos à medida (crops.py): recorte → ampliada; sem recorte → inteira
        cover = set()
        for i, n in enumerate(names):
            if (ROOT / "assets/img/obras" / f"{n}--{key}.webp").exists():
                names[i] = f"{n}--{key}"
                cover.add(names[i])
    slides = "".join(
        f'<div class="car__slide" role="group" aria-roledescription="foto" aria-label="{i + 1} de {len(names)}">'
        f'<img class="car__bg" src="assets/img/obras/{n}-sm.webp" alt="" aria-hidden="true" loading="{"lazy" if i > 0 else "eager"}" decoding="async">'
        f'{img(n, f"{label} — obra Abracaixilhos ({i + 1}/{len(names)})", sizes="(max-width: 900px) 100vw, 50vw", lazy=i > 0, cls="car__img is-cover" if n in cover else "car__img")}</div>'
        for i, n in enumerate(names))
    if len(names) < 2:
        return f'<div class="car"><div class="car__track">{slides}</div></div>'
    dots = "".join(f'<button type="button" class="car__dot{" is-active" if i == 0 else ""}" aria-label="Ver foto {i + 1}"></button>' for i in range(len(names)))
    return (f'<div class="car" data-carousel aria-roledescription="carrossel" aria-label="Fotos: {escape(label)}">'
            f'<div class="car__track" tabindex="0">{slides}</div>'
            f'<button type="button" class="car__btn car__btn--prev" data-car="prev" aria-label="Foto anterior">{icon("arrow-left")}</button>'
            f'<button type="button" class="car__btn car__btn--next" data-car="next" aria-label="Foto seguinte">{icon("arrow-right")}</button>'
            f'<div class="car__dots">{dots}</div><span class="car__count"><span data-car-i>1</span>/{len(names)}</span></div>')


def thumbs(names, label, group):
    items = "".join(
        f'<button class="thumb" type="button" data-lightbox="{group}" data-full="assets/img/obras/{n}.webp" aria-label="Ampliar foto: {escape(label)}">'
        f'{img(n, f"{label} — obra Abracaixilhos", sizes="160px")}</button>' for n in names)
    return f'<div class="thumbs" aria-label="Mais fotos: {escape(label)}">{items}</div>'


def build_galeria():
    filters = "".join(
        f'<button class="filter-btn{" is-active" if k == "todos" else ""}" type="button" data-filter="{k}" aria-pressed="{"true" if k == "todos" else "false"}">{escape(v)}</button>'
        for k, v in GALLERY_CATS)
    catname = dict(GALLERY_CATS)
    items = "".join(
        f'<button class="gallery__item reveal" type="button" data-lightbox="galeria" data-cat="{c}" data-full="assets/img/obras/{n}.webp" aria-label="Ampliar: {escape(alt)}">'
        f'{img(n, alt, sizes="(max-width: 700px) 100vw, 33vw")}<span class="cap"><small>{escape(catname[c])}</small>{escape(alt)}</span></button>'
        for n, c, alt in GALLERY)
    body = f'''
{page_hero("Galeria", "Obras que falam <span class='accent'>por nós</span>", "Uma seleção de trabalhos realizados pela nossa equipa. Toque numa imagem para ampliar.", "claraboia-telhado-1")}
<section class="section">
  <div class="container">
    <div class="filters" role="group" aria-label="Filtrar obras">{filters}</div>
    <div class="gallery">{items}</div>
    <p class="center mt-lg">Veja mais obras no nosso <a href="{CO["instagram"]}" target="_blank" rel="noopener noreferrer">Instagram</a> e <a href="{CO["facebook"]}" target="_blank" rel="noopener noreferrer">Facebook</a>.</p>
  </div>
</section>
{LIGHTBOX}
{cta_band("Gostou do que viu?", "Podemos fazer o mesmo na sua casa. Peça já o seu orçamento gratuito.")}
'''
    page("galeria.html", "Galeria de Obras | Abracaixilhos – Alumínio, PVC e Clarabóias",
         "Veja obras realizadas pela Abracaixilhos: janelas em alumínio e PVC, clarabóias, portas de entrada e de prédio, portadas e guardas de vidro.",
         body, "galeria.html", og_img="claraboia-telhado-1")


def build_contactos():
    choices = "".join(
        f'<div class="choice"><input type="checkbox" class="sv-box" id="sv-{s["slug"]}" value="{s["slug"]}" data-label="{escape(s["nome"])}">'
        f'<label for="sv-{s["slug"]}">{icon(s["icon"])}{escape(s["menu"])}</label></div>' for s in SERVICES)
    choices += f'<div class="choice"><input type="checkbox" class="sv-box" id="sv-outro" value="outro" data-label="Outro trabalho"><label for="sv-outro">{icon("tools")}Outro</label></div>'
    body = f'''
{page_hero("Contactos", "Vamos falar sobre o <span class='accent'>seu projeto</span>", "Peça o seu orçamento gratuito em menos de 2 minutos. Respondemos por email em 48 horas.", "porta-correr")}
<section class="section" id="orcamento">
  <div class="container contact-grid">
    <aside class="info-card reveal">
      <span class="open-now" data-open-now>Horário</span>
      <h2>Fale connosco</h2>
      <ul class="info-list">
        <li><span class="ico">{icon("phone")}</span><div><small>Telefone</small><a href="tel:{CO["tel_href"]}">{CO["tel"]}</a> <span>(rede fixa)</span><br><a href="tel:{CO["tlm_href"]}">{CO["tlm"]}</a> <span>(rede móvel)</span></div></li>
        <li><span class="ico">{icon("whatsapp")}</span><div><small>WhatsApp</small><a href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer">{CO["wa"]}</a></div></li>
        <li><span class="ico">{icon("mail")}</span><div><small>Email</small><a href="mailto:{CO["email"]}">{CO["email"]}</a></div></li>
        <li><span class="ico">{icon("pin")}</span><div><small>Morada</small><strong>{CO["morada1"]}<br>{CO["morada2"]}</strong></div></li>
      </ul>
      <h3>Horário</h3>
      <table class="hours">
        <tr><td>Segunda a sexta</td><td>8h30 – 12h30</td></tr>
        <tr><td></td><td>13h30 – 17h30</td></tr>
        <tr><td>Sábado e domingo</td><td>Encerrado</td></tr>
      </table>
    </aside>

    <div class="wizard reveal reveal-d1">
      <ol class="wizard__progress" aria-hidden="true">
        <li class="is-current"><span></span><small>Serviço</small></li>
        <li><span></span><small>Detalhes</small></li>
        <li><span></span><small>Contacto</small></li>
      </ol>
      <form id="quote-form" action="{CO["form_endpoint"]}" method="post" enctype="multipart/form-data" novalidate>
        <input type="hidden" name="_subject" value="Novo pedido de orçamento — site Abracaixilhos">
        <input type="hidden" name="_template" value="table">
        <input type="hidden" name="_captcha" value="false">
        <input type="hidden" name="_next" value="">
        <input type="hidden" name="_autoresponse" value="Obrigado pelo seu pedido! Recebemos os seus dados e vamos responder no prazo máximo de 48 horas úteis. — Abracaixilhos, Serralharia Civil · 219 940 295">
        <input type="hidden" name="Serviços" value="">
        <div class="hp" aria-hidden="true">
          <label for="website">Não preencher</label>
          <input class="hp-input" type="text" id="website" name="_honey" tabindex="-1" autocomplete="off">
        </div>

        <fieldset class="wizard__step is-active">
          <legend>De que precisa?</legend>
          <p>Escolha <strong>todos os serviços</strong> de que precisa — pode selecionar vários.</p>
          <div class="choice-grid">{choices}</div>
          <p class="choice-count" aria-live="polite" data-choice-count>Nenhum serviço selecionado</p>
          <p class="step-error form-alert" role="alert" hidden>Escolha pelo menos uma opção para continuar.</p>
        </fieldset>

        <fieldset class="wizard__step">
          <legend>Conte-nos mais</legend>
          <p>Quanto mais detalhes, mais rápido e rigoroso será o orçamento.</p>
          <div class="form-row">
            <div class="field">
              <label for="localidade">Localidade da obra</label>
              <input id="localidade" name="Localidade" type="text" maxlength="80" required autocomplete="address-level2" placeholder="Ex.: Sacavém">
              <span class="error" aria-live="polite"></span>
            </div>
            <div class="field">
              <label for="prazo">Quando pretende avançar?</label>
              <select id="prazo" name="Prazo">
                <option>O mais rápido possível</option>
                <option selected>Nos próximos 1 a 3 meses</option>
                <option>Daqui a mais de 3 meses</option>
                <option>Ainda estou a avaliar</option>
              </select>
            </div>
          </div>
          <div class="field">
            <label for="mensagem">Descreva o que procura</label>
            <textarea id="mensagem" name="Descrição" maxlength="3000" required placeholder="Ex.: Substituir 3 janelas de correr da sala (aprox. 2,00 x 1,20 m) por alumínio com corte térmico, cor branca, com estores elétricos."></textarea>
            <span class="error" aria-live="polite"></span>
          </div>
          <div class="field">
            <span class="label-like"><strong>Fotografia</strong> <span class="opt">(opcional)</span></span>
            <label class="dropzone" for="foto">
              {icon("upload")}
              <span><strong>Adicionar uma fotografia do local</strong><small data-file-name>JPG, PNG ou WEBP até 5 MB</small></span>
              <input id="foto" name="Fotografia" type="file" accept="image/jpeg,image/png,image/webp">
            </label>
            <span class="error" aria-live="polite"></span>
          </div>
        </fieldset>

        <fieldset class="wizard__step">
          <legend>Os seus contactos</legend>
          <p>Usamos estes dados apenas para responder ao seu pedido.</p>
          <div class="field">
            <label for="nome">Nome</label>
            <input id="nome" name="Nome" type="text" maxlength="80" required autocomplete="name">
            <span class="error" aria-live="polite"></span>
          </div>
          <div class="form-row">
            <div class="field">
              <label for="email">Email</label>
              <input id="email" name="email" type="email" maxlength="120" required autocomplete="email">
              <span class="error" aria-live="polite"></span>
            </div>
            <div class="field">
              <label for="telefone">Telemóvel</label>
              <input id="telefone" name="Telemóvel" type="tel" maxlength="20" required autocomplete="tel" inputmode="tel">
              <span class="error" aria-live="polite"></span>
            </div>
          </div>
          <div class="field">
            <label for="preferencia">Como prefere ser contactado?</label>
            <select id="preferencia" name="Contacto preferido">
              <option>Email</option>
              <option>Telefone</option>
              <option>WhatsApp</option>
            </select>
          </div>
          <div class="summary"><strong>Resumo do pedido</strong><dl></dl></div>
          <div class="field">
            <label class="check"><input type="checkbox" id="rgpd" name="Consentimento RGPD" value="Sim" required> <span>Li e aceito a <a href="privacidade.html" target="_blank">Política de Privacidade</a> e autorizo o tratamento dos meus dados para resposta a este pedido.</span></label>
            <span class="error" aria-live="polite"></span>
          </div>
        </fieldset>

        <div class="wizard__nav">
          <button class="btn btn--ghost" type="button" data-prev hidden>{icon("arrow-left")} Voltar</button>
          <button class="btn btn--blue" type="button" data-next>Continuar {ARROW}</button>
          <button class="btn btn--primary" type="submit" data-send hidden>Enviar pedido</button>
        </div>
        <p class="form-status" role="alert" aria-live="assertive" data-form-status></p>
      </form>
      <div class="success-panel" hidden tabindex="-1">
        <span class="ico">{icon("check")}</span>
        <h2>Pedido enviado!</h2>
        <p>Obrigado pelo seu contacto. Vamos analisar o seu pedido e responder no prazo máximo de 48 horas úteis.</p>
        <a class="btn btn--blue" href="index.html">Voltar ao início</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head section-head--row reveal">
      <div>
        <span class="eyebrow">Onde estamos</span>
        <h2>Estamos no Catujal</h2>
        <p class="lead mb-0">{CO["morada1"]}, {CO["morada2"]}</p>
      </div>
      <a class="btn btn--ghost" href="{CO["map_link"]}" target="_blank" rel="noopener noreferrer">{icon("map")} Abrir no Google Maps</a>
    </div>
    <div class="map reveal" data-map-src="{CO["map"]}">
      <div class="map__consent">
        <span class="ico">{icon("pin")}</span>
        <p>Para proteger a sua privacidade, o mapa do Google só é carregado com a sua autorização. O Google poderá definir cookies.</p>
        <button class="btn btn--blue btn--sm" type="button" data-map-load>Mostrar mapa</button>
      </div>
    </div>
  </div>
</section>
{faq_html()}
'''
    page("contactos.html", "Contactos e Orçamento Grátis | Abracaixilhos – Catujal, Loures",
         "Peça o seu orçamento gratuito de caixilharia em alumínio ou PVC. Telefone 219 940 295 · WhatsApp 925 246 085 · Rua Nova da Trindade 3, Catujal.",
         body, "contactos.html", og_img="porta-correr")


def build_privacidade():
    body = f'''
{page_hero("Privacidade", "Política de Privacidade e Cookies", "Como tratamos os seus dados pessoais, em conformidade com o RGPD (Regulamento (UE) 2016/679).", "janela-exterior")}
<section class="section">
  <div class="container prose">
    <p><em>Última atualização: novembro de 2026.</em></p>
    <h2>1. Responsável pelo tratamento</h2>
    <p>{CO["nome"]}, com sede em {CO["morada1"]}, {CO["morada2"]}. Contacto: <a href="mailto:{CO["email"]}">{CO["email"]}</a> · {CO["tel"]}.</p>
    <h2>2. Que dados recolhemos</h2>
    <ul>
      <li>Dados que nos envia pelo formulário de orçamento: nome, email, telemóvel, localidade, descrição do pedido e, opcionalmente, uma fotografia.</li>
      <li>Dados técnicos mínimos necessários à segurança do site (endereço IP, de forma temporária, para prevenir abusos do formulário).</li>
    </ul>
    <h2>3. Finalidade e fundamento</h2>
    <p>Os dados são usados exclusivamente para responder ao seu pedido de contacto ou orçamento (diligências pré-contratuais a pedido do titular — art.º 6.º, n.º 1, al. b) do RGPD) e, se vier a ser nosso cliente, para a execução do contrato e cumprimento de obrigações legais.</p>
    <h2>4. Conservação</h2>
    <p>Os pedidos de orçamento que não resultem em adjudicação são eliminados no prazo máximo de 12 meses. Os dados de clientes são conservados pelo período exigido pela legislação fiscal.</p>
    <h2>5. Partilha de dados</h2>
    <p>Não vendemos nem cedemos os seus dados a terceiros. Para funcionar, o site recorre a prestadores de serviços técnicos:</p>
    <ul>
      <li><strong>GitHub Pages</strong> (GitHub, Inc.) — alojamento do site;</li>
      <li><strong>FormSubmit</strong> (formsubmit.co) — recebe o formulário de orçamento e reencaminha-o, com a fotografia, para o nosso email. Este serviço pode tratar os dados fora do Espaço Económico Europeu; não guarda as fotografias enviadas;</li>
      <li>o nosso fornecedor de <strong>email</strong>.</li>
    </ul>
    <h2>6. Os seus direitos</h2>
    <p>Pode, a qualquer momento, pedir o acesso, retificação, apagamento, limitação ou portabilidade dos seus dados, ou opor-se ao seu tratamento, através de <a href="mailto:{CO["email"]}">{CO["email"]}</a>. Tem ainda o direito de apresentar reclamação à Comissão Nacional de Proteção de Dados (<a href="https://www.cnpd.pt" target="_blank" rel="noopener noreferrer">www.cnpd.pt</a>).</p>
    <h2>7. Segurança</h2>
    <p>O site utiliza ligação cifrada (HTTPS), uma política de segurança de conteúdos restritiva e filtros anti-spam no formulário. As fotografias enviadas seguem apenas para o nosso email e não ficam publicamente acessíveis.</p>
    <h2 id="cookies">8. Cookies</h2>
    <p>Este site não usa cookies próprios. Usa apenas:</p>
    <ul>
      <li><strong>Armazenamento local</strong> — apenas para lembrar se autorizou a apresentação do mapa.</li>
    </ul>
    <p>Não usamos cookies de publicidade nem de análise. O mapa do Google só é carregado se clicar em “Mostrar mapa”; nesse caso, o Google pode definir os seus próprios cookies, de acordo com a <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">política de privacidade da Google</a>.</p>
    <h2>9. Resolução alternativa de litígios</h2>
    <p>Em caso de litígio de consumo, o consumidor pode recorrer a uma entidade de resolução alternativa de litígios, nomeadamente o Centro de Arbitragem de Conflitos de Consumo de Lisboa (<a href="https://www.centroarbitragemlisboa.pt" target="_blank" rel="noopener noreferrer">www.centroarbitragemlisboa.pt</a>). Mais informações no Portal do Consumidor (<a href="https://www.consumidor.gov.pt" target="_blank" rel="noopener noreferrer">www.consumidor.gov.pt</a>).</p>
  </div>
</section>
'''
    page("privacidade.html", "Política de Privacidade | Abracaixilhos",
         "Política de privacidade e cookies da Abracaixilhos – Serralharia Civil, Lda.", body)


def build_404():
    body = f'''
<section class="section notfound">
  <div class="container">
    <div class="big">4<span>0</span>4</div>
    <h1>Esta página saiu do caixilho</h1>
    <p class="lead">A página que procura não existe ou mudou de lugar.</p>
    <div class="hero__actions" style="justify-content:center"></div>
    <p><a class="btn btn--blue" href="index.html">Voltar ao início {ARROW}</a> &nbsp; {btn_quote("Pedir orçamento")}</p>
  </div>
</section>'''.replace(' style="justify-content:center"', "")
    # O GitHub Pages mostra o 404.html em qualquer endereço; o <base> garante que imagens/estilos carregam
    page("404.html", "Página não encontrada | Abracaixilhos", "Página não encontrada.", body, noindex=True, base=BASE_PATH)


def build_obrigado():
    body = f'''
<section class="section notfound">
  <div class="container">
    <div class="success-panel">
      <span class="ico">{icon("check")}</span>
      <h1>Pedido enviado!</h1>
      <p class="lead">Obrigado pelo seu contacto. Recebemos o seu pedido e vamos responder no prazo máximo de 48 horas úteis.</p>
      <p>Se precisar de falar connosco antes disso, ligue <a href="tel:{CO["tel_href"]}">{CO["tel"]}</a> ou envie mensagem pelo <a href="{CO["wa_href"]}" target="_blank" rel="noopener noreferrer">WhatsApp</a>.</p>
      <p><a class="btn btn--blue" href="index.html">Voltar ao início {ARROW}</a> &nbsp; <a class="btn btn--ghost" href="servicos.html">Ver serviços</a></p>
    </div>
  </div>
</section>'''
    page("obrigado.html", "Pedido enviado | Abracaixilhos", "O seu pedido de orçamento foi enviado.", body, noindex=True)


def build_redirects():
    """Páginas mínimas em /<endereço-antigo>/index.html que reencaminham para a página nova."""
    for old, new in REDIRECTS.items():
        d = ROOT / old
        d.mkdir(exist_ok=True)
        target = "../" + new
        (d / "index.html").write_text(f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<title>A redirecionar… | Abracaixilhos</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{SITE}/{new.split("#")[0] if new != "index.html" else ""}">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p>Esta página mudou de lugar. <a href="{target}">Continuar para a nova página</a>.</p>
</body>
</html>
''', encoding="utf-8")
    print("✓", len(REDIRECTS), "reencaminhamentos")


def build_sitemap():
    urls = ["", "servicos.html", "empresa.html", "galeria.html", "contactos.html", "privacidade.html"]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f"  <url><loc>{SITE}/{u}</loc></url>\n" for u in urls)
    xml += "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    print("✓ sitemap.xml")


if __name__ == "__main__":
    build_index()
    build_servicos()
    build_empresa()
    build_galeria()
    build_contactos()
    build_privacidade()
    build_404()
    build_obrigado()
    build_redirects()
    build_sitemap()
