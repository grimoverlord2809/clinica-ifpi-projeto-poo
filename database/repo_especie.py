"""RepositorioEspecie — camada DAO para a entidade Especie (CRUD completo)."""

import pymysql

from database.conexao import ConexaoBD
from models.especie import Cao, Especie, Gato


class RepositorioEspecie:
    """Persiste e recupera especies no banco (padrao DAO).

    Operacoes: inserir, buscar, listar, atualizar e excluir (CRUD 4.4).
    """

    COLUNAS = ("idEspecie, nome, valorConsulta, valorProcedimento, "
               "tipo, porte, manejoEspecial")

    def __init__(self, conexao=None):
        self._conn = conexao

    @property
    def conn(self):
        return self._conn or ConexaoBD.get_conexao()

    # ------------------------------------------------------------ CREATE
    def inserir(self, especie):
        """Insere a especie e devolve o objeto com o id gerado."""
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tb_especie "
                    "(nome, valorConsulta, valorProcedimento, tipo, "
                    " porte, manejoEspecial) VALUES (%s,%s,%s,%s,%s,%s)",
                    (especie.nome, especie.valor_consulta,
                     especie.valor_procedimento, especie.TIPO,
                     getattr(especie, "porte", None),
                     bool(getattr(especie, "manejo_especial", False))),
                )
                especie.id = cur.lastrowid
            self.conn.commit()
            return especie
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            if isinstance(erro, pymysql.err.IntegrityError):
                raise ValueError(
                    f"Ja existe uma especie com o nome '{especie.nome}'.")
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # -------------------------------------------------------------- READ
    def _row_para_objeto(self, row):
        # row vem como dicionario (DictCursor)
        valores = (row["idEspecie"], row["nome"], row["valorConsulta"],
                   row["valorProcedimento"], row["tipo"],
                   row["porte"], row["manejoEspecial"])
        return Especie.from_row(valores, tipo=row["tipo"])

    def buscar(self, especie_id):
        """Busca uma especie pelo id; devolve None se nao existir."""
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    f"SELECT {self.COLUNAS} FROM tb_especie "
                    "WHERE idEspecie = %s",
                    (especie_id,))
                row = cur.fetchone()
            return self._row_para_objeto(row) if row else None
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    def listar(self):
        """Lista todas as especies, ordenadas pelo nome."""
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    f"SELECT {self.COLUNAS} FROM tb_especie ORDER BY nome")
                rows = cur.fetchall()
            return [self._row_para_objeto(r) for r in rows]
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # ----------------------------------------------------------- UPDATE
    def atualizar(self, especie):
        """Atualiza nome, precos e campos proprios da subclasse."""
        if especie.id is None:
            raise ValueError("Especie sem id nao pode ser atualizada.")
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE tb_especie SET nome=%s, valorConsulta=%s, "
                    "valorProcedimento=%s, tipo=%s, porte=%s, "
                    "manejoEspecial=%s WHERE idEspecie=%s",
                    (especie.nome, especie.valor_consulta,
                     especie.valor_procedimento, especie.TIPO,
                     getattr(especie, "porte", None),
                     bool(getattr(especie, "manejo_especial", False)),
                     especie.id),
                )
                alterados = cur.rowcount
            self.conn.commit()
            if alterados == 0:
                raise ValueError(
                    f"Especie {especie.id} nao encontrada para atualizacao.")
            return especie
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            if isinstance(erro, pymysql.err.IntegrityError):
                raise ValueError(
                    f"Ja existe uma especie com o nome '{especie.nome}'.")
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # ----------------------------------------------------------- DELETE
    def excluir(self, especie_id):
        """Exclui a especie.

        Requisito 4.5/6: se a especie estiver associada a animais
        cadastrados, a FK (ON DELETE RESTRICT) bloqueia a remocao e o
        erro e convertido em ValueError com mensagem clara.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM tb_especie WHERE idEspecie = %s",
                            (especie_id,))
                removidos = cur.rowcount
            self.conn.commit()
            if removidos == 0:
                raise ValueError("Especie nao encontrada.")
            return True
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            if isinstance(erro, pymysql.err.IntegrityError):
                raise ValueError(
                    "Nao e possivel remover a especie: existem animais "
                    "cadastrados utilizando-a.") from erro
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro
