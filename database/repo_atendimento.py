"""RepositorioAtendimento — camada DAO para a entidade Atendimento.

Conforme o item 4.4 do trabalho, atendimentos possuem apenas
Create e Read — os registros sao imutaveis.
"""

import pymysql

from database.conexao import ConexaoBD
from database.repo_animal import RepositorioAnimal
from models.atendimento import Atendimento


class RepositorioAtendimento:
    """Persiste e recupera atendimentos no banco (padrao DAO).

    Ao ler, remonta a associacao Atendimento->Animal (com sua especie)
    usando o RepositorioAnimal.
    """

    COLUNAS = "idAtendimento, idAnimal, dataAtendimento, qtdProcedimentos, valor"

    def __init__(self, conexao=None, repo_animal=None):
        self._conn = conexao
        self._repo_animal = repo_animal or RepositorioAnimal(conexao)

    @property
    def conn(self):
        return self._conn or ConexaoBD.get_conexao()

    # ------------------------------------------------------------ CREATE
    def inserir(self, atendimento):
        """Persiste um atendimento; devolve o objeto com id e data."""
        if atendimento.animal.id is None:
            raise ValueError(
                "O animal do atendimento ainda nao esta cadastrado.")
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tb_atendimento "
                    "(idAnimal, dataAtendimento, qtdProcedimentos, valor) "
                    "VALUES (%s,%s,%s,%s)",
                    (atendimento.animal.id, atendimento.data_iso,
                     atendimento.qtd_procedimentos, atendimento.valor),
                )
                atendimento.id = cur.lastrowid
            self.conn.commit()
            return atendimento
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # -------------------------------------------------------------- READ
    def _row_para_objeto(self, row):
        animal = self._repo_animal.buscar(row["idAnimal"])
        return Atendimento(animal=animal,
                           qtd_procedimentos=row["qtdProcedimentos"],
                           valor=row["valor"],
                           data=row["dataAtendimento"], id=row["idAtendimento"])

    def buscar(self, atendimento_id):
        """Busca um atendimento pelo id; devolve None se nao existir."""
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    f"SELECT {self.COLUNAS} FROM tb_atendimento "
                    "WHERE idAtendimento = %s",
                    (atendimento_id,))
                row = cur.fetchone()
            return self._row_para_objeto(row) if row else None
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    def listar(self, animal_id=None, tutor=None, data_inicio=None,
               data_fim=None):
        """Lista atendimentos com filtros opcionais (secao 5.4).

        Filtros: por animal, por tutor e por data — todos opcionais.
        """
        sql = (f"SELECT a.{', a.'.join(self.COLUNAS.split(', '))} "
               "FROM tb_atendimento a JOIN tb_animal an "
               "ON an.idAnimal = a.idAnimal")
        clausulas, params = [], []
        if animal_id:
            clausulas.append("a.idAnimal = %s")
            params.append(animal_id)
        if tutor:
            clausulas.append("an.tutor LIKE %s")
            params.append(f"%{tutor}%")
        if data_inicio:
            clausulas.append("a.dataAtendimento >= %s")
            params.append(data_inicio)
        if data_fim:
            clausulas.append("a.dataAtendimento < DATE_ADD(%s, INTERVAL 1 DAY)")
            params.append(data_fim)
        if clausulas:
            sql += " WHERE " + " AND ".join(clausulas)
        sql += " ORDER BY a.dataAtendimento DESC, a.idAtendimento DESC"
        try:
            with self.conn.cursor() as cur:
                cur.execute(sql, tuple(params))
                rows = cur.fetchall()
            return [self._row_para_objeto(r) for r in rows]
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro
