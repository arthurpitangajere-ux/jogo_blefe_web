import math
import os
import random
import string
import threading
import uuid
from functools import wraps

from flask import Flask, render_template, request
from flask_socketio import SocketIO

from palavras import palavras

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(24).hex()
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

MAX_JOGADORES = 8
MAX_NOME = 20
MAX_RESPOSTA = 200
ESPERA_SALA_VAZIA = 120  # segundos antes de descartar uma partida sem ninguém

trava = threading.RLock()

# {pid: {"nome", "token", "sid" (None = desconectado), "pontos", "pronto", "encerrar"}}
jogadores = {}

estado = {
    "fase": "LOBBY",  # LOBBY, ESCREVER, VOTAR, RESULTADO, FIM_DE_JOGO
    "rodada": 0,
    "limite_rodadas": 12,
    "palavra_atual": None,
    "palavras_restantes": [],
    "respostas": {},  # {pid: texto}
    "votos": {},      # {pid: letra}
    "opcoes": [],
    "historico_pontos": [],
    "evento_seq": 0,
    "tempo_restante": 0,
    "timer_id": 0,
    "contagem_id": 0,
    "contagem_texto": "",
    "sala_vazia_id": 0,
    "espera_id": 0,
}


def com_trava(funcao):
    """Impede que duas ações mexam no estado ao mesmo tempo."""
    @wraps(funcao)
    def protegida(*args, **kwargs):
        with trava:
            return funcao(*args, **kwargs)
    return protegida


def online():
    return {pid: j for pid, j in jogadores.items() if j["sid"]}


def pid_atual():
    return next((pid for pid, j in jogadores.items() if j["sid"] == request.sid), None)


def texto_de(data, chave, limite):
    valor = data.get(chave) if isinstance(data, dict) else None
    return str(valor or "").strip()[:limite]


def formatar_resposta(texto):
    texto = texto.strip()
    if not texto:
        return ""
    texto = texto[0].upper() + texto[1:]
    if not texto.endswith((".", "!", "?")):
        texto += "."
    return texto


def sortear_proxima_palavra():
    """Nenhuma palavra repete até que todas tenham sido usadas."""
    if not estado["palavras_restantes"]:
        fila = list(palavras)
        random.shuffle(fila)
        if len(fila) > 1 and estado["palavra_atual"] == fila[-1]:
            fila[0], fila[-1] = fila[-1], fila[0]
        estado["palavras_restantes"] = fila
    return estado["palavras_restantes"].pop()


def votos_necessarios_validar():
    total = len(online())
    return total if total <= 2 else math.ceil(total / 2)


def registrar_ganho_ponto(pid, pontos, motivo):
    if pid not in jogadores:
        return
    jogadores[pid]["pontos"] += pontos
    estado["evento_seq"] += 1
    estado["historico_pontos"].append({
        "seq": estado["evento_seq"], "pid": pid,
        "nome": jogadores[pid]["nome"], "pontos": pontos, "motivo": motivo,
    })


def limpar_marcas():
    for j in jogadores.values():
        j["pronto"] = False
        j["encerrar"] = False


def cancelar_contagem():
    estado["contagem_id"] += 1
    estado["contagem_texto"] = ""


def voltar_ao_lobby():
    cancelar_contagem()
    estado["timer_id"] += 1
    estado.update(fase="LOBBY", rodada=0, palavra_atual=None, respostas={},
                  votos={}, opcoes=[], historico_pontos=[])
    for pid in [p for p, j in jogadores.items() if not j["sid"]]:
        del jogadores[pid]
    for j in jogadores.values():
        j["pontos"] = 0
    limpar_marcas()


def finalizar_partida():
    cancelar_contagem()
    estado["timer_id"] += 1
    estado["fase"] = "FIM_DE_JOGO"
    limpar_marcas()


def verificar_prontos_e_encerrar():
    if estado["fase"] not in ("LOBBY", "RESULTADO"):
        return
    ativos = online().values()
    if estado["fase"] == "RESULTADO" and ativos and all(j["encerrar"] for j in ativos):
        finalizar_partida()
    elif ativos and all(j["pronto"] for j in ativos):
        if estado["fase"] == "RESULTADO" and estado["rodada"] >= estado["limite_rodadas"]:
            finalizar_partida()
        else:
            iniciar_contagem(5 if estado["fase"] == "LOBBY" else 3)
    else:
        cancelar_contagem()


def todos_enviaram():
    ativos = online()
    return bool(ativos) and all(p in estado["respostas"] for p in ativos)


def agendar_votacao():
    """Espera 3s para dar tempo de cancelar um envio acidental."""
    estado["espera_id"] += 1
    meu_id = estado["espera_id"]

    def esperar():
        socketio.sleep(3)
        with trava:
            if estado["espera_id"] == meu_id and estado["fase"] == "ESCREVER" and todos_enviaram():
                avancar_para_votacao()

    socketio.start_background_task(esperar)


def avancar_se_todos_agiram():
    ativos = online()
    if not ativos:
        return
    if estado["fase"] == "ESCREVER" and todos_enviaram():
        agendar_votacao()
    elif estado["fase"] == "VOTAR" and all(p in estado["votos"] for p in ativos):
        avancar_para_resultado()


def aplicar_validacoes():
    if estado["fase"] != "RESULTADO" or not online():
        return
    meta = votos_necessarios_validar()
    for op in estado["opcoes"]:
        if op["autor"] and not op["validado"] and len(op["validacoes"] & set(online())) >= meta:
            op["validado"] = True
            registrar_ganho_ponto(op["autor"], 5, "Acertou o significado (validado pelos jogadores)")


def iniciar_contagem(segundos):
    cancelar_contagem()
    meu_id = estado["contagem_id"]
    estado["contagem_texto"] = str(segundos)

    def contagem():
        passos = [str(n) for n in range(segundos, 0, -1)] + ["Começando..."]
        for texto in passos:
            with trava:
                if estado["contagem_id"] != meu_id:
                    return
                estado["contagem_texto"] = texto
                emit_estado()
            socketio.sleep(0.5 if texto == "Começando..." else 1)
        with trava:
            if estado["contagem_id"] == meu_id:
                iniciar_rodada()

    socketio.start_background_task(contagem)


def iniciar_timer(segundos, proxima_acao):
    estado["timer_id"] += 1
    meu_id = estado["timer_id"]
    estado["tempo_restante"] = segundos

    def contagem():
        while True:
            with trava:
                if estado["timer_id"] != meu_id:
                    return
                if estado["tempo_restante"] <= 0:
                    proxima_acao()
                    return
                socketio.emit("atualizar_timer",
                              {"tempo": estado["tempo_restante"], "total": segundos})
            socketio.sleep(1)
            with trava:
                if estado["timer_id"] != meu_id:
                    return
                estado["tempo_restante"] -= 1

    socketio.start_background_task(contagem)


def iniciar_rodada():
    if not online():
        return
    cancelar_contagem()
    estado["rodada"] += 1
    estado.update(fase="ESCREVER", palavra_atual=sortear_proxima_palavra(),
                  respostas={}, votos={}, opcoes=[], historico_pontos=[])
    limpar_marcas()
    emit_estado()
    iniciar_timer(90, avancar_para_votacao)


def avancar_para_votacao():
    if estado["fase"] != "ESCREVER":
        return
    estado["fase"] = "VOTAR"
    definicao = estado["palavra_atual"][1]

    # autor None = definição oficial
    textos = [(None, formatar_resposta(definicao))] + list(estado["respostas"].items())
    random.shuffle(textos)
    estado["opcoes"] = [
        {"id": letra, "texto": texto, "autor": autor, "validado": False, "validacoes": set()}
        for letra, (autor, texto) in zip(string.ascii_uppercase, textos)
    ]
    estado["votos"] = {}
    emit_estado()
    iniciar_timer(90, avancar_para_resultado)


def avancar_para_resultado():
    if estado["fase"] != "VOTAR":
        return
    estado["fase"] = "RESULTADO"
    estado["timer_id"] += 1
    cancelar_contagem()
    limpar_marcas()

    for pid, letra in estado["votos"].items():
        op = next((o for o in estado["opcoes"] if o["id"] == letra), None)
        if not op or pid not in jogadores:
            continue
        if op["autor"] is None:
            registrar_ganho_ponto(pid, 1, "Acertou a resposta verdadeira")
        elif op["autor"] != pid:
            registrar_ganho_ponto(op["autor"], 1, f"Enganou {jogadores[pid]['nome']} com o blefe")

    emit_estado()


def rotulo_autor(autor):
    if autor is None:
        return "VERDADEIRA"
    return f"FALSA DE {jogadores.get(autor, {}).get('nome', '?').upper()}"


def emit_estado():
    ativos = online()
    fase = estado["fase"]
    resultado = fase == "RESULTADO"

    palavra = None
    if estado["palavra_atual"]:
        p, d, c = estado["palavra_atual"]
        palavra = {"palavra": p, "classe": c}
        if resultado:
            palavra["definicao"] = d

    base = {
        "fase": fase,
        "rodada": estado["rodada"],
        "limite_rodadas": estado["limite_rodadas"],
        "palavra": palavra,
        "contagem_texto": estado["contagem_texto"],
        "meta_validar": votos_necessarios_validar(),
        "todos_enviaram": fase == "ESCREVER" and todos_enviaram(),
        "historico_pontos": estado["historico_pontos"] if resultado else [],
        "ranking": sorted(
            [{"nome": j["nome"], "pontos": j["pontos"]} for j in jogadores.values()],
            key=lambda x: (-x["pontos"], x["nome"].lower()),
        ) if fase == "FIM_DE_JOGO" else [],
        "jogadores": [
            {"id": pid, "nome": j["nome"], "pontos": j["pontos"], "pronto": j["pronto"],
             "encerrar": j["encerrar"], "respondeu": pid in estado["respostas"],
             "votou": pid in estado["votos"]}
            for pid, j in ativos.items()
        ],
        "total_jogadores": len(ativos),
        "total_prontos": sum(j["pronto"] for j in ativos.values()),
        "total_encerrar": sum(j["encerrar"] for j in ativos.values()),
    }

    # Cada jogador recebe a sua versão: ninguém vê os autores antes do resultado
    for pid, j in ativos.items():
        opcoes = [{
            "id": o["id"],
            "texto": o["texto"],
            "minha": o["autor"] == pid,
            "oficial": resultado and o["autor"] is None,
            "autor": rotulo_autor(o["autor"]) if resultado else None,
            "validado": o["validado"],
            "validacoes": list(o["validacoes"] & set(ativos)),
            "votantes": [jogadores[v]["nome"] for v, letra in estado["votos"].items()
                         if letra == o["id"] and v in jogadores] if resultado else [],
        } for o in estado["opcoes"]]
        socketio.emit("estado_jogo",
                      {**base, "opcoes": opcoes, "meu_voto": estado["votos"].get(pid)},
                      to=j["sid"])


@app.route("/")
def index():
    return render_template("index.html")


@socketio.on("entrar")
@com_trava
def on_entrar(data):
    nome = " ".join(texto_de(data, "nome", 100).split())[:MAX_NOME]
    token = texto_de(data, "token", 64)
    if not nome or not token or pid_atual():
        return

    def recusar(msg):
        socketio.emit("erro_entrada", {"msg": msg}, to=request.sid)

    # 1º pelo token (mesma aba reconectando); 2º pelo nome de quem caiu
    pid = next((p for p, j in jogadores.items() if j["token"] == token), None)
    if not pid:
        mesmo_nome = next((p for p, j in jogadores.items()
                           if j["nome"].lower() == nome.lower()), None)
        if mesmo_nome and jogadores[mesmo_nome]["sid"]:
            return recusar("Já tem alguém com esse nome. Escolha outro.")
        pid = mesmo_nome

    if (not pid or not jogadores[pid]["sid"]) and len(online()) >= MAX_JOGADORES:
        return recusar(f"A sala está cheia ({MAX_JOGADORES} jogadores).")

    if not pid:
        pid = uuid.uuid4().hex
        jogadores[pid] = {"nome": nome, "pontos": 0, "pronto": False, "encerrar": False}
    jogadores[pid].update(sid=request.sid, token=token)
    estado["sala_vazia_id"] += 1

    socketio.emit("entrou", {"id": pid}, to=request.sid)
    cancelar_contagem()
    emit_estado()


@socketio.on("definir_limite_rodadas")
@com_trava
def on_definir_limite_rodadas(data):
    limite = data.get("limite") if isinstance(data, dict) else None
    if pid_atual() and estado["fase"] == "LOBBY" and limite in (12, 16, 25):
        estado["limite_rodadas"] = limite
        emit_estado()


def alternar(marca, oposta, fases):
    pid = pid_atual()
    if not pid or estado["fase"] not in fases:
        return
    jogadores[pid][marca] = not jogadores[pid][marca]
    if jogadores[pid][marca]:
        jogadores[pid][oposta] = False
    verificar_prontos_e_encerrar()
    emit_estado()


@socketio.on("toggle_pronto")
@com_trava
def on_toggle_pronto():
    alternar("pronto", "encerrar", ("LOBBY", "RESULTADO"))


@socketio.on("toggle_encerrar")
@com_trava
def on_toggle_encerrar():
    alternar("encerrar", "pronto", ("RESULTADO",))


@socketio.on("nova_partida")
@com_trava
def on_nova_partida():
    if pid_atual() and estado["fase"] == "FIM_DE_JOGO":
        voltar_ao_lobby()
        emit_estado()


@socketio.on("enviar_resposta")
@com_trava
def on_enviar_resposta(data):
    pid = pid_atual()
    if not pid or estado["fase"] != "ESCREVER" or pid in estado["respostas"]:
        return
    texto = formatar_resposta(texto_de(data, "texto", MAX_RESPOSTA))
    if texto:
        estado["respostas"][pid] = texto
        emit_estado()
        avancar_se_todos_agiram()


@socketio.on("cancelar_resposta")
@com_trava
def on_cancelar_resposta():
    pid = pid_atual()
    if pid and estado["fase"] == "ESCREVER" and estado["respostas"].pop(pid, None):
        estado["espera_id"] += 1
        emit_estado()


@socketio.on("enviar_voto")
@com_trava
def on_enviar_voto(data):
    pid = pid_atual()
    if not pid or estado["fase"] != "VOTAR" or pid in estado["votos"]:
        return
    letra = texto_de(data, "id", 2)
    op = next((o for o in estado["opcoes"] if o["id"] == letra), None)
    if not op:
        return
    if op["autor"] == pid:
        socketio.emit("erro_voto", {"msg": "Você não pode votar na sua opção!"}, to=request.sid)
        return
    estado["votos"][pid] = letra
    emit_estado()
    avancar_se_todos_agiram()


@socketio.on("toggle_validar")
@com_trava
def on_toggle_validar(data):
    pid = pid_atual()
    if not pid or estado["fase"] != "RESULTADO":
        return
    letra = texto_de(data, "id", 2)
    op = next((o for o in estado["opcoes"] if o["id"] == letra), None)
    if not op or op["autor"] is None or op["validado"]:
        return
    if len(online()) >= 3 and pid == op["autor"]:
        return
    op["validacoes"] ^= {pid}
    aplicar_validacoes()
    emit_estado()


def descartar_sala_vazia(meu_id):
    socketio.sleep(ESPERA_SALA_VAZIA)
    with trava:
        if estado["sala_vazia_id"] == meu_id and not online():
            voltar_ao_lobby()


@socketio.on("disconnect")
@com_trava
def on_disconnect(*_):
    pid = pid_atual()
    if not pid:
        return
    jogadores[pid].update(sid=None, pronto=False, encerrar=False)
    if estado["fase"] == "LOBBY":
        del jogadores[pid]

    if not online():
        cancelar_contagem()
        estado["sala_vazia_id"] += 1
        socketio.start_background_task(descartar_sala_vazia, estado["sala_vazia_id"])
        return

    avancar_se_todos_agiram()
    aplicar_validacoes()
    verificar_prontos_e_encerrar()
    emit_estado()


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
