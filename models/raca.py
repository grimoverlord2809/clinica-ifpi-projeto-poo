"""Modelo de raça vinculada ao tipo de animal e, quando aplicável, ao porte."""


class Raca:
    """Representa uma raça cadastrada para um tipo de espécie."""

    TIPOS = {"especie", "cao", "gato"}
    PORTES = {"pequeno", "medio", "grande"}

    def __init__(self, nome, tipo="especie", porte=None, id=None):
        """Cria uma raca, normaliza seus textos e valida tipo e porte."""
        nome = str(nome).strip()
        tipo = str(tipo).strip().lower()
        porte = str(porte).strip().lower() if porte else None
        if not nome:
            raise ValueError("O nome da raca nao pode ser vazio.")
        if tipo not in self.TIPOS:
            raise ValueError("Tipo de raca invalido.")
        if tipo == "cao" and porte not in self.PORTES:
            raise ValueError("A raca de cao precisa de um porte valido.")
        if tipo != "cao":
            porte = None
        self.id = id
        self.nome = nome
        self.tipo = tipo
        self.porte = porte

    def __str__(self):
        """Retorna o nome da raca com tipo e porte, quando houver."""
        detalhe = f" | porte: {self.porte}" if self.porte else ""
        return f"{self.nome} ({self.tipo}{detalhe})"
