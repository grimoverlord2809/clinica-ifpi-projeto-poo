# Sistema de Gerenciamento de Clínica Veterinária

**IFPI — Curso TDS — Programação Orientada a Objetos**  
**Trabalho Final — 2ª Nota**

### Desenvolvedores

- Ana lee de Carvalho Alves
- Mateus da costa silva
- Valdeney Sousa Amaral

Sistema web para administrar animais, espécies, raças e atendimentos de uma clínica veterinária. O projeto demonstra os principais pilares da Programação Orientada a Objetos (POO), persistência em banco relacional, separação de responsabilidades e construção de uma interface web com Flask.

![Tela da aplicação](./_qa_funcional.png)

## 1. Objetivo

O sistema permite:

- cadastrar, listar, editar e remover animais;
- associar uma espécie e uma raça a cada animal;
- cadastrar espécies genéricas, cães e gatos;
- calcular o valor de um atendimento de forma polimórfica;
- registrar atendimentos com data, procedimentos e valor pago;
- consultar o histórico de atendimentos;
- filtrar o histórico por animal, tutor e período;
- impedir operações inválidas e informar erros com mensagens claras.

Além das funcionalidades, o projeto demonstra abstração, encapsulamento, associação entre classes, herança, polimorfismo, padrão DAO, integridade referencial e separação entre interface, regras de negócio e banco de dados.

## 2. Justificativa das bibliotecas escolhidas

### 2.1 Banco de dados: MySQL + XAMPP + PyMySQL

Foi utilizado o MySQL, executado pelo XAMPP, com a biblioteca PyMySQL para acesso pelo Python.

- **MySQL** é um banco relacional robusto, com suporte a chaves estrangeiras, transações e integridade referencial.
- **PyMySQL** é uma biblioteca escrita em Python e pode ser instalada com um único comando, sem exigir bibliotecas nativas adicionais.
- **XAMPP** fornece o servidor MySQL usado no ambiente de desenvolvimento, normalmente em `127.0.0.1:3306`, com usuário `root` sem senha.
- O banco e as tabelas são criados automaticamente na primeira conexão por meio de `database/migrations.py`.

Alternativas consideradas:

- `sqlite3`: simples e nativo do Python, mas não possui um servidor separado;
- SQLAlchemy: completo, porém adicionaria complexidade desnecessária para o porte do trabalho;
- PostgreSQL com `psycopg2`: exigiria instalação e configuração adicionais do servidor.

### 2.2 Interface: Flask + Jinja2

Foi escolhida uma interface web com Flask porque:

- Flask é leve e possui uma curva de aprendizado pequena;
- Jinja2 separa os templates HTML do código Python;
- formulários HTML atendem aos requisitos de cadastro, edição e filtros;
- mensagens `flash` exibem sucesso e erro sem mostrar traceback;
- a interface possui dashboard, menu lateral, cards, tabelas e modais;
- o backend pode ser reutilizado por outra interface, pois as regras de domínio não dependem diretamente das telas.

### 2.3 O projeto cria o banco automaticamente?

Sim. O banco e as tabelas são criados e administrados pela própria aplicação
Python, conforme exigido nas seções 4.1 e 4.2 do enunciado.

O fluxo é: `main.py` chama `interface/app.py::criar_app()`, que chama
`database/conexao.py::ConexaoBD.get_conexao()`, que chama
`database/migrations.py::aplicar_migrations()`. As migrations executam
`CREATE DATABASE IF NOT EXISTS` e `CREATE TABLE IF NOT EXISTS`.

São criados automaticamente o banco `clinica_veterinaria`, a tabela de controle
`tb_schemaMigration` e as tabelas `tb_raca`, `tb_especie`, `tb_animal` e
`tb_atendimento`, incluindo chaves estrangeiras e regras `ON DELETE RESTRICT`.

Importante: a aplicação cria o banco e as tabelas automaticamente, mas o
servidor MySQL precisa estar instalado e em execução. No ambiente do projeto,
isso é feito iniciando o módulo MySQL no XAMPP.

## 3. Estrutura do projeto

```text
clinica/
├── main.py                         # ponto de entrada da aplicação
├── README.md                        # esta documentação
├── README.docx                      # documentação em formato Word
├── requirements.txt                 # dependências Python
├── testes_interface.py              # testes automatizados da interface
├── testes_modelos.py                # testes unitários sem necessidade do MySQL
├── _qa_funcional.png                # imagem de validação da interface
├── models/                          # classes de domínio, sem SQL
│   ├── __init__.py
│   ├── especie.py                   # Especie, Cao e Gato
│   ├── animal.py                    # Animal
│   ├── atendimento.py               # Atendimento
│   ├── raca.py                      # Raca
│   └── clinica.py                   # Clinica e associação 1:N
├── database/                        # persistência e padrão DAO
│   ├── __init__.py
│   ├── conexao.py                   # conexão singleton/context manager
│   ├── migrations.py                # criação e atualização do schema
│   ├── repo_animal.py               # CRUD de Animal
│   ├── repo_especie.py              # CRUD de Especie
│   ├── repo_atendimento.py          # Create/Read de Atendimento
│   └── repo_raca.py                 # busca e criação de Raca
└── interface/                       # aplicação web Flask
    ├── __init__.py
    ├── app.py                       # rotas e tratamento de erros
    ├── templates/                   # páginas e componentes Jinja2
    │   ├── base.html
    │   ├── index.html
    │   ├── animais.html
    │   ├── especies.html
    │   ├── atendimento_form.html
    │   ├── historico.html
    │   ├── erro.html
    │   └── _modal_atendimento.html
    └── static/
        ├── style.css                # estilos e temas
        └── img/logo-veterinaria.png
```

### Responsabilidade de cada camada

| Camada | Responsabilidade | O que não deve fazer |
|---|---|---|
| `models/` | Representar entidades e aplicar regras de negócio | Executar SQL diretamente |
| `database/` | Abrir conexão e transformar objetos em SQL e linhas em objetos | Controlar a interface HTML |
| `interface/` | Receber requisições, chamar o domínio e renderizar páginas | Implementar regras de preço ou SQL espalhado nas rotas |
| `main.py` | Inicializar a aplicação e escolher a porta | Conhecer detalhes das entidades |

## 4. Pré-requisitos

- Python 3.10 ou superior;
- XAMPP instalado;
- módulo **MySQL** iniciado no painel do XAMPP;
- terminal aberto na pasta do projeto;
- dependências instaladas com `pip`.

O Apache do XAMPP não é necessário, pois o Flask fornece o servidor web de desenvolvimento.

## 5. Instalação e execução

### 5.1 Instalar dependências

```bash
pip install -r requirements.txt
```

O arquivo `requirements.txt` contém:

```text
Flask>=3.0
PyMySQL>=1.1
```

### 5.2 Iniciar o MySQL

1. Abra o painel do XAMPP.
2. Inicie o módulo **MySQL**.
3. Não é necessário iniciar o Apache.

### 5.3 Executar a aplicação

```bash
python main.py
```

Na primeira execução, se o MySQL estiver disponível, o sistema cria automaticamente o banco `clinica_veterinaria`, a tabela de migrações e as tabelas `tb_raca`, `tb_especie`, `tb_animal` e `tb_atendimento`.

Abra no navegador:

```text
http://127.0.0.1:5000
```

Se a porta `5000` estiver ocupada, o programa tenta automaticamente as portas seguintes. Também é possível escolher uma porta explicitamente:

```bash
python main.py --port 5001
```

Nesse caso, acesse `http://127.0.0.1:5001`. Para encerrar, pressione `Ctrl+C`.

> **Banco indisponível:** o servidor Flask ainda inicia para que a interface possa ser acessada, mas operações de cadastro, consulta e atendimento exibem uma mensagem de erro até que o MySQL seja iniciado. A aplicação tenta reconectar automaticamente nas requisições seguintes.

## 6. Configuração do banco de dados

Os valores padrão são:

| Variável | Padrão |
|---|---|
| `CLINICA_DB_HOST` | `127.0.0.1` |
| `CLINICA_DB_PORT` | `3306` |
| `CLINICA_DB_USER` | `root` |
| `CLINICA_DB_PASS` | vazio |
| `CLINICA_DB_NAME` | `clinica_veterinaria` |
| `CLINICA_SECRET_KEY` | chave de desenvolvimento local |

### Windows PowerShell

```powershell
$env:CLINICA_DB_HOST="127.0.0.1"
$env:CLINICA_DB_PORT="3306"
$env:CLINICA_DB_USER="root"
$env:CLINICA_DB_PASS="sua_senha"
$env:CLINICA_DB_NAME="clinica_veterinaria"
$env:CLINICA_SECRET_KEY="uma-chave-secreta-longa"
python main.py
```

### Linux/macOS

```bash
export CLINICA_DB_HOST=127.0.0.1
export CLINICA_DB_PORT=3306
export CLINICA_DB_USER=root
export CLINICA_DB_PASS=sua_senha
export CLINICA_DB_NAME=clinica_veterinaria
export CLINICA_SECRET_KEY=uma-chave-secreta-longa
python main.py
```

O arquivo `database/conexao.py` abre a conexão, executa as migrações e seleciona o schema configurado.

## 7. Funcionalidades implementadas

### 7.1 Animais

- listagem, cadastro, edição e remoção;
- validação de nome, tutor e idade;
- associação opcional a uma espécie e uma raça;
- uma raça de cão mantém um único porte; tentar cadastrá-la novamente com outro porte gera erro;
- bloqueio da remoção quando há atendimentos relacionados.

#### Consistência do cadastro de raças

O repositório identifica uma raça por `nome + tipo`. Para cães, o porte já
registrado deve ser mantido:

```text
Labrador + cão + grande  → reutiliza a raça existente
Labrador + cão + pequeno → rejeita o conflito
```

Assim, a mesma raça não fica cadastrada com dois portes diferentes. Para gatos
e espécies genéricas, o porte não se aplica. Essa validação é feita em
`RepositorioRaca.obter_ou_criar()` antes do `INSERT` e o `ValueError` é exibido
pela interface como mensagem de erro.

### 7.2 Espécies

É possível cadastrar espécie genérica, `Cao` com porte pequeno/médio/grande ou `Gato` com ou sem manejo especial. As espécies permitem listagem, cadastro, edição de valores e atributos próprios e remoção quando não estão associadas a animais.

### 7.3 Atendimento

O fluxo ocorre em duas etapas:

1. selecionar o animal e informar a quantidade de procedimentos;
2. visualizar a composição do valor e confirmar o registro.

O sistema calcula consulta base, acréscimo de porte, subtotal dos procedimentos, taxa de manejo e valor total. A prévia é guardada na sessão para impedir divergência entre o valor exibido e o valor gravado.

### 7.4 Histórico

O histórico mostra data, animal, tutor, espécie, quantidade de procedimentos e valor pago. É possível filtrar por animal, tutor, data inicial e data final.

Atendimentos possuem somente **Create** e **Read**. Depois de registrados, não são editados nem excluídos.

### 7.5 Tratamento de erros

São tratados campos vazios, idade ou preços inválidos, quantidade de procedimentos menor ou igual a zero, animal sem espécie, registros inexistentes, falhas de conexão, remoções bloqueadas por FK e confirmações de atendimento expiradas ou alteradas.

### 7.6 Conformidade com o PDF do trabalho

| Exigência do enunciado | Implementação | Arquivos principais |
|---|---|---|
| Banco criado automaticamente | `CREATE DATABASE IF NOT EXISTS` e migrations versionadas | `database/conexao.py`, `database/migrations.py` |
| Tabelas e relacionamentos | `tb_especie`, `tb_animal`, `tb_atendimento` e FKs | `database/migrations.py` |
| Padrão DAO | Repositórios separados por entidade | `database/repo_*.py` |
| CRUD de animais | Inserir, buscar, listar, atualizar e excluir | `repo_animal.py`, `interface/app.py` |
| CRUD de espécies | Inserir, buscar, listar, atualizar e excluir | `repo_especie.py`, `interface/app.py` |
| Atendimento CR | Criação e leitura de histórico imutável | `repo_atendimento.py` |
| Integridade referencial | Exclusões bloqueadas por `ON DELETE RESTRICT` | `migrations.py`, repositórios |
| Associação 1:1 | Animal possui uma espécie associada | `models/animal.py` |
| Associação 1:N | Clínica administra vários animais | `models/clinica.py` |
| Herança e polimorfismo | `Cao` e `Gato` herdam e sobrescrevem métodos | `models/especie.py` |
| Interface mínima | Cadastros, edição, remoção, atendimento e histórico | `interface/` |
| Erros amigáveis | `ValueError`, `ConnectionError`, `flash` e página 500 | `interface/app.py` |

Essa tabela relaciona cada item pedido no PDF com o código que deve ser
demonstrado na apresentação.

## 8. Pilares da POO aplicados

### 8.1 Abstração

`Especie` concentra os dados e comportamentos comuns das espécies, como nome, valor da consulta, valor do procedimento e cálculo básico.

### 8.2 Encapsulamento

As classes usam atributos internos, como `_nome`, `_idade` e `_valor_consulta`, acessados por `@property`. Os setters validam os dados antes de armazená-los.

Exemplo:

```python
@idade.setter
def idade(self, valor):
    valor = int(valor)
    if valor < 0:
        raise ValueError("A idade nao pode ser negativa.")
    self._idade = valor
```

### 8.3 Herança

`Cao` e `Gato` herdam de `Especie`:

```text
Especie
├── Cao
└── Gato
```

### 8.4 Polimorfismo

Todas as espécies respondem a `calcular_valor(qtd_procedimentos)`, mas cada classe aplica sua própria regra:

- espécie genérica: consulta + procedimentos;
- cão: acréscimo percentual conforme o porte;
- gato: taxa de manejo quando necessário.

O `Animal` não precisa verificar manualmente se a espécie é cão ou gato:

```python
valor = self._especie.calcular_valor(qtd_procedimentos)
```

Python escolhe o método correto conforme o objeto concreto associado. O método `imprimir_detalhes(atendimento)` também é sobrescrito para acrescentar informações específicas.

### 8.5 Associação

```text
Clinica 1:N Animal
Animal  1:1 Especie
Animal  0:1 Raca
Atendimento N:1 Animal
```

### 8.6 Persistência

As classes de domínio não montam SQL. Os repositórios DAO recebem os objetos, executam os comandos SQL e reconstroem objetos Python quando fazem consultas.

## 9. Testes automatizados da interface

Com a aplicação em execução, abra outro terminal e execute:

```bash
python testes_interface.py 5000
```

Se a aplicação estiver em outra porta:

```bash
python testes_interface.py 5001
```

O arquivo `testes_interface.py` faz requisições HTTP e verifica as principais rotas, redirecionamentos, mensagens de sucesso, mensagens de erro, CRUD, filtros, bloqueios de integridade e páginas de erro.

Os testes utilizam requisições que não seguem redirecionamentos para verificar o status real e requisições que seguem redirecionamentos, preservando cookies para verificar mensagens `flash` do Flask.

## 9.1 Testes unitários dos modelos

As regras de cálculo, associação e validação do domínio podem ser testadas sem
iniciar o MySQL ou o servidor Flask:

```bash
python -m unittest -v testes_modelos.py
```

Esses testes verificam o cálculo de espécies genéricas, os acréscimos por porte
de cães, a taxa de manejo de gatos, o bloqueio de atendimentos sem espécie e a
validação da quantidade de procedimentos.

## 10. Fluxo detalhado: HTML, Flask, modelos, DAO e MySQL

Uma operação percorre as camadas nesta ordem:

```text
NAVEGADOR / VIEW HTML
        │ formulário POST ou GET
        ▼
FLASK / interface/app.py
        │ request.form ou request.args
        ▼
MODELOS DE DOMÍNIO
        │ validação, associação e polimorfismo
        ▼
REPOSITÓRIOS / DAO
        │ SQL parametrizado
        ▼
MYSQL / TABELAS
        │ linhas e id gerado
        ▲
DAO reconstrói objetos Python
        ▲
Flask monta contexto + Jinja renderiza
        ▲
NAVEGADOR recebe nova resposta HTML
```

A view não acessa o banco diretamente. Ela envia uma requisição para uma rota; a rota chama o modelo ou o repositório; o resultado é enviado ao template.

### 10.1 A view HTML prepara o envio

O modal de atendimento está em `interface/templates/_modal_atendimento.html`.

```html
<form method="post" action="{{ url_for('novo_atendimento') }}">
  <input type="hidden" name="animal_id">
  <input type="number" name="qtd_procedimentos" min="1" required>
  <button type="submit">Calcular e revisar</button>
</form>
```

O atributo `method="post"` envia os dados no corpo da requisição. O `action` define a rota de destino. Os atributos `name` definem as chaves lidas por `request.form`.

| Campo HTML | Como chega ao Python | Uso |
|---|---|---|
| `animal_id` | `request.form.get("animal_id")` | Localiza o animal no repositório |
| `qtd_procedimentos` | `request.form.get("qtd_procedimentos")` | É convertido e validado como inteiro |
| `method="post"` | `request.method == "POST"` | Escolhe o fluxo de envio |
| `action=url_for(...)` | Rota `/atendimentos/novo` | Define o destino do formulário |

### 10.2 O navegador envia uma requisição HTTP

Ao clicar em **Calcular e revisar**, o navegador pode enviar:

```text
POST /atendimentos/novo
animal_id=2&qtd_procedimentos=3
```

O navegador apenas transporta os valores. Ele não executa `calcular_valor()` e não monta SQL.

### 10.3 Flask lê os dados e coordena as camadas

A rota `novo_atendimento()` converte os textos recebidos, busca o animal e solicita o cálculo ao domínio:

```python
animal_id = _inteiro(valores["animal_id"], "Animal")
qtd = _inteiro(valores["qtd_procedimentos"],
               "Quantidade de procedimentos")
animal = repo_animal.buscar(animal_id)
atendimento = animal.realizar_atendimento(qtd)
```

A sequência real é:

```text
novo_atendimento
    → RepositorioAnimal.buscar
    → Animal.realizar_atendimento
    → Especie/Cao/Gato.calcular_valor
```

Neste momento o atendimento é uma prévia; ainda não foi persistido.

### 10.4 Python devolve dados para a view

O Flask usa `render_template()` para enviar objetos ao Jinja:

```python
return render_template(
    "atendimento_form.html",
    animais=animais,
    valores=valores or {},
    atendimento=atendimento,
    animal=animal,
    composicao=composicao,
)
```

O Jinja substitui expressões como `{{ animal.nome }}`, executa condicionais e laços `{% if %}` e `{% for %}`, e gera HTML para o navegador.

### 10.5 A segunda view mostra a confirmação

A tela de confirmação apresenta animal, tutor, espécie, consulta base, acréscimo de porte, procedimentos, manejo especial e valor total.

```html
<strong>R$ {{ '%.2f' | format(atendimento.valor) }}</strong>
<p>{{ animal.especie.imprimir_detalhes(atendimento) }}</p>
```

Os campos ocultos transportam novamente `animal_id` e `qtd_procedimentos`. O registro definitivo só acontece depois do clique em **Confirmar e registrar**.

### 10.6 Confirmação, DAO, MySQL e redirecionamento

A rota `registrar_atendimento()` lê os dados, compara-os com a prévia guardada na sessão, busca novamente o animal, valida a espécie, cria o objeto `Atendimento`, chama o DAO e redireciona para o histórico.

```python
animal.realizar_atendimento(qtd)
atendimento = Atendimento(
    animal=animal,
    qtd_procedimentos=qtd,
    valor=float(pendente["valor"]),
)
atendimento.registrar(repo_atendimento)
return redirect(url_for("historico_atendimentos"))
```

O método `Atendimento.registrar()` delega a gravação ao DAO:

```python
def registrar(self, repositorio):
    return repositorio.inserir(self)
```

O repositório é a camada que conhece SQL, cursor, `commit()` e `rollback()`.

### 10.7 Fluxo de filtros e resposta do histórico

O formulário do histórico usa `GET`. Os filtros são enviados na query string, por exemplo:

```text
/atendimentos?tutor=Carlos&data_inicio=2026-01-01
```

A rota usa `request.args` e passa os valores para `RepositorioAtendimento.listar()`:

```python
atendimentos = repo_atendimento.listar(
    animal_id=int(animal_id) if animal_id else None,
    tutor=tutor or None,
    data_inicio=data_inicio or None,
    data_fim=data_fim or None,
)
```

O DAO monta uma consulta parametrizada, reconstrói objetos `Atendimento` e o Flask entrega a lista ao template `historico.html`.

## 11. Atualizações da interface

| Alteração | Arquivo principal | Efeito |
|---|---|---|
| Paleta da logo | `interface/static/style.css` | Cores azul-marinho e turquesa |
| Modo claro/escuro | `base.html` e `style.css` | Tema alternável salvo no navegador |
| Menu de atendimentos | `base.html` | Acesso para histórico, filtros e novo atendimento |
| Modal reutilizável | `_modal_atendimento.html` | Evita duplicação do formulário |
| Porta alternativa | `main.py` | Permite usar `--port 5001` ou outra porta |
| Mensagens de resultado | `interface/app.py` | Sucesso e erros exibidos com `flash` |

Essas alterações são visuais e de navegação. As mesmas rotas continuam usando as camadas `models/` e `database/`.

## 12. Banco de dados, tabelas e integridade

### 12.1 Tabelas

| Tabela | Finalidade | Principais campos |
|---|---|---|
| `tb_raca` | Raças informadas no cadastro | `idRaca`, `nome`, `tipo`, `porte` |
| `tb_especie` | Espécies e preços | `idEspecie`, `nome`, `valorConsulta`, `valorProcedimento`, `tipo`, `porte`, `manejoEspecial` |
| `tb_animal` | Animais e associações | `idAnimal`, `nome`, `tutor`, `idade`, `idEspecie`, `idRaca` |
| `tb_atendimento` | Histórico imutável | `idAtendimento`, `idAnimal`, `dataAtendimento`, `qtdProcedimentos`, `valor` |

### 12.2 Chaves estrangeiras

As relações são protegidas por `ON DELETE RESTRICT`:

- não é possível apagar uma espécie usada por um animal;
- não é possível apagar um animal que possua atendimentos;
- o histórico de atendimentos permanece preservado.

Quando o MySQL informa violação de integridade, o sistema faz rollback e converte o erro em mensagem compreensível.

### 12.3 Regra de consistência das raças

O cadastro de raça é reutilizado por nome e tipo. Para cães, o porte faz parte da identidade da raça: se `Labrador` já estiver cadastrado como `grande`, tentar cadastrá-lo como `pequeno` é rejeitado com uma mensagem clara. Isso evita que a mesma raça tenha dois portes diferentes no sistema.

### 12.4 Migrações

`database/migrations.py` cria o banco e controla as versões na tabela `tb_schemaMigration`. A função `aplicar_migrations()` é idempotente: pode ser executada várias vezes sem recriar as tabelas nem inserir dados de negócio. Instalações antigas são convertidas para os nomes `tb_*` e para as chaves `idRaca`, `idEspecie`, `idAnimal` e `idAtendimento` sem apagar os registros.

## 13. Estrutura das classes e requisitos implementados

### 13.1 Classes de domínio

| Classe | Responsabilidade | Pilar/requisito |
|---|---|---|
| `Clinica` | Agrega animais e delega operações ao DAO | Associação 1:N |
| `Animal` | Nome, tutor, idade, espécie, raça e atendimento | Associação e encapsulamento |
| `Especie` | Superclasse com preço e cálculo base | Abstração e herança |
| `Cao` | Porte e acréscimo de 0%, 20% ou 50% | Herança e polimorfismo |
| `Gato` | Manejo especial e taxa fixa de R$ 40 | Herança e polimorfismo |
| `Atendimento` | Animal, procedimentos, valor e data | Associação e requisito 4.4 |
| `Raca` | Validação de raça, tipo e porte | Associação |

### 13.2 Classes de persistência

| Classe | Responsabilidade | Operações |
|---|---|---|
| `RepositorioAnimal` | Persistir e reconstruir animais | CRUD completo |
| `RepositorioEspecie` | Persistir e reconstruir espécies concretas | CRUD completo |
| `RepositorioAtendimento` | Persistir e consultar histórico | Create e Read |
| `RepositorioRaca` | Buscar ou criar raças | Read e Create |
| `ConexaoBD` | Gerenciar conexão, migrações e erros | Singleton/context manager |

A classe de domínio representa uma entidade ou regra da clínica. A classe de repositório transforma objetos em comandos SQL e linhas SQL novamente em objetos Python.

### 13.3 Métodos importantes e chamadas

| Elemento | Chamado por | Responsabilidade |
|---|---|---|
| `Clinica.adicionar_animal` | Rota de novo animal | Delegar o `INSERT` ao `RepositorioAnimal` |
| `Clinica.listar_animais` | Página de animais | Buscar animais persistidos |
| `Animal.associar_especie` | Construtor e edição | Manter a associação e a FK da espécie |
| `Animal.realizar_atendimento` | Prévia e registro | Validar, calcular e criar `Atendimento` |
| `Especie.calcular_valor` | `Animal.realizar_atendimento` | Calcular consulta e procedimentos |
| `Cao/Gato.calcular_valor` | Chamada polimórfica | Aplicar porte ou manejo especial |
| `Atendimento.registrar` | Rota de confirmação | Delegar o `INSERT` ao DAO |
| `RepositorioAnimal.inserir` | `Clinica.adicionar_animal` | Executar `INSERT`, commit e devolver objeto |
| `RepositorioAnimal.buscar/listar` | Rotas e `Clinica` | Executar `SELECT` e reconstruir associações |
| `RepositorioAnimal.atualizar/excluir` | Rotas de edição/remoção | Executar `UPDATE` ou `DELETE` |
| `RepositorioAtendimento.listar` | Página de histórico | Consultar histórico com filtros |
| `ConexaoBD.get_conexao` | Propriedades `conn` dos DAOs | Abrir/reabrir conexão e executar migrações |

### 13.4 Exemplo de polimorfismo

O método de `Animal` não precisa conhecer todas as subclasses:

```python
valor = self._especie.calcular_valor(qtd_procedimentos)
```

Se `_especie` for `Especie`, será usado o cálculo genérico. Se for `Cao`, será usado o cálculo com acréscimo de porte. Se for `Gato`, será usado o cálculo com taxa de manejo.

### 13.5 Requisitos de persistência

| Requisito | Onde é atendido | Implementação |
|---|---|---|
| 4.1 Modelagem | `database/migrations.py` | Tabelas, PKs, FKs, tipos e índices |
| 4.2 Criação automática | `database/conexao.py` e `migrations.py` | Banco e tabelas criados na primeira conexão |
| 4.3 Padrão DAO | `database/repo_*.py` | SQL concentrado nos repositórios |
| 4.4 CRUD | Repositórios de animal e espécie | CRUD completo; atendimento apenas Create/Read |
| 4.5 Integridade | Migrações e exclusões | `ON DELETE RESTRICT`, rollback e mensagens claras |

### 13.6 Rotas da interface

| Rota | Método HTTP | Função Flask | View/template |
|---|---|---|---|
| `/` | `GET` | `index` | `index.html` |
| `/animais` | `GET` | `listar_animais` | `animais.html` |
| `/animais/novo` | `GET/POST` | `novo_animal` | `animais.html` |
| `/animais/<id>/editar` | `GET/POST` | `editar_animal` | `animais.html` |
| `/animais/<id>/remover` | `POST` | `remover_animal` | Redireciona para animais |
| `/especies` | `GET` | `listar_especies` | `especies.html` |
| `/especies/nova` | `GET/POST` | `nova_especie` | `especies.html` |
| `/especies/<id>/editar` | `GET/POST` | `editar_especie` | `especies.html` |
| `/especies/<id>/remover` | `POST` | `remover_especie` | Redireciona para espécies |
| `/atendimentos/novo` | `GET/POST` | `novo_atendimento` | `atendimento_form.html` |
| `/atendimentos/registrar` | `POST` | `registrar_atendimento` | Redireciona para histórico |
| `/atendimentos` | `GET` | `historico_atendimentos` | `historico.html` |

A view é o template Jinja renderizado pelo Flask. A rota é o ponto de entrada HTTP. A classe de domínio aplica as regras, e o DAO acessa o MySQL.

## 14. Checklist para estudar e apresentar

1. Mostrar `models/especie.py` e explicar superclasse, subclasses e sobrescrita.
2. Mostrar `models/animal.py` e explicar a associação 1:1 com `Especie`.
3. Mostrar `models/clinica.py` e explicar a associação 1:N com `Animal`.
4. Mostrar `Atendimento` e explicar por que o histórico possui apenas Create/Read.
5. Mostrar os DAOs e identificar `INSERT`, `SELECT`, `UPDATE`, `DELETE`, `commit` e `rollback`.
6. Mostrar `database/migrations.py` para comprovar PKs, FKs e criação automática.
7. Abrir um template e localizar `form`, `action` e `name`.
8. Acompanhar os dados do formulário até `request.form`.
9. Explicar `render_template()` como o caminho de retorno para o HTML.
10. Demonstrar a confirmação do atendimento e a proteção contra alteração da prévia.
11. Demonstrar uma exclusão bloqueada por chave estrangeira.
12. Executar os testes com `python testes_interface.py <porta>`.

## 15. Licença e contexto acadêmico

Este projeto foi desenvolvido para fins acadêmicos no curso de Tecnologia em Desenvolvimento de Sistemas do IFPI, na disciplina de Programação Orientada a Objetos.
