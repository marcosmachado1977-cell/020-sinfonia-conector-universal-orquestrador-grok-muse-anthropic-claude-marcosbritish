#!/usr/bin/env python3
"""Teste real local do Conector Universal Orquestrador via MCP stdio + SQLite direto."""
import json, os, sqlite3, subprocess, sys, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
DB = os.path.join(tmp, "fila-teste.db")
env = {**os.environ, "CONECTOR_UNIVERSAL_DB": DB}
p = subprocess.Popen([sys.executable, os.path.join(BASE, "servidor_mcp.py")],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
_id = 0
def rpc(method, params=None):
    global _id; _id += 1
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": _id, "method": method, "params": params or {}}) + "\n")
    p.stdin.flush()
    return json.loads(p.stdout.readline())
def tool(name, args=None):
    r = rpc("tools/call", {"name": name, "arguments": args or {}})
    txt = r["result"]["content"][0]["text"]
    return ("ERRO" in txt), (txt if "ERRO" in txt else json.loads(txt))

ok = total = 0
def check(nome, cond):
    global ok, total; total += 1; ok += bool(cond)
    print(("OK  " if cond else "FALHOU ") + nome)

r = rpc("initialize"); check("initialize", r["result"]["serverInfo"]["name"] == "sinfonia-conector-universal-orquestrador")
tools = [t["name"] for t in rpc("tools/list")["result"]["tools"]]
check("28 ferramentas", len(tools) == 28)
e, d = tool("participantes")
check("grandes nomes+codex+diretor+12 agentes", all(x in d["participantes"] for x in ["marcos", "muse", "claude", "grok", "codex", "diretor"]) and len(d["agentes"]) == 12)
check("6 IAs gratuitas participantes", all(x in d["participantes"] for x in ["groq","cerebras","mistral","openrouter","cohere","huggingface"]))
e, d = tool("semear_mapa_padrao")
check("mapa semeado com cabos n8n", d["semeado"] and len(d["nos"]) >= 44 and any(c["tipo"] == "n8n" for c in d["cabos"]))
e, d = tool("semear_mapa_padrao"); check("semear de novo nao duplica", d["semeado"] is False)
e, m1 = tool("enviar_mensagem", {"de": "marcos", "para": "orquestrador", "texto": "cabos para o projeto inteiro"})
check("marcos -> orquestrador", not e and m1["hash"])
e, d = tool("distribuir_tarefa", {"de": "muse", "para_lista": "claude,grok,agente-04", "texto": "tarefa do centro"})
check("distribuir para claude+grok+agente", len(d["mensagens"]) == 3)
e, d = tool("ler_fila", {"para": "grok"}); check("grok le a fila dele", len(d) == 1 and d[0]["de"] == "muse")
e, d = tool("responder", {"id": m1["id"], "texto": "recebido, centro ativo", "de": "grok"})
check("grok responde ligado ao original", d["responde_a"] == m1["id"])
e, d = tool("registrar_entrega", {"de": "agente-10", "texto": "mapa de cabos entregue"})
check("entrega registrada", d["tipo"] == "entrega")
e, d = tool("registrar_no", {"nome": "novo-app", "tipo": "app", "descricao": "teste"})
check("registrar no", d["nome"] == "novo-app")
e, d = tool("registrar_cabo", {"de_no": "orquestrador", "para_no": "novo-app", "tipo": "n8n"})
check("registrar cabo n8n", d["tipo"] == "n8n")
e, d = tool("mapa_cabos"); check("mapa lista nos e cabos", len(d["cabos"]) >= 44)
check("cabos proprios das IAs gratuitas", sum(1 for c in d["cabos"] if c["tipo"]=="container-chave-free")==6)
e, d = tool("disparar_fluxo", {"fluxo": "distribuicao-departamentos", "de": "marcos", "carga": "teste"})
check("fluxo simulado marcado", d["simulado"] is True and "SIMULADO" in d["resultado"] and len(d["destinos"]) >= 19)
e, d = tool("enviar_mensagem", {"de": "desconhecido", "para": "muse", "texto": "x"})
check("participante desconhecido recusado", e)
e, d = tool("status_geral"); check("status conta tudo", d["cabos"] >= 44 and d["disparos_simulados"] == 1)
e, hist = tool("historico")
check("hash chain encadeada", all(hist[i]["hash_anterior"] == hist[i-1]["hash"] for i in range(1, len(hist))))
e, d = tool("semear_programacao")
check("programacao semeada 21 turnos", d["semeada"] and len(d["turnos"]) == 21)
e, d = tool("semear_programacao"); check("programacao nao duplica", d["semeada"] is False)
e, d = tool("programacao", {"dono": "grok"})
check("turno do grok com criterio", len(d) == 1 and d[0]["criterio_pronto"] and d[0]["entrada"] and d[0]["saida"])
e, d = tool("programacao")
check("12 agentes + grandes nomes na agenda", {t["dono"] for t in d} >= {"muse","claude","grok","codex","marcos"} | {"agente-%02d"%i for i in range(1,13)})
tid = d[0]["id"]
e, d = tool("atualizar_turno", {"turno_id": tid, "status": "fazendo"})
check("status fazendo", d["status"] == "fazendo")
e, d = tool("atualizar_turno", {"turno_id": tid, "status": "pronto", "nota": "sincronizado"})
check("status pronto registra entrega", d["status"] == "pronto")
e, d = tool("registrar_turno", {"horario":"15:00","dono":"claude","caixinha":"extra","tarefa":"revisar cabos","entrada":"mapa","saida":"relatorio","criterio_pronto":"relatorio na fila"})
check("registrar turno novo", d["dono"] == "claude" and d["status"] == "pendente")
e, d = tool("alarmes_parado")
check("alarmes de parado listados", len(d["alarmes"]) >= 20 and "regra" in d and "cabos_com_problema" in d)
e, d = tool("atualizar_turno", {"turno_id": tid, "status": "inventado"})
check("status invalido recusado", e)

import json as _j
e, d = tool("ler_ficha"); check("ficha ausente no inicio", d["ficha"] is None and len(d["perguntas"])==5)
e, d = tool("registrar_ficha", {"de":"marcos","dados":_j.dumps({"o_que_vende":"x"})})
check("ficha incompleta recusada", e)
ficha={"o_que_vende":"Sinfonia","para_quem":"quem tem dificuldade de atencao","como_cliente_compra":"loja","jeito_de_falar":"direto","o_que_nao_pode_ser_dito":"prometer milagre"}
e, d = tool("registrar_ficha", {"de":"marcos","dados":_j.dumps(ficha)})
check("ficha 5 perguntas registrada", not e and d["respostas"]["o_que_vende"]=="Sinfonia")
e, d = tool("registrar_correcao", {"de":"marcos","correcao":"sem giria"})
check("correcao de memoria registrada", not e)
e, d = tool("ler_ficha"); check("ficha+correcao legiveis por todos", d["ficha"]["para_quem"] and len(d["correcoes"])==1)
e, d = tool("diretor_pedir", {"texto":"peca do dia"})
check("modo diretor distribui aos 4", d["distribuido_para"]==["muse","claude","grok","codex"] and d["ficha_presente"])
e, d = tool("solicitar_publicacao", {"de":"agente-04","peca":"post Sofia"})
pub=d["id"]; check("publicacao aguardando aprovacao", d["status"]=="aguardando-aprovacao")
e, d = tool("publicar", {"publicacao_id":pub}); check("TRAVA: sem aprovacao nao publica", e)
e, d = tool("aprovar_publicacao", {"publicacao_id":pub,"de":"agente-04"})
check("agente nao aprova a propria peca", e)
e, d = tool("aprovar_publicacao", {"publicacao_id":pub,"de":"marcos"})
check("marcos aprova", d["status"]=="aprovada")
e, d = tool("publicar", {"publicacao_id":pub}); check("aprovada publica (registro local)", d["status"]=="publicada-registrada")
e, d = tool("solicitar_publicacao", {"de":"codex","peca":"carrossel"})
pub2=d["id"]
e, d = tool("aprovar_publicacao", {"publicacao_id":pub2,"de":"marcos","aprovar":False})
check("recusa registrada", d["status"]=="recusada")
e, d = tool("publicar", {"publicacao_id":pub2}); check("TRAVA: recusada nao publica", e)
e, d = tool("health_check_cabos")
check("health check cobre todos os cabos", d["total"]>=44 and d["resumo"].get("aguardando-chave")==6)
e, d = tool("sala_orquestra")
check("sala: todos num local so", len(d["participantes"])>=26 and d["ficha"] and "turnos_atuais" in d and d["cabos_total"]>=44)
e, d = tool("diretor_consolidar"); check("diretor consolida entregas+alarmes", "entregas_recentes" in d and "alarmes" in d)
e, d = tool("enviar_mensagem", {"de":"groq","para":"orquestrador","texto":"pronta quando ligar a chave"})
check("IA gratuita fala na fila", not e)
p.stdin.close(); p.wait(timeout=5)
c = sqlite3.connect(DB)
for tabela in ["mensagens", "nos", "cabos", "disparos", "programacao", "ficha", "publicacoes", "saude"]:
    for op in [f"UPDATE {tabela} SET id=id", f"DELETE FROM {tabela}"]:
        try:
            c.execute(op); c.commit(); check(f"{op.split()[0]} bloqueado em {tabela}", False)
        except sqlite3.IntegrityError:
            check(f"{op.split()[0]} bloqueado em {tabela}", True)
print(f"\n{ok}/{total} OK")
sys.exit(0 if ok == total else 1)
