"""Testes automatizados da interface web (secao 5 do trabalho).

Em linguagem simples: este script age como um navegador. Ele acessa as
paginas do sistema Flask (que precisa estar rodando), preenche formularios,
cadastra/edita/remove dados de teste e imprime "OK" ou "FALHOU" para cada
verificacao. Ao final, termina com codigo 1 se algo falhou (0 se tudo OK).

Uso: python testes_interface.py [porta]
Observacao: GETs nao seguem redirects; POSTs seguem (para capturar a
mensagem flash exibida na pagina de destino).
"""
import http.cookiejar
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Porta do servidor: argumento opcional da linha de comando (padrao 5000).
PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
BASE = f"http://127.0.0.1:{PORTA}"


class SemRedirect(urllib.request.HTTPRedirectHandler):
    """Nao segue 3xx: mostra o status real devolvido pela rota."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Devolve None para que o redirecionamento NAO seja seguido."""
        return None


# Cliente HTTP "cru": enxerga o status real (200, 302, 404...).
OPENER_SEM = urllib.request.build_opener(SemRedirect)
# segue redirects e guarda o cookie de sessao (flash messages do Flask)
_JAR = http.cookiejar.CookieJar()
OPENER_COM = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(_JAR))

# Espera o servidor subir: tenta ate 15 vezes (1 s entre tentativas).
for _ in range(15):
    try:
        OPENER_SEM.open(BASE + "/", timeout=2)
        break
    except Exception:
        time.sleep(1)


def get(path):
    """Faz GET em ``path`` sem seguir redirect.

    Retorno: tupla (status_http, html_da_pagina). Erros HTTP (404, 500...)
    tambem retornam status e corpo, em vez de gerar excecao.
    """
    try:
        r = OPENER_SEM.open(BASE + path, timeout=10)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def post(path, data):
    """POST sem seguir redirect: devolve (status, corpo vazio do 3xx).

    Usado para ver a pagina de erro de validacao (status 200 com mensagem).
    """
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body)
    try:
        r = OPENER_SEM.open(req, timeout=10)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def post_e_ver(path, data):
    """POST seguindo o redirect: devolve o HTML da pagina de destino.

    Necessario para ler a mensagem "flash" (sucesso/erro) mostrada la.
    """
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body)
    r = OPENER_COM.open(req, timeout=10)
    return r.status, r.read().decode("utf-8", "replace")


def post_com_sessao(path, data):
    """POST sem redirect usando o mesmo cookie jar da confirmacao."""
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body)
    try:
        r = OPENER_COM.open(req, timeout=10)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


# Contador global de verificacoes que falharam.
falhas = 0


def check(nome, cond, extra=""):
    """Registra o resultado de uma verificacao e imprime OK ou FALHOU.

    Parametros:
        nome: descricao do que esta sendo testado.
        cond: True se passou, False se falhou.
        extra: informacao de diagnostico mostrada so em caso de falha
            (limitada a 300 caracteres).
    """
    global falhas
    if not cond:
        falhas += 1
    print(("OK  " if cond else "FALHOU ") + nome +
          ("" if cond else "  -> " + str(extra)[:300]))


def flash_erro(html):
    """Extrai do HTML as mensagens de erro (notificacao vermelha).

    Retorno: textos encontrados, separados por " | " (vazio se nao houver).
    """
    return " | ".join(re.findall(
        r'class="notificacao notificacao-erro".*?'
        r'<div class="notificacao-conteudo">.*?<span>(.*?)</span>',
        html, re.S))


def flash_ok(html):
    """Extrai do HTML as mensagens de sucesso (notificacao verde).

    Retorno: textos encontrados, separados por " | " (vazio se nao houver).
    """
    return " | ".join(re.findall(
        r'class="notificacao notificacao-sucesso".*?'
        r'<div class="notificacao-conteudo">.*?<span>(.*?)</span>',
        html, re.S))


def id_por_nome(html, padrao):
    """Descobre o id de um registro lendo a tabela HTML.

    Parametros:
        html: pagina de listagem.
        padrao: expressao regular com UM grupo que captura o codigo.
    Retorno: id como texto (ex.: "59") ou None se nao encontrado.
    """
    m = re.search(padrao, html, re.S)
    # As tabelas exibem códigos com seis dígitos (ex.: 000059), mas as
    # rotas usam o id inteiro real (59).
    return str(int(m.group(1))) if m else None


# --- paginas das secoes 5.1/5.2/5.4 ---
# Verifica se cada pagina principal abre (status 200) e mostra seu titulo.
s, home = get("/")
check("GET / index", s == 200 and "Animais cadastrados" in home)
s, anim = get("/animais")
check("GET /animais", s == 200 and "Animais cadastrados" in anim)
s, esp = get("/especies")
check("GET /especies", s == 200 and "Espécies cadastradas" in esp)
s, novo = get("/animais/novo")
check("GET /animais/novo", s == 200 and "Cadastrar animal" in novo)
s, nesp = get("/especies/nova")
check("GET /especies/nova", s == 200 and "Tipo de cadastro" in nesp)
s, atn = get("/atendimentos/novo")
check("GET /atendimentos/novo", s == 200 and
      ("procedimentos" in atn or "Nenhum animal cadastrado" in atn))
s, hist = get("/atendimentos")
check("GET /atendimentos (historico)", s == 200 and
      ("Valor pago" in hist or "Nenhum atendimento encontrado" in hist))

# O teste cria seus próprios dados pela interface. A aplicação não possui
# seed/demo automático; esta espécie é um registro real de teste no banco.
# Etapa 1: cadastra uma espécie (cão grande) que os animais de teste usarão.
s, r = post_e_ver("/especies/nova", {
    "tipo": "cao", "nome": "Cao Base Teste",
    "valor_consulta": "90", "valor_procedimento": "55", "porte": "grande"
})
check("POST especie base do teste", "cadastrada com sucesso" in flash_ok(r), flash_erro(r))
s, esp = get("/especies")
eid_base = id_por_nome(esp, r"<td[^>]*>(\d+)</td>\s*<td[^>]*>Cao Base Teste</td>")
print(f"  (especie base do teste: {eid_base})")

# --- filtros (5.4, valorizado) ---
# Os filtros do historico devem responder; uma data futura nao acha nada.
s, f1 = get("/atendimentos?tutor=Carlos")
check("filtro por tutor", s == 200)
s, f2 = get("/atendimentos?data_inicio=2030-01-01")
check("filtro por data (vazio)", s == 200 and "Nenhum atendimento" in f2)

# --- 5.1 CRUD de animais (registros PROPIOS do teste) ---
# Create: cadastra o animal e confere mensagem, listagem e raca exibida.
s, r = post_e_ver("/animais/novo", {"nome": "Teste Web",
                                     "tutor": "Prof Teste",
                                     "idade": "4",
                                     "especie_id": eid_base,
                                     "raca": "Labrador"})
check("POST novo animal (flash sucesso)",
      "cadastrado com sucesso" in flash_ok(r), flash_erro(r))
s, anim = get("/animais")
check("animal na listagem", "Teste Web</td>" in anim)
check("raca na listagem", "Labrador" in anim)
aid = id_por_nome(anim, r"<td[^>]*>(\d+)</td>\s*<td[^>]*>Teste Web</td>")
print(f"  (animal teste: {aid})")

# Update: altera nome e idade do animal e confere na listagem.
s, r = post_e_ver(f"/animais/{aid}/editar",
                   {"nome": "Teste Web Edit", "tutor": "Prof Teste",
                    "idade": "5", "especie_id": eid_base,
                    "raca": "Labrador"})
check("POST editar animal (flash sucesso)",
      "atualizado com sucesso" in flash_ok(r), flash_erro(r))
s, anim = get("/animais")
check("edicao refletida", "Teste Web Edit</td>" in anim)

# --- validacoes 5.5: mensagens claras, sem traceback ---
# Dados invalidos devem mostrar erro amigavel, nunca a pilha de erro do Python.
# Nome vazio:
s, r = post("/animais/novo", {"nome": "", "tutor": "x", "idade": "1",
                              "especie_id": ""})
check("campo vazio -> erro sem traceback",
      s == 200 and "nao pode ser vazio" in r and "Traceback" not in r,
      flash_erro(r))
# Idade que nao e numero:
s, r = post("/animais/novo", {"nome": "Y", "tutor": "x", "idade": "abc",
                              "especie_id": ""})
check("idade texto -> erro claro",
      s == 200 and "inteiro" in r and "Traceback" not in r,
      flash_erro(r))

# --- 5.3 atendimento: calcular, confirmar e registrar ---
# Passo 1: calcular o valor mostra a tela de confirmacao (ainda nao grava).
s, r = post_e_ver("/atendimentos/novo", {"animal_id": aid,
                                         "qtd_procedimentos": "2"})
check("calcular valor + tela de confirmacao",
      s == 200 and "Confirmar" in r and "Valor total" in r,
      flash_erro(r) or r[:150])
# Passo 2: confirmar efetivamente grava o atendimento.
s, r = post_e_ver("/atendimentos/registrar",
                  {"animal_id": aid, "qtd_procedimentos": "2"})
check("registrar atendimento (flash sucesso)",
      "registrado com sucesso" in r, flash_erro(r))
s, hist = get("/atendimentos")
check("atendimento no historico", "Teste Web Edit" in hist)
check("modal de detalhes do atendimento",
      "Detalhes do atendimento" in hist and "modal-detalhes-" in hist)

# Regra de negocio: zero procedimentos deve ser recusado.
s, r = post("/atendimentos/novo", {"animal_id": aid,
                                   "qtd_procedimentos": "0"})
check("qtd 0 -> erro claro",
      s == 200 and "maior que zero" in r and "Traceback" not in r,
      flash_erro(r))

# --- 5.2 especies: cao e gato pela web ---
# Cadastra um cao e um gato e confere se aparecem na listagem.
s, r = post_e_ver("/especies/nova",
                  {"tipo": "cao", "nome": "Cao Web Teste",
                   "valor_consulta": "100", "valor_procedimento": "50",
                   "porte": "medio"})
check("POST nova especie cao (flash sucesso)",
      "cadastrada com sucesso" in flash_ok(r), flash_erro(r))
s, esp = get("/especies")
check("especie cao listada", "Cao Web Teste" in esp)

s, r = post_e_ver("/especies/nova",
                  {"tipo": "gato", "nome": "Gato Web Teste",
                   "valor_consulta": "80", "valor_procedimento": "40",
                   "manejo_especial": "on"})
check("POST nova especie gato (flash sucesso)",
      "cadastrada com sucesso" in flash_ok(r), flash_erro(r))
s, esp = get("/especies")
check("especie gato listada", "Gato Web Teste" in esp)

# edicao da propria especie de teste
eid_teste = id_por_nome(esp, r"<td[^>]*>(\d+)</td>\s*<td[^>]*>Cao Web Teste</td>")
s, r = post_e_ver(f"/especies/{eid_teste}/editar",
                  {"tipo": "cao", "nome": "Cao Web Teste",
                   "valor_consulta": "99.90",
                   "valor_procedimento": "50", "porte": "grande"})
check("POST editar especie (flash sucesso)",
      "atualizada com sucesso" in flash_ok(r), flash_erro(r))
s, esp = get("/especies")
check("edicao de especie refletida (valor 99.90)",
      "99.90" in esp and "Cao Web Teste" in esp)

# --- remocao bloqueada (4.5/6): especie associada a animais ---
# Integridade referencial: nao pode apagar especie que ainda tem animais.
s, r = post_e_ver(f"/especies/{eid_base}/remover", {})
check("remocao de especie com animais bloqueada (flash erro)",
      "Nao e possivel remover a especie" in flash_erro(r), flash_erro(r))
s, esp = get("/especies")
check("especie com animais NAO removida (por id)",
      f"/especies/{eid_base}/editar" in esp)

# --- remocao bloqueada: animal com atendimentos ---
# O historico de atendimentos deve ser preservado: animal nao e apagado.
s, r = post_e_ver(f"/animais/{aid}/remover", {})
check("remocao de animal com atendimentos bloqueada (flash erro)",
      "atendimentos registrados" in flash_erro(r), flash_erro(r))
s, anim = get("/animais")
check("animal com atendimentos NAO removido",
      f"/animais/{aid}/editar" in anim)

# --- remocao valida: animal novo SEM atendimentos ---
# Delete: sem atendimentos, a remocao deve funcionar.
s, r = post_e_ver("/animais/novo", {"nome": "Teste Web 2",
                                    "tutor": "Outro", "idade": "1",
                                    "especie_id": ""})
check("POST novo animal 2 (flash sucesso)",
      "cadastrado com sucesso" in flash_ok(r), flash_erro(r))
s, anim = get("/animais")
aid2 = id_por_nome(anim, r"<td[^>]*>(\d+)</td>\s*<td[^>]*>Teste Web 2</td>")
s, r = post_e_ver(f"/animais/{aid2}/remover", {})
check("animal sem atendimentos removido (flash sucesso)",
      "removido com sucesso" in flash_ok(r), flash_erro(r))
s, anim = get("/animais")
check("animal some da listagem",
      f"/animais/{aid2}/editar" not in anim and aid2 is not None)

# --- 404 tratado ---
# Rota inexistente deve mostrar pagina amigavel com status 404.
s, r = get("/rota-inexistente")
check("erro 404 tratado", s == 404 and "nao encontrada" in r)

# --- polimorfismo no historico ---
# O historico mostra detalhes especificos da especie (porte ou manejo).
s, hist = get("/atendimentos")
check("detalhe polimorfico no historico",
      "Porte:" in hist or "manejo" in hist or "Taxa de manejo" in hist)

print("--- contadores na home ---")
s, home = get("/")
print(re.findall(r'class="numero">(\d+)', home))
print(f"\n{'TODOS OS TESTES OK' if falhas == 0 else str(falhas) + ' FALHAS'}")
# Codigo de saida 1 sinaliza falha para quem executou o script.
sys.exit(1 if falhas else 0)
