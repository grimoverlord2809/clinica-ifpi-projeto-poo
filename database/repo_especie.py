"""RepositorioEspecie — camada DAO para a entidade Especie (CRUD completo).

CRUD = Create (inserir), Read (buscar/listar), Update (atualizar) e Delete
(excluir). Todo o SQL da tabela ``tb_especie`` fica neste arquivo. Os erros
do banco são convertidos em ValueError (regra de negócio, ex.: nome
duplicado) ou ConnectionError (falha técnica) com mensagens claras.
"""

import pymysql

from database.conexao import ConexaoBD
from models.especie import Cao, Especie, Gato


class RepositorioEspecie:
    """Persiste e recupera especies no banco (padrao DAO).

    Operacoes: inserir, buscar, listar, atualizar e excluir (CRUD 4.4).
    """

    # Colunas lidas nos SELECTs (reaproveitadas para evitar repetição).
    COLUNAS = ("idEspecie, nome, valorConsulta, valorProcedimento, "
               "tipo, porte, manejoEspecial")

    def __init__(self, conexao=None):
        """Parâmetro opcional ``conexao``: se omitido, usa a conexão singleton."""
        self._conn = conexao

    @property
    def conn(self):
        """Conexão ativa: a injetada no construtor ou a da ConexaoBD."""
        return self._conn or ConexaoBD.get_conexao()

    # ------------------------------------------------------------ CREATE
    def inserir(self, especie):
        """Insere a especie e devolve o objeto com o id gerado.

        Erros: ValueError se já existir espécie com o mesmo nome;
        ConnectionError para outras falhas do banco.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tb_especie "
                    "(nome, valorConsulta, valorProcedimento, tipo, "
                    " porte, manejoEspecial) VALUES (%s,%s,%s,%s,%s,%s)",
                    # getattr: porte/manejo_especial só existem em certas
                    # subclasses (Cao, Gato...); nas demais usa o padrão.
                    (especie.nome, especie.valor_consulta,
                     especie.valor_procedimento, especie.TIPO,
                     getattr(especie, "porte", None),
                     bool(getattr(especie, "manejo_especial", False))),
                )
                especie.id = cur.lastrowid  # id gerado pelo AUTO_INCREMENT
            self.conn.commit()
            return especie
        except pymysql.MySQLError as erro:
            self.conn.rollback()  # desfaz a transação em caso de erro
            if isinstance(erro, pymysql.err.IntegrityError):
                # Violação da chave UNIQUE uq_especie_nome (nome repetido).
                raise ValueError(
                    f"Ja existe uma especie com o nome '{especie.nome}'.")
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # -------------------------------------------------------------- READ
    def _row_para_objeto(self, row):
        """Converte uma linha do banco (dict) no objeto Especie/Cao/Gato.

        A subclasse correta é escolhida pela coluna ``tipo``.
        """
        # row vem como dicionario (DictCursor)
        valores = (row["idEspecie"], row["nome"], row["valorConsulta"],
                   row["valorProcedimento"], row["tipo"],
                   row["porte"], row["manejoEspecial"])
        return Especie.from_row(valores, tipo=row["tipo"])

    def buscar(self, especie_id):
        """Busca uma especie pelo id; devolve None se nao existir.

        Erros: ConnectionError se o banco falhar.
        """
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
        """Lista todas as especies, ordenadas pelo nome.

        Retorno: lista de objetos Especie (vazia se não houver nenhuma).
        """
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
        """Atualiza nome, precos e campos proprios da subclasse.

        Parâmetro: especie - objeto com ``id`` já preenchido.
        Retorno: a própria espécie.
        Erros: ValueError (sem id, id inexistente ou nome duplicado);
        ConnectionError para falhas do banco.
        """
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
                if alterados == 0:
                    # Um UPDATE sem mudança de valores também retorna zero.
                    # Só é erro quando o ID realmente não existe.
                    cur.execute(
                        "SELECT idEspecie FROM tb_especie WHERE idEspecie=%s",
                        (especie.id,),
                    )
                    if cur.fetchone() is None:
                        raise ValueError(
                            f"Especie {especie.id} nao encontrada para atualizacao.")
            self.conn.commit()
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

        Parâmetro: especie_id - id da espécie a remover.
        Retorno: True se removeu.
        Erros: ValueError (não encontrada ou em uso); ConnectionError.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM tb_especie WHERE idEspecie = %s",
                            (especie_id,))
                removidos = cur.rowcount  # 0 = nenhum registro com esse id
            self.conn.commit()
            if removidos == 0:
                raise ValueError("Especie nao encontrada.")
            return True
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            if isinstance(erro, pymysql.err.IntegrityError):
                # Chave estrangeira em tb_animal impede a exclusão.
                raise ValueError(
                    "Nao e possivel remover a especie: existem animais "
                    "cadastrados utilizando-a.") from erro
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro
