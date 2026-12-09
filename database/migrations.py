"""Migrações do schema do banco da clínica.

As tabelas de negócio usam o padrão ``tb_`` e as chaves primárias usam nomes
explícitos em camelCase: idRaca, idEspecie, idAnimal e idAtendimento.

Para leigos: "migração" é um script que cria ou altera a estrutura do banco
(tabelas e colunas). Cada versão aplicada é registrada na tabela
``tb_schemaMigration``, assim cada migração roda uma única vez. Este arquivo
também converte bancos criados por versões antigas do sistema (nomes de
tabelas/colunas diferentes) sem perder os dados.

Mapa das tabelas:
  tb_raca        -> raças de cães/gatos (nome, tipo, porte)
  tb_especie     -> espécies e seus valores de consulta/procedimento
  tb_animal      -> animais, ligados a uma espécie e a uma raça
  tb_atendimento -> atendimentos realizados, ligados a um animal
"""


# Nome da tabela que controla quais versões de migração já foram aplicadas.
MIGRATION_TABLE = "tb_schemaMigration"

# Versão -> script SQL. A versão 1 cria o schema atual completo (tb_raca:
# o trio nome+tipo+porte é único; tb_especie: nome único; tb_animal e
# tb_atendimento: chaves estrangeiras com ON DELETE RESTRICT, que impedem
# apagar um registro que ainda é usado por outro). As versões 2, 3 e 4 só
# contêm comentários porque a lógica delas é feita em Python (funções
# _migrar_* abaixo) para converter instalações antigas. Atenção: não coloque
# comentários "--" dentro do SQL da versão 1, pois o script é dividido por ";".
MIGRATIONS = {
    1: """
    CREATE TABLE IF NOT EXISTS tb_raca (
        idRaca INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(80) NOT NULL,
        tipo ENUM('especie','cao','gato') NOT NULL DEFAULT 'especie',
        porte VARCHAR(10) NULL,
        UNIQUE KEY uq_raca_nome_tipo_porte (nome, tipo, porte)
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS tb_especie (
        idEspecie INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(80) NOT NULL,
        valorConsulta DECIMAL(10,2) NOT NULL DEFAULT 0,
        valorProcedimento DECIMAL(10,2) NOT NULL DEFAULT 0,
        tipo ENUM('especie','cao','gato') NOT NULL DEFAULT 'especie',
        porte VARCHAR(10) NULL,
        manejoEspecial BOOLEAN NOT NULL DEFAULT FALSE,
        UNIQUE KEY uq_especie_nome (nome)
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS tb_animal (
        idAnimal INT AUTO_INCREMENT PRIMARY KEY,
        nome VARCHAR(80) NOT NULL,
        tutor VARCHAR(80) NOT NULL,
        idade INT NOT NULL,
        idEspecie INT NULL,
        idRaca INT NULL,
        CONSTRAINT fk_tb_animal_especie FOREIGN KEY (idEspecie)
            REFERENCES tb_especie (idEspecie)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_tb_animal_raca FOREIGN KEY (idRaca)
            REFERENCES tb_raca (idRaca)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS tb_atendimento (
        idAtendimento INT AUTO_INCREMENT PRIMARY KEY,
        idAnimal INT NOT NULL,
        dataAtendimento DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        qtdProcedimentos INT NOT NULL,
        valor DECIMAL(10,2) NOT NULL,
        CONSTRAINT fk_tb_atendimento_animal FOREIGN KEY (idAnimal)
            REFERENCES tb_animal (idAnimal)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;
    """,
    2: """-- Compatibilidade com instalações anteriores.""",
    3: """-- Compatibilidade com nomes camelCase anteriores.""",
    4: """-- Conversão das tabelas para o padrão tb_ e PKs explícitas.""",
}


def _coluna_existe(cursor, banco, tabela, coluna):
    """Informa se a coluna existe na tabela.

    Parâmetros: cursor aberto, nome do banco, da tabela e da coluna.
    Retorno: True/False. Consulta o catálogo do MySQL (information_schema).
    """
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.columns
           WHERE table_schema=%s AND table_name=%s AND column_name=%s""",
        (banco, tabela, coluna),
    )
    return bool(cursor.fetchone()["total"])


def _tabela_existe(cursor, banco, tabela):
    """Informa se a tabela existe no banco (True/False).

    Parâmetros: cursor aberto, nome do banco e da tabela.
    """
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.tables
           WHERE table_schema=%s AND table_name=%s""",
        (banco, tabela),
    )
    return bool(cursor.fetchone()["total"])


def _foreign_key_existe(cursor, banco, tabela, constraint):
    """Informa se a restrição (chave estrangeira) existe na tabela (True/False).

    Parâmetros: cursor aberto, nome do banco, da tabela e da constraint.
    """
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.table_constraints
           WHERE table_schema=%s AND table_name=%s
             AND constraint_name=%s""",
        (banco, tabela, constraint),
    )
    return bool(cursor.fetchone()["total"])


def _migrar_v1_para_camel_case(cursor, banco):
    """Atualiza instalações antigas sem alterar registros de negócio.

    Troca nomes de colunas em snake_case (ex.: valor_consulta) para camelCase
    (ex.: valorConsulta). Não retorna valor; altera o banco via ``cursor``.
    """
    # Instalações novas já nascem no padrão atual.
    if _tabela_existe(cursor, banco, "tb_animal"):
        return

    # Renomeia appliedAt na tabela de controle antiga, se ainda for applied_at.
    if (_tabela_existe(cursor, banco, "schemaMigration") and
            _coluna_existe(cursor, banco, "schemaMigration", "applied_at") and
            not _coluna_existe(cursor, banco, "schemaMigration", "appliedAt")):
        cursor.execute(
            "ALTER TABLE schemaMigration CHANGE COLUMN applied_at appliedAt "
            "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP"
        )

    # (tabela, nome antigo, nome novo, definição da coluna). CHANGE COLUMN
    # exige repetir a definição completa da coluna.
    renomes = [
        ("especie", "valor_consulta", "valorConsulta",
         "DECIMAL(10,2) NOT NULL DEFAULT 0"),
        ("especie", "valor_procedimento", "valorProcedimento",
         "DECIMAL(10,2) NOT NULL DEFAULT 0"),
        ("especie", "manejo_especial", "manejoEspecial",
         "BOOLEAN NOT NULL DEFAULT FALSE"),
        ("animal", "especie_id", "especieId", "INT NULL"),
        ("atendimento", "animal_id", "animalId", "INT NOT NULL"),
        ("atendimento", "data_atendimento", "dataAtendimento",
         "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP"),
        ("atendimento", "qtd_procedimentos", "qtdProcedimentos",
         "INT NOT NULL"),
    ]
    for tabela, antiga, nova, definicao in renomes:
        # Só renomeia se a coluna antiga existe e a nova ainda não
        # (torna a operação segura para rodar mais de uma vez).
        if (_tabela_existe(cursor, banco, tabela) and
                _coluna_existe(cursor, banco, tabela, antiga) and
                not _coluna_existe(cursor, banco, tabela, nova)):
            cursor.execute(
                f"ALTER TABLE `{tabela}` CHANGE COLUMN `{antiga}` "
                f"`{nova}` {definicao}"
            )


def _renomear_schema_antigo(cursor, banco):
    """Coloca a tabela de controle de migrações no padrão tb_.

    Renomeia ``schema_migration`` ou ``schemaMigration`` (nomes antigos)
    para ``tb_schemaMigration``, mantendo o histórico de versões aplicadas.
    """
    if _tabela_existe(cursor, banco, "schema_migration") and not _tabela_existe(cursor, banco, MIGRATION_TABLE):
        cursor.execute(
            "RENAME TABLE schema_migration TO tb_schemaMigration"
        )
    if _tabela_existe(cursor, banco, "schemaMigration") and not _tabela_existe(cursor, banco, MIGRATION_TABLE):
        cursor.execute(
            "RENAME TABLE schemaMigration TO tb_schemaMigration"
        )


def _migrar_tabelas_para_tb(cursor, banco):
    """Renomeia tabelas e chaves antigas preservando os dados existentes.

    Converte animal/especie/raca/atendimento para tb_animal/tb_especie/
    tb_raca/tb_atendimento e as colunas ``id`` para ``idAnimal`` etc.
    Não faz nada em instalações novas (já no padrão) ou sem tabelas antigas.
    """
    if _tabela_existe(cursor, banco, "tb_animal"):
        return
    if not _tabela_existe(cursor, banco, "animal"):
        return

    # FKs antigas precisam ser removidas antes da troca de nomes das colunas.
    antigas = [
        ("animal", "fk_animal_especie"),
        ("animal", "fk_animal_raca"),
        ("atendimento", "fk_atendimento_animal"),
    ]
    for tabela, constraint in antigas:
        if _foreign_key_existe(cursor, banco, tabela, constraint):
            cursor.execute(
                f"ALTER TABLE `{tabela}` DROP FOREIGN KEY `{constraint}`"
            )

    # Renomeia as tabelas de uma só vez (RENAME TABLE mantém os dados).
    cursor.execute(
        "RENAME TABLE raca TO tb_raca, especie TO tb_especie, "
        "animal TO tb_animal, atendimento TO tb_atendimento"
    )

    # Renomeia as colunas de chave primária/estrangeira para idXxx.
    renomes = [
        ("tb_raca", "id", "idRaca", "INT AUTO_INCREMENT"),
        ("tb_especie", "id", "idEspecie", "INT AUTO_INCREMENT"),
        ("tb_animal", "id", "idAnimal", "INT AUTO_INCREMENT"),
        ("tb_animal", "especieId", "idEspecie", "INT NULL"),
        ("tb_animal", "racaId", "idRaca", "INT NULL"),
        ("tb_atendimento", "id", "idAtendimento", "INT AUTO_INCREMENT"),
        ("tb_atendimento", "animalId", "idAnimal", "INT NOT NULL"),
    ]
    for tabela, antiga, nova, definicao in renomes:
        if (_coluna_existe(cursor, banco, tabela, antiga) and
                not _coluna_existe(cursor, banco, tabela, nova)):
            cursor.execute(
                f"ALTER TABLE `{tabela}` CHANGE COLUMN `{antiga}` "
                f"`{nova}` {definicao}"
            )

    # Recria as chaves estrangeiras com os novos nomes. RESTRICT impede
    # apagar espécie/raça/animal em uso; CASCADE propaga mudanças de id.
    cursor.execute(
        "ALTER TABLE tb_animal "
        "ADD CONSTRAINT fk_tb_animal_especie FOREIGN KEY (idEspecie) "
        "REFERENCES tb_especie (idEspecie) ON DELETE RESTRICT ON UPDATE CASCADE, "
        "ADD CONSTRAINT fk_tb_animal_raca FOREIGN KEY (idRaca) "
        "REFERENCES tb_raca (idRaca) ON DELETE RESTRICT ON UPDATE CASCADE"
    )
    cursor.execute(
        "ALTER TABLE tb_atendimento "
        "ADD CONSTRAINT fk_tb_atendimento_animal FOREIGN KEY (idAnimal) "
        "REFERENCES tb_animal (idAnimal) ON DELETE RESTRICT ON UPDATE CASCADE"
    )


def aplicar_migrations(conexao, nome_banco):
    """Cria o schema atual e converte instalações antigas com segurança.

    Parâmetros:
        conexao: conexão PyMySQL já aberta (sem banco selecionado).
        nome_banco: nome do banco a criar/usar.
    Efeitos: cria o banco se não existir, aplica as migrações pendentes,
    registra cada versão em tb_schemaMigration e confirma (commit).
    """
    # Escapa crases no nome do banco para evitar SQL injection, pois nomes
    # de banco não podem ser passados como parâmetro (%s).
    nome_seguro = str(nome_banco).replace("`", "``")
    with conexao.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{nome_seguro}`")
        cur.execute(f"USE `{nome_seguro}`")
        _renomear_schema_antigo(cur, nome_banco)
        # Tabela de controle: guarda cada versão de migração já aplicada.
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS {MIGRATION_TABLE} (
                version INT PRIMARY KEY,
                appliedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)
        # Descobre a maior versão já aplicada (0 se nenhuma).
        cur.execute(
            f"SELECT COALESCE(MAX(version), 0) AS version "
            f"FROM {MIGRATION_TABLE}"
        )
        atual = int(cur.fetchone()["version"])

        for versao in sorted(MIGRATIONS):
            if versao <= atual:
                continue  # já aplicada anteriormente
            if versao in (2, 3):
                _migrar_v1_para_camel_case(cur, nome_banco)
            elif versao == 4:
                _migrar_tabelas_para_tb(cur, nome_banco)
            else:
                # O PyMySQL executa um comando por vez: divide o script
                # por ";" e ignora pedaços vazios ou só de comentário.
                for statement in MIGRATIONS[versao].split(";"):
                    if statement.strip() and not statement.strip().startswith("--"):
                        cur.execute(statement)
            # Registra a versão para não executá-la novamente.
            cur.execute(
                f"INSERT INTO {MIGRATION_TABLE} (version) VALUES (%s)",
                (versao,),
            )
        conexao.commit()
