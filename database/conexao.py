"""Gerenciamento da conexao com o banco MySQL (padrao singleton + context manager).

A aplicacao cria o banco e as tabelas automaticamente na primeira
execucao (requisitos 4.1 e 4.2 do trabalho).

Para leigos: este arquivo é a "ponte" entre o sistema e o MySQL. Todos os
repositórios pedem a conexão aqui (ConexaoBD.get_conexao()) em vez de
abrirem a sua própria, evitando várias conexões abertas ao mesmo tempo.
Também traduz erros técnicos do banco em mensagens compreensíveis.
"""

import os
import socket

import pymysql
from pymysql.cursors import DictCursor
from database.migrations import aplicar_migrations

# Configuracao via variaveis de ambiente (facilita a instalacao/uso).
# Se a variável não existir, usa o valor padrão do XAMPP (segundo argumento).
DB_HOST = os.environ.get("CLINICA_DB_HOST", "127.0.0.1")  # endereço do MySQL
DB_PORT = int(os.environ.get("CLINICA_DB_PORT", "3306"))  # porta do MySQL
DB_USER = os.environ.get("CLINICA_DB_USER", "root")       # usuário
DB_PASS = os.environ.get("CLINICA_DB_PASS", "")           # senha (vazia no XAMPP)
DB_NAME = os.environ.get("CLINICA_DB_NAME", "clinica_veterinaria")  # nome do banco

class ConexaoBD:
    """Singleton: uma unica conexao compartilhada pela aplicacao.

    Singleton = padrão em que a classe só possui UMA instância em todo o
    programa; qualquer ``ConexaoBD()`` devolve sempre o mesmo objeto.

    Tambem funciona como context manager:
        with ConexaoBD() as conn:
            conn.execute(...)
    """

    _instancia = None  # guarda a única instância já criada (None = ainda não criada)

    def __new__(cls):
        """Cria a instância na primeira chamada e reaproveita nas seguintes.

        Retorno: a instância única de ConexaoBD.
        Atributos internos: ``_conn`` (conexão PyMySQL) e ``_aberta``
        (indica se a conexão está pronta para uso).
        """
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._conn = None
            cls._instancia._aberta = False
        return cls._instancia

    @classmethod
    def get_conexao(cls):
        """Retorna a conexao unica (abre/reabre se necessario).

        Antes de devolver, testa a conexao com ping: se o MySQL derrubou
        a sessao (timeout de ociosidade ou reinicio do XAMPP -> erro 2006
        'MySQL server has gone away'), a conexao morta e descartada e uma
        nova e aberta automaticamente.

        Retorno: objeto de conexão PyMySQL pronto para uso.
        Efeitos: pode abrir nova conexão e executar as migrações (cria o
        banco/tabelas se não existirem).
        Erros: levanta ConnectionError se o MySQL estiver inacessível.
        """
        conn = cls()
        if conn._conn is not None and conn._aberta:
            try:
                conn._conn.ping(reconnect=False)  # teste rapido da sessao
            except pymysql.MySQLError:
                cls.invalidar()  # descarta a conexao morta
        if conn._conn is None or not conn._aberta:
            try:
                # Faz uma sondagem curta antes do PyMySQL. Em algumas
                # configuracoes do Windows, a tentativa de conexao pode
                # ignorar o timeout e deixar a aplicacao bloqueada.
                try:
                    with socket.create_connection(
                            (DB_HOST, DB_PORT), timeout=1):
                        pass
                except OSError as erro:
                    raise ConnectionError(
                        f"Servidor MySQL indisponivel em "
                        f"{DB_HOST}:{DB_PORT}: {erro}") from erro

                # Abre sem banco definido: a migração cria/seleciona o schema.
                # autocommit=True: cada SELECT enxerga os dados atuais
                # (sem snapshots antigos presos em transacao aberta)
                conn._conn = pymysql.connect(
                    host=DB_HOST, port=DB_PORT, user=DB_USER,
                    password=DB_PASS, autocommit=True,
                    charset="utf8mb4", cursorclass=DictCursor,
                    # evita que o servidor Flask fique preso esperando o
                    # MySQL quando o XAMPP estiver desligado ou indisponivel
                    connect_timeout=3,
                    read_timeout=3,
                    write_timeout=3,
                )
                aplicar_migrations(conn._conn, DB_NAME)  # cria/atualiza o schema
                conn._aberta = True
            except pymysql.MySQLError as erro:
                # Converte o erro técnico do driver em ConnectionError simples.
                raise ConnectionError(
                    f"Falha na conexao com o banco de dados "
                    f"({DB_HOST}:{DB_PORT}): {erro}"
                ) from erro
        return conn._conn

    @classmethod
    def invalidar(cls):
        """Descarta a conexao atual (mortas/derrubadas pelo servidor).

        Usado quando o ping falha ou quando o banco responde 2006/2013:
        a proxima chamada a get_conexao() reabre tudo automaticamente.
        Não recebe parâmetros nem retorna valor.
        """
        inst = cls._instancia
        if inst is not None and inst._conn is not None:
            try:
                inst._conn.close()
            except pymysql.MySQLError:
                pass  # conexão já estava morta; ignorar o erro é seguro
            inst._conn = None
            inst._aberta = False

    @classmethod
    def fechar(cls):
        """Fecha a conexao singleton (usada ao encerrar a aplicacao).

        Não recebe parâmetros nem retorna valor; se já estiver fechada,
        não faz nada.
        """
        inst = cls._instancia
        if inst is not None and inst._conn is not None and inst._aberta:
            try:
                inst._conn.close()
            except pymysql.MySQLError:
                pass  # ao encerrar, falhas ao fechar não importam
            inst._aberta = False
            inst._conn = None

    # ------------------------------------------------- context manager
    def __enter__(self):
        """Início do bloco ``with``: devolve a conexão pronta para uso."""
        return self.get_conexao()

    def __exit__(self, exc_type, exc_value, traceback):
        """Fim do bloco ``with``.

        Parâmetros: dados da exceção ocorrida no bloco (None se não houve).
        Efeito: se houve erro, desfaz (rollback) a transação pendente.
        Retorno: False, para que a exceção continue sendo propagada.
        """
        # em erro, desfaz a transacao; a conexao fica disponivel
        if exc_type is not None and self._conn is not None:
            try:
                self._conn.rollback()
            except pymysql.MySQLError:
                pass
        return False  # propaga excecoes

    @staticmethod
    def tratar_erro_banco(erro):
        """Converte erro do PyMySQL em mensagem clara para o usuario.

        Trata especificamente:
          - integridade referencial (item 4.5): animal com atendimentos e
            especie associada a animais nao podem ser removidos;
          - conexao perdida (2006/2013): invalida a sessao morta para que
            a proxima requisicao reconecte sozinha.

        Parâmetro: ``erro`` - a exceção capturada.
        Retorno: texto (str) com a mensagem para exibir ao usuário.
        """
        import pymysql
        # IntegrityError = violação de regra do banco (chave estrangeira etc.)
        if isinstance(erro, pymysql.err.IntegrityError):
            codigo = erro.args[0] if erro.args else None
            if codigo in (1451, 1452):  # FK impede a remocao/atualizacao
                return ("Operacao bloqueada: o registro esta associado a "
                        "outros dados (integridade referencial).")
            return f"Viacao de integridade no banco: {erro}"
        if isinstance(erro, pymysql.MySQLError):
            codigo = erro.args[0] if erro.args else None
            if codigo in (2006, 2013):  # sessao derrubada pelo servidor
                ConexaoBD.invalidar()   # proxima chamada reconecta
                return ("Conexao com o banco perdida (o MySQL pode ter "
                        "reiniciado). Recarregue a pagina e tente novamente.")
            return f"Erro no banco de dados: {erro}"
        return str(erro)
