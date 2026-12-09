"""classe Clinica: agrega multiplos animais (relacao 1:N) e persiste.

Em linguagem simples: a Clinica e a "porta de entrada" para cadastrar,
listar, buscar, editar e remover animais. Ela nao acessa o banco
diretamente: delega ao repositorio (DAO) recebido no construtor, o que
separa as regras do negocio do acesso a dados e facilita testes.
"""

from models.animal import Animal


class Clinica:
    """Clinica veterinaria: cadastra e lista animais.

    Associacao 1:N — uma clinica possui varios animais.
    Todos os dados sao lidos/gravados pelo RepositorioAnimal (DAO).
    """

    def __init__(self, nome, repositorio_animal):
        """Cria a clinica e guarda o repositorio usado para acessar animais.

        Parametros:
            nome: nome da clinica (obrigatorio).
            repositorio_animal: objeto DAO que le/grava animais no banco.
        Excecoes:
            ValueError: se o nome estiver vazio ou so com espacos.
        """
        if not str(nome).strip():
            raise ValueError("O nome da clinica nao pode ser vazio.")
        self.nome = str(nome).strip()
        self._repo_animal = repositorio_animal

    def adicionar_animal(self, animal):
        """Adiciona um animal e persiste no banco.

        Excecoes propagadas do modelo/repo:
            - campos obrigatorios vazios/invalidos -> ValueError
            - falha de conexao com o banco         -> ConnectionError

        Parametros:
            animal: instancia de Animal a cadastrar.
        Retorno: o que o repositorio devolver ao inserir (ex.: id gerado).
        """
        # Garante que so objetos Animal sejam gravados (evita dados invalidos).
        if not isinstance(animal, Animal):
            raise ValueError("Objeto informado nao e um Animal.")
        return self._repo_animal.inserir(animal)

    def listar_animais(self):
        """Retorna os animais cadastrados (leitura do banco).

        Retorno: lista de objetos Animal.
        """
        return self._repo_animal.listar()

    def buscar_animal(self, animal_id):
        """Busca no banco um animal pelo identificador informado.

        Parametros:
            animal_id: id do animal.
        Retorno: o Animal encontrado (ou o que o repositorio devolver
        quando nao existe, normalmente None).
        """
        return self._repo_animal.buscar(animal_id)

    def editar_animal(self, animal):
        """Atualiza os dados de um animal existente.

        Parametros:
            animal: Animal ja com o id preenchido e os novos dados.
        Excecoes:
            ValueError: se o objeto informado nao for um Animal.
        """
        if not isinstance(animal, Animal):
            raise ValueError("Objeto informado nao e um Animal.")
        return self._repo_animal.atualizar(animal)

    def remover_animal(self, animal_id):
        """Remove um animal; bloqueia se houver atendimentos (FK).

        Parametros:
            animal_id: id do animal a remover.
        O bloqueio (chave estrangeira) e aplicado pelo repositorio/banco,
        que impede apagar animais que ja possuem atendimentos registrados.
        """
        return self._repo_animal.excluir(animal_id)
