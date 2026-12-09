"""classe Animal: nome, tutor, idade e a especie associada (relacao 1:1).

Em linguagem simples: um Animal e o paciente da clinica. Alem dos dados
basicos (nome, tutor, idade), ele aponta para sua Especie e sua Raca, e e
ele quem "realiza" o atendimento — pedindo a Especie para calcular o preco.
Os dados sao validados nos setters, entao um Animal invalido nao existe.
"""

from models.atendimento import Atendimento


class Animal:
    """Representa um animal atendido pela clinica.

    Associacao 1:1 com Especie — cada animal tem exatamente uma especie
    (definida via associar_especie) e a clinica pode ter varios animais (1:N).

    Atributos:
        id: identificador no banco (None ate ser salvo).
        nome, tutor, idade: dados validados por propriedades (setters).
        especie / raca: objetos associados (opcionais).
    """

    def __init__(self, nome, tutor, idade, especie=None, raca=None, id=None):
        """Inicializa um animal e associa especie e raca quando informadas.

        Parametros:
            nome: nome do animal (obrigatorio).
            tutor: nome do responsavel (obrigatorio).
            idade: idade em anos (inteiro >= 0).
            especie: objeto Especie (ou subclasse), opcional.
            raca: objeto Raca, opcional.
            id: identificador vindo do banco, opcional.
        Excecoes:
            ValueError: nome/tutor vazios ou idade invalida.
        """
        self.id = id
        # Estas atribuicoes passam pelos setters, que validam os dados.
        self.nome = nome
        self.tutor = tutor
        self.idade = idade
        # Valores iniciais dos atributos internos antes de associar.
        self._especie = None
        self._raca = None
        if especie is not None:
            self.associar_especie(especie)
        if raca is not None:
            self.associar_raca(raca)

    # ------------------------------------------------------- validacoes
    @property
    def nome(self):
        """Retorna o nome do animal armazenado no atributo interno."""
        return self._nome

    @nome.setter
    def nome(self, valor):
        """Valida e grava o nome do animal sem espacos nas extremidades.

        Excecoes: ValueError se o nome for vazio ou so espacos.
        """
        if not str(valor).strip():
            raise ValueError("O nome do animal nao pode ser vazio.")
        self._nome = str(valor).strip()

    @property
    def tutor(self):
        """Retorna o nome do tutor responsavel pelo animal."""
        return self._tutor

    @tutor.setter
    def tutor(self, valor):
        """Valida e grava o nome do tutor sem espacos nas extremidades.

        Excecoes: ValueError se o nome for vazio ou so espacos.
        """
        if not str(valor).strip():
            raise ValueError("O nome do tutor nao pode ser vazio.")
        self._tutor = str(valor).strip()

    @property
    def idade(self):
        """Retorna a idade do animal em anos."""
        return self._idade

    @idade.setter
    def idade(self, valor):
        """Converte a idade para inteiro e impede valores negativos.

        Excecoes: ValueError se nao for numero inteiro ou for negativa.
        """
        try:
            valor = int(valor)
        except (TypeError, ValueError):
            raise ValueError("A idade deve ser um numero inteiro (anos).")
        if valor < 0:
            raise ValueError("A idade nao pode ser negativa.")
        self._idade = valor

    # ------------------------------------------------------- associacao
    @property
    def especie(self):
        """Retorna a especie atualmente associada ao animal."""
        return self._especie

    def associar_especie(self, especie):
        """Vincula ou remove a especie do animal.

        ``None`` remove a associacao. Isso permite editar um cadastro e
        deixar o animal temporariamente sem especie; o atendimento continua
        bloqueado por ``realizar_atendimento`` enquanto essa associacao nao
        for refeita.
        """
        self._especie = especie

    @property
    def especie_id(self):
        """FK idEspecie usada pela camada de persistencia.

        Retorna o id da especie associada, ou None se nao houver.
        """
        return self._especie.id if self._especie is not None else None

    @property
    def raca(self):
        """Retorna a raca atualmente associada ao animal."""
        return self._raca

    def associar_raca(self, raca):
        """Vincula uma raça real ao animal.

        Parametro:
            raca: objeto Raca (ou None para remover o vinculo).
        """
        self._raca = raca

    @property
    def raca_id(self):
        """FK idRaca usada pela camada de persistência.

        Retorna o id da raca associada, ou None se nao houver.
        """
        return self._raca.id if self._raca is not None else None

    # ----------------------------------------------------- atendimento
    def realizar_atendimento(self, qtd_procedimentos, repositorio=None,
                             data=None):
        """Cria e persiste um Atendimento deste animal.

        Parametros:
            qtd_procedimentos: inteiro maior que zero.
            repositorio: DAO de atendimentos; se informado, grava no banco.
            data: data/hora do atendimento (None = agora).
        Retorno: o objeto Atendimento criado.

        Regras/excecoes exigidas no trabalho:
            - qtd de procedimentos zero ou negativa -> ValueError
            - animal sem especie associada         -> ValueError
        """
        # isinstance(..., int) tambem rejeita textos, decimais e None.
        if not isinstance(qtd_procedimentos, int) or qtd_procedimentos <= 0:
            raise ValueError(
                "Quantidade de procedimentos invalida: "
                "informe um inteiro maior que zero.")
        # Sem especie nao ha como calcular o preco: bloqueia o atendimento.
        if self._especie is None:
            raise ValueError(
                f"O animal '{self.nome}' nao possui especie associada. "
                "Associe uma especie antes de realizar o atendimento.")

        # polimorfismo: cada especie calcula o valor do seu jeito
        valor = self._especie.calcular_valor(qtd_procedimentos)
        atendimento = Atendimento(animal=self,
                                  qtd_procedimentos=qtd_procedimentos,
                                  valor=valor, data=data)
        if repositorio is not None:
            atendimento.registrar(repositorio)
        return atendimento

    def exibir_dados(self):
        """Monta uma linha de texto com os dados principais do animal.

        Retorno: texto como "Rex | tutor: Maria | 5 ano(s) | especie: ...".
        """
        especie_nome = self._especie.nome if self._especie else "sem especie"
        raca_nome = self._raca.nome if self._raca else "sem raca"
        return (f"{self.nome} | tutor: {self.tutor} | "
                f"{self.idade} ano(s) | especie: {especie_nome} | "
                f"raca: {raca_nome}")

    def __str__(self):
        """Permite exibir o animal usando o mesmo texto de exibir_dados."""
        return self.exibir_dados()
