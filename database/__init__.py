"""Pacote database: conexão e repositórios (padrão DAO).

Este pacote concentra TUDO que fala com o banco de dados MySQL:
  - conexao.py          -> abre/gerencia a conexão única com o MySQL;
  - migrations.py       -> cria o banco e as tabelas (e atualiza versões antigas);
  - repo_especie.py     -> CRUD (criar, ler, atualizar, excluir) de espécies;
  - repo_raca.py        -> busca/criação de raças;
  - repo_animal.py      -> CRUD de animais;
  - repo_atendimento.py -> criação e consulta de atendimentos.

DAO (Data Access Object) é um padrão em que classes "repositório" isolam o
código SQL, de modo que o restante do sistema trabalhe apenas com objetos
Python (Animal, Especie etc.) sem precisar conhecer o banco.
"""
