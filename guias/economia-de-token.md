# Economia de token no Claude Code: o que eu uso na minha máquina

Três hábitos que fazem o Claude Code gastar menos token (token é o pedaço de texto que a IA cobra
e que enche a conversa) sem perder qualidade. Os números são da minha máquina, medidos em
14/12/2026, com a estimativa de 4 caracteres por token.

---

## 1. Graphify: o Claude consulta o mapa do código em vez de ler os arquivos

**O que é:** o [Graphify](https://pypi.org/project/graphifyy/) lê o seu projeto uma vez e monta um grafo
(mapa) de funções, arquivos e ligações. A extração é local, sem custo de API. Depois, em vez de abrir
dezenas de arquivos, o Claude pergunta ao grafo e abre só o trecho que ele apontar.

**Meu número:** na minha fábrica de sites, a pergunta "onde o frete é calculado e cobrado no checkout"
respondida pelo grafo devolveu cerca de **6,7 mil caracteres** (o próprio Graphify limita a resposta a
cerca de 2 mil tokens). Sem o grafo, o caminho seria vasculhar os **51 arquivos** que citam "frete":
cerca de **1,27 milhão de caracteres**.

**Passo a passo:**

```powershell
cd C:\caminho\do\seu\projeto
python -m pip install graphifyy
graphify update .
graphify query "onde fica a regra X"
```

Para o grafo se atualizar sozinho a cada commit: `graphify hook install`.

Depois, coloque esta regra no seu `CLAUDE.md` para o Claude usar o grafo sozinho:

```markdown
## Graphify
Se o projeto tiver graphify-out/graph.json, rode `graphify query "<pergunta>"` antes de qualquer
busca ampla no código, e abra só os arquivos e linhas que o grafo indicar.
```

---

## 2. Handoff curto + histórico separado

**O que é:** um arquivo `handoff.md` na raiz do projeto guarda o estado vivo (o que está feito, o que
falta, o que não tentar de novo). O Claude lê esse arquivo no começo de cada sessão em vez de
redescobrir o projeto. O que já foi concluído sai do handoff e vai para o `handoff_historico.md`, que
o Claude só abre quando precisa.

**Meu número:** na fábrica de sites, o handoff tem **6,5 KB** e o histórico, **58,4 KB**. A cada sessão o
Claude lê só os 6,5 KB, cerca de **10% de tudo o que já foi registrado**.

**Passo a passo:**

1. Instale a skill [handoff-projeto](../skills/handoff-projeto/INSTALAR.md) deste repositório.
2. No seu `CLAUDE.md`, acrescente: `Se existir ./handoff.md na raiz, leia antes de começar qualquer tarefa.`
3. No fim de cada sessão, peça: "atualiza o handoff".
4. **Limpeza:** quando o handoff passar de uns 15 KB, peça: "limpa o handoff: move o que já foi concluído
   para o handoff_historico.md, sem apagar nada". O que está aberto fica; o que fechou vai para o histórico.

---

## 3. Varredura pesada em um agente separado, com modelo mais barato

**O que é:** quando a tarefa é ler muita coisa (dezenas de arquivos, páginas, posts), mande um subagente
fazer. Ele lê tudo no contexto dele e devolve só o resumo. A conversa principal não enche, e o subagente
pode rodar em um modelo mais barato.

**Meu número:** um agente com o Sonnet leu **40 posts salvos** do meu Instagram e gastou cerca de
**121 mil tokens** no contexto dele. Para a conversa principal voltou só o relatório, com **menos de
4 mil caracteres**.

**Passo a passo:** peça ao Claude Code em português, por exemplo:

```text
Usa um subagente com o modelo Sonnet para ler todos os arquivos da pasta X e me devolve só um
resumo de até 300 palavras.
```

---

Material do post do Instagram [@douglasg.castro](https://www.instagram.com/douglasg.castro/).
