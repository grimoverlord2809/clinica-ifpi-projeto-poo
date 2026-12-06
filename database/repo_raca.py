"""DAO de raças: cria/recupera raças reais informadas no cadastro de animal."""

import pymysql

from database.conexao import ConexaoBD
from models.raca import Raca


class RepositorioRaca:
    """Persiste raças vinculadas a tipo e porte."""

    @property
    def conn(self):
        return ConexaoBD.get_conexao()

    def buscar(self, raca_id):
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT id, nome, tipo, porte FROM raca WHERE id=%s",
                    (raca_id,),
                )
                row = cur.fetchone()
            return Raca(row["nome"], row["tipo"], row["porte"], row["id"]) if row else None
        except pymysql.MySQLError as erro:
            raise ConnectionError(ConexaoBD.tratar_erro_banco(erro)) from erro

    def obter_ou_criar(self, nome, tipo, porte=None):
        raca = Raca(nome, tipo, porte)
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT id, nome, tipo, porte FROM raca "
                    "WHERE nome=%s AND tipo=%s AND (porte=%s OR (porte IS NULL AND %s IS NULL))",
                    (raca.nome, raca.tipo, raca.porte, raca.porte),
                )
                row = cur.fetchone()
                if row:
                    return Raca(row["nome"], row["tipo"], row["porte"], row["id"])
                cur.execute(
                    "INSERT INTO raca (nome, tipo, porte) VALUES (%s,%s,%s)",
                    (raca.nome, raca.tipo, raca.porte),
                )
                raca.id = cur.lastrowid
            self.conn.commit()
            return raca
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            raise ConnectionError(ConexaoBD.tratar_erro_banco(erro)) from erro
