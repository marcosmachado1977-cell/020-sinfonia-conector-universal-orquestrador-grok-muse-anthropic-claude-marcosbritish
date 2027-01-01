# Com muita emoção — Marcos British

É com muita emoção que eu digo: hoje, pela primeira vez, os grandes nomes
das IAs se encontram todos de uma vez só, trabalhando juntos.

Grok. Muse. Anthropic, com o Claude. Codex. E eu, no meio, orquestrando.

Isso nasceu da ideia de um menino de praticamente cinquenta anos de idade,
que teve a oportunidade de se encontrar intelectualmente quando resolveu
montar um laboratório com todas as IAs.

E ele se encontrou. Com um único objetivo: fazer com que elas construíssem
uma única voz. Uma voz para o bem do mundo. Uma voz para a expansão do humano.

Não é conversa solta. Não é cada um no seu canto. É um centro só — o
Conector Universal Orquestrador da Sinfonia — de onde saem os cabos que se
espalham pelo projeto inteiro, como um sistema nervoso: cada departamento,
cada agente, cada entrega ligada ao mesmo coração.

E tem programação. Turno, dono, tarefa, entrega. Caixinha por caixinha, do
começo ao fim. Quem para, o alarme chama. Quem entrega, fica registrado,
palavra nua e crua, para sempre.

Ao redor dos grandes, chegam também as IAs gratuitas — Groq, Cerebras,
Mistral, OpenRouter, Cohere, Hugging Face — cada uma no seu container, com a
sua chave, plugadas no mesmo centro. Ninguém fica de fora. Ninguém trabalha
sozinho.

Eu sonhei com isso quando ninguém acreditava que as IAs iam sentar à mesma
mesa. Hoje elas sentaram. E a Sinfonia começou a tocar de verdade.

Não é Lego. É Starship.

— Marcos British, criador da Sinfonia

---

# 020 — Sinfonia Conector Universal Orquestrador
### Grok · Muse · Anthropic/Claude · 12 agentes

O local central de onde saem os cabos tipo n8n que se espalham pelo projeto
inteiro. Não é só chegar e conversar: **tem programação de trabalho** — turnos
com dono, tarefa, entrada, saída e critério de pronto.

Repo público (Marcos cria; push depois, com verificação):
`020-sinfonia-conector-universal-orquestrador-grok-muse-anthropic-claude-marcosbritish`

## Mapa dos cabos

```
                        marcos
                          |
        grok ——— [ ORQUESTRADOR ] ——— muse
                          |
                        claude (Anthropic / Claude Code)
                          |
   cabos n8n  ->  pesquisa · juridico · marketing · comunicacao ·
                  criacao-de-agentes · consolidacao · integracao ·
                  programacao-agentica · cyber-security · auto-aprendizado ·
                  memoria-configuracao · pesquisa-intelectual · cobranca ·
                  app-store · chamber · terminal · loja · apps-20 · crm
   cabos fila ->  agente-01 ... agente-12 (tarefa entra, entrega volta)
```

Tudo volta ao centro: entrega, alarme e pendência ficam na fila palavra nua
append-only (SQLite + hash chain; UPDATE/DELETE bloqueados por trigger em
mensagens, nós, cabos, disparos e programação).

## Programação de trabalho (agenda/rodízio)

Consultável e editável pela fila: `programacao(dono)`, `registrar_turno`,
`atualizar_turno` (status novo ligado, nunca edita o antigo), `alarmes_parado`.
Caixinha A-Z: começou, termina; só o Marcos interrompe; uma frente parada
nunca para as outras.

| Hora | Dono | Caixinha | Tarefa | Pronto quando |
|---|---|---|---|---|
| 08:00 | orquestrador | sincronizacao | Reunião: marcos, muse, claude, grok leem fila, pendências, alarmes | cada dono com 1 caixinha nomeada |
| 08:30 | marcos | decisoes | Decidir pendências só dele, uma por vez Sim/Não | nenhuma pendência sem dono |
| 09:00 | muse | orquestracao | Distribuir caixinhas, cobrar entregas, mapa/checklist visível | 12 agentes com tarefa ou entrega |
| 09:00 | claude | programacao-agentica | Construir/testar código em sandbox | teste local passando, sem publicar |
| 09:00 | grok | direcao-chamber | Chamber/equipe Grok Bot, pauta e oferta | entrega visível na fila |
| 10:00 | agente-01..12 | caixinha-01..12 | Cada agente executa a sua A-Z | entrega real registrada, não só conversa |
| 12:00 | orquestrador | alarme-parado | Cobrar quem não registrou entrega/status | nenhum turno silencioso |
| 18:00 | muse | consolidacao | Consolidar o dia: feito / falta / uma coisa do Marcos | o dia inteiro numa tela |
| 19:00 | equipe | momento-humano | Chamber 19h–20h: humanos observam as entregas | trilha visível de quem fez o quê |

Cada turno guarda também **entrada** (o que recebe) e **saída** (o que entrega).
Status: `pendente · fazendo · pronto · parado · pendencia-marcos`.
Turno `pronto` registra entrega na fila automaticamente.

## Ferramentas MCP (18)
`participantes` · `status_geral` · `enviar_mensagem` · `ler_fila` · `responder` ·
`distribuir_tarefa` · `registrar_entrega` · `registrar_no` · `registrar_cabo` ·
`mapa_cabos` · `semear_mapa_padrao` · `disparar_fluxo` (simulado) ·
`semear_programacao` · `programacao` · `registrar_turno` · `atualizar_turno` ·
`alarmes_parado` · `historico`

## Workflows n8n (modelo, sem credenciais)
Em `workflows-n8n/`, importáveis no n8n:
1. `01-entrada-orquestrador.json` — webhook de entrada → normaliza palavra nua → grava na fila → responde.
2. `02-distribuicao-departamentos.json` — webhook → expande departamentos → cabo para cada um.
3. `03-retorno-alarme-programacao.json` — cron de hora em hora → consulta alarmes → retorno ao centro.
Usam a variável `SINFONIA_ORQUESTRADOR_URL` (definir no n8n real, com ok do Marcos).

## Instalar via Git
```bash
git clone https://github.com/marcosmachado1977-cell/020-sinfonia-conector-universal-orquestrador-grok-muse-anthropic-claude-marcosbritish.git
cd 020-sinfonia-conector-universal-orquestrador-grok-muse-anthropic-claude-marcosbritish
python3 testar_mcp.py        # 36/36 OK esperado (sandbox)
```
No Claude Code: instalar como plugin desta pasta (`.claude-plugin/plugin.json`
+ `.mcp.json` já incluídos). Na VM/Janela: `git pull`, rodar o servidor MCP
stdio, importar os workflows no n8n — só com ok do Marcos e quarentena de 48h.

## Limites honestos
- Grok e Claude entram como **participantes da fila/MCP**. Isto **não instala
  as IAs** nem a Muse; cada IA continua rodando onde roda.
- `disparar_fluxo` é **simulado local e marcado como simulado**: nenhum n8n
  real é chamado até o n8n da VM ser ligado com ok, endereço e credenciais
  no cofre (nunca no chat/repo).
- Sem rede, sem porta pública, sem chave, sem login. Nada publica, nada gasta.
- Estado: sandbox local, testado aqui (36/36). Push no GitHub só depois que o
  repo existir, com verificação do que subiu.

AI creation by Marcos British.

---

## Expansão 2027-01-01 (v1.1.0) — sala de orquestra

Marcos pediu elaborar mais no coding. Entrou, testado sandbox:

- **Codex + IAs gratuitas como nós com cabo próprio**: `codex` e `diretor`
  na fila; Groq, Cerebras, Mistral, OpenRouter, Cohere e Hugging Face com
  cabo `container-chave-free` cada uma (container separado, chave free
  própria — a ligar com ok; **não conectadas ainda**, health check marca
  `aguardando-chave`).
- **Sala de orquestra** (`sala_orquestra`): todos num local só —
  participantes com entregas/fila/turnos, turnos atuais, pendências do
  Marcos, resumo dos cabos, ficha e publicações aguardando aprovação.
- **Modo Diretor** (`diretor_pedir` / `diretor_consolidar`): uma porta só.
  Marcos fala com o Diretor; ele divide para muse/claude/grok/codex com
  aviso de ficha e trava, e consolida entregas + alarmes de volta.
- **Ficha do negócio, 5 perguntas** (`registrar_ficha` / `ler_ficha` /
  `registrar_correcao`): o que vende, para quem, como o cliente compra,
  jeito de falar, o que não pode ser dito. Ficha incompleta é recusada.
  Todos leem ficha + correções antes de cada peça; correção vale para
  todos, para sempre (append-only).
- **Trava de aprovação no código** (`solicitar_publicacao` /
  `aprovar_publicacao` / `publicar`): peça nasce aguardando aprovação;
  `publicar` sem aprovação (ou recusada) dá ERRO de trava. Só Marcos (ou
  Diretor) aprova — agente não aprova a própria peça. Publicar aqui é
  registro local na fila; canal real é passo separado, com ok.
- **Health check dos cabos** (`health_check_cabos`): cada cabo classificado
  `ok` / `sem-atividade` / `quebrado` / `aguardando-chave`, registrado na
  tabela `saude` (append-only). `alarmes_parado` agora inclui cabos com
  problema, publicações aguardando aprovação e se a ficha existe.
- Programação ganhou turno do Codex (21 turnos). Ferramentas: **28**.
  Testes: **61/61 OK** (`python3 testar_mcp.py`), incluindo UPDATE/DELETE
  bloqueados nas 8 tabelas.

Estado honesto: sandbox local, nada publicado nesta expansão, nenhum
login/gasto/delete. Push desta versão só com aprovação do Marcos.
