"""classe Atendimento: registra um atendimento e exibe resumo formatado.

Em linguagem simples: um Atendimento e o "recibo" de uma consulta — guarda
qual animal foi atendido, quantos procedimentos foram feitos, o valor
cobrado e quando aconteceu. Depois de criado, nao e alterado nem apagado.
"""

from datetime import datetime


class Atendimento:
    """Registra um atendimento: animal, procedimentos e valor pago.

    Registros sao imutaveis (CRUD apenas Create e Read, conforme o
    item 4.4 do trabalho).

    Atributos:
        id: identificador no banco (None ate ser salvo).
        animal: objeto Animal atendido.
        qtd_procedimentos: quantidade de procedimentos realizados.
        valor: valor total cobrado (float, em reais).
        data: data/hora do atendimento (datetime).
    """

    def __init__(self, animal, qtd_procedimentos, valor, data=None, id=None):
        """Cria um atendimento, normalizando valor e data para o modelo.

        Parametros:
            animal: Animal atendido (obrigatorio).
            qtd_procedimentos: numero de procedimentos feitos.
            valor: valor total; convertido para float.
            data: datetime, texto ISO ("2026-01-31 10:00:00") ou None
                (None usa o momento atual).
            id: identificador vindo do banco (opcional).
        Excecoes:
            ValueError: animal ausente, valor nao numerico ou data invalida.
        """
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
            # isinstance verifica se data ja é um objeto datetime
            # se nao for, assume que é uma string ISO e converte para datetime
            self.data = data
        else:
            self.data = datetime.fromisoformat(str(data))
            #fromisoformat converte string ISO para datetime

    @property
    def data_formatada(self):
        """Retorna a data no formato amigavel usado na tela (dd/mm/aaaa hh:mm)."""
        return self.data.strftime("%d/%m/%Y %H:%M")

    @property
    def data_iso(self):
        """Formato usado no banco (MySQL DATETIME) e em filtros."""
        return self.data.strftime("%Y-%m-%d %H:%M:%S")

    def registrar(self, repositorio):
        """Persiste o atendimento no banco via repositorio (DAO).

        Parametro:
            repositorio: objeto com o metodo ``inserir(atendimento)``.
        Retorno: o que o repositorio devolver (ex.: id gerado).
        """
        return repositorio.inserir(self)

    def exibir_resumo(self):
        """Retorna string formatada com os dados do atendimento.

        Inclui data, animal, tutor, especie, procedimentos e valor pago.
        """
        # O animal pode estar sem especie; nesse caso mostra um texto padrao.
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
