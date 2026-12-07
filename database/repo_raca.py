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
                    "SELECT idRaca, nome, tipo, porte FROM tb_raca "
                    "WHERE idRaca=%s",
                    (raca_id,),
                )
                row = cur.fetchone()
            return Raca(row["nome"], row["tipo"], row["porte"],
                        row["idRaca"]) if row else None
        except pymysql.MySQLError as erro:
            raise ConnectionError(ConexaoBD.tratar_erro_banco(erro)) from erro

    def obter_ou_criar(self, nome, tipo, porte=None):
        """Busca ou cria uma raça sem permitir portes conflitantes.

        Uma raça de cão deve possuir um único porte. Por isso, a consulta
        considera nome e tipo antes de comparar o porte: cadastrar "Labrador"
        como grande e depois como pequeno gera erro, em vez de criar duas
        raças com o mesmo nome.
        """
        raca = Raca(nome, tipo, porte)
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT idRaca, nome, tipo, porte FROM tb_raca "
                    "WHERE nome=%s AND tipo=%s ORDER BY id",
                    (raca.nome, raca.tipo),
                )
                rows = cur.fetchall()
                if rows:
                    row = rows[0]
                    if row["porte"] != raca.porte:
                        porte_existente = row["porte"] or "sem porte"
                        porte_novo = raca.porte or "sem porte"
                        raise ValueError(
                            f"A raça '{raca.nome}' já está cadastrada para "
                            f"o tipo '{raca.tipo}' com porte "
                            f"'{porte_existente}'. Não é possível usar "
                            f"o porte '{porte_novo}' para a mesma raça."
                        )
                    return Raca(row["nome"], row["tipo"], row["porte"],
                                row["idRaca"])
                cur.execute(
                    "INSERT INTO tb_raca (nome, tipo, porte) "
                    "VALUES (%s,%s,%s)",
                    (raca.nome, raca.tipo, raca.porte),
                )
                raca.id = cur.lastrowid
            self.conn.commit()
            return raca
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            raise ConnectionError(ConexaoBD.tratar_erro_banco(erro)) from erro
