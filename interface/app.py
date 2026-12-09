"""Arquivo: interface/app.py
Aplicacao web Flask — interface do Sistema de Gerenciamento da Clinica Veterinaria.

Atende a secao 5 do trabalho (interface web: Flask + Jinja2), com layout
de dashboard (menu lateral) e cadastros em modal:
  5.1 gerenciamento de animais   5.2 gerenciamento de especies
  5.3 atendimento                5.4 historico de atendimentos
  5.5 tratamento de erros na interface (mensagens claras, sem traceback)
"""

# Recursos do Flask usados pelas rotas, pelos formulários e pelas mensagens
# exibidas na interface.
import os
from datetime import datetime

from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)

from database.conexao import ConexaoBD
from database.repo_animal import RepositorioAnimal
from database.repo_atendimento import RepositorioAtendimento
from database.repo_especie import RepositorioEspecie
from database.repo_raca import RepositorioRaca
from models.animal import Animal
from models.atendimento import Atendimento
from models.clinica import Clinica
from models.especie import Cao, Especie, Gato

app = Flask(__name__)
# A chave permite que o Flask mantenha mensagens flash e dados temporários
# da sessão entre uma requisição e outra.
app.secret_key = os.environ.get(
    "CLINICA_SECRET_KEY", "chave-desenvolvimento-clinica-ifpi")

# --------------------------------------------------------------- dependencias
# Os repositórios concentram o acesso ao banco. As instâncias são compartilhadas
# pelas rotas para preservar a separação entre interface e persistência.
repo_especie = RepositorioEspecie()
repo_raca = RepositorioRaca()
repo_animal = RepositorioAnimal(repo_especie=repo_especie, repo_raca=repo_raca)
repo_atendimento = RepositorioAtendimento(repo_animal=repo_animal)
# Clinica reúne operações de negócio relacionadas aos animais.
clinica = Clinica("Clinica Veterinaria IFPI", repo_animal)

# Opções utilizadas pelos formulários de cadastro de espécies e animais.
OPCOES_ESPECIE = [
    ("especie", "Espécie genérica"),
    ("cao", "Cão"),
    ("gato", "Gato"),
]
# Portes possíveis para cães (usados no <select> do formulário de espécie).
PORTES = ["pequeno", "medio", "grande"]


def tratar_erro(erro):
    """Converte exceções em mensagens claras (5.5) sem traceback.

    A mensagem é enviada com flash() na categoria "erro" e aparece na
    próxima página renderizada (ver base.html).
    """
    # Erros previstos podem ser apresentados diretamente ao usuário.
    if isinstance(erro, (ValueError, ConnectionError)):
        flash(str(erro), "erro")
    else:
        # Erros inesperados são registrados para diagnóstico, mas o traceback
        # não é exposto na página.
        app.logger.exception("Erro inesperado")
        flash(f"Erro inesperado: {type(erro).__name__}", "erro")


def _inteiro(texto, rotulo):
    """Converte um campo de formulário em inteiro com mensagem clara."""
    try:
        return int(str(texto).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{rotulo} invalido: informe um numero inteiro.")


def _data_filtro(texto, rotulo):
    """Valida uma data ISO recebida pelo filtro do histórico."""
    texto = str(texto or "").strip()
    if not texto:
        return None
    try:
        datetime.strptime(texto, "%Y-%m-%d")
    except ValueError as erro:
        raise ValueError(
            f"{rotulo} invalida: use uma data no formato AAAA-MM-DD."
        ) from erro
    return texto


def _composicao_valor_atendimento(animal, qtd_procedimentos, valor_total):
    """Monta a composição do preço para a tela de confirmação.

    O cálculo oficial continua sendo feito pelo método polimórfico da
    espécie. Esta função apenas organiza os mesmos valores para explicar ao
    usuário como o total foi formado.
    """
    # Os valores são separados para que a tela mostre como o total foi obtido.
    especie = animal.especie
    consulta_base = float(especie.valor_consulta)
    valor_unitario = float(especie.valor_procedimento)
    subtotal_procedimentos = qtd_procedimentos * valor_unitario
    adicional_porte = 0.0
    taxa_manejo = 0.0
    consulta_aplicada = consulta_base

    if hasattr(especie, "acrecimo_percentual"):
        adicional_porte = consulta_base * especie.acrecimo_percentual
        consulta_aplicada = consulta_base + adicional_porte
    elif hasattr(especie, "taxa_manejo"):
        taxa_manejo = float(especie.taxa_manejo)

    return {
        "consulta_base": consulta_base,
        "consulta_aplicada": consulta_aplicada,
        "valor_unitario": valor_unitario,
        "qtd_procedimentos": qtd_procedimentos,
        "subtotal_procedimentos": subtotal_procedimentos,
        "adicional_porte": adicional_porte,
        "taxa_manejo": taxa_manejo,
        "valor_total": float(valor_total),
    }


# ---------------------------------------------------------- paginas base
@app.route("/")
def index():
    """Rota: GET /  — página inicial (dashboard).

    Mostra os totais de animais, espécies e atendimentos.
    Renderiza: index.html. Se o banco falhar, mostra erro e totais zerados.
    """
    try:
        # O dashboard mostra apenas contagens; os dados completos ficam nas
        # páginas específicas de animais, espécies e atendimentos.
        total_animais = len(repo_animal.listar())
        total_especies = len(repo_especie.listar())
        total_atendimentos = repo_atendimento.contar()
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        total_animais = total_especies = total_atendimentos = 0
    return render_template("index.html", total_animais=total_animais,
                           total_especies=total_especies,
                           total_atendimentos=total_atendimentos)


def _listar_animais_page(modal=None, form_action=None, valores=None,
                         busca=""):
    """Monta a pagina de animais, aplicando a busca informada.

    A busca e feita sobre nome do animal, tutor, especie e raca. O filtro e
    executado depois da leitura pelo DAO para manter o repositorio simples e
    preservar a mesma experiencia de pesquisa da tela de atendimentos.
    """
    try:
        animais = clinica.listar_animais()
        especies = repo_especie.listar()
        termo = str(busca or "").strip().lower()
        if termo:
            animais = [animal for animal in animais if termo in (
                f"{animal.nome} {animal.tutor} "
                f"{animal.especie.nome if animal.especie else ''} "
                f"{animal.raca.nome if animal.raca else ''}"
            ).lower()]
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        animais, especies = [], []
    return render_template("animais.html", animais=animais,
                           especies=especies, modal=modal,
                           form_action=form_action or url_for("novo_animal"),
                           valores=valores or {}, busca=busca or "")


# ------------------------------------------------------- 5.1 animais
@app.route("/animais")
def listar_animais():
    """Rota: GET /animais?busca=texto — lista os animais.

    O parâmetro opcional "busca" filtra por nome, tutor, espécie ou raça.
    Renderiza: animais.html (via _listar_animais_page).
    """
    return _listar_animais_page(busca=request.args.get("busca", ""))


def _especie_do_form(form):
    """Obtém a espécie selecionada no formulário de animal."""
    especie_id = form.get("especie_id", "")
    if especie_id:
        especie = repo_especie.buscar(_inteiro(especie_id, "Especie"))
        if especie is None:
            raise ValueError("A especie selecionada nao existe mais.")
        return especie
    return None  # animal sem especie (permitido; atendimento exigira especie)


def _raca_do_form(form, especie):
    """Cria/recupera uma raça vinculada ao tipo e ao porte da espécie."""
    nome = form.get("raca", "").strip()
    if not nome:
        return None
    if especie is None:
        raise ValueError("Associe uma especie antes de informar a raca.")
    porte = getattr(especie, "porte", None) if especie.TIPO == "cao" else None
    return repo_raca.obter_ou_criar(nome, especie.TIPO, porte)


@app.route("/animais/novo", methods=["GET", "POST"])
def novo_animal():
    """Rota: GET/POST /animais/novo — cadastro de animal.

    GET: mostra a lista de animais com o modal de cadastro aberto.
    POST: valida e grava o animal; em sucesso redireciona para /animais
    com mensagem; em erro reabre o modal mantendo o que foi digitado.
    """
    valores = {}
    if request.method == "POST":
        try:
            # A espécie e a raça são resolvidas antes da criação do animal para
            # validar os vínculos e reaproveitar raças já existentes.
            especie = _especie_do_form(request.form)
            animal = Animal(nome=request.form.get("nome", ""),
                            tutor=request.form.get("tutor", ""),
                            idade=request.form.get("idade", ""),
                            especie=especie,
                            raca=_raca_do_form(request.form, especie))
            clinica.adicionar_animal(animal)
            flash(f"Animal '{animal.nome}' cadastrado com sucesso!", "ok")
            return redirect(url_for("listar_animais"))
        except (ValueError, ConnectionError) as erro:
            tratar_erro(erro)          # 5.5: mensagem clara, sem traceback
            valores = dict(request.form)  # reabre o modal com o que foi digitado
    return _listar_animais_page(modal="novo",
                                form_action=url_for("novo_animal"),
                                valores=valores)


@app.route("/animais/<int:animal_id>/editar", methods=["GET", "POST"])
def editar_animal(animal_id):
    """Rota: GET/POST /animais/<animal_id>/editar — edição de animal.

    GET: abre o modal de edição preenchido com os dados atuais.
    POST: grava as alterações e redireciona para /animais; em erro,
    reabre o modal com os valores digitados.
    """
    valores = {}
    try:
        animal = clinica.buscar_animal(animal_id)
        if animal is None:
            raise ValueError("Animal nao encontrado.")
        if request.method == "POST":
            # Atualiza os campos enviados e mantém a mesma validação do
            # cadastro, inclusive para espécie e raça.
            try:
                animal.nome = request.form.get("nome", "")
                animal.tutor = request.form.get("tutor", "")
                animal.idade = request.form.get("idade", "")
                especie = _especie_do_form(request.form)
                animal.associar_especie(especie)
                animal.associar_raca(_raca_do_form(request.form, especie))
                clinica.editar_animal(animal)
                flash(f"Animal '{animal.nome}' atualizado com sucesso!", "ok")
                return redirect(url_for("listar_animais"))
            except (ValueError, ConnectionError) as erro:
                tratar_erro(erro)
                valores = dict(request.form)  # modal de edicao reaberto
        else:
            valores = {"nome": animal.nome, "tutor": animal.tutor,
                       "idade": str(animal.idade),
                       "especie_id": str(animal.especie_id or ""),
                       "raca": animal.raca.nome if animal.raca else ""}
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        return redirect(url_for("listar_animais"))
    return _listar_animais_page(modal="editar",
                                form_action=url_for(
                                    "editar_animal", animal_id=animal_id),
                                valores=valores)


@app.route("/animais/<int:animal_id>/remover", methods=["POST"])
def remover_animal(animal_id):
    """Rota: POST /animais/<animal_id>/remover — exclui um animal.

    Respeita as restrições do banco (ex.: animal com atendimentos não pode
    ser removido). Sempre redireciona para /animais com uma mensagem.
    """
    try:
        clinica.remover_animal(animal_id)
        flash("Animal removido com sucesso!", "ok")
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)  # bloqueio de FK vira mensagem clara (4.5/6)
    return redirect(url_for("listar_animais"))


# ------------------------------------------------------- 5.2 especies
def _listar_especies_page(modal=None, form_action=None, valores=None):
    """Monta o contexto da pagina de especies (lista + modal)."""
    try:
        especies = repo_especie.listar()
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        especies = []
    return render_template("especies.html", especies=especies, modal=modal,
                           form_action=form_action or url_for("nova_especie"),
                           valores=valores or {},
                           opcoes_tipo=OPCOES_ESPECIE, opcoes_porte=PORTES)


@app.route("/especies")
def listar_especies():
    """Rota: GET /especies — lista as espécies. Renderiza especies.html."""
    return _listar_especies_page()


def _especie_do_form_especie(form, especie_id=None):
    """Le o formulario de especie e monta a subclasse correta."""
    tipo = form.get("tipo", "especie")
    nome = form.get("nome", "")
    valor_consulta = form.get("valor_consulta", "")
    valor_procedimento = form.get("valor_procedimento", "")

    if tipo == "cao":
        return Cao(nome, valor_consulta, valor_procedimento,
                   porte=form.get("porte", ""), id=especie_id)
    if tipo == "gato":
        return Gato(nome, valor_consulta, valor_procedimento,
                    manejo_especial=form.get("manejo_especial") == "on",
                    id=especie_id)
    return Especie(nome, valor_consulta, valor_procedimento, id=especie_id)


@app.route("/especies/nova", methods=["GET", "POST"])
def nova_especie():
    """Rota: GET/POST /especies/nova — cadastro de espécie.

    GET: lista com o modal de cadastro aberto.
    POST: grava a espécie (genérica, cão ou gato) e redireciona para
    /especies; em erro reabre o modal com os dados digitados.
    """
    valores = {}
    if request.method == "POST":
        try:
            especie = _especie_do_form_especie(request.form)
            repo_especie.inserir(especie)
            flash(f"Especie '{especie.nome}' cadastrada com sucesso!", "ok")
            return redirect(url_for("listar_especies"))
        except (ValueError, ConnectionError) as erro:
            tratar_erro(erro)
            valores = dict(request.form)  # modal reaberto com os dados
    return _listar_especies_page(modal="novo",
                                 form_action=url_for("nova_especie"),
                                 valores=valores)


@app.route("/especies/<int:especie_id>/editar", methods=["GET", "POST"])
def editar_especie(especie_id):
    """Rota: GET/POST /especies/<especie_id>/editar — edição de espécie.

    GET: abre o modal de edição preenchido (o tipo não pode ser mudado).
    POST: atualiza a espécie e redireciona para /especies; em erro,
    reabre o modal com os valores digitados.
    """
    valores = {}
    try:
        especie = repo_especie.buscar(especie_id)
        if especie is None:
            raise ValueError("Especie nao encontrada.")
        if request.method == "POST":
            # nome, precos e campos proprios (porte/manejo) atualizados
            nova = _especie_do_form_especie(request.form,
                                            especie_id=especie_id)
            repo_especie.atualizar(nova)
            flash(f"Especie '{nova.nome}' atualizada com sucesso!", "ok")
            return redirect(url_for("listar_especies"))
        # o tipo nao muda na edicao; os campos aparecem conforme ele
        valores = {"tipo": especie.TIPO, "nome": especie.nome,
                   "valor_consulta": str(especie.valor_consulta),
                   "valor_procedimento": str(especie.valor_procedimento),
                   "porte": getattr(especie, "porte", "") or "",
                   "manejo_especial": getattr(especie, "manejo_especial",
                                              False)}
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        if request.method == "POST":
            valores = dict(request.form)
            return _listar_especies_page(
                modal="editar",
                form_action=url_for("editar_especie",
                                    especie_id=especie_id),
                valores=valores)
        return redirect(url_for("listar_especies"))
    return _listar_especies_page(
        modal="editar",
        form_action=url_for("editar_especie", especie_id=especie_id),
        valores=valores)


@app.route("/especies/<int:especie_id>/remover", methods=["POST"])
def remover_especie(especie_id):
    """Rota: POST /especies/<especie_id>/remover — exclui uma espécie.

    Só funciona se nenhum animal usar a espécie. Redireciona para
    /especies com mensagem de sucesso ou erro.
    """
    try:
        repo_especie.excluir(especie_id)
        flash("Especie removida com sucesso!", "ok")
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)  # especie associada a animais -> mensagem clara
    return redirect(url_for("listar_especies"))


# ----------------------------------------------------- 5.3 atendimento
def _pagina_atendimento(valores=None, atendimento=None, animal=None,
                        composicao=None):
    """Renderiza o formulário de atendimento e sua eventual prévia."""
    try:
        animais = clinica.listar_animais()
    except (ValueError, ConnectionError) as erro:
        tratar_erro(erro)
        animais = []
    return render_template("atendimento_form.html", animais=animais,
                           valores=valores or {}, atendimento=atendimento,
                           animal=animal,
                           composicao=composicao,
                           abrir_modal_atendimento=(atendimento is None))


@app.route("/atendimentos/novo", methods=["GET", "POST"])
def novo_atendimento():
    """Rota: GET/POST /atendimentos/novo — novo atendimento (2 etapas).

    GET: mostra o formulário (e limpa qualquer prévia pendente da sessão).
    POST: calcula o valor e renderiza atendimento_form.html com a tela de
    confirmação; NADA é gravado ainda (ver registrar_atendimento).
    """
    if request.method == "POST":
        valores = {"animal_id": request.form.get("animal_id", ""),
                   "qtd_procedimentos":
                       request.form.get("qtd_procedimentos", "1")}
        try:
            animal_id = _inteiro(valores["animal_id"], "Animal")
            qtd = _inteiro(valores["qtd_procedimentos"],
                           "Quantidade de procedimentos")
            animal = repo_animal.buscar(animal_id)
            if animal is None:
                raise ValueError("Animal nao encontrado.")

            # Valida as regras antes de registrar (quantidade positiva e
            # espécie existente) e calcula o valor de forma polimórfica.
            atendimento = animal.realizar_atendimento(qtd)
            composicao = _composicao_valor_atendimento(
                animal, qtd, atendimento.valor)

            # Guarda a prévia na sessão. O valor confirmado será exatamente o
            # valor persistido, mesmo que a espécie mude antes do clique final.
            session["atendimento_pendente"] = {
                "animal_id": animal.id,
                "especie_id": animal.especie_id,
                "qtd_procedimentos": qtd,
                "valor": float(atendimento.valor),
            }

            # O atendimento só é salvo após o usuário confirmar o valor.
            return _pagina_atendimento(valores=valores,
                                       atendimento=atendimento, animal=animal,
                                       composicao=composicao)
        except (ValueError, ConnectionError, TypeError) as erro:
            tratar_erro(erro)
            return _pagina_atendimento(valores=valores)
    # Uma prévia antiga não deve reaparecer em uma nova abertura do fluxo.
    session.pop("atendimento_pendente", None)
    return _pagina_atendimento()


@app.route("/atendimentos/registrar", methods=["POST"])
def registrar_atendimento():
    """Rota: POST /atendimentos/registrar — grava o atendimento confirmado.

    Confere se os dados batem com a prévia guardada na sessão. Em sucesso
    redireciona para o histórico (/atendimentos); em erro volta para
    /atendimentos/novo com mensagem.
    """
    try:
        animal_id = _inteiro(request.form.get("animal_id", 0), "Animal")
        qtd = _inteiro(request.form.get("qtd_procedimentos", 0),
                       "Quantidade de procedimentos")
        pendente = session.get("atendimento_pendente")
        if not pendente:
            raise ValueError(
                "A confirmação expirou. Calcule o valor novamente antes "
                "de registrar o atendimento.")
        if (int(pendente["animal_id"]) != animal_id or
                int(pendente["qtd_procedimentos"]) != qtd):
            session.pop("atendimento_pendente", None)
            raise ValueError(
                "Os dados do atendimento foram alterados. Calcule o valor "
                "novamente antes de confirmar.")
        animal = repo_animal.buscar(animal_id)
        if animal is None:
            raise ValueError("Animal nao encontrado.")

        if animal.especie_id != int(pendente["especie_id"]):
            session.pop("atendimento_pendente", None)
            raise ValueError(
                "A especie do animal foi alterada. Calcule o valor "
                "novamente antes de confirmar.")

        # Mantém as validações de domínio, mas usa o valor da prévia para
        # impedir divergência entre o que foi mostrado e o que será gravado.
        animal.realizar_atendimento(qtd)
        atendimento = Atendimento(
            animal=animal,
            qtd_procedimentos=qtd,
            valor=float(pendente["valor"]),
        )

        atendimento.registrar(repo_atendimento)
        session.pop("atendimento_pendente", None)
        flash(
            f"Atendimento de '{animal.nome}' registrado com sucesso: "
            f"{qtd} procedimento(s) — R$ {atendimento.valor:.2f}.", "ok")
        return redirect(url_for("historico_atendimentos"))
    except (ValueError, ConnectionError, TypeError) as erro:
        tratar_erro(erro)
        return redirect(url_for("novo_atendimento"))


# ------------------------------------------- 5.4 historico (com filtros)
@app.route("/atendimentos")
def historico_atendimentos():
    """Rota: GET /atendimentos — histórico de atendimentos.

    Filtros opcionais na URL: animal_id, tutor, data_inicio e data_fim
    (AAAA-MM-DD). Renderiza historico.html.
    """
    # Os filtros são opcionais e chegam pela query string da URL.
    animal_id = request.args.get("animal_id", "").strip()
    tutor = request.args.get("tutor", "").strip()
    data_inicio = request.args.get("data_inicio", "").strip()
    data_fim = request.args.get("data_fim", "").strip()

    if animal_id:
        # Entrada inválida no filtro não interrompe a página: é substituída
        # por um filtro vazio e uma mensagem clara é exibida ao usuário.
        try:
            int(animal_id)
        except ValueError:
            flash("Filtro de animal invalido: selecione um da lista.", "erro")
            animal_id = ""

    try:
        data_inicio_sql = _data_filtro(data_inicio, "Data inicial")
        data_fim_sql = _data_filtro(data_fim, "Data final")
        if (data_inicio_sql and data_fim_sql and
                data_inicio_sql > data_fim_sql):
            raise ValueError(
                "A data inicial nao pode ser posterior a data final.")
        atendimentos = repo_atendimento.listar(
            animal_id=int(animal_id) if animal_id else None,
            tutor=tutor or None,
            data_inicio=data_inicio_sql,
            data_fim=data_fim_sql,
        )
        animais = clinica.listar_animais()
    except (ValueError, ConnectionError, TypeError) as erro:
        tratar_erro(erro)
        atendimentos, animais = [], []

    return render_template("historico.html", atendimentos=atendimentos,
                           animais=animais,
                           filtros={"animal_id": animal_id, "tutor": tutor,
                                    "data_inicio": data_inicio,
                                    "data_fim": data_fim})


# ------------------------------------------------- 5.5 tratamento de erros
@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    """Tratador de erro HTTP 404 (URL inexistente): renderiza erro.html."""
    return render_template("erro.html", codigo=404,
                           mensagem="Pagina nao encontrada."), 404


@app.errorhandler(500)
def erro_interno(erro):
    """Tratador de erro HTTP 500 (falha interna): renderiza erro.html."""
    # O traceback fica apenas nos logs do servidor, nunca na resposta HTML.
    return render_template(
        "erro.html", codigo=500,
        mensagem="Erro interno. Verifique o banco de dados (MySQL/XAMPP)."
    ), 500


def criar_app():
    """Prepara a aplicação Flask para ser executada pelo ``main.py``.

    A conexão com o banco é tentada antecipadamente para criar o schema, mas
    uma falha temporária do MySQL não impede o servidor web de iniciar. As
    rotas continuam tratando ``ConnectionError`` e exibem uma mensagem clara;
    quando o banco voltar, a próxima requisição poderá reconectar
    automaticamente por meio de ``ConexaoBD.get_conexao()``.
    """
    # O Flask pode servir a interface mesmo durante uma indisponibilidade
    # temporaria do banco; as operacoes de dados tratam o erro nas rotas.
    try:
        # garante banco e tabelas quando o MySQL estiver disponivel (4.1/4.2)
        ConexaoBD.get_conexao()
        app.logger.info("Banco de dados conectado e schema verificado.")
    except ConnectionError as erro:
        app.logger.warning(
            "Banco indisponivel na inicializacao; o servidor continuara "
            "ativo e tentara reconectar nas requisicoes: %s", erro)
    return app
