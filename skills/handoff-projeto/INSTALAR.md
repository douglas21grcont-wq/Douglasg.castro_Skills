# Instalar a skill "handoff-projeto"

Skills são pastas que o Claude Code carrega sozinho quando o assunto aparece.
Esta mantém um `handoff.md` curto na raiz do seu projeto (um índice: onde paramos e qual
arquivo abrir) e um arquivo por assunto em `docs/`, para a próxima sessão (ou a próxima
máquina) retomar sem se perder e sem ler tudo.

## Claude Code (terminal / VS Code)

1. Baixe a pasta `handoff-projeto/` **inteira**: `SKILL.md`, `template.md`,
   `conferir_indice.py` e `conferir_remocao.py`.
2. Mova para a pasta de skills do seu usuário:
   - **Windows:** `%USERPROFILE%\.claude\skills\handoff-projeto\`
   - **macOS / Linux:** `~/.claude/skills/handoff-projeto/`
3. **Recomendado: leitura automática no início da sessão.**
   Abra o seu `CLAUDE.md` global (`~/.claude/CLAUDE.md`; crie se não existir) e
   adicione a linha:
   ```
   Se existir ./handoff.md na raiz, leia antes de começar qualquer tarefa.
   ```
   Sem essa linha a skill ainda funciona, mas só quando você pedir
   ("lê o handoff", "onde paramos").
4. Feche e reabra o Claude Code.
5. **Teste:**
   - No fim de uma sessão, em um projeto qualquer: `gera o handoff`.
   - Na sessão seguinte: `onde paramos?`

Os dois scripts conferem o resultado (Python 3.9 ou mais novo; o `conferir_remocao.py`
também precisa de git). Sem Python a skill funciona, só sem a conferência automática.

## Já usava a versão antiga (um arquivo só, com seções de 1 a 7)?

Substitua a pasta da skill pela nova. Seus arquivos continuam valendo. Quando quiser,
peça `converte o handoff`: o original inteiro é guardado em `docs/historico/` antes de
qualquer mudança.

## Instalar como plugin (alternativa)

```
/plugin marketplace add douglas21grcont-wq/Douglasg.castro_Skills
/plugin install douglasg-castro-skills
```

## claude.ai (sem terminal)

Configurações → Habilidades → nova habilidade → cole o conteúdo do `SKILL.md`.
O `template.md` você cola junto, no fim, como referência do formato. Os scripts não se
aplicam: a conferência é à mão.

## Como funciona, em uma frase

Toda sessão nova lê o índice e abre só o assunto do pedido; toda sessão que fecha
atualiza o assunto, e o que ficou velho vai para o histórico, sem ser apagado.
