"""RepositorioAnimal — camada DAO para a entidade Animal (CRUD completo).

Todo o SQL da tabela ``tb_animal`` fica aqui. Ao ler um animal, o repositório
também busca sua espécie e raça (tabelas relacionadas) e devolve um objeto
Animal completo. Erros do banco viram ValueError (regra de negócio) ou
ConnectionError (falha técnica).
"""

import pymysql

from database.conexao import ConexaoBD
from database.repo_especie import RepositorioEspecie
from database.repo_raca import RepositorioRaca
from models.animal import Animal


class RepositorioAnimal:
    """Persiste e recupera animais no banco (padrao DAO).

    Operacoes: inserir, buscar, listar, atualizar e excluir (CRUD 4.4).
    Ao ler, remonta a associacao Animal-Especie (1:1) usando o
    RepositorioEspecie.
    """

    # Colunas lidas nos SELECTs.
    COLUNAS = "idAnimal, nome, tutor, idade, idEspecie, idRaca"

    def __init__(self, conexao=None, repo_especie=None, repo_raca=None):
        """Parâmetros opcionais (úteis em testes): conexão e repositórios
        de espécie/raça; se omitidos, usa os padrões do sistema."""
        self._conn = conexao
        self._repo_especie = repo_especie or RepositorioEspecie(conexao)
        self._repo_raca = repo_raca or RepositorioRaca()

    @property
    def conn(self):
        """Conexão ativa: a injetada no construtor ou a da ConexaoBD."""
        return self._conn or ConexaoBD.get_conexao()

    # ------------------------------------------------------------ CREATE
    def inserir(self, animal):
        """Insere o animal e devolve o objeto com o id gerado.

        Erros: ConnectionError se o banco falhar (transação desfeita).
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tb_animal "
                    "(nome, tutor, idade, idEspecie, idRaca) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (animal.nome, animal.tutor, animal.idade,
                     animal.especie_id, animal.raca_id),
                )
                animal.id = cur.lastrowid  # id gerado pelo AUTO_INCREMENT
            self.conn.commit()
            return animal
        except pymysql.MySQLError as erro:
            self.conn.rollback()  # desfaz a transação em caso de erro
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # -------------------------------------------------------------- READ
    def _row_para_objeto(self, row, cur=None):
        """Reconstroi o Animal e sua especie (associacao 1:1).

        Parâmetros: ``row`` - linha do banco (dict); ``cur`` - não usado,
        mantido por compatibilidade.
        Retorno: objeto Animal com espécie e raça já carregadas (ou None
        nesses campos quando não informados).
        """
        # Busca a espécie e a raça relacionadas apenas se houver id.
        especie = None
        if row["idEspecie"] is not None:
            especie = self._repo_especie.buscar(row["idEspecie"])
        raca = None
        if row["idRaca"] is not None:
            raca = self._repo_raca.buscar(row["idRaca"])
        return Animal(nome=row["nome"], tutor=row["tutor"],
                      idade=row["idade"], especie=especie, raca=raca,
                      id=row["idAnimal"])

    def buscar(self, animal_id):
        """Busca um animal pelo id; devolve None se nao existir.

        Erros: ConnectionError se o banco falhar.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    f"SELECT {self.COLUNAS} FROM tb_animal "
                    "WHERE idAnimal = %s",
                    (animal_id,))
                row = cur.fetchone()
            if row is None:
                return None
            return self._row_para_objeto(row)
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    def listar(self):
        """Lista todos os animais, ordenados pelo nome.

        Retorno: lista de objetos Animal (vazia se não houver nenhum).
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    f"SELECT {self.COLUNAS} FROM tb_animal ORDER BY nome")
                rows = cur.fetchall()
            return [self._row_para_objeto(r) for r in rows]
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # ----------------------------------------------------------- UPDATE
    def atualizar(self, animal):
        """Atualiza nome, tutor, idade, especie e raca do animal.

        Parâmetro: animal - objeto com ``id`` já preenchido.
        Retorno: o próprio animal.
        Erros: ValueError (sem id ou id inexistente); ConnectionError.
        """
        if animal.id is None:
            raise ValueError("Animal sem id nao pode ser atualizado.")
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE tb_animal SET nome=%s, tutor=%s, idade=%s, "
                    "idEspecie=%s, idRaca=%s WHERE idAnimal=%s",
                    (animal.nome, animal.tutor, animal.idade,
                     animal.especie_id, animal.raca_id, animal.id),
                )
                alterados = cur.rowcount
                if alterados == 0:
                    # MySQL retorna zero também quando o registro existe,
                    # mas os valores enviados são iguais aos atuais.
                    cur.execute(
                        "SELECT idAnimal FROM tb_animal WHERE idAnimal=%s",
                        (animal.id,),
                    )
                    if cur.fetchone() is None:
                        raise ValueError(
                            f"Animal {animal.id} nao encontrado para atualizacao.")
            self.conn.commit()
            return animal
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # ----------------------------------------------------------- DELETE
    def excluir(self, animal_id):
        """Exclui o animal.

        Requisito 4.5/6: se o animal possuir atendimentos registrados,
        a FK (ON DELETE RESTRICT) impede a remocao e o erro vira
        ValueError com mensagem clara (preserva o historico).

        Parâmetro: animal_id - id do animal a remover.
        Retorno: True se removeu.
        Erros: ValueError (não encontrado ou com atendimentos);
        ConnectionError para outras falhas do banco.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM tb_animal WHERE idAnimal = %s",
                            (animal_id,))
                removidos = cur.rowcount  # 0 = nenhum registro com esse id
            self.conn.commit()
            if removidos == 0:
                raise ValueError("Animal nao encontrado.")
            return True
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            if isinstance(erro, pymysql.err.IntegrityError):
                # Chave estrangeira de tb_atendimento bloqueou a exclusão.
                raise ValueError(
                    "Nao e possivel remover o animal: ele possui "
                    "atendimentos registrados (historico preservado)."
                ) from erro
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro
