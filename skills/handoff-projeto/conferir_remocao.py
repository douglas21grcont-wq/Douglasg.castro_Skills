"""Confere que NADA saiu do handoff.md sem cópia no histórico (docs/historico/*.md, docs/**/*.md ou handoff_historico.md).

    python -I conferir_remocao.py <pasta-do-projeto> [--base HEAD] [--arquivo README.md]

--arquivo confere outro texto que foi dividido (README, ESTRUTURA, handoff_historico.md, mesmo já apagado).

Saída: 0 ok · 1 texto perdido ou handoff.md apagado · 2 não deu para comparar · 3 nada a comparar ·
4 linha que mudou de texto e não tem cópia da versão antiga (revisar uma a uma).
--teste prova os casos em pasta temporária.

Compara o handoff.md de agora com o da versão --base (padrão HEAD, o último commit) e olha cada linha
que sumiu:
  - COBERTA: existe, igual, em um dos destinos;
  - EDITADA NO LUGAR: o começo da linha (40 caracteres) continua no handoff atual (só se trocou uma frase,
    por exemplo um status velho) — listada para você ver, não bloqueia;
  - FALTA: não está no histórico nem no handoff -> o texto foi perdido. Sai com código 1.

Se a limpeza já foi commitada, HEAD não serve: use --base <commit anterior> (o script avisa e sai com 3).
Rodar DEPOIS de qualquer limpeza ou reescrita do handoff e ANTES de dizer que terminou. Se o handoff
tem alteração sem commit, --base HEAD é a única referência do que existia antes: não commitar no meio.
"""
import contextlib
import io
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def linhas(texto):
    return [l.rstrip() for l in texto.replace("\r\n", "\n").split("\n")]


def main(args):
    args = list(args)
    valores = {"--base": "HEAD", "--arquivo": "handoff.md"}
    for opcao in valores:
        if opcao in args:
            i = args.index(opcao)
            if i + 1 >= len(args) or args[i + 1].startswith("--"):
                print(f"{opcao} precisa de um valor, por exemplo: {opcao} " + ("HEAD~1" if opcao == "--base" else "README.md"))
                return 2
            valores[opcao] = args[i + 1]
            del args[i:i + 2]
    base, nome = valores["--base"], valores["--arquivo"]
    pasta = Path(args[0] if args else ".").resolve()
    atual = pasta / nome
    destinos = [d for d in (pasta / "handoff_historico.md", *(pasta / "historico").glob("*.md"), *(pasta / "docs").rglob("*.md"))
                if d.exists() and d != atual]

    if nome == "handoff.md" and not atual.is_file():
        print("FALTA: o handoff.md não existe mais. Recupere pelo git ou recrie o índice antes de conferir.")
        return 1

    antes = subprocess.run(["git", "show", f"{base}:./{nome}"], cwd=pasta, capture_output=True)
    if antes.returncode != 0:
        print(f"Não consegui ler o {nome} da versão", base, "- sem commit anterior não há o que comparar.")
        return 2
    try:
        antigas = linhas(antes.stdout.decode("utf-8-sig"))
        novas = linhas(atual.read_text(encoding="utf-8-sig")) if atual.exists() else []
    except UnicodeDecodeError:
        print(f"O {nome} (o de agora ou o da versão {base}) não está em UTF-8: salve como UTF-8 para poder comparar.")
        return 2
    hist = set()
    for d in destinos:
        try:
            texto = d.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            print(f"AVISO: {d.relative_to(pasta).as_posix()} não está em UTF-8; linha com acento pode aparecer como FALTA.")
            texto = d.read_text(encoding="utf-8", errors="replace")
        hist.update(linhas(texto))

    conjunto_novo = set(novas)
    sumiram = [l for l in antigas if l.strip() and l not in conjunto_novo]
    cobertas, editadas, faltam = [], [], []
    for l in sumiram:
        if l in hist:
            cobertas.append(l)
        elif any(n.startswith(l[:40]) for n in novas if len(l) >= 40):
            editadas.append(l)
        else:
            faltam.append(l)

    if base == "HEAD" and antigas == novas:
        print(f"ATENÇÃO: o {nome} é igual ao do último commit (HEAD), então não há o que comparar.")
        print("Se a limpeza JÁ foi commitada, rode de novo com --base <commit de antes da limpeza>")
        print("(ache com: git log --oneline -- <arquivo>). Não vale dizer 'ok' sem comparar.")
        return 3

    print(f"{len(sumiram)} linha(s) saíram do {nome} em relação a {base}:")
    print(f"  {len(cobertas)} coberta(s) no histórico | {len(editadas)} editada(s) no lugar | {len(faltam)} SEM CÓPIA")
    for l in editadas:
        print("  mudou, antes:", l)
        print("         agora:", next(n for n in novas if n.startswith(l[:40])))
    for l in faltam:
        print("  FALTA:", l[:100])
    if faltam:
        print("\nCopie essas linhas, sem edição, para docs/historico/AAAA-MM.md (formato antigo: no topo do handoff_historico.md).")
        return 1
    if editadas:
        print(f"\nREVISAR: {len(editadas)} linha(s) mudaram de texto e a versão antiga não está no histórico. Confira uma a uma;")
        print("se o sentido mudou, copie a antiga para docs/historico/AAAA-MM.md.")
        return 4
    print("\nOk: nada se perdeu.")
    return 0


def teste():
    regra = "- Nunca apagar a pasta de dados do cliente sem "
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        h = p / "handoff.md"

        def git(*a):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a],
                           cwd=p, check=True, capture_output=True)

        def roda(*a):
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main([str(p), *a])
            return codigo, saida.getvalue()

        git("init", "-q")
        h.write_text(regra + "cópia conferida\n", encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "a")
        assert roda()[0] == 3
        for args in (("--base",), ("--arquivo",), ("--base", "--arquivo", "x")):
            codigo, texto = roda(*args)
            assert codigo == 2 and "precisa de um valor" in texto, (args, texto)
        h.write_text(regra + "avisar\n", encoding="utf-8")
        codigo, texto = roda()
        assert codigo == 4 and "REVISAR" in texto and "cópia conferida" in texto and "nada se perdeu" not in texto, texto
        (p / "docs").mkdir()
        (p / "docs" / "h.md").write_text(regra + "cópia conferida\n", encoding="utf-8")
        assert roda()[0] == 0
        h.write_bytes("Ação\n".encode("latin-1"))
        codigo, texto = roda()
        assert codigo == 2 and "UTF-8" in texto, texto
        h.unlink()
        codigo, texto = roda()
        assert codigo == 1 and "não existe mais" in texto, texto
    print("ok: sem valor, linha reescrita, não UTF-8 e handoff apagado são acusados; cópia no histórico passa")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        teste()
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
