"""Modelo de raça vinculada ao tipo de animal e, quando aplicável, ao porte.

Em linguagem simples: uma "raça" é, por exemplo, Labrador (cão), Siamês
(gato). Este arquivo define a classe Raca, que guarda o nome da raça, a que
tipo de animal ela pertence e, no caso dos cães, o porte (tamanho).
As validações ficam aqui para que dados inválidos nunca cheguem ao banco.
"""


class Raca:
    """Representa uma raça cadastrada para um tipo de espécie.

    Atributos:
        id: identificador no banco (None enquanto não foi salva).
        nome: nome da raça (ex.: "Labrador").
        tipo: "especie" (genérica), "cao" ou "gato".
        porte: "pequeno", "medio" ou "grande" (somente para cães; senão None).
    """

    # Valores aceitos (conjuntos permitem checagem rápida com "in").
    TIPOS = {"especie", "cao", "gato"}
    PORTES = {"pequeno", "medio", "grande"}

    def __init__(self, nome, tipo="especie", porte=None, id=None):
        """Cria uma raca, normaliza seus textos e valida tipo e porte.

        Parametros:
            nome: nome da raça (obrigatório, não pode ficar em branco).
            tipo: um dos valores de TIPOS (padrão "especie").
            porte: obrigatório quando tipo == "cao"; ignorado nos demais.
            id: identificador vindo do banco (opcional).
        Excecoes:
            ValueError: nome vazio, tipo inválido ou cão sem porte válido.
        """
        # Normalização: remove espaços e padroniza em minúsculas.
        nome = str(nome).strip()
        tipo = str(tipo).strip().lower()
        porte = str(porte).strip().lower() if porte else None
        if not nome:
            raise ValueError("O nome da raca nao pode ser vazio.")
        if tipo not in self.TIPOS:
            raise ValueError("Tipo de raca invalido.")
        # Regra de negócio: só cães têm porte, e ele é obrigatório.
        if tipo == "cao" and porte not in self.PORTES:
            raise ValueError("A raca de cao precisa de um porte valido.")
        # Para gatos/espécies genéricas o porte não se aplica: descarta.
        if tipo != "cao":
            porte = None
        self.id = id
        self.nome = nome
        self.tipo = tipo
        self.porte = porte

    def __str__(self):
        """Retorna o nome da raca com tipo e porte, quando houver.

        Exemplo: "Labrador (cao | porte: grande)" ou "Siames (gato)".
        """
        detalhe = f" | porte: {self.porte}" if self.porte else ""
        return f"{self.nome} ({self.tipo}{detalhe})"
