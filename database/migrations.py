"""Migrações do schema do banco da clínica.

As tabelas de negócio usam o padrão ``tb_`` e as chaves primárias usam nomes
explícitos em camelCase: idRaca, idEspecie, idAnimal e idAtendimento.
"""


MIGRATION_TABLE = "tb_schemaMigration"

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


def _foreign_key_existe(cursor, banco, tabela, constraint):
    cursor.execute(
        """SELECT COUNT(*) AS total FROM information_schema.table_constraints
           WHERE table_schema=%s AND table_name=%s
             AND constraint_name=%s""",
        (banco, tabela, constraint),
    )
    return bool(cursor.fetchone()["total"])


def _migrar_v1_para_camel_case(cursor, banco):
    """Atualiza instalações antigas sem alterar registros de negócio."""
    # Instalações novas já nascem no padrão atual.
    if _tabela_existe(cursor, banco, "tb_animal"):
        return

    if (_tabela_existe(cursor, banco, "schemaMigration") and
            _coluna_existe(cursor, banco, "schemaMigration", "applied_at") and
            not _coluna_existe(cursor, banco, "schemaMigration", "appliedAt")):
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
        if (_tabela_existe(cursor, banco, tabela) and
                _coluna_existe(cursor, banco, tabela, antiga) and
                not _coluna_existe(cursor, banco, tabela, nova)):
            cursor.execute(
                f"ALTER TABLE `{tabela}` CHANGE COLUMN `{antiga}` "
                f"`{nova}` {definicao}"
            )


def _renomear_schema_antigo(cursor, banco):
    """Coloca a tabela de controle de migrações no padrão tb_."""
    if _tabela_existe(cursor, banco, "schema_migration") and not _tabela_existe(cursor, banco, MIGRATION_TABLE):
        cursor.execute(
            "RENAME TABLE schema_migration TO tb_schemaMigration"
        )
    if _tabela_existe(cursor, banco, "schemaMigration") and not _tabela_existe(cursor, banco, MIGRATION_TABLE):
        cursor.execute(
            "RENAME TABLE schemaMigration TO tb_schemaMigration"
        )


def _migrar_tabelas_para_tb(cursor, banco):
    """Renomeia tabelas e chaves antigas preservando os dados existentes."""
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

    cursor.execute(
        "RENAME TABLE raca TO tb_raca, especie TO tb_especie, "
        "animal TO tb_animal, atendimento TO tb_atendimento"
    )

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
    """Cria o schema atual e converte instalações antigas com segurança."""
    nome_seguro = str(nome_banco).replace("`", "``")
    with conexao.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{nome_seguro}`")
        cur.execute(f"USE `{nome_seguro}`")
        _renomear_schema_antigo(cur, nome_banco)
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS {MIGRATION_TABLE} (
                version INT PRIMARY KEY,
                appliedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)
        cur.execute(
            f"SELECT COALESCE(MAX(version), 0) AS version "
            f"FROM {MIGRATION_TABLE}"
        )
        atual = int(cur.fetchone()["version"])

        for versao in sorted(MIGRATIONS):
            if versao <= atual:
                continue
            if versao in (2, 3):
                _migrar_v1_para_camel_case(cur, nome_banco)
            elif versao == 4:
                _migrar_tabelas_para_tb(cur, nome_banco)
            else:
                for statement in MIGRATIONS[versao].split(";"):
                    if statement.strip() and not statement.strip().startswith("--"):
                        cur.execute(statement)
            cur.execute(
                f"INSERT INTO {MIGRATION_TABLE} (version) VALUES (%s)",
                (versao,),
            )
        conexao.commit()
