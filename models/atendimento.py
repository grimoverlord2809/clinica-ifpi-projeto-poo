"""classe Atendimento: registra um atendimento e exibe resumo formatado."""

from datetime import datetime


class Atendimento:
    """Registra um atendimento: animal, procedimentos e valor pago.

    Registros sao imutaveis (CRUD apenas Create e Read, conforme o
    item 4.4 do trabalho).
    """

    def __init__(self, animal, qtd_procedimentos, valor, data=None, id=None):
        """Cria um atendimento, normalizando valor e data para o modelo."""
        if animal is None:
            raise ValueError("O atendimento precisa de um animal.")
        self.id = id
        self.animal = animal
        self.qtd_procedimentos = qtd_procedimentos
        self.valor = float(valor)
        # data pode chegar como datetime, str (ISO) ou None (agora)
        if data is None:
            self.data = datetime.now()
        elif isinstance(data, datetime):
            self.data = data
        else:
            self.data = datetime.fromisoformat(str(data))

    @property
    def data_formatada(self):
        """Retorna a data no formato amigavel usado na tela."""
        return self.data.strftime("%d/%m/%Y %H:%M")

    @property
    def data_iso(self):
        """Formato usado no banco (MySQL DATETIME) e em filtros."""
        return self.data.strftime("%Y-%m-%d %H:%M:%S")

    def registrar(self, repositorio):
        """Persiste o atendimento no banco via repositorio (DAO)."""
        return repositorio.inserir(self)

    def exibir_resumo(self):
        """Retorna string formatada com os dados do atendimento."""
        especie = self.animal.especie
        especie_nome = especie.nome if especie else "sem especie"
        return (
            f"[{self.data_formatada}] "
            f"Animal: {self.animal.nome} | Tutor: {self.animal.tutor} | "
            f"Especie: {especie_nome} | "
            f"Procedimentos: {self.qtd_procedimentos} | "
            f"Valor pago: R$ {self.valor:.2f}"
        )

    def __str__(self):
        """Converte o atendimento diretamente para seu resumo textual."""
        return self.exibir_resumo()
