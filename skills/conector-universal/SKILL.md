---
name: conector-universal-orquestrador
description: Centro Sinfonia de onde saem os cabos tipo n8n. Use para orquestrar marcos, muse, claude (Anthropic), grok e os 12 agentes, consultar a programação de trabalho, o mapa de cabos e registrar entregas.
---

# Conector Universal Orquestrador — Sinfonia 020

Não é só conversa: tem programação. Cada turno tem dono, tarefa, entrada,
saída e critério de pronto. Caixinha A-Z: começou, termina; só o Marcos
interrompe; uma frente parada nunca para as outras.

## Regras da casa
- Palavra nua append-only: nada se edita, nada se apaga. Correção = registro novo ligado.
- Mensagem de agente sempre marcada como agente, nunca fingindo ser o Marcos.
- Nada publica, nada gasta, nenhum login sem ok do Marcos.
- Fluxo n8n aqui é simulado e marcado como simulado até o n8n real ser ligado com ok.

## Ferramentas MCP (sinfonia-orquestrador)
- `participantes`, `status_geral`, `historico`
- `enviar_mensagem`, `ler_fila`, `responder`, `distribuir_tarefa`, `registrar_entrega`
- `semear_mapa_padrao`, `registrar_no`, `registrar_cabo`, `mapa_cabos`, `disparar_fluxo` (simulado)
- `semear_programacao`, `programacao(dono)`, `registrar_turno`, `atualizar_turno`, `alarmes_parado`

AI creation by Marcos British.
