"""classe Clinica: agrega multiplos animais (relacao 1:N) e persiste."""

from models.animal import Animal


class Clinica:
    """Clinica veterinaria: cadastra e lista animais.

    Associacao 1:N — uma clinica possui varios animais.
    Todos os dados sao lidos/gravados pelo RepositorioAnimal (DAO).
    """

    def __init__(self, nome, repositorio_animal):
        """Cria a clinica e guarda o repositorio usado para acessar animais."""
        if not str(nome).strip():
            raise ValueError("O nome da clinica nao pode ser vazio.")
        self.nome = str(nome).strip()
        self._repo_animal = repositorio_animal

    def adicionar_animal(self, animal):
        """Adiciona um animal e persiste no banco.

        Excecoes propagadas do modelo/repo:
            - campos obrigatorios vazios/invalidos -> ValueError
            - falha de conexao com o banco         -> ConnectionError
        """
        if not isinstance(animal, Animal):
            raise ValueError("Objeto informado nao e um Animal.")
        return self._repo_animal.inserir(animal)

    def listar_animais(self):
        """Retorna os animais cadastrados (leitura do banco)."""
        return self._repo_animal.listar()

    def buscar_animal(self, animal_id):
        """Busca no banco um animal pelo identificador informado."""
        return self._repo_animal.buscar(animal_id)

    def editar_animal(self, animal):
        """Atualiza os dados de um animal existente."""
        if not isinstance(animal, Animal):
            raise ValueError("Objeto informado nao e um Animal.")
        return self._repo_animal.atualizar(animal)

    def remover_animal(self, animal_id):
        """Remove um animal; bloqueia se houver atendimentos (FK)."""
        return self._repo_animal.excluir(animal_id)
