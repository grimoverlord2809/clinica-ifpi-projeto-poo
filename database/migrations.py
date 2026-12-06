"""Migrações do schema do banco da clínica.

As migrações criam somente a estrutura necessária para a aplicação.
Nenhum animal, espécie ou atendimento é inserido automaticamente.
"""

MIGRATIONS = {
    1: """
    CREATE TABLE IF NOT EXISTS raca (
        id    INT AUTO_INCREMENT PRIMARY KEY,
        nome  VARCHAR(80) NOT NULL,
        tipo  ENUM('especie','cao','gato') NOT NULL DEFAULT 'especie',
        porte VARCHAR(10) NULL,
        UNIQUE KEY uq_raca_nome_tipo_porte (nome, tipo, porte)
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS especie (
        id                INT AUTO_INCREMENT PRIMARY KEY,
        nome              VARCHAR(80)  NOT NULL,
        valorConsulta     DECIMAL(10,2) NOT NULL DEFAULT 0,
        valorProcedimento DECIMAL(10,2) NOT NULL DEFAULT 0,
        tipo              ENUM('especie','cao','gato') NOT NULL DEFAULT 'especie',
        porte             VARCHAR(10)  NULL,
        manejoEspecial    BOOLEAN      NOT NULL DEFAULT FALSE,
        UNIQUE KEY uq_especie_nome (nome)
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS animal (
        id        INT AUTO_INCREMENT PRIMARY KEY,
        nome      VARCHAR(80) NOT NULL,
        tutor     VARCHAR(80) NOT NULL,
        idade     INT         NOT NULL,
        especieId INT         NULL,
        racaId    INT         NULL,
        CONSTRAINT fk_animal_especie FOREIGN KEY (especieId)
            REFERENCES especie (id) ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_animal_raca FOREIGN KEY (racaId)
            REFERENCES raca (id) ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;

    CREATE TABLE IF NOT EXISTS atendimento (
        id              INT AUTO_INCREMENT PRIMARY KEY,
        animalId        INT      NOT NULL,
        dataAtendimento DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        qtdProcedimentos INT     NOT NULL,
        valor           DECIMAL(10,2) NOT NULL,
        CONSTRAINT fk_atendimento_animal FOREIGN KEY (animalId)
            REFERENCES animal (id) ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;
    """,
    2: """-- A conversão de instalações antigas é executada em Python.""",
    3: """-- Ajustes finais de nomes camelCase são executados em Python.""",
}


def _coluna_existe(cursor, banco, tabela, coluna):
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.columns
           WHERE table_schema=%s AND table_name=%s AND column_name=%s""",
        (banco, tabela, coluna),
    )
    return bool(cursor.fetchone()["total"])


def _tabela_existe(cursor, banco, tabela):
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.tables
           WHERE table_schema=%s AND table_name=%s""",
        (banco, tabela),
    )
    return bool(cursor.fetchone()["total"])


def _migrar_v1_para_camel_case(cursor, banco):
    """Converte a instalação anterior sem apagar os registros existentes."""
    if _coluna_existe(cursor, banco, "schemaMigration", "applied_at") and not _coluna_existe(cursor, banco, "schemaMigration", "appliedAt"):
        cursor.execute(
            "ALTER TABLE schemaMigration CHANGE COLUMN applied_at appliedAt "
            "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP"
        )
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
        if _coluna_existe(cursor, banco, tabela, antiga) and not _coluna_existe(cursor, banco, tabela, nova):
            cursor.execute(
                f"ALTER TABLE `{tabela}` CHANGE COLUMN `{antiga}` `{nova}` {definicao}"
            )

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raca (
            id    INT AUTO_INCREMENT PRIMARY KEY,
            nome  VARCHAR(80) NOT NULL,
            tipo  ENUM('especie','cao','gato') NOT NULL DEFAULT 'especie',
            porte VARCHAR(10) NULL,
            UNIQUE KEY uq_raca_nome_tipo_porte (nome, tipo, porte)
        ) ENGINE=InnoDB
    """)
    if not _coluna_existe(cursor, banco, "animal", "racaId"):
        cursor.execute("ALTER TABLE animal ADD COLUMN racaId INT NULL")
    if not _foreign_key_existe(cursor, banco, "animal", "fk_animal_raca"):
        cursor.execute("""
            ALTER TABLE animal ADD CONSTRAINT fk_animal_raca
            FOREIGN KEY (racaId) REFERENCES raca (id)
            ON DELETE RESTRICT ON UPDATE CASCADE
        """)


def _foreign_key_existe(cursor, banco, tabela, constraint):
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.table_constraints
           WHERE table_schema=%s AND table_name=%s
             AND constraint_name=%s""",
        (banco, tabela, constraint),
    )
    return bool(cursor.fetchone()["total"])


def aplicar_migrations(conexao, nome_banco):
    """Cria o banco, controla versões e aplica migrações pendentes.

    A função é idempotente: executar várias vezes não recria tabelas nem
    insere dados de negócio. Registros só entram por ações da interface.
    """
    nome_seguro = str(nome_banco).replace("`", "``")
    with conexao.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{nome_seguro}`")
        cur.execute(f"USE `{nome_seguro}`")
        # Renomeia o controle antigo quando ele veio da primeira versão.
        if _tabela_existe(cur, nome_banco, "schema_migration") and not _tabela_existe(cur, nome_banco, "schemaMigration"):
            cur.execute("RENAME TABLE schema_migration TO schemaMigration")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schemaMigration (
                version    INT PRIMARY KEY,
                appliedAt  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)
        cur.execute("SELECT COALESCE(MAX(version), 0) AS version FROM schemaMigration")
        atual = int(cur.fetchone()["version"])

        for versao in sorted(MIGRATIONS):
            if versao <= atual:
                continue
            if versao in (2, 3):
                _migrar_v1_para_camel_case(cur, nome_banco)
            else:
                for statement in MIGRATIONS[versao].split(";"):
                    if statement.strip() and not statement.strip().startswith("--"):
                        cur.execute(statement)
            cur.execute(
                "INSERT INTO schemaMigration (version) VALUES (%s)",
                (versao,),
            )
        conexao.commit()
