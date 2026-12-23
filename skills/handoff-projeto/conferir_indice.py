"""Confere o handoff.md no formato índice: tamanho, tabela de assuntos e links.

    python -I conferir_indice.py <pasta-do-projeto>
    python -I conferir_indice.py --teste

Código 0 = em ordem. Código 1 = lista o que corrigir. Precisa de Python 3.9 ou mais novo.
"""
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

TETO_INDICE, TETO_README = 8 * 1024, 20 * 1024
CABECALHO = re.compile(r"^\|\s*Assunto\s*\|\s*Abrir quando\s*\|\s*Onde\s*\|", re.M | re.I)
LINK = re.compile(r"\]\((?:<([^>\n]*)>|([^)\s]+))[^)\n]*\)")  # [a](<com espaço.md>) ou [a](caminho.md "título")
COLUNA = re.compile(r"(?<!\\)\|")  # \| é texto da célula, não separa coluna
# o que só existe no template.md ainda em branco; o que está entre crases não conta
MODELO = ("[Projeto]", "[AAAA-MM-DD", "[o que ficou pronto]", "[ponto de retomada]", "[só o que causa", "[Assunto]", "[mexer em X")
# estado vivo, que se reescreve; os links destes arquivos também são conferidos
VIVO = re.compile(r"(^|/)docs/(assuntos/[^/]+|pendencias)\.md$")


class NaoUtf8(Exception):
    pass


def ler(arq):
    try:
        return arq.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise NaoUtf8(f"{arq.name}: não está em UTF-8; salve o arquivo como UTF-8 e confira de novo") from None


def links(arq):
    """Links locais do arquivo, já resolvidos. Os da internet não entram."""
    alvos = [(entre or solto).split("#")[0] for entre, solto in LINK.findall(ler(arq))]
    return [(a, (arq.parent / unquote(a)).resolve()) for a in alvos if a and not re.match(r"\w+:", a)]


def arquivos_vivos(handoff):
    """O handoff e os arquivos de estado que ele aponta, só dentro da pasta dele."""
    base = handoff.parent.resolve()
    try:
        apontados = links(handoff)
    except NaoUtf8:
        return [handoff]  # conferir() é quem avisa
    achados = {a for _, a in apontados
               if a.is_file() and a.is_relative_to(base) and VIVO.search(a.relative_to(base).as_posix())}
    return [handoff, *(handoff.parent / a.relative_to(base) for a in sorted(achados))]


def conferir(pasta):
    try:
        return _conferir(Path(pasta))
    except NaoUtf8 as e:
        return [str(e)]


def _conferir(pasta):
    pend = []
    h, leia = pasta / "handoff.md", pasta / "README.md"
    if not h.exists():
        return ["handoff.md não existe"]
    texto, tam = ler(h), h.stat().st_size
    cabecalho = CABECALHO.search(texto)
    if not cabecalho:
        return ["handoff.md sem a tabela 'Assunto | Abrir quando | Onde' (formato antigo? veja 'Converter' no SKILL.md)"]
    if tam > TETO_INDICE:
        pend.append(f"handoff.md: {tam} B, teto {TETO_INDICE} B: algum assunto precisa sair dele")
    if leia.exists() and leia.stat().st_size > TETO_README:
        pend.append(f"README.md: {leia.stat().st_size} B, teto {TETO_README} B: dividir em docs/")
    sem_crase = re.sub(r"`[^`\n]*`", "", texto)
    sobrou = [m for m in MODELO if re.search(re.escape(m) + r"(?!\()", sem_crase)]
    if sobrou:
        pend.append("handoff.md: o modelo ainda não foi preenchido: " + ", ".join(sobrou))
    parou = re.search(r"^## Onde paramos[^\n]*\n(.*?)(?=^## |^\||\Z)", texto, re.M | re.S)
    if not parou:
        pend.append("handoff.md: falta a seção '## Onde paramos'")
    elif len([x for x in parou.group(1).splitlines() if x.strip()]) > 3:
        pend.append("handoff.md: 'Onde paramos' passou de 3 linhas")
    for linha in texto[cabecalho.start():].splitlines()[2:]:
        if not linha.startswith("|"):
            break
        corpo = linha.strip().removeprefix("|")
        if corpo.endswith("|") and not corpo.endswith("\\|"):
            corpo = corpo[:-1]
        celulas = [c.strip() for c in COLUNA.split(corpo)]
        if len(celulas) != 3 or not all(celulas):
            pend.append(f"handoff.md: linha da tabela sem as três colunas: {linha[:80]}")
    for arq in arquivos_vivos(h):
        for alvo, destino in links(arq):
            if not destino.exists():
                pend.append(f"{arq.relative_to(pasta).as_posix()}: link para o vazio: {alvo}")
    if (pasta / "handoff_historico.md").exists():
        pend.append("handoff_historico.md ainda existe: no formato índice o passado fica em docs/historico/AAAA-MM.md")
    orfaos = set((pasta / "docs" / "assuntos").glob("*.md")) - set(arquivos_vivos(h))
    pend += [f"docs/assuntos/{o.name}: não está no índice" for o in sorted(orfaos)]
    return pend


def teste():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "docs" / "assuntos").mkdir(parents=True)
        (p / "docs" / "assuntos" / "a.md").write_text("texto", encoding="utf-8")
        cab = "## Onde paramos\num\n\n| Assunto | Abrir quando | Onde |\n|---|---|---|\n"
        h = p / "handoff.md"
        h.write_text(cab + "| A | mexer em A | [a](docs/assuntos/a.md) |\n| W | x | [w](https://x.y/z) |\n", encoding="utf-8")
        assert conferir(p) == [], conferir(p)
        h.write_text(cab + "| A |  | [a](docs/assuntos/b.md) |\n" + "x" * 9000, encoding="utf-8")
        r = " ".join(conferir(p))
        for trecho in ("teto 8192", "três colunas", "vazio: docs/assuntos/b.md", "a.md: não está no índice"):
            assert trecho in r, (trecho, r)
        h.write_text("# Handoff\n## 7. Histórico\n", encoding="utf-8")
        assert "formato antigo" in conferir(p)[0]
        ok = "## Onde paramos\num\n\n| Assunto | Abrir quando | Onde |\n|---|---|---|\n"
        (p / "docs" / "assuntos" / "com espaço.md").write_text("texto", encoding="utf-8")
        for alvo in ("<docs/assuntos/com espaço.md>", "docs/assuntos/com%20espa%C3%A7o.md", "docs/assuntos/com%20espa%C3%A7o.md#parte"):
            h.write_text(ok + f"| A | x | [a](docs/assuntos/a.md) |\n| E | rodar a \\| b | [e]({alvo}) |\n", encoding="utf-8")
            assert conferir(p) == [], (alvo, conferir(p))
        h.write_text(ok + "| [Assunto] | [mexer em X] | `docs/assuntos/<assunto>.md` |\n", encoding="utf-8")
        assert "modelo ainda não foi preenchido" in " ".join(conferir(p))
        h.write_text(ok + "\nVer [Projeto](docs/assuntos/meu%20assunto.md)\n", encoding="utf-8")
        assert "modelo ainda" not in " ".join(conferir(p)), "link chamado Projeto não é modelo"
        h.write_bytes("# Ação\n".encode("latin-1"))
        assert "não está em UTF-8" in conferir(p)[0] and arquivos_vivos(h) == [h]
    print("ok: índice certo passa; grande, sem coluna, link vazio, assunto solto e formato antigo são acusados; link com espaço e \\| passam; modelo em branco e não UTF-8 também acusados")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--teste"]:
        teste()
        sys.exit(0)
    pendencias = conferir(sys.argv[1] if len(sys.argv) > 1 else ".")
    print(*(pendencias or ["Índice em ordem."]), sep="\n")
    sys.exit(1 if pendencias else 0)
