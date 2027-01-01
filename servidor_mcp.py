#!/usr/bin/env python3
"""020 Sinfonia Conector Universal Orquestrador — Grok, Muse, Anthropic/Claude.
O local central de onde saem os cabos tipo n8n que se espalham pelo projeto inteiro.
MCP stdio, stdlib Python, sem porta, sem chave, sem login, sem rede.
Palavra nua append-only: SQLite + hash chain; UPDATE/DELETE bloqueados por trigger
em mensagens, nos, cabos e disparos. Disparo de fluxo aqui e SIMULADO local e
marcado como simulado — nenhum n8n real e chamado, nada publica, nada gasta.
Grok e Claude entram como participantes da fila/MCP; isto nao instala as IAs."""
import sys, os, json, sqlite3, hashlib, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("CONECTOR_UNIVERSAL_DB", os.path.join(BASE, "fila.db"))

EQUIPE = [
    {"numero": "01", "cargo": "Diretor de Orquestra", "persona": "O Maestro", "time": "Grok Bot"},
    {"numero": "02", "cargo": "Vigia de Mercado", "persona": "Olho Vivo", "time": "Grok Bot"},
    {"numero": "03", "cargo": "Arquiteto de Oferta", "persona": "O Construtor de Preco", "time": "Grok Bot"},
    {"numero": "04", "cargo": "Voz da Marca", "persona": "Sofia", "time": "Grok Bot"},
    {"numero": "05", "cargo": "Designer de Carrossel", "persona": "O Olho Azul-Dourado", "time": "Codex"},
    {"numero": "06", "cargo": "Cineasta Curto", "persona": "Corte Seco", "time": "Codex"},
    {"numero": "07", "cargo": "Animador", "persona": "Movimento", "time": "Codex"},
    {"numero": "08", "cargo": "Social Sinfonia", "persona": "A Agenda Viva", "time": "Codex"},
    {"numero": "09", "cargo": "Construtor de Pagina", "persona": "Plug and Play", "time": "Claude Code"},
    {"numero": "10", "cargo": "Engenheiro de Ligacao", "persona": "O Conector", "time": "Claude Code"},
    {"numero": "11", "cargo": "Midia Paga", "persona": "O Calculista", "time": "Claude Code"},
    {"numero": "12", "cargo": "Fechador Comercial", "persona": "A Voz que Fecha", "time": "Claude Code"},
]
PARTICIPANTES = (["marcos", "muse", "claude", "grok", "equipe", "orquestrador"]
                 + ["agente-" + a["numero"] for a in EQUIPE])

DEPARTAMENTOS = ["pesquisa", "juridico", "marketing", "comunicacao", "criacao-de-agentes",
                 "consolidacao", "integracao", "programacao-agentica", "cyber-security",
                 "auto-aprendizado", "memoria-configuracao", "pesquisa-intelectual",
                 "cobranca", "app-store", "chamber", "terminal", "loja", "apps-20", "crm"]

TABELAS = {
 "mensagens": "id INTEGER PRIMARY KEY AUTOINCREMENT, criado_em TEXT, de TEXT, para TEXT, tipo TEXT, texto TEXT, responde_a INTEGER, hash_anterior TEXT, hash TEXT",
 "nos": "id INTEGER PRIMARY KEY AUTOINCREMENT, criado_em TEXT, nome TEXT, tipo TEXT, descricao TEXT, hash_anterior TEXT, hash TEXT",
 "cabos": "id INTEGER PRIMARY KEY AUTOINCREMENT, criado_em TEXT, de_no TEXT, para_no TEXT, tipo TEXT, descricao TEXT, hash_anterior TEXT, hash TEXT",
 "disparos": "id INTEGER PRIMARY KEY AUTOINCREMENT, criado_em TEXT, fluxo TEXT, de TEXT, carga TEXT, resultado TEXT, simulado INTEGER, hash_anterior TEXT, hash TEXT",
 "programacao": "id INTEGER PRIMARY KEY AUTOINCREMENT, criado_em TEXT, tipo TEXT, ref_id INTEGER, horario TEXT, dono TEXT, caixinha TEXT, tarefa TEXT, entrada TEXT, saida TEXT, criterio_pronto TEXT, status TEXT, hash_anterior TEXT, hash TEXT",
}

# Programacao de trabalho: nao e so conversa. Cada turno tem dono, tarefa,
# entrada, saida e criterio de pronto. Caixinha A-Z: comecou, termina; so
# Marcos interrompe; uma frente parada nao para as outras.
PROGRAMACAO_PADRAO = [
 ("08:00", "orquestrador", "sincronizacao", "Reuniao de sincronizacao: marcos, muse, claude, grok leem fila, pendencias e alarmes",
  "historico + pendencias da vespera", "lista do dia, uma caixinha por dono", "cada dono com 1 caixinha nomeada"),
 ("08:30", "marcos", "decisoes", "Decidir pendencias que so o Marcos decide (uma por vez, Sim/Nao)",
  "pendencias numeradas", "decisao registrada na fila", "nenhuma pendencia sem dono"),
 ("09:00", "muse", "orquestracao", "Distribuir caixinhas, cobrar entregas, manter mapa de cabos e checklist visivel",
  "decisoes do marcos", "tarefas distribuidas na fila", "12 agentes com tarefa ou entrega"),
 ("09:00", "claude", "programacao-agentica", "Construir/testar codigo da caixinha do dia em sandbox (Anthropic/Claude Code)",
  "tarefa + criterio de pronto", "codigo testado + entrega registrada", "teste local passando, sem publicar"),
 ("09:00", "grok", "direcao-chamber", "Dirigir Chamber/equipe Grok Bot, pauta e oferta do dia",
  "tarefa + criterio de pronto", "pauta/oferta registradas", "entrega visivel na fila"),
] + [
 ("10:00", "agente-%02d" % (i + 1), "caixinha-%02d" % (i + 1),
  a["cargo"] + " (" + a["persona"] + "): executar a caixinha do dia A-Z",
  "tarefa da sincronizacao", "entrega registrada com arquivo/resultado",
  "entrega real visivel, nao so conversa")
 for i, a in enumerate(EQUIPE)
] + [
 ("12:00", "orquestrador", "alarme-parado", "Alarme de parado: quem nao registrou entrega nem status recebe cobranca na fila",
  "status da programacao", "alarmes registrados", "nenhum turno silencioso"),
 ("18:00", "muse", "consolidacao", "Consolidar entregas do dia, atualizar pendencias e preparar sincronizacao seguinte",
  "entregas do dia", "resumo feito/falta/uma-coisa-do-marcos", "Marcos ve o dia inteiro numa tela"),
 ("19:00", "equipe", "momento-humano", "Momento humano Chamber 19h-20h: humanos observam, agentes mostram entregas",
  "entregas consolidadas", "registro do momento humano", "trilha visivel de quem fez o que"),
]

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    for t, cols in TABELAS.items():
        c.execute(f"CREATE TABLE IF NOT EXISTS {t}({cols})")
        c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_sem_update BEFORE UPDATE ON {t} BEGIN SELECT RAISE(ABORT,'palavra nua: update proibido'); END")
        c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_sem_delete BEFORE DELETE ON {t} BEGIN SELECT RAISE(ABORT,'palavra nua: delete proibido'); END")
    c.commit(); return c

def _inserir(tabela, campos):
    c = db()
    r = c.execute(f"SELECT hash FROM {tabela} ORDER BY id DESC LIMIT 1").fetchone()
    ant = r["hash"] if r else "GENESIS"
    agora = datetime.datetime.now(datetime.timezone.utc).isoformat()
    corpo = "|".join([ant, agora] + [str(campos[k]) for k in campos])
    h = hashlib.sha256(corpo.encode()).hexdigest()
    cols = ["criado_em"] + list(campos) + ["hash_anterior", "hash"]
    vals = [agora] + list(campos.values()) + [ant, h]
    cur = c.execute(f"INSERT INTO {tabela}({','.join(cols)}) VALUES({','.join('?'*len(cols))})", vals)
    c.commit()
    return {"id": cur.lastrowid, "criado_em": agora, **campos, "hash": h}

def linhas(q, args=()):
    c = db(); return [dict(r) for r in c.execute(q, args).fetchall()]

def gravar(de, para, texto, tipo="mensagem", responde_a=None):
    if de not in PARTICIPANTES: raise ValueError("participante desconhecido (de): " + str(de))
    if para not in PARTICIPANTES: raise ValueError("participante desconhecido (para): " + str(para))
    return _inserir("mensagens", {"de": de, "para": para, "tipo": tipo, "texto": texto, "responde_a": responde_a})

def mapa_cabos():
    return {"centro": "orquestrador", "nos": linhas("SELECT * FROM nos ORDER BY id"),
            "cabos": linhas("SELECT * FROM cabos ORDER BY id")}

def semear_mapa_padrao():
    if linhas("SELECT id FROM nos LIMIT 1"):
        return {"semeado": False, "motivo": "mapa ja existe (append-only, nao duplica)", **mapa_cabos()}
    _inserir("nos", {"nome": "orquestrador", "tipo": "centro",
                     "descricao": "Conector Universal: daqui saem todos os cabos tipo n8n"})
    for p in ["marcos", "muse", "claude", "grok"]:
        _inserir("nos", {"nome": p, "tipo": "participante", "descricao": "entra pela fila/MCP"})
        _inserir("cabos", {"de_no": "orquestrador", "para_no": p, "tipo": "fila-palavra-nua",
                           "descricao": "mensagens, tarefas e entregas"})
    for d in DEPARTAMENTOS:
        _inserir("nos", {"nome": d, "tipo": "departamento", "descricao": "departamento Sinfonia"})
        _inserir("cabos", {"de_no": "orquestrador", "para_no": d, "tipo": "n8n",
                           "descricao": "fluxo n8n de distribuicao e retorno"})
    for a in EQUIPE:
        pid = "agente-" + a["numero"]
        _inserir("nos", {"nome": pid, "tipo": "agente", "descricao": a["cargo"] + " — " + a["persona"]})
        _inserir("cabos", {"de_no": "orquestrador", "para_no": pid, "tipo": "fila-palavra-nua",
                           "descricao": "tarefa e entrega do agente"})
    return {"semeado": True, **mapa_cabos()}

def disparar_fluxo(fluxo, de, carga=""):
    if de not in PARTICIPANTES: raise ValueError("participante desconhecido (de): " + str(de))
    cabos = linhas("SELECT * FROM cabos WHERE tipo='n8n' ORDER BY id")
    destinos = [c["para_no"] for c in cabos]
    resultado = ("SIMULADO local: fluxo '%s' sairia do orquestrador pelos cabos n8n para %d destinos (%s). "
                 "Nenhum n8n real foi chamado." % (fluxo, len(destinos), ", ".join(destinos[:6]) + ("..." if len(destinos) > 6 else "")))
    d = _inserir("disparos", {"fluxo": fluxo, "de": de, "carga": carga, "resultado": resultado, "simulado": 1})
    gravar(de, "orquestrador", f"[fluxo simulado] {fluxo}: {carga}", "fluxo-simulado")
    return {**d, "simulado": True, "destinos": destinos}

def registrar_turno(horario, dono, caixinha, tarefa, entrada="", saida="", criterio=""):
    if dono not in PARTICIPANTES: raise ValueError("dono desconhecido: " + str(dono))
    return _inserir("programacao", {"tipo": "turno", "ref_id": None, "horario": horario,
        "dono": dono, "caixinha": caixinha, "tarefa": tarefa, "entrada": entrada,
        "saida": saida, "criterio_pronto": criterio, "status": "pendente"})

def semear_programacao():
    if linhas("SELECT id FROM programacao WHERE tipo='turno' LIMIT 1"):
        return {"semeada": False, "motivo": "programacao ja existe (append-only)", "turnos": programacao()}
    for h, dono, cx, tarefa, ent, sai, crit in PROGRAMACAO_PADRAO:
        registrar_turno(h, dono, cx, tarefa, ent, sai, crit)
    return {"semeada": True, "turnos": programacao()}

def programacao(dono=None):
    turnos = linhas("SELECT * FROM programacao WHERE tipo='turno' ORDER BY horario, id")
    for t in turnos:
        ult = linhas("SELECT * FROM programacao WHERE tipo='status' AND ref_id=? ORDER BY id DESC LIMIT 1", (t["id"],))
        if ult: t["status"] = ult[0]["status"]
    return [t for t in turnos if not dono or t["dono"] == dono]

def atualizar_turno(turno_id, status, nota=""):
    orig = linhas("SELECT * FROM programacao WHERE id=? AND tipo='turno'", (turno_id,))
    if not orig: raise ValueError("turno nao encontrado")
    if status not in ("pendente", "fazendo", "pronto", "parado", "pendencia-marcos"):
        raise ValueError("status invalido: " + status)
    r = _inserir("programacao", {"tipo": "status", "ref_id": turno_id,
        "horario": orig[0]["horario"], "dono": orig[0]["dono"], "caixinha": orig[0]["caixinha"],
        "tarefa": nota or orig[0]["tarefa"], "entrada": "", "saida": "",
        "criterio_pronto": orig[0]["criterio_pronto"], "status": status})
    if status == "pronto":
        gravar(orig[0]["dono"] if orig[0]["dono"] in PARTICIPANTES else "orquestrador",
               "equipe", f"[programacao] turno {turno_id} ({orig[0]['caixinha']}) pronto. {nota}", "entrega")
    return r

def alarmes_parado():
    alarmes = []
    for t in programacao():
        if t["status"] in ("pendente", "parado"):
            alarmes.append({"turno_id": t["id"], "horario": t["horario"], "dono": t["dono"],
                            "caixinha": t["caixinha"], "status": t["status"],
                            "alarme": "turno sem entrega/status: cobrar na fila, sem parar as outras frentes"})
    pend = [t for t in programacao() if t["status"] == "pendencia-marcos"]
    return {"alarmes": alarmes, "pendencias_marcos": pend,
            "regra": "uma frente parada nunca para as outras; so Marcos interrompe uma caixinha"}

def status_geral():
    return {"participantes": PARTICIPANTES,
            "mensagens": linhas("SELECT COUNT(*) n FROM mensagens")[0]["n"],
            "entregas": linhas("SELECT COUNT(*) n FROM mensagens WHERE tipo='entrega'")[0]["n"],
            "nos": linhas("SELECT COUNT(*) n FROM nos")[0]["n"],
            "cabos": linhas("SELECT COUNT(*) n FROM cabos")[0]["n"],
            "disparos_simulados": linhas("SELECT COUNT(*) n FROM disparos WHERE simulado=1")[0]["n"],
            "turnos_programacao": linhas("SELECT COUNT(*) n FROM programacao WHERE tipo='turno'")[0]["n"],
            "equipe": [{"id": "agente-" + a["numero"], **a,
                        "entregas": linhas("SELECT COUNT(*) n FROM mensagens WHERE de=? AND tipo='entrega'",
                                           ("agente-" + a["numero"],))[0]["n"]} for a in EQUIPE]}

S = lambda props, req=(): {"type": "object", "properties": {k: {"type": v} for k, v in props.items()}, "required": list(req)}
TOOLS = {
 "participantes": {"title": "Participantes", "annotations": {"readOnlyHint": True},
   "description": "Quem esta no centro: marcos, muse, claude (Anthropic/Claude Code), grok, orquestrador, equipe e agente-01..12.",
   "inputSchema": S({})},
 "status_geral": {"title": "Status geral", "annotations": {"readOnlyHint": True},
   "description": "Contagens da fila, nos, cabos, disparos simulados e entregas por agente.",
   "inputSchema": S({})},
 "enviar_mensagem": {"title": "Enviar mensagem", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Palavra nua de um participante para outro (ex.: de=grok para=muse, de=claude para=equipe).",
   "inputSchema": S({"de": "string", "para": "string", "texto": "string"}, ["de", "para", "texto"])},
 "ler_fila": {"title": "Ler fila", "annotations": {"readOnlyHint": True},
   "description": "Mensagens destinadas a um participante.",
   "inputSchema": S({"para": "string"}, ["para"])},
 "responder": {"title": "Responder", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Responde pelo id com mensagem nova ligada; nunca edita a original.",
   "inputSchema": S({"id": "integer", "texto": "string", "de": "string"}, ["id", "texto"])},
 "distribuir_tarefa": {"title": "Distribuir tarefa (orquestracao)", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Orquestrador distribui uma tarefa para varios participantes de uma vez (lista separada por virgula).",
   "inputSchema": S({"de": "string", "para_lista": "string", "texto": "string"}, ["de", "para_lista", "texto"])},
 "registrar_entrega": {"title": "Registrar entrega", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Registra entrega real na fila para marcos ver. Nao publica nada.",
   "inputSchema": S({"de": "string", "texto": "string"}, ["de", "texto"])},
 "registrar_no": {"title": "Registrar no", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Registra um no no mapa (departamento, app, servico) ligado ao centro.",
   "inputSchema": S({"nome": "string", "tipo": "string", "descricao": "string"}, ["nome"])},
 "registrar_cabo": {"title": "Registrar cabo", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Registra um cabo entre dois nos (tipo: n8n, fila-palavra-nua, webhook, git...).",
   "inputSchema": S({"de_no": "string", "para_no": "string", "tipo": "string", "descricao": "string"}, ["de_no", "para_no"])},
 "mapa_cabos": {"title": "Mapa de cabos", "annotations": {"readOnlyHint": True},
   "description": "O mapa inteiro: centro orquestrador, todos os nos e todos os cabos que saem dele.",
   "inputSchema": S({})},
 "semear_mapa_padrao": {"title": "Semear mapa padrao", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Cria o mapa inicial: centro + marcos/muse/claude/grok + departamentos + 12 agentes, cabos n8n e de fila. Idempotente.",
   "inputSchema": S({})},
 "disparar_fluxo": {"title": "Disparar fluxo n8n (simulado)", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "SIMULADO local: mostra por quais cabos n8n o fluxo sairia do centro. Nao chama n8n real, nao gasta, nao publica.",
   "inputSchema": S({"fluxo": "string", "de": "string", "carga": "string"}, ["fluxo", "de"])},
 "semear_programacao": {"title": "Semear programacao de trabalho", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Agenda/rodizio padrao: sincronizacao, turnos de marcos/muse/claude/grok e 12 agentes, alarme 12h, consolidacao, momento humano 19h. Idempotente.",
   "inputSchema": S({})},
 "programacao": {"title": "Programacao de trabalho", "annotations": {"readOnlyHint": True},
   "description": "Turnos consultaveis: horario, dono, caixinha, tarefa, entrada, saida, criterio de pronto, status atual. Filtre por dono.",
   "inputSchema": S({"dono": "string"})},
 "registrar_turno": {"title": "Registrar turno", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Novo turno na programacao (editavel pela fila: turno novo, nunca edita o antigo).",
   "inputSchema": S({"horario": "string", "dono": "string", "caixinha": "string", "tarefa": "string",
                     "entrada": "string", "saida": "string", "criterio_pronto": "string"},
                    ["horario", "dono", "caixinha", "tarefa"])},
 "atualizar_turno": {"title": "Atualizar status do turno", "annotations": {"readOnlyHint": False, "destructiveHint": False},
   "description": "Status novo ligado ao turno: pendente|fazendo|pronto|parado|pendencia-marcos. Pronto registra entrega na fila.",
   "inputSchema": S({"turno_id": "integer", "status": "string", "nota": "string"}, ["turno_id", "status"])},
 "alarmes_parado": {"title": "Alarmes de parado e pendencias", "annotations": {"readOnlyHint": True},
   "description": "Turnos pendentes/parados (alarme) e pendencias esperando o Marcos.",
   "inputSchema": S({})},
 "historico": {"title": "Historico", "annotations": {"readOnlyHint": True},
   "description": "Historico completo append-only com hashes.",
   "inputSchema": S({})},
}

def chamar(nome, a):
    if nome == "participantes": return {"participantes": PARTICIPANTES, "agentes": EQUIPE, "departamentos": DEPARTAMENTOS}
    if nome == "status_geral": return status_geral()
    if nome == "enviar_mensagem": return gravar(a["de"], a["para"], a["texto"])
    if nome == "ler_fila": return linhas("SELECT * FROM mensagens WHERE para=? ORDER BY id", (a["para"],))
    if nome == "responder":
        orig = linhas("SELECT * FROM mensagens WHERE id=?", (a["id"],))
        if not orig: raise ValueError("id nao encontrado")
        return gravar(a.get("de", orig[0]["para"]), orig[0]["de"], a["texto"], "resposta", a["id"])
    if nome == "distribuir_tarefa":
        alvos = [x.strip() for x in a["para_lista"].split(",") if x.strip()]
        return {"distribuido_para": alvos,
                "mensagens": [gravar(a["de"], t, a["texto"], "tarefa") for t in alvos]}
    if nome == "registrar_entrega": return gravar(a["de"], "equipe", a["texto"], "entrega")
    if nome == "registrar_no":
        return _inserir("nos", {"nome": a["nome"], "tipo": a.get("tipo", "departamento"),
                                "descricao": a.get("descricao", "")})
    if nome == "registrar_cabo":
        return _inserir("cabos", {"de_no": a["de_no"], "para_no": a["para_no"],
                                  "tipo": a.get("tipo", "n8n"), "descricao": a.get("descricao", "")})
    if nome == "mapa_cabos": return mapa_cabos()
    if nome == "semear_mapa_padrao": return semear_mapa_padrao()
    if nome == "disparar_fluxo": return disparar_fluxo(a["fluxo"], a["de"], a.get("carga", ""))
    if nome == "semear_programacao": return semear_programacao()
    if nome == "programacao": return programacao(a.get("dono"))
    if nome == "registrar_turno":
        return registrar_turno(a["horario"], a["dono"], a["caixinha"], a["tarefa"],
                               a.get("entrada", ""), a.get("saida", ""), a.get("criterio_pronto", ""))
    if nome == "atualizar_turno": return atualizar_turno(a["turno_id"], a["status"], a.get("nota", ""))
    if nome == "alarmes_parado": return alarmes_parado()
    if nome == "historico": return linhas("SELECT * FROM mensagens ORDER BY id")
    raise ValueError("ferramenta desconhecida: " + nome)

def responder_msg(mid, result=None, error=None):
    m = {"jsonrpc": "2.0", "id": mid}
    if error: m["error"] = error
    else: m["result"] = result
    sys.stdout.write(json.dumps(m, ensure_ascii=False) + "\n"); sys.stdout.flush()

def main():
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha: continue
        try: req = json.loads(linha)
        except Exception: continue
        metodo, mid = req.get("method"), req.get("id")
        if metodo == "initialize":
            responder_msg(mid, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                "serverInfo": {"name": "sinfonia-conector-universal-orquestrador", "version": "1.0.0"}})
        elif metodo == "notifications/initialized": pass
        elif metodo == "tools/list":
            responder_msg(mid, {"tools": [{"name": n, **t} for n, t in TOOLS.items()]})
        elif metodo == "tools/call":
            p = req.get("params", {})
            try:
                r = chamar(p["name"], p.get("arguments", {}))
                responder_msg(mid, {"content": [{"type": "text", "text": json.dumps(r, ensure_ascii=False)}]})
            except Exception as e:
                responder_msg(mid, {"content": [{"type": "text", "text": "ERRO: " + str(e)}], "isError": True})
        elif mid is not None:
            responder_msg(mid, error={"code": -32601, "message": "metodo nao suportado: " + str(metodo)})

if __name__ == "__main__": main()
