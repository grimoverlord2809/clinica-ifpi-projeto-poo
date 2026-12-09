"""RepositorioAtendimento — camada DAO para a entidade Atendimento.

Conforme o item 4.4 do trabalho, atendimentos possuem apenas
Create e Read — os registros sao imutaveis (não há atualizar/excluir).
Todo o SQL da tabela ``tb_atendimento`` fica aqui.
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

    # Colunas lidas nos SELECTs.
    COLUNAS = "idAtendimento, idAnimal, dataAtendimento, qtdProcedimentos, valor"

    def __init__(self, conexao=None, repo_animal=None):
        """Parâmetros opcionais (úteis em testes): conexão e repositório de
        animais; se omitidos, usa os padrões do sistema."""
        self._conn = conexao
        self._repo_animal = repo_animal or RepositorioAnimal(conexao)

    @property
    def conn(self):
        """Conexão ativa: a injetada no construtor ou a da ConexaoBD."""
        return self._conn or ConexaoBD.get_conexao()

    # ------------------------------------------------------------ CREATE
    def inserir(self, atendimento):
        """Persiste um atendimento; devolve o objeto com id e data.

        Erros: ValueError se o animal não foi cadastrado (sem id);
        ConnectionError se o banco falhar (transação desfeita).
        """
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
                atendimento.id = cur.lastrowid  # id gerado pelo AUTO_INCREMENT
            self.conn.commit()
            return atendimento
        except pymysql.MySQLError as erro:
            self.conn.rollback()  # desfaz a transação em caso de erro
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    # -------------------------------------------------------------- READ
    def _row_para_objeto(self, row):
        """Converte uma linha do banco (dict) em um objeto Atendimento.

        Também carrega o Animal relacionado (com espécie e raça).
        """
        animal = self._repo_animal.buscar(row["idAnimal"])
        return Atendimento(animal=animal,
                           qtd_procedimentos=row["qtdProcedimentos"],
                           valor=row["valor"],
                           data=row["dataAtendimento"], id=row["idAtendimento"])

    def buscar(self, atendimento_id):
        """Busca um atendimento pelo id; devolve None se nao existir.

        Erros: ConnectionError se o banco falhar.
        """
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

    def contar(self):
        """Retorna a quantidade de atendimentos sem carregar os registros.

        Retorno: número inteiro (usa COUNT(*), mais rápido que listar).
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS total FROM tb_atendimento")
                return int(cur.fetchone()["total"])
        except pymysql.MySQLError as erro:
            raise ConnectionError(
                ConexaoBD.tratar_erro_banco(erro)) from erro

    def listar(self, animal_id=None, tutor=None, data_inicio=None,
               data_fim=None):
        """Lista atendimentos com filtros opcionais (secao 5.4).

        Filtros: por animal, por tutor e por data — todos opcionais.

        Parâmetros:
            animal_id: id do animal (igualdade exata).
            tutor: trecho do nome do tutor (busca parcial, LIKE).
            data_inicio / data_fim: período inclusivo (datas 'AAAA-MM-DD').
        Retorno: lista de Atendimento, do mais recente para o mais antigo.
        Erros: ConnectionError se o banco falhar.
        """
        # Monta o SELECT prefixando cada coluna com "a." (alias de tb_atendimento);
        # o JOIN com tb_animal permite filtrar pelo tutor.
        sql = (f"SELECT a.{', a.'.join(self.COLUNAS.split(', '))} "
               "FROM tb_atendimento a JOIN tb_animal an "
               "ON an.idAnimal = a.idAnimal")
        # Cada filtro informado adiciona uma cláusula e seu valor; os valores
        # vão separados em ``params`` (%s) para evitar SQL injection.
        clausulas, params = [], []
        if animal_id:
            clausulas.append("a.idAnimal = %s")
            params.append(animal_id)
        if tutor:
            clausulas.append("an.tutor LIKE %s")
            params.append(f"%{tutor}%")  # % = qualquer texto antes/depois
        if data_inicio:
            clausulas.append("a.dataAtendimento >= %s")
            params.append(data_inicio)
        if data_fim:
            # "< dia seguinte" inclui todo o último dia (que tem horário).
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
