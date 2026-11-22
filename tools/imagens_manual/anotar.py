#!/usr/bin/env python3
"""Recorta e marca as capturas de tela dos manuais, em três conjuntos.

Entrada: as capturas brutas (2x) e o `caixas.json` que os `passo*.py` gravam (as caixas medidas na própria página,
em pixels CSS). Nada de coordenadas fixas aqui.

Conjuntos (`--conjunto`):
  manuais  as imagens de `docs/images/manual/pt-BR/` e de `docs/pt-BR/<papel>/imagens/`: 1013 px de largura, círculos
           numerados e contorno vermelho desenhados depois da redução (não borram);
  pdf      as mesmas capturas em 2x (2026 px), com marcas, em `PDF_SAIDA/<papel>/`, com um `lista.md` que liga cada
           imagem ao manual e à legenda;
  capa     capturas sem marcas e com margem larga em `docs/images/capa/` (o `capa.py` monta a capa com elas).

O que faz com cada captura: tira a barra de menu do alto e a barra "sessão iniciada" de baixo, corta o branco que
sobra (margem de 14 px), põe uma borda cinza e desenha as marcas.

Uso, da raiz do repositório:
    python3 tools/imagens_manual/anotar.py PASTA_DAS_BRUTAS --legendas
    python3 tools/imagens_manual/anotar.py PASTA_DAS_BRUTAS --conjunto pdf --so freeze.png
Precisa do Pillow (`pip install pillow`).
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PDF_SAIDA = os.environ.get('PDF_SAIDA') or os.path.join(RAIZ, 'tools', 'imagens_manual', 'saida', 'pdf')  # fora do git (veja .gitignore)

# captura bruta -> arquivos finais (relativos a docs/)
DESTINOS = {
    'admin-home.png': ['images/manual/pt-BR/admin-home.png', 'pt-BR/gestor/imagens/admin-home.png'],
    'admins.png': ['images/manual/pt-BR/admins.png', 'pt-BR/gestor/imagens/admins.png'],
    'booth-question.png': ['images/manual/pt-BR/booth-question.png', 'pt-BR/eleitor/imagens/cabine-questao.png'],
    'booth-review.png': ['images/manual/pt-BR/booth-review.png', 'pt-BR/eleitor/imagens/cabine-revisao.png'],
    'booth-start.png': ['images/manual/pt-BR/booth-start.png', 'pt-BR/eleitor/imagens/cabine-inicio.png'],
    'cast-done.png': ['images/manual/pt-BR/cast-done.png', 'pt-BR/eleitor/imagens/voto-depositado.png'],
    'cast-login.png': ['images/manual/pt-BR/cast-login.png', 'pt-BR/eleitor/imagens/depositar-login.png'],
    'compute-tally.png': ['images/manual/pt-BR/compute-tally.png', 'pt-BR/gestor/imagens/compute-tally.png'],
    'election-open.png': ['images/manual/pt-BR/election-open.png', 'pt-BR/gestor/imagens/election-open.png'],
    'email-voters.png': ['images/manual/pt-BR/email-voters.png', 'pt-BR/gestor/imagens/email-voters.png'],
    'freeze.png': ['images/manual/pt-BR/freeze.png', 'pt-BR/gestor/imagens/freeze.png'],
    'new-election.png': ['images/manual/pt-BR/new-election.png', 'pt-BR/gestor/imagens/new-election.png'],
    'question-form.png': ['images/manual/pt-BR/question-form.png', 'pt-BR/gestor/imagens/question-form.png'],
    'questions.png': ['images/manual/pt-BR/questions.png'],
    'release.png': ['images/manual/pt-BR/release.png', 'pt-BR/gestor/imagens/release.png'],
    'results-admin.png': ['images/manual/pt-BR/results-admin.png', 'pt-BR/gestor/imagens/results-admin.png'],
    'results-public.png': ['images/manual/pt-BR/results-public.png', 'pt-BR/gestor/imagens/results-public.png'],
    'tracking-center.png': ['images/manual/pt-BR/tracking-center.png', 'pt-BR/eleitor/imagens/rastreamento.png'],
    'trustees.png': ['images/manual/pt-BR/trustees.png'],
    'voters-confirm.png': ['images/manual/pt-BR/voters-confirm.png', 'pt-BR/gestor/imagens/voters-confirm.png'],
    'voters-empty.png': ['images/manual/pt-BR/voters-empty.png', 'pt-BR/gestor/imagens/voters-empty.png'],
    'voters-list.png': ['images/manual/pt-BR/voters-list.png', 'pt-BR/gestor/imagens/voters-list.png'],
    'apurador-painel.png': ['pt-BR/apurador/imagens/apurador-painel.png'],
    'chave-secreta.png': ['pt-BR/apurador/imagens/chave-secreta.png'],
    'decifragem.png': ['pt-BR/apurador/imagens/decifragem.png'],
    'email-apurador.png': ['pt-BR/apurador/imagens/email-apurador.png'],
    'cabine-anular.png': ['pt-BR/eleitor/imagens/cabine-anular.png'],
    'cedula-auditada.png': ['pt-BR/eleitor/imagens/cedula-auditada.png'],
    'cedulas-auditadas.png': ['pt-BR/eleitor/imagens/cedulas-auditadas.png', 'pt-BR/fiscal/imagens/cedulas-auditadas.png'],
    'email-eleitor.png': ['pt-BR/eleitor/imagens/email-eleitor.png'],
    'email-voto-registrado.png': ['pt-BR/eleitor/imagens/email-voto-registrado.png'],
    'email-resultado-liberado.png': ['pt-BR/eleitor/imagens/email-resultado-liberado.png'],
    'email-chave-publica.png': ['pt-BR/gestor/imagens/email-chave-publica.png'],
    'email-eleitores-processados.png': ['pt-BR/gestor/imagens/email-eleitores-processados.png'],
    'email-apuracao-calculada.png': ['pt-BR/gestor/imagens/email-apuracao-calculada.png'],
    'email-decifragem-helios.png': ['pt-BR/gestor/imagens/email-decifragem-helios.png'],
    'email-decifragem-parcial.png': ['pt-BR/gestor/imagens/email-decifragem-parcial.png'],
    'verificador-cedula.png': ['pt-BR/fiscal/imagens/verificador-cedula.png'],
    'verificador-eleicao-inicio.png': ['pt-BR/fiscal/imagens/verificador-eleicao-inicio.png'],
    'verificador-eleicao.png': ['pt-BR/fiscal/imagens/verificador-eleicao.png'],
}

# captura bruta -> legenda que vai sob a imagem nos manuais (um item por marca, na mesma ordem)
LEGENDAS = {
    'admin-home.png': '(1) **criar eleição**.',
    'new-election.png': '(1) **Nome curto**. (2) **Início da votação**, opcional. (3) **Fim da votação**, opcional. (4) **Próximo**.',
    'question-form.png': '(1) Texto da questão. (2) **Escolha entre _X_ e _Y_ opções**. (3) Opções de resposta. (4) **Adicionar mais 5 opções**. (5) **Ordem aleatória**. (6) **Adicionar a questão**.',
    'questions.png': '(1) **editar** e **×**, que editam e removem a questão. (2) **↑**, que sobe a questão. (3) Formulário de uma nova questão.',
    'voters-empty.png': '(1) **Quem pode votar?** (2) **enviar eleitores em lote**.',
    'voters-confirm.png': '(1) As primeiras linhas do arquivo enviado. (2) **Sim, pode seguir**.',
    'voters-list.png': '(1) **enviar eleitores em lote**. (2) **remover todos os eleitores**. (3) **[x]**, que remove um eleitor.',
    'email-voters.png': '(1) Modelos. (2) Prévia do e-mail. (3) **Corpo da mensagem**. (4) **Enviar para**. (5) **Enviar**.',
    'trustees.png': '(1) **adicionar um apurador**. (2) **enviar o acesso**. (3) Impressão digital da chave pública.',
    'admins.png': '(1) **adicionar uma pessoa administradora**. (2) **remover**.',
    'freeze.png': '(1) **Congelar a urna**. (2) **NÃO congelar ainda**.',
    'election-open.png': '(1) Menu da eleição. (2) **Próximo passo**.',
    'compute-tally.png': '(1) **calcular a apuração cifrada!** (2) **desistir**.',
    'results-admin.png': '(1) **Próximo passo**: liberar o resultado. (2) Apuração, visível só para quem administra.',
    'release.png': '(1) Aviso por e-mail aos eleitores. (2) **liberar o resultado!**',
    'results-public.png': '(1) Aviso de eleição concluída. (2) Apuração. (3) **Informações de auditoria**.',
    'tracking-center.png': '(1) Número de votos depositados. (2) Código de rastreamento de cada cédula.',
    'cast-login.png': '(1) Código de rastreamento da sua cédula. (2) **ID do eleitor** e **Senha**. (3) **autenticar & depositar a cédula**. (4) **Esqueceu a senha?**',
    'cast-done.png': '(1) Código de rastreamento da sua cédula. (2) **lista de eleitores**.',
    'booth-start.png': '(1) **Iniciar**.',
    'booth-question.png': '(1) Opções marcadas. (2) Aviso de máximo de opções. (3) **Próximo**.',
    'booth-review.png': '(1) Resumo da cédula. (2) Código de rastreamento. (3) **Prosseguir para o login**. (4) **Anular e auditar**.',
    'cabine-anular.png': '(1) **Prosseguir para o login**. (2) **Anular e auditar**.',
    'cedula-auditada.png': '(1) Dados da cédula auditada. (2) **voltar à votação**. (3) **publicar cédula auditada no centro de rastreamento**.',
    'cedulas-auditadas.png': '(1) **verificador de cédula única**. (2) **ver**.',
    'apurador-painel.png': '(1) Impressão digital da chave pública. (2) **verificar se tem a chave secreta certa**. (3) Aviso para guardar o e-mail.',
    'chave-secreta.png': '(1) **Mostrar a minha chave secreta**. (2) Chave secreta, que aparece uma vez.',
    'decifragem.png': '(1) Impressões digitais da chave pública e da apuração cifrada. (2) Decifragem parcial. (3) **Enviar os fatores de decifragem ao servidor**.',
    'email-apurador.png': '(1) Assunto. (2) Link do painel do apurador.',
    'email-eleitor.png': '(1) Endereço da eleição. (2) **ID do eleitor** e **Senha**. (3) Impressão digital da eleição.',
    'verificador-cedula.png': '(1) Endereço da eleição. (2) Cédula auditada. (3) **Verificar**. (4) Resultado da verificação.',
    'verificador-eleicao-inicio.png': '(1) Endereço da eleição. (2) **iniciar a verificação**.',
    'verificador-eleicao.png': '(1) Apuradores e chave pública da eleição. (2) Resultado final.',
}
PREFIXO_LEGENDA = '*Na imagem:'
LARGURA_UTIL = 985   # largura do recorte nos manuais, em pixels
MARGEM = 14          # margem em volta do recorte
RAIO = 13            # raio do círculo numerado
VERMELHO = (214, 40, 40)
CINZA = (170, 170, 170)

# capa: captura bruta -> (arquivo em docs/images/capa/, região em pixels CSS da captura). Sem marcas, com margem larga.
CAPA = {
    'booth-question.png': ('cabine.png', (45, 16, 1055, 650)),   # até a borda de baixo da cabine
    'results-public.png': ('resultado.png', (60, 262, 1040, 742)),
}
MARGEM_CAPA = 56     # pixels CSS de branco em volta de cada captura da capa


def _media(p):
    return sum(p[:3]) // 3


def _limites_verticais(im):
    """Devolve (topo, fim): a faixa da captura sem a barra de menu e sem a barra de baixo."""
    w, h = im.size
    topo = 0
    if _media(im.getpixel((1, 2))) < 40:  # barra de menu escura
        topo = 2
        while topo < h and _media(im.getpixel((1, topo))) < 40:
            topo += 1
    fim = h
    if _media(im.getpixel((1, h - 3))) in range(215, 226):  # barra cinza "sessão iniciada"
        fim = h - 3
        while fim > 0 and _media(im.getpixel((1, fim - 1))) in range(215, 226):
            fim -= 1
        while fim > 0 and _media(im.getpixel((1, fim - 1))) < 120:  # linha de borda
            fim -= 1
    return topo, fim


def _caixa_do_conteudo(im, topo, fim, f):
    """Menor caixa (x0, y0, x1, y1) com algo que não é branco, dentro da faixa topo..fim.

    Nas páginas com barra de menu, ignora os 20 px CSS da direita (barra de rolagem)."""
    direita = im.size[0] - 20 * f if topo > 0 else im.size[0]
    faixa = im.crop((0, topo, direita, fim)).convert('L').point(lambda v: 0 if v > 244 else 255)
    caixa = faixa.getbbox()
    if not caixa:
        return (0, topo, im.size[0], fim)
    return (caixa[0], caixa[1] + topo, caixa[2], caixa[3] + topo)


def _fonte(tam):
    for caminho in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                    '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def carregar_caixas(entrada):
    """Lê as caixas medidas pelo h.foto: nome.png -> (fator, [(x0, y0, x1, y1, número, lado), ...]) em px CSS."""
    arq = os.path.join(entrada, 'caixas.json')
    todas = json.load(open(arq)) if os.path.exists(arq) else {}
    return {n: (v['fator'], [tuple(m) for m in v['marcas']]) for n, v in todas.items()}


def processar(bruta, fator, marcas, k=1):
    """Recorta a captura bruta (fator = deviceScaleFactor) e desenha as marcas.

    k = 1: largura de LARGURA_UTIL px (manuais); k = 2: o dobro (PDF). A imagem é reduzida primeiro e as marcas
    são desenhadas depois, no tamanho final, para não borrar."""
    f = fator
    im = Image.open(bruta).convert('RGB')
    w, _ = im.size
    topo, fim = _limites_verticais(im)
    cx0, cy0, cx1, cy1 = _caixa_do_conteudo(im, topo, fim, f)
    ms = [(m[0] * f, m[1] * f, m[2] * f, m[3] * f, m[4], m[5] if len(m) > 5 else 'e') for m in marcas]
    for m in ms:  # as marcas (e o círculo do número) também entram no recorte
        lado = m[5]
        cx0 = min(cx0, m[0] - (RAIO * 2 + 8 if lado == 'e' else 8) * f)
        cx1 = max(cx1, m[2] + (RAIO * 2 + 10 if lado == 'd' else 8) * f)
        cy0 = min(cy0, m[1] - (RAIO * 2 + 18 if lado == 'a' else 8) * f)
        cy1 = max(cy1, m[3] + (RAIO * 2 + 18 if lado == 'b' else 8) * f)
    y0 = int(max(topo, cy0 - MARGEM * f))
    y1 = int(min(fim, cy1 + MARGEM * f))
    util = LARGURA_UTIL * f
    if cx1 - cx0 <= util:
        x0 = int(max(0, min(w - util, cx0)))
        x1 = x0 + util
    else:
        x0, x1 = int(max(0, cx0)), int(min(w, cx1))
    escala = LARGURA_UTIL * k / (x1 - x0)
    corte = im.crop((x0, y0, x1, y1))
    corte = corte.resize((LARGURA_UTIL * k, round(corte.size[1] * escala)), Image.LANCZOS)
    cw, ch = corte.size
    mg = MARGEM * k
    saida = Image.new('RGB', (cw + 2 * mg, ch + 2 * mg), (255, 255, 255))
    saida.paste(corte, (mg, mg))
    d = ImageDraw.Draw(saida)
    d.rectangle((mg - 1, mg - 1, mg + cw, mg + ch), outline=CINZA, width=2 * k)
    fonte = _fonte(17 * k)
    raio = RAIO * k

    def ponto(x, y):
        return ((x - x0) * escala + mg, (y - y0) * escala + mg)

    for m in ms:
        lado = m[5]
        px0, py0 = ponto(m[0], m[1])
        px1, py1 = ponto(m[2], m[3])
        d.rounded_rectangle((px0 - 4 * k, py0 - 4 * k, px1 + 4 * k, py1 + 4 * k), radius=8 * k, outline=VERMELHO, width=3 * k)
        meio = min(py0 + raio + 2 * k, (py0 + py1) / 2)
        if lado == 'e':
            cx, cy = px0 - 4 * k - raio - 3 * k, meio
        elif lado == 'd':
            cx, cy = px1 + 4 * k + raio + 3 * k, meio
        elif lado == 'b':
            cx, cy = px0 + 4 * k, py1 + 4 * k + raio + 3 * k
        else:
            cx, cy = px0 + 4 * k, py0 - 4 * k - raio - 3 * k
        d.ellipse((cx - raio, cy - raio, cx + raio, cy + raio), fill=VERMELHO, outline='white', width=2 * k)
        d.text((cx, cy), str(m[4]), fill='white', font=fonte, anchor='mm')
    return saida


def capa(bruta, fator, regiao):
    """Recorte sem marcas, com margem larga de branco, no tamanho da captura (2x)."""
    im = Image.open(bruta).convert('RGB')
    f = fator
    c = im.crop(tuple(int(v * f) for v in regiao))
    m = MARGEM_CAPA * f
    saida = Image.new('RGB', (c.size[0] + 2 * m, c.size[1] + 2 * m), (255, 255, 255))
    saida.paste(c, (m, m))
    return saida


def _papel(rel):
    p = rel.split('/')
    return p[1] if len(p) > 3 and p[0] == 'pt-BR' else None


def mapa_manuais():
    """Para cada imagem final (caminho absoluto): os .md que a citam, em docs/pt-BR."""
    import glob
    import re
    usos = {}
    for md in sorted(glob.glob(os.path.join(RAIZ, 'docs', 'pt-BR', '**', '*.md'), recursive=True)):
        for m in re.finditer(r'!\[[^\]]*\]\(([^)\s]+\.png)\)', open(md, encoding='utf-8').read()):
            alvo = os.path.normpath(os.path.join(os.path.dirname(md), m.group(1)))
            usos.setdefault(alvo, []).append(os.path.relpath(md, RAIZ))
    return usos


def escrever_legendas(caixas):
    """Põe (ou troca) a legenda "Na imagem: (1) ... (2) ..." sob cada imagem citada nos manuais."""
    import glob
    import re
    por_destino = {}
    for n, lista in DESTINOS.items():
        for rel in lista:
            por_destino[os.path.normpath(os.path.join(RAIZ, 'docs', rel))] = n
    alterados = 0
    for md in sorted(glob.glob(os.path.join(RAIZ, 'docs', '**', '*.md'), recursive=True)):
        linhas = open(md, encoding='utf-8').read().split('\n')
        mudou = False
        i = 0
        while i < len(linhas):
            m = re.match(r'^!\[[^\]]*\]\(([^)\s]+\.png)\)\s*$', linhas[i])
            i += 1
            if not m:
                continue
            alvo = os.path.normpath(os.path.join(os.path.dirname(md), m.group(1)))
            nome = por_destino.get(alvo)
            if not nome or nome not in LEGENDAS or not (caixas.get(nome) or (0, []))[1]:
                continue
            nova = '%s %s*' % (PREFIXO_LEGENDA, LEGENDAS[nome])
            if i + 1 < len(linhas) and linhas[i] == '' and linhas[i + 1].startswith(PREFIXO_LEGENDA):
                if linhas[i + 1] != nova:
                    linhas[i + 1] = nova
                    mudou = True
            else:
                linhas[i:i] = ['', nova]
                mudou = True
        if mudou:
            open(md, 'w', encoding='utf-8').write('\n'.join(linhas))
            alterados += 1
            print('legendas em', os.path.relpath(md, RAIZ))
    return alterados


def confere_legendas(caixas, nomes):
    """Cada captura com legenda tem de ter tantas marcas (em `caixas.json`) quantos itens "(n)" a legenda tem.

    Falha também quando faltam marcas, quando as caixas de duas marcas são iguais (uma cobre a outra) ou quando os
    números não vão de 1 até o fim."""
    import re
    erros = []
    for n in nomes:
        leg = LEGENDAS.get(n)
        if not leg:
            continue
        itens = len(re.findall(r'\((\d+)\)', leg))
        marcas = caixas.get(n, (2, []))[1]
        if itens != len(marcas):
            erros.append('%s: legenda com %d itens, %d marcas em caixas.json' % (n, itens, len(marcas)))
        if [m[4] for m in marcas] != list(range(1, len(marcas) + 1)):
            erros.append('%s: números das marcas fora de ordem' % n)
        caixas_iguais = [tuple(m[:4]) for m in marcas]
        if len(set(caixas_iguais)) != len(caixas_iguais):
            erros.append('%s: duas marcas com a mesma caixa' % n)
    return erros


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('entrada', help='pasta com as capturas brutas e o caixas.json')
    ap.add_argument('--conjunto', choices=['manuais', 'pdf', 'capa', 'todos'], default='todos')
    ap.add_argument('--so', action='append', help='refaz só esta captura (pode repetir)')
    ap.add_argument('--pdf-saida', default=PDF_SAIDA, help='pasta do conjunto do PDF (padrão: %(default)s)')
    ap.add_argument('--legendas', action='store_true', help='também escreve as legendas nos manuais (docs/**/*.md)')
    a = ap.parse_args()
    caixas = carregar_caixas(a.entrada)
    nomes = a.so or sorted(DESTINOS)
    faltam = [n for n in nomes if not os.path.exists(os.path.join(a.entrada, n))]
    if faltam:
        sys.exit('faltam capturas em %s: %s' % (a.entrada, ', '.join(faltam)))
    erros = confere_legendas(caixas, nomes)
    if erros:
        sys.exit('legendas e marcas não batem:\n  ' + '\n  '.join(erros))
    fim = {}
    if a.conjunto in ('manuais', 'todos'):
        for n in nomes:
            fator, marcas = caixas.get(n, (2, []))
            img = processar(os.path.join(a.entrada, n), fator, marcas)
            for rel in DESTINOS[n]:
                img.save(os.path.join(RAIZ, 'docs', rel), optimize=True)
            print('manual %-34s -> %dx%d' % (n, img.size[0], img.size[1]))
    if a.conjunto in ('pdf', 'todos'):
        usos = mapa_manuais()
        itens = {}
        for n in nomes:
            fator, marcas = caixas.get(n, (2, []))
            img = processar(os.path.join(a.entrada, n), fator, marcas, k=2)
            dests = DESTINOS[n]
            papeis = [_papel(r) for r in dests if _papel(r)] or ['gestor']
            for papel in dict.fromkeys(papeis):
                rel = next((r for r in dests if _papel(r) == papel), dests[0])
                pasta = os.path.join(a.pdf_saida, papel)
                os.makedirs(pasta, exist_ok=True)
                img.save(os.path.join(pasta, os.path.basename(rel)), optimize=True)
                mds = usos.get(os.path.normpath(os.path.join(RAIZ, 'docs', rel)), [])
                itens.setdefault(papel, []).append((os.path.basename(rel), mds, LEGENDAS.get(n) if marcas else ''))
            print('pdf    %-34s -> %dx%d' % (n, img.size[0], img.size[1]))
        for papel, lista in itens.items():
            with open(os.path.join(a.pdf_saida, papel, 'lista.md'), 'w', encoding='utf-8') as fh:
                fh.write('# Imagens do manual %s para o PDF\n\nCada imagem tem o dobro da largura do manual (%d px) e as marcas numeradas.\n\n'
                         % (papel, LARGURA_UTIL * 2 + 2 * MARGEM * 2))
                for arq, mds, leg in sorted(lista):
                    fh.write('- `%s`\n  - Manual: %s\n  - Legenda: %s\n' % (
                        arq, ', '.join('`%s`' % m for m in mds) or '(nenhum manual cita esta imagem)', leg or '(sem marcas)'))
    if a.conjunto in ('capa', 'todos'):
        pasta = os.path.join(RAIZ, 'docs', 'images', 'capa')
        os.makedirs(pasta, exist_ok=True)
        for n, (saida, regiao) in CAPA.items():
            fator = caixas.get(n, (2, []))[0]
            img = capa(os.path.join(a.entrada, n), fator, regiao)
            img.save(os.path.join(pasta, saida), optimize=True)
            print('capa   %-34s -> %dx%d' % (saida, img.size[0], img.size[1]))
    if a.legendas:
        escrever_legendas(caixas)


if __name__ == '__main__':
    main()
