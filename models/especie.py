"""classes de especie: Especie (superclasse), Cao e Gato.

Pilares demonstrados: abstracao, heranca e polimorfismo.
Cada especie sabe calcular o valor de um atendimento (calcular_valor)
e apresentar seus detalhes de forma polimorfica (imprimir_detalhes).
"""

VALOR_CONSULTA_PADRAO = 80.0
VALOR_PROCEDIMENTO_PADRAO = 50.0


class Especie:
    """Superclasse que representa uma especie generica de animal.

    Atributos:
        nome: nome da especie (ex.: 'Coelho', 'Ave').
        valor_consulta: valor base da consulta (R$).
        valor_procedimento: valor cobrado por procedimento (R$).
    """

    TIPO = "especie"

    def __init__(self, nome, valor_consulta=VALOR_CONSULTA_PADRAO,
                 valor_procedimento=VALOR_PROCEDIMENTO_PADRAO, id=None):
        """Cria uma especie validando nome, consulta e preco do procedimento."""
        if not str(nome).strip():
            raise ValueError("O nome da especie nao pode ser vazio.")
        self._nome = str(nome).strip()
        try:  # entrada invalida -> mensagem clara (sem 'invalid literal')
            valor_consulta = float(valor_consulta)
            valor_procedimento = float(valor_procedimento)
        except (TypeError, ValueError):
            raise ValueError("Valores da especie devem ser numericos "
                             "(ex.: 80.00).")
        if valor_consulta < 0 or valor_procedimento < 0:
            raise ValueError("Valores da especie nao podem ser negativos.")
        self._valor_consulta = valor_consulta
        self._valor_procedimento = valor_procedimento
        self.id = id  # preenchido pelo repositorio apos inserir

    # ------------------------------------------------------------- props
    @property
    def nome(self):
        """Retorna o nome da especie."""
        return self._nome

    @nome.setter
    def nome(self, valor):
        """Valida e atualiza o nome da especie."""
        if not str(valor).strip():
            raise ValueError("O nome da especie nao pode ser vazio.")
        self._nome = str(valor).strip()

    @property
    def valor_consulta(self):
        """Retorna o valor base cobrado pela consulta."""
        return self._valor_consulta

    @valor_consulta.setter
    def valor_consulta(self, valor):
        """Converte, valida e atualiza o valor da consulta."""
        try:
            valor = float(valor)
        except (TypeError, ValueError):
            raise ValueError("Valor da consulta deve ser numerico.")
        if valor < 0:
            raise ValueError("Valor da consulta nao pode ser negativo.")
        self._valor_consulta = valor

    @property
    def valor_procedimento(self):
        """Retorna o valor cobrado por cada procedimento."""
        return self._valor_procedimento

    @valor_procedimento.setter
    def valor_procedimento(self, valor):
        """Converte, valida e atualiza o valor de cada procedimento."""
        try:
            valor = float(valor)
        except (TypeError, ValueError):
            raise ValueError("Valor do procedimento deve ser numerico.")
        if valor < 0:
            raise ValueError("Valor do procedimento nao pode ser negativo.")
        self._valor_procedimento = valor

    # ------------------------------------------------------- calculo/preco
    def calcular_valor(self, qtd_procedimentos):
        """Retorna o valor total: consulta + (procedimentos x unitario).

        Metodo polimorfico: as subclasses sobrescrevem para aplicar
        variacoes de preco (porte do cao, manejo especial do gato).
        """
        if not isinstance(qtd_procedimentos, int) or qtd_procedimentos <= 0:
            raise ValueError(
                "Quantidade de procedimentos deve ser um inteiro maior que zero.")
        return self._valor_consulta + qtd_procedimentos * self._valor_procedimento

    # ---------------------------------------------------------- descricao
    def detalhes(self):
        """Texto com as informacoes proprias da especie (sobrescrito)."""
        return f"Consulta R$ {self._valor_consulta:.2f} | " \
               f"Procedimento R$ {self._valor_procedimento:.2f}"

    def imprimir_detalhes(self, atendimento):
        """Metodo POLIMORFICO: monta o resumo completo do atendimento.

        Recebe um Atendimento e devolve uma string com especie, animal,
        tutor e valor total. As subclasses acrescentam informacoes proprias.
        """
        animal = atendimento.animal
        return (
            f"Especie: {self._nome} | Animal: {animal.nome} | "
            f"Tutor: {animal.tutor} | "
            f"Procedimentos: {atendimento.qtd_procedimentos} | "
            f"Valor total: R$ {atendimento.valor:.2f} | "
            f"Detalhes: {self.detalhes()}"
        )

    @classmethod
    def from_row(cls, row, tipo=None):
        """Reconstroi a subclasse correta a partir de uma linha do banco.

        A coluna 'tipo' da tabela 'especie' indica qual classe instanciar,
        preservando o polimorfismo na leitura (padrao da persistencia).
        """
        tipo = tipo or (row[4] if len(row) > 4 else "especie")
        id_, nome, valor_consulta, valor_procedimento = row[0], row[1], row[2], row[3]

        if tipo == "cao":
            porte = row[5] if len(row) > 5 else "medio"
            return Cao(nome, valor_consulta, valor_procedimento, porte=porte, id=id_)
        if tipo == "gato":
            # row = (id, nome, valor_consulta, valor_procedimento, tipo,
            #        porte, manejo_especial)  -> manejo esta no indice 6
            manejo = bool(row[6]) if len(row) > 6 else False
            return Gato(nome, valor_consulta, valor_procedimento,
                        manejo_especial=manejo, id=id_)
        return Especie(nome, valor_consulta, valor_procedimento, id=id_)

    def __str__(self):
        """Retorna o nome da especie acompanhado dos seus valores."""
        return f"{self._nome} ({self.detalhes()})"


class Cao(Especie):
    """Subclasse de Especie: acrescenta o porte (pequeno/medio/grande).

    O valor da consulta sofre acrecimo percentual conforme o porte:
        pequeno -> 0%   medio -> +20%   grande -> +50%
    """

    TIPO = "cao"
    ACRESCIMO_PORTE = {"pequeno": 0.0, "medio": 0.20, "grande": 0.50}

    def __init__(self, nome, valor_consulta=VALOR_CONSULTA_PADRAO,
                 valor_procedimento=VALOR_PROCEDIMENTO_PADRAO,
                 porte="medio", id=None):
        """Cria um cao e valida o porte depois de inicializar os dados comuns."""
        super().__init__(nome, valor_consulta, valor_procedimento, id=id)
        self.porte = porte  # usa a property (valida o valor)

    @property
    def porte(self):
        """Retorna o porte definido para o cao."""
        return self._porte

    @porte.setter
    def porte(self, valor):
        """Normaliza e valida o porte do cao."""
        valor = str(valor).strip().lower()
        if valor not in self.ACRESCIMO_PORTE:
            raise ValueError(
                "Porte invalido. Use: pequeno, medio ou grande.")
        self._porte = valor

    @property
    def acrecimo_percentual(self):
        """Retorna o percentual de acrescimo correspondente ao porte."""
        return self.ACRESCIMO_PORTE[self._porte]

    def calcular_valor(self, qtd_procedimentos):
        """Sobrescrita: consulta com acrecimo do porte + procedimentos."""
        base = super().calcular_valor(qtd_procedimentos)
        consulta_com_acrecimo = self._valor_consulta * (1 + self.acrecimo_percentual)
        return consulta_com_acrecimo + qtd_procedimentos * self._valor_procedimento

    def detalhes(self):
        """Retorna os valores da consulta e do procedimento, incluindo o porte."""
        return (f"Cao | porte: {self._porte} "
                f"(acrecimo {self.acrecimo_percentual:.0%}) | "
                f"Consulta R$ {self._valor_consulta:.2f} | "
                f"Procedimento R$ {self._valor_procedimento:.2f}")

    def imprimir_detalhes(self, atendimento):
        """Sobrescrita polimorfica: acrescenta o porte do animal."""
        return super().imprimir_detalhes(atendimento) + \
            f" | Porte: {self._porte}"


class Gato(Especie):
    """Subclasse de Especie: acrescenta manejo_especial (bool).

    Quando manejo_especial = True (animal agitado ou agressivo),
    soma-se uma taxa fixa de manejo ao atendimento.
    """

    TIPO = "gato"
    TAXA_MANEJO = 40.0  # taxa fixa em R$

    def __init__(self, nome, valor_consulta=VALOR_CONSULTA_PADRAO,
                 valor_procedimento=VALOR_PROCEDIMENTO_PADRAO,
                 manejo_especial=False, id=None):
        """Cria um gato e registra se ele precisa de manejo especial."""
        super().__init__(nome, valor_consulta, valor_procedimento, id=id)
        self.manejo_especial = bool(manejo_especial)

    @property
    def taxa_manejo(self):
        """Retorna a taxa fixa de manejo ou zero quando ela nao se aplica."""
        return self.TAXA_MANEJO if self.manejo_especial else 0.0

    def calcular_valor(self, qtd_procedimentos):
        """Sobrescrita: soma a taxa de manejo quando aplicavel."""
        return super().calcular_valor(qtd_procedimentos) + self.taxa_manejo

    def detalhes(self):
        """Retorna os valores do gato e informa se ha manejo especial."""
        manejo = (f"manejo especial: SIM (+R$ {self.TAXA_MANEJO:.2f})"
                  if self.manejo_especial else "manejo especial: nao")
        return (f"Gato | {manejo} | "
                f"Consulta R$ {self._valor_consulta:.2f} | "
                f"Procedimento R$ {self._valor_procedimento:.2f}")

    def imprimir_detalhes(self, atendimento):
        """Sobrescrita polimorfica: acrescenta a taxa de manejo."""
        texto = super().imprimir_detalhes(atendimento)
        if self.manejo_especial:
            texto += f" | Taxa de manejo: R$ {self.TAXA_MANEJO:.2f}"
        return texto
