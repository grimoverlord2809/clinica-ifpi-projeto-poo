"""DAO de raças: cria/recupera raças reais informadas no cadastro de animal.

DAO = classe que isola o acesso ao banco. Aqui ficam as consultas SQL da
tabela ``tb_raca``; o resto do sistema recebe objetos ``Raca``.
"""

import pymysql

from database.conexao import ConexaoBD
from models.raca import Raca


class RepositorioRaca:
    """Persiste raças vinculadas a tipo e porte."""

    @property
    def conn(self):
        """Conexão ativa com o banco (obtida da ConexaoBD singleton)."""
        return ConexaoBD.get_conexao()

    def buscar(self, raca_id):
        """Busca uma raça pelo id.

        Parâmetro: raca_id - identificador (idRaca) da raça.
        Retorno: objeto Raca, ou None se não existir.
        Erros: ConnectionError com mensagem amigável se o banco falhar.
        """
        try:
            with self.conn.cursor() as cur:
                # %s é um parâmetro: o driver o escapa, evitando SQL injection.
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

        Parâmetros: nome e tipo ('cao', 'gato' ou 'especie') da raça; porte
        opcional.
        Retorno: Raca existente ou recém-criada (com id).
        Erros: ValueError se a raça já existe com outro porte;
        ConnectionError se o banco falhar (a transação é desfeita).
        """
        raca = Raca(nome, tipo, porte)  # normaliza/valida os dados
        try:
            with self.conn.cursor() as cur:
                # Procura primeiro por nome+tipo (sem o porte) para detectar conflito.
                cur.execute(
                    "SELECT idRaca, nome, tipo, porte FROM tb_raca "
                    "WHERE nome=%s AND tipo=%s ORDER BY idRaca",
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
                # Não existe: cria a raça nova.
                cur.execute(
                    "INSERT INTO tb_raca (nome, tipo, porte) "
                    "VALUES (%s,%s,%s)",
                    (raca.nome, raca.tipo, raca.porte),
                )
                raca.id = cur.lastrowid  # id gerado pelo AUTO_INCREMENT
            self.conn.commit()  # confirma a inclusão
            return raca
        except pymysql.MySQLError as erro:
            self.conn.rollback()  # desfaz qualquer alteração pendente
            raise ConnectionError(ConexaoBD.tratar_erro_banco(erro)) from erro
