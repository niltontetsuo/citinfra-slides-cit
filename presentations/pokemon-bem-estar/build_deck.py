"""
Build — Pokémon no Trabalho: Uma Jornada de Bem-Estar
Phase 1: zip-level slide selection (clean, no duplicates)
Phase 2: python-pptx content population
"""
import zipfile, copy, re
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor

ROOT   = Path(__file__).parent.parent.parent
TMPL   = ROOT / "docs" / "CI&T - Slide Presentation Template.pptx"
OUTPUT = Path(__file__).parent / "pokemon-bem-estar.pptx"

# Template slides (1-based), in presentation order — may repeat
CHOSEN = [9, 18, 25, 21, 26, 25, 22, 56, 27, 22, 38, 30, 22, 58, 51, 23, 26, 50, 79, 82]

GREEN = RGBColor(0x00, 0xFF, 0x82)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

NS_P   = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NS_R   = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS_PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
SLIDE_CT   = 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'
SLIDE_TYPE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide'


# ── PHASE 1 ───────────────────────────────────────────────────────────────────

def phase1_structure():
    """Create a clean PPTX with only the chosen slides — zero duplicate zip entries."""
    with zipfile.ZipFile(str(TMPL), 'r') as z:
        files = {n: z.read(n) for n in z.namelist()}

    prs_xml  = etree.fromstring(files['ppt/presentation.xml'])
    rels_xml = etree.fromstring(files['ppt/_rels/presentation.xml.rels'])
    ct_xml   = etree.fromstring(files['[Content_Types].xml'])

    slide_re = re.compile(r'^ppt/slides/(?:_rels/)?slide\d+\.xml(?:\.rels)?$')
    out = {
        n: d for n, d in files.items()
        if not slide_re.match(n)
        and n not in ('ppt/presentation.xml',
                      'ppt/_rels/presentation.xml.rels',
                      '[Content_Types].xml')
    }

    # Add chosen slides renumbered 1..N
    for new_n, tmpl_n in enumerate(CHOSEN, 1):
        out[f'ppt/slides/slide{new_n}.xml'] = files[f'ppt/slides/slide{tmpl_n}.xml']
        rk = f'ppt/slides/_rels/slide{tmpl_n}.xml.rels'
        if rk in files:
            out[f'ppt/slides/_rels/slide{new_n}.xml.rels'] = files[rk]

    # Rebuild sldIdLst
    sld_id_lst = prs_xml.find(f'{{{NS_P}}}sldIdLst')
    if sld_id_lst is None:
        sld_id_lst = prs_xml.find(f'.//{{{NS_P}}}sldIdLst')
    sld_id_lst.clear()
    for i in range(len(CHOSEN)):
        e = etree.SubElement(sld_id_lst, f'{{{NS_P}}}sldId')
        e.set('id', str(300 + i))
        e.set(f'{{{NS_R}}}id', f'rId{300 + i}')
    out['ppt/presentation.xml'] = etree.tostring(
        prs_xml, xml_declaration=True, encoding='UTF-8', standalone=True)

    # Rebuild presentation rels (keep non-slide rels)
    new_rels = etree.Element(f'{{{NS_PKG}}}Relationships')
    for rel in rels_xml:
        if not re.search(r'slides/slide\d+\.xml', rel.get('Target', '')):
            new_rels.append(copy.deepcopy(rel))
    for i in range(len(CHOSEN)):
        r = etree.SubElement(new_rels, f'{{{NS_PKG}}}Relationship')
        r.set('Id', f'rId{300 + i}')
        r.set('Type', SLIDE_TYPE)
        r.set('Target', f'slides/slide{i + 1}.xml')
    out['ppt/_rels/presentation.xml.rels'] = etree.tostring(
        new_rels, xml_declaration=True, encoding='UTF-8', standalone=True)

    # Rebuild Content_Types (drop old slide overrides, add new)
    m = re.match(r'\{([^}]+)\}', ct_xml.tag)
    ct_ns  = m.group(1) if m else ''
    ov_tag = f'{{{ct_ns}}}Override' if ct_ns else 'Override'
    for ov in list(ct_xml):
        if re.match(r'^/ppt/slides/slide\d+\.xml$', ov.get('PartName', '')):
            ct_xml.remove(ov)
    for i in range(len(CHOSEN)):
        ov = etree.SubElement(ct_xml, ov_tag)
        ov.set('PartName', f'/ppt/slides/slide{i + 1}.xml')
        ov.set('ContentType', SLIDE_CT)
    out['[Content_Types].xml'] = etree.tostring(
        ct_xml, xml_declaration=True, encoding='UTF-8', standalone=True)

    with zipfile.ZipFile(str(OUTPUT), 'w', zipfile.ZIP_DEFLATED) as zout:
        for name in sorted(out):
            zout.writestr(name, out[name])

    print(f'Phase 1 done: {len(CHOSEN)} slides, clean zip -> {OUTPUT.name}')


# ── PHASE 2 ───────────────────────────────────────────────────────────────────

def tshapes(slide):
    return [s for s in slide.shapes if s.has_text_frame]


def set_text(shape, text, bold=False, pt=None, color=None):
    """Clear a shape and set plain text in first run of first paragraph."""
    tf = shape.text_frame
    tf.clear()
    para = tf.paragraphs[0]
    run  = para.add_run()
    run.text = text
    if bold:  run.font.bold  = True
    if pt:    run.font.size  = Pt(pt)
    if color: run.font.color.rgb = color


def add_note(slide, text):
    try:
        ns = slide.notes_slide
        for ph in ns.placeholders:
            if ph.placeholder_format.idx == 1:
                ph.text_frame.clear()
                para = ph.text_frame.paragraphs[0]
                run  = para.add_run()
                run.text = text
                return
    except Exception:
        pass


# Slide content (0-based index matches the 20 slides we built)
CONTENT = {
    0: [   # capa — tmpl 9
        ('Pokémon no Trabalho', True, 40, GREEN),
        ('Uma Jornada de Bem-Estar', False, 24, WHITE),
        ('CI&T People & Culture', False, 16, WHITE),
    ],
    1: [   # agenda — tmpl 18
        ('Agenda', True, 32, GREEN),
        ('ATO I — Atenção\nPor que bem-estar é pauta de negócio.', False, 16, WHITE),
        ('ATO II — Evidências\nSaúde física, conexão social e gamificação.', False, 16, WHITE),
        ('ATO III — Ação\nTrês decisões para sair daqui.', False, 16, WHITE),
    ],
    2: [   # verdade comum quote — tmpl 25
        ('"Funcionários com bem-estar apoiado pela empresa são 3 vezes mais engajados — e organizações com estratégias sólidas têm até 11% menos rotatividade."', False, 18, WHITE),
        ('Workhuman & Gallup, Workplace Wellness Statistics 2025', False, 11, WHITE),
    ],
    3: [   # conflito — tmpl 21
        ('Programas de bem-estar existem. A maioria falha pelo mesmo motivo: são obrigação, não escolha.', True, 26, WHITE),
        ('O desafio não é criar mais um programa. É criar um que as pessoas queiram participar — que mova o corpo, a mente e as conexões humanas.', False, 18, WHITE),
    ],
    4: [   # provocação — tmpl 26
        ('"E se 25 anos de dados científicos já tivessem validado o motor de atividade física, conexão social e bem-estar emocional que procuramos? E se esse motor fosse... Pokémon?"', False, 22, WHITE),
    ],
    5: [   # mensagem central — tmpl 25
        ('"Pokémon transforma bem-estar em movimento real: mais saúde, mais conexão, mais pertencimento — dentro da CI&T."', False, 20, GREEN),
        ('Mensagem central desta apresentação', False, 11, WHITE),
    ],
    6: [   # transição arg 1 — tmpl 22
        ('01.', True, 18, GREEN),
        ('Saúde Física', True, 36, WHITE),
        ('Pokémon GO gera movimento real, documentado em estudos científicos com trabalhadores adultos.', False, 18, WHITE),
    ],
    7: [   # big numbers — tmpl 56
        ('68%', True, 48, GREEN),
        ('dos usuários de Pokémon GO atingiram altos níveis de atividade física', False, 14, WHITE),
        ('80%+', True, 48, GREEN),
        ('relataram aumento nas distâncias caminhadas', False, 14, WHITE),
        ('39%', True, 48, GREEN),
        ('indicaram melhora no humor geral', False, 14, WHITE),
        ('Fonte: NIH/PMC — Influence of Pokémon Go on Physical Activity (2016)', False, 11, WHITE),
    ],
    8: [   # pesquisa Nature — tmpl 27
        ('O que a ciência diz sobre trabalhadores', True, 28, GREEN),
        ('Estudo com 3.915 trabalhadores adultos em tempo integral', False, 18, WHITE),
        ('Publicado na Scientific Reports (Nature), o estudo acompanhou trabalhadores japoneses que jogaram Pokémon GO por pelo menos um mês.\n\nResultado: jogadores apresentaram menor angústia psicológica, menos queixas físicas e melhor desempenho no trabalho — benefícios explicados pelo aumento de atividade física e socialização.\n\nFonte: nature.com/articles/s41598-017-11176-2', False, 14, WHITE),
    ],
    9: [   # transição arg 2 — tmpl 22
        ('02.', True, 18, GREEN),
        ('Conexão Social', True, 36, WHITE),
        ('O jogo cria vínculos entre pessoas que talvez nunca interagissem — quebrando silos organizacionais.', False, 18, WHITE),
    ],
    10: [  # duas colunas — tmpl 38
        ('Pokémon GO como pontes entre pessoas', True, 26, GREEN),
        ('Quando um Pikachu aparece, as pessoas param, olham pro mesmo lugar — e falam.', False, 16, WHITE),
        ('O que acontece no jogo\n\nRaids e batalhas em grupo exigem colaboração entre pessoas de áreas diferentes. Um Diretor de Engenharia e um Coordenador de Design, lado a lado, tentando capturar um Mewtwo lendário.', False, 13, WHITE),
        ('O que acontece no trabalho\n\nInterações fora do contexto de projeto criam confiança. Times que se conhecem como pessoas — não só como papéis — colaboram melhor e têm menos atrito.', False, 13, WHITE),
    ],
    11: [  # quote PMC — tmpl 30
        ('Satisfação de vida e relações sociais', True, 22, GREEN),
        ('"O jogo influencia positivamente satisfação de vida, bem-estar emocional e relações sociais — inclusive em pessoas com baixo nível de socialização anterior."', False, 18, WHITE),
        ('PMC/NIH — Playing Pokémon Go: Increased Life Satisfaction Through More (Positive) Social Interactions (2022)', False, 11, WHITE),
    ],
    12: [  # transição arg 3 — tmpl 22
        ('03.', True, 18, GREEN),
        ('Gamificação que Engaja', True, 36, WHITE),
        ('As mecânicas do universo Pokémon são um framework natural para um programa de bem-estar com adesão sustentável.', False, 18, WHITE),
    ],
    13: [  # 4 colunas framework — tmpl 58
        ('O framework Pokémon para bem-estar', True, 24, GREEN),
        ('Cada elemento do jogo tem um paralelo direto no programa.', False, 16, WHITE),
        ('Tipos\n\nPerfis de participante. Cada CI&Ter começa como Bulbasaur, Squirtle ou Charmander.', False, 13, WHITE),
        ('Evoluções\n\nProgressão no programa. Quanto mais missões, mais o CI&Ter evolui.', False, 13, WHITE),
        ('Missões\n\nDesafios semanais. Ex.: dormir 7h por 5 dias (missão Snorlax).', False, 13, WHITE),
        ('Badges\n\nReconhecimento visível. Conquistas que aparecem no perfil interno.', False, 13, WHITE),
    ],
    14: [  # objeções — tmpl 51
        ('Antecipando as dúvidas', True, 28, GREEN),
        ('Objeção\n\n"Vão ficar no celular no trabalho."\n\n"Só funciona para quem já joga."\n\n"Gamificação já foi testada e não funcionou."', False, 13, WHITE),
        ('Resposta\n\nO programa acontece fora do expediente. O estudo da Nature com 3.915 trabalhadores não exigiu jogo no horário de trabalho.\n\nEevee evolui em 9 formas. O onboarding começa no nível 1, para qualquer CI&Ter.\n\nA diferença é o IP. Pokémon é a franquia de maior valor do mundo. O apelo emocional já existe.', False, 13, WHITE),
    ],
    15: [  # retorno ATO III — tmpl 23
        ('De volta ao começo — agora com evidências.', True, 32, GREEN),
        ('Saúde física comprovada. Conexão social validada. Gamificação com IP de 25 anos de engajamento.', False, 18, WHITE),
    ],
    16: [  # mensagem central retorno — tmpl 26
        ('"Pokémon transforma bem-estar em movimento real: mais saúde, mais conexão, mais pertencimento — dentro da CI&T."', False, 22, GREEN),
    ],
    17: [  # call to action — tmpl 50
        ('Três decisões. Nos próximos 30 dias.', True, 26, GREEN),
        ('Não pedimos verba. Pedimos decisão.', False, 16, WHITE),
        ('01 — Aprovação do piloto\nAutorizar piloto de 60 dias com 30 a 50 CI&Ters voluntários, com métricas de adesão e bem-estar.', False, 14, WHITE),
        ('02 — Sponsor executivo\nIndicar um nome deste grupo como sponsor visível — para sinalizar à organização que isso importa para a liderança.', False, 14, WHITE),
        ('03 — Co-criação\nAbrir sessão de 2h com People, Cultura e times operacionais para co-desenhar missões e progressão.', False, 14, WHITE),
    ],
    18: [  # referências — tmpl 79
        ('Referências', True, 28, GREEN),
        ('1. Workhuman & Gallup — Workplace Wellness Statistics 2025\nworkhuman.com/blog/workplace-wellness-statistics\n\n2. NIH/PMC — Influence of Pokémon Go on Physical Activity (2016)\npmc.ncbi.nlm.nih.gov/articles/PMC5174727\n\n3. Scientific Reports/Nature — Pokémon GO and psychological distress among adult workers (2017)\nnature.com/articles/s41598-017-11176-2', False, 11, WHITE),
        ('4. PMC/NIH — Playing Pokémon Go: Increased Life Satisfaction (2022)\nncbi.nlm.nih.gov/pmc/articles/PMC9304577\n\n5. Exame — Gamificação: o que é e como usar no ambiente de trabalho\nexame.com/carreira/guia-de-carreira/gamificacao\n\n6. Medium/Ms. KJ — Lessons on Teamwork From a Pokémon Game\nmedium.com/bouncin-and-behavin-academy', False, 11, WHITE),
    ],
    19: [],  # thank you — keep as-is
}

NOTES = {
    0:  'Apresente-se e contextualize: esta é uma proposta de programa interno de bem-estar. Tom: curioso e energizante.',
    1:  'Oriente a audiência pelos 3 atos. Deixe claro que o Ato III termina com uma decisão concreta.',
    2:  'Pause após a citação. Dados do Gallup validam que bem-estar é pauta de resultado, não de felicidade corporativa.',
    3:  'Deixe a tensão do conflito no ar. Não ofereça a solução ainda — ela vem no próximo slide.',
    4:  'A última pergunta vai gerar reação. Sorriso, ceticismo, curiosidade — todas são bem-vindas. Não defenda ainda.',
    5:  'Diga essa frase com calma e convicção. Ela volta no Ato III. Quanto mais clara agora, mais impacto no fechamento.',
    6:  'Transição de tom: entramos no território dos dados. Mantenha energia alta.',
    7:  'Use esses três números como âncora visual. Fonte: NIH — insuspeita, científica.',
    8:  'Nature e Scientific Reports são referências de alto prestígio. Enfatize: 3.915 trabalhadores adultos.',
    9:  'Transição. Conecte: movimento físico cria oportunidade de encontro — mas o encontro precisa ser cultivado.',
    10: 'Humanize aqui. Se você tem um exemplo pessoal de conversa que surgiu de um momento inesperado com alguém do time, use.',
    11: 'Dado importante: o efeito positivo foi observado inclusive em pessoas com baixa socialização anterior.',
    12: 'Transição. Configure a expectativa: o universo Pokémon já tem a estrutura de um programa de bem-estar pronta.',
    13: 'Se possível, mostre um esboço visual do sistema. Mesmo rascunho torna o conceito concreto para executivos.',
    14: 'Antecipe as dúvidas antes que alguém as levante. Isso aumenta — não diminui — a credibilidade.',
    15: 'Pausa deliberada. Deixe a audiência processar o arco completo antes do fechamento.',
    16: 'Repita a frase central devagar. Este é o momento de silêncio produtivo antes do call to action.',
    17: 'Termine com a pergunta: "Quem topa ser o sponsor?" Tenha os três pontos visíveis enquanto faz a pergunta.',
    18: 'Slide de referências — disponível para quem quiser aprofundar. Não leia em voz alta.',
    19: 'Agradeça e abra para perguntas. Mantenha o clima positivo e energizante.',
}


def phase2_content():
    """Populate text content using python-pptx on the clean PPTX."""
    prs = Presentation(str(OUTPUT))

    for slide_idx, slide in enumerate(prs.slides):
        shapes = tshapes(slide)
        texts  = CONTENT.get(slide_idx, [])

        for shape_idx, (text, bold, pt, color) in enumerate(texts):
            if shape_idx < len(shapes):
                set_text(shapes[shape_idx], text, bold=bold, pt=pt, color=color)

        note = NOTES.get(slide_idx, '')
        if note:
            add_note(slide, note)

        print(f'  Slide {slide_idx+1:02d} populated ({len(texts)} text shapes updated)')

    prs.save(str(OUTPUT))
    print(f'Phase 2 done — content written to {OUTPUT.name}')


# ── MAIN ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    phase1_structure()
    phase2_content()
    print(f'\nDeck ready: {OUTPUT}')
