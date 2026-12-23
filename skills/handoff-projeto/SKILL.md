---
name: handoff-projeto
description: >
  Passagem de bastão entre sessões de IA dentro de um mesmo projeto: um handoff.md curto
  na raiz, que é um índice (onde paramos, cuidados e link de cada assunto), e um arquivo
  por assunto dentro do projeto. Use quando você disser "gera handoff",
  "atualiza o handoff", "fecha a sessão", "passa o bastão", "documenta o estado",
  "onde paramos", "retoma o projeto", "lê o handoff", "me põe em contexto",
  "limpa o handoff", "converte o handoff", pedir para registrar o que NÃO tentar de novo,
  ou perguntar "já não tínhamos resolvido isso?". Funciona em qualquer projeto.
---

# Handoff de Projeto

O `handoff.md` é um **índice**: diz onde paramos e qual arquivo abrir. O detalhe mora dentro do projeto, um arquivo
por assunto, versionado junto com o código. A sessão seguinte, inclusive em outra máquina, lê um arquivo pequeno e
abre só o que o pedido precisa.

Não confundir com a memória do Claude Code: memória = fatos que valem em todo projeto; handoff = estado de **um** projeto.

**Projeto com o formato antigo** (seções numeradas de 1 a 7, sem a tabela de assuntos): converter só quando a pessoa
pedir (ver "Converter o formato antigo"). Enquanto isso, atualizar como está:
- Ler o arquivo inteiro; retomar pela seção 5, conferindo a proposta contra a 4.
- No fim, reescrever as seções 1, 2, 3, 5 e 6 com o estado de agora.
- As seções 4 (O que NÃO fazer) e 7 (Histórico de sessões) só crescem: entrada nova com data, nunca apagar.

## O que vai em cada lugar

| Conteúdo | Onde |
|---|---|
| Onde paramos (até 3 linhas), cuidados graves (uma linha cada), tabela de assuntos | `handoff.md` |
| Como o assunto está hoje, decisões vigentes, o que falta nele, o que já falhou nele | `docs/assuntos/<assunto>.md` |
| O que falta e não é de um assunto só | `docs/pendencias.md` |
| Regra permanente do projeto | `CLAUDE.md` do projeto |
| O que ficou velho e a linha de cada sessão | `docs/historico/AAAA-MM.md` |

Regras:
- `handoff.md` até **8 KB** (o esperado é 2 a 3); `README.md` até 20 KB. Passou, algum assunto precisa sair.
- Tabela sempre `| Assunto | Abrir quando | Onde |`, com "Abrir quando" preenchido: só o nome faz a sessão abrir tudo.
- Quebrar por assunto, nunca em "parte 1 e 2". Um nível de link só: um assunto não exige abrir outro para fazer sentido.
- Mover, nunca copiar: cada fato em um lugar só.
- Assunto se **reescreve**, não se empilha. Diário de sessão não entra nele.
- Datas absolutas (`AAAA-MM-DD`). Nunca senha, token, chave ou dado pessoal de cliente.
- Repositório público: tudo isso fica visível. O que é interno não entra.
- Projeto dividido em partes (monorepo): cada parte pode ter o próprio `<parte>/docs/assuntos/`, ligado no índice.

## Onde fica

`handoff.md` fica **na raiz da pasta onde o Claude Code foi aberto**, para a linha do `CLAUDE.md` (ver `INSTALAR.md`)
encontrá-lo sozinho. Antes de criar, procure um handoff já existente: um projeto tem um só. Se a pasta não for um
repositório git, avise que o arquivo não é versionado.

## Primeira vez em um projeto

**Segurança de publicação.** Se o repositório publica a raiz (site, servidor):

- Conferir `.github/workflows/*.yml`, `.deployignore` ou o script de rsync/ssh/ftp.
- Conferir antes **qual pasta é publicada**: há sites publicados a partir de `docs/`, e excluir a pasta inteira os
  derruba.
- Excluir só `handoff.md`, `docs/assuntos/`, `docs/pendencias.md` e `docs/historico/`, e avisar antes do próximo push.
- Nunca resolver com `.gitignore`: quebraria a sincronização entre máquinas.
- Depois da primeira publicação, conferir que esses arquivos não abrem pela internet.

Antes de escrever, ler o que dá para saber sem perguntar: `git log --oneline -20`, `git status`, a branch atual e a
stack (`package.json`, `requirements.txt`, `pyproject.toml`, `composer.json`, `go.mod`).

Depois, copiar `template.md` (desta pasta) para `handoff.md` na raiz, preencher e criar `docs/pendencias.md`.

## Início de sessão: ler e retomar

1. Ler o `handoff.md` inteiro.
2. Pela coluna "Abrir quando", abrir **só** o arquivo do assunto do pedido. Nenhum casa: `docs/pendencias.md` se a
   pergunta for "o que falta"; senão, nenhum. Não ler `docs/historico/`.
3. Responder a partir dali: onde paramos, próximo passo e o que não repetir.
4. Se o arquivo citar função, arquivo ou opção, conferir se ainda existe. Se contradisser o código, vale o código.
5. Se o `git log` tiver commits que o handoff não conhece, avisar e atualizar antes de seguir.

## Fim de sessão: guardar no mesmo lugar

1. **Assunto tocado:** reescrever no arquivo dele o que mudou (estado, decisão com o motivo, o que falta, o que
   falhou e por quê). Assunto novo com conteúdo: arquivo novo e linha na tabela. Assunto pequeno: uma linha em
   `docs/pendencias.md`.
2. **`handoff.md`:** só "Onde paramos", e a tabela se mudou o nome ou o lugar de um assunto.
3. **O que saiu por estar velho** vai, sem edição, para o topo de `docs/historico/AAAA-MM.md`, com o título
   `## AAAA-MM-DD · <assunto>`. Ali também entra a linha da sessão: `AAAA-MM-DD · máquina · o que foi feito · onde parou`.
4. **Conferir antes de dizer que terminou** (os scripts ficam na pasta desta skill; em macOS/Linux use `python3`):

   ```
   python -I <pasta-da-skill>/conferir_indice.py <pasta-do-projeto>
   ```

   Se saiu texto do handoff, rodar também `conferir_remocao.py <pasta-do-projeto>` (precisa de git): 0 linhas "FALTA",
   e cada linha listada em "REVISAR" conferida uma a uma.
   Sem os scripts, conferir à mão: tamanho, três colunas preenchidas, links que abrem.
5. **Não commitar sozinho.** Avisar que os arquivos estão prontos; handoff, assuntos e histórico sobem juntos.

## Limpeza: quando o índice ou um assunto incha

Não há rotação por data. Índice acima de 8 KB: algum detalhe subiu para ele; levar ao assunto. Assunto acima de uns
12 KB: ou guarda diário (vai para `docs/historico/`) ou são dois assuntos (dividir pelo "abrir quando"). Propor antes
de gravar quando o corte for além de um status velho. Regra permanente e erro que não pode voltar nunca ficam só no
histórico.

## Converter o formato antigo (sem perder nada)

Só quando a pessoa pedir, com o projeto sem alteração pendente.

1. **Guardar o original inteiro primeiro:** copiar `handoff.md` (e `handoff_historico.md`, se existir), sem editar, para
   `docs/historico/AAAA-MM.md`, cada um com o seu título.
2. **Separar cada trecho do antigo:**

   | Seção antiga | Vai para |
   |---|---|
   | 1. Escopo e 2. Arquitetura | `README.md` ou o arquivo do assunto |
   | 3. Estado atual | o arquivo de cada assunto |
   | 4. O que NÃO fazer | o assunto de cada item; o que vale para tudo, `CLAUDE.md` do projeto |
   | 5. Próximos passos | "Onde paramos" (o primeiro) e `docs/pendencias.md` |
   | 6. Diretrizes e restrições | `CLAUDE.md` do projeto; as graves também em "Cuidados" |
   | 7. Histórico de sessões | já está em `docs/historico/` pelo passo 1 |

3. **Conferir cada pendência** no código e nos commits antes de levar: pendência velha é o mais comum. Sem prova, marcar
   "a confirmar", nunca "feito".
4. **Montar o índice** pelo `template.md` e apagar o `handoff_historico.md` só depois de ele estar inteiro em
   `docs/historico/`.
5. **Provar:** `conferir_indice.py`, e `conferir_remocao.py` antes de qualquer commit (e de novo com
   `--arquivo handoff_historico.md`, se ele existia). Eles provam que o texto não sumiu, não que ele continua vivo:
   percorrer as antigas seções 4, 5 e 6 item por item e mostrar onde cada um está agora.
6. Mostrar o antes e depois. O commit é da pessoa.

## Consulta ao histórico

`docs/historico/` só se abre sob demanda: "já não tínhamos resolvido isso?", "por que decidimos X?", "o que tentamos
antes?". Buscar por trecho (`grep`), nunca abrir inteiro; procurar também no `git log --grep`. Achou: dizer o que foi
decidido, quando e por quê. Não achou: dizer que não há registro e perguntar, em vez de afirmar.

## Restrições

- Nada sai do handoff ou de um assunto sem estar em `docs/historico/`.
- Um `handoff.md` por projeto. Não duplicar o que já está no `CLAUDE.md`, na memória ou no `git log`.
