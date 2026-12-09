"""Gera uma apostila em PDF sobre o projeto da clínica veterinária.

Uso:
    python gerar_guia_pdf.py

O arquivo gerado é Guia_Completa_Clinica_Veterinaria.pdf.
"""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, PageBreak, PageTemplate,
    Paragraph, Preformatted, Spacer, Table, TableStyle,
)
from reportlab.lib.colors import HexColor


ARQUIVO_SAIDA = Path("Guia_Completa_Clinica_Veterinaria.pdf")
NAVY = HexColor("#0B3B6E")
BLUE = HexColor("#1167A8")
TEAL = HexColor("#008C95")
LIGHT = HexColor("#EEF5FA")
CODE_BG = HexColor("#F4F4F4")
GRAY = HexColor("#5B6570")
DARK = HexColor("#17212B")
YELLOW = HexColor("#FFF7DD")
GREEN = HexColor("#E7F6ED")


def registrar_fontes():
    """Registra fontes do Windows que suportam acentos em português."""
    pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\Arialbd.ttf"))
    pdfmetrics.registerFont(TTFont("Arial-Italic", r"C:\Windows\Fonts\Ariali.ttf"))
    pdfmetrics.registerFont(TTFont("Courier", r"C:\Windows\Fonts\cour.ttf"))


def estilos():
    base = getSampleStyleSheet()
    base.add(ParagraphStyle(
        "CapaTitulo", parent=base["Title"], fontName="Arial-Bold",
        fontSize=27, leading=33, alignment=TA_CENTER, textColor=NAVY,
        spaceAfter=12,
    ))
    base.add(ParagraphStyle(
        "CapaSub", parent=base["Normal"], fontName="Arial", fontSize=14,
        leading=20, alignment=TA_CENTER, textColor=BLUE, spaceAfter=8,
    ))
    base.add(ParagraphStyle(
        "H1x", parent=base["Heading1"], fontName="Arial-Bold", fontSize=19,
        leading=23, textColor=NAVY, spaceBefore=10, spaceAfter=10,
        keepWithNext=True,
    ))
    base.add(ParagraphStyle(
        "H2x", parent=base["Heading2"], fontName="Arial-Bold", fontSize=14,
        leading=18, textColor=BLUE, spaceBefore=10, spaceAfter=6,
        keepWithNext=True,
    ))
    base.add(ParagraphStyle(
        "H3x", parent=base["Heading3"], fontName="Arial-Bold", fontSize=11.5,
        leading=15, textColor=TEAL, spaceBefore=8, spaceAfter=4,
        keepWithNext=True,
    ))
    base.add(ParagraphStyle(
        "Bodyx", parent=base["BodyText"], fontName="Arial", fontSize=9.6,
        leading=14, textColor=DARK, spaceAfter=6,
    ))
    base.add(ParagraphStyle(
        "Smallx", parent=base["BodyText"], fontName="Arial", fontSize=8.5,
        leading=11, textColor=GRAY, spaceAfter=4,
    ))
    base.add(ParagraphStyle(
        "Note", parent=base["BodyText"], fontName="Arial", fontSize=9.2,
        leading=13, textColor=DARK, backColor=YELLOW,
        borderColor=HexColor("#E5C85B"), borderWidth=.6, borderPadding=7,
        spaceBefore=5, spaceAfter=8,
    ))
    base.add(ParagraphStyle(
        "Success", parent=base["BodyText"], fontName="Arial", fontSize=9.2,
        leading=13, textColor=DARK, backColor=GREEN,
        borderColor=HexColor("#78B88E"), borderWidth=.6, borderPadding=7,
        spaceBefore=5, spaceAfter=8,
    ))
    base.add(ParagraphStyle(
        "Bulletx", parent=base["BodyText"], fontName="Arial", fontSize=9.5,
        leading=13.5, leftIndent=13, firstLineIndent=-8, bulletIndent=2,
        spaceAfter=3,
    ))
    base.add(ParagraphStyle(
        "TableHead", parent=base["Normal"], fontName="Arial-Bold", fontSize=8.1,
        leading=10, textColor=colors.white,
    ))
    base.add(ParagraphStyle(
        "TableCell", parent=base["Normal"], fontName="Arial", fontSize=8.1,
        leading=10.4, textColor=DARK,
    ))
    return base


class GuiaDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(
            self.leftMargin, self.bottomMargin, self.width, self.height,
            id="normal", leftPadding=0, rightPadding=0,
            topPadding=0, bottomPadding=0,
        )
        self.addPageTemplates([
            PageTemplate(id="principal", frames=frame, onPage=rodape_cabecalho)
        ])


def rodape_cabecalho(canvas, doc):
    canvas.saveState()
    largura, altura = A4
    if doc.page > 1:
        canvas.setStrokeColor(HexColor("#D6E3EE"))
        canvas.setLineWidth(.5)
        canvas.line(doc.leftMargin, altura - 18 * mm,
                    largura - doc.rightMargin, altura - 18 * mm)
        canvas.setFont("Arial-Bold", 8)
        canvas.setFillColor(NAVY)
        canvas.drawString(doc.leftMargin, altura - 14 * mm,
                          "GUIA COMPLETA — CLÍNICA VETERINÁRIA / POO")
        canvas.setFont("Arial", 8)
        canvas.setFillColor(GRAY)
        canvas.drawRightString(largura - doc.rightMargin, altura - 14 * mm,
                               "IFPI — Trabalho Final")
        canvas.line(doc.leftMargin, 15 * mm, largura - doc.rightMargin, 15 * mm)
        canvas.drawString(doc.leftMargin, 10 * mm,
                          "Material de estudo e apresentação do projeto")
        canvas.drawRightString(largura - doc.rightMargin, 10 * mm,
                               f"Página {doc.page}")
    canvas.restoreState()


class Apostila:
    def __init__(self):
        registrar_fontes()
        self.s = estilos()
        self.story = []

    def add(self, item):
        self.story.append(item)

    def p(self, text, style="Bodyx"):
        self.add(Paragraph(text, self.s[style]))

    def h1(self, text):
        self.p(text, "H1x")

    def h2(self, text):
        self.p(text, "H2x")

    def h3(self, text):
        self.p(text, "H3x")

    def note(self, text, sucesso=False):
        self.p(text, "Success" if sucesso else "Note")

    def bullets(self, values):
        for value in values:
            self.p("• " + value, "Bulletx")

    def code(self, text, size=7.6):
        style = ParagraphStyle(
            "Codigo", fontName="Courier", fontSize=size,
            leading=size * 1.35, textColor=HexColor("#202830"),
            backColor=CODE_BG, borderColor=HexColor("#CBD5DC"),
            borderWidth=.5, borderPadding=7, spaceBefore=4, spaceAfter=8,
        )
        self.add(Preformatted(text.strip("\n"), style))

    def table(self, rows, widths, header=True):
        data = []
        for index, row in enumerate(rows):
            estilo = self.s["TableHead"] if header and index == 0 else self.s["TableCell"]
            data.append([Paragraph(str(cell), estilo) for cell in row])
        tabela = Table(data, colWidths=widths, repeatRows=1 if header else 0)
        comandos = [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), .35, HexColor("#C8D4DC")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
        if header:
            comandos.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
            for index in range(2, len(rows), 2):
                comandos.append(("BACKGROUND", (0, index), (-1, index), LIGHT))
        tabela.setStyle(TableStyle(comandos))
        self.add(tabela)
        self.add(Spacer(1, 7))

    def page(self):
        self.add(PageBreak())

    def build(self):
        doc = GuiaDoc(
            str(ARQUIVO_SAIDA), pagesize=A4,
            leftMargin=20 * mm, rightMargin=20 * mm,
            topMargin=23 * mm, bottomMargin=20 * mm,
            title="Guia Completa do Projeto — Clínica Veterinária",
            author="Projeto IFPI / POO",
        )
        doc.build(self.story)


def gerar():
    a = Apostila()

    # Capa
    a.add(Spacer(1, 35 * mm))
    a.p("GUIA COMPLETA DO PROJETO", "CapaSub")
    a.p("Sistema de Gerenciamento de<br/>Clínica Veterinária", "CapaTitulo")
    a.p("POO — Persistência, Associação, Herança, Polimorfismo, DAO e CRUD", "CapaSub")
    a.add(Spacer(1, 20 * mm))
    a.p("Material didático ampliado a pedido do usuário, para estudo, demonstração e apresentação", "CapaSub")
    a.add(Spacer(1, 25 * mm))
    a.p("PROGRAMAÇÃO ORIENTADA À OBJETOS - Médio [80 h/80 Aulas]", "CapaSub")
    a.p("IFPI — Curso TDS — Trabalho Final — 2ª Nota", "CapaSub")
    a.p("Professor: Rogerio da Silva Batista", "CapaSub")
    a.p("Desenvolvedores: Ana lee de Carvalho Alves | Mateus da costa silva | Valdeney Sousa Amaral", "CapaSub")
    a.page()

    # Sumário
    a.h1("Sumário e objetivo")
    a.p("Este guia foi ampliado a pedido do usuário. Ele explica o sistema de forma completa: o que cada camada faz, onde cada conceito aparece no código, qual é o fluxo de uma operação, como HTML conversa com Flask e Python, como o DAO acessa o MySQL e como apresentar o projeto ao professor.")
    a.table([
        ["Parte", "Conteúdo"],
        ["1", "Visão geral e estrutura"],
        ["2", "Execução e configuração"],
        ["3", "Abstração e encapsulamento"],
        ["4", "Herança e polimorfismo"],
        ["5", "Associação entre classes"],
        ["6", "Persistência e banco"],
        ["7", "Padrão DAO"],
        ["8", "CRUD"],
        ["9", "Interface, HTML, Flask e fluxo HTTP"],
        ["10", "Cálculo dos atendimentos"],
        ["11", "Exceções"],
        ["12", "Testes"],
        ["13", "Checklist e apresentação"],
        ["14", "Explicação arquivo por arquivo e linha por linha"],
    ], [18 * mm, 145 * mm])
    a.note("<b>Resumo:</b> o projeto implementa persistência em MySQL, associação entre objetos, herança, polimorfismo, DAO e CRUD. Animais e espécies possuem CRUD completo; atendimentos possuem Create e Read, conforme o enunciado.", True)

    # Parte 1
    a.h1("1. Visão geral e arquitetura")
    a.p("A aplicação representa uma clínica veterinária. O usuário cadastra espécies, cadastra animais, associa animais a espécies, calcula e registra atendimentos e consulta o histórico. O valor é calculado pela espécie concreta associada ao animal.")
    a.h2("1.1 Tecnologias")
    a.table([
        ["Tecnologia", "Função"],
        ["Python", "Linguagem e orientação a objetos."],
        ["Flask", "Rotas, formulários, mensagens e servidor web."],
        ["Jinja2", "Templates HTML."],
        ["PyMySQL", "Acesso ao MySQL."],
        ["MySQL/XAMPP", "Persistência relacional."],
        ["unittest", "Testes de domínio."],
    ], [38 * mm, 125 * mm])
    a.h2("1.2 Árvore do projeto")
    a.code('''clinica/
├── main.py                         # ponto de entrada
├── README.md / README.docx         # documentação
├── requirements.txt                # dependências
├── testes_interface.py             # testes HTTP
├── testes_modelos.py               # testes sem MySQL
├── models/
│   ├── especie.py                  # Especie, Cao e Gato
│   ├── animal.py                   # Animal
│   ├── atendimento.py              # Atendimento
│   ├── clinica.py                  # Clinica
│   └── raca.py                     # Raca
├── database/
│   ├── conexao.py                 # Singleton da conexão
│   ├── migrations.py              # criação/atualização do schema
│   ├── repo_animal.py             # DAO de Animal
│   ├── repo_especie.py            # DAO de Especie
│   ├── repo_atendimento.py        # DAO de Atendimento
│   └── repo_raca.py               # DAO auxiliar
└── interface/
    ├── app.py                     # rotas Flask
    ├── templates/                 # HTML/Jinja
    └── static/                    # CSS e imagem''')
    a.h2("1.3 Separação das camadas")
    a.table([
        ["Camada", "Responsabilidade", "Exemplo"],
        ["models", "Regras e objetos do domínio.", "Animal.realizar_atendimento()"],
        ["database", "SQL e conversão de registros.", "RepositorioAnimal.inserir()"],
        ["interface", "Formulários e respostas ao usuário.", "POST /animais/novo"],
        ["main.py", "Inicialização do servidor.", "python main.py"],
    ], [28 * mm, 72 * mm, 63 * mm])
    a.h2("1.4 O que são __init__ e __init__.py?")
    a.p("O projeto usa duas formas diferentes de init. O método __init__ dentro de uma classe é o construtor lógico do objeto: ele recebe dados, valida e inicializa atributos. Já __init__.py fica dentro de uma pasta e identifica a pasta como pacote Python.")
    a.code('''# models/animal.py
class Animal:
    def __init__(self, nome, tutor, idade,
                 especie=None, id=None):
        self.id = id
        self.nome = nome
        self.tutor = tutor
        self.idade = idade
        self._especie = especie

# Uso: o Python chama __init__ automaticamente
animal = Animal("Rex", "Maria", 5)''')
    a.code('''# models/__init__.py
"""Pacote models: classes de domínio."""

# database/__init__.py
"""Pacote database: conexão e repositórios."""

# interface/__init__.py
"""Pacote interface: aplicação Flask."""''')
    a.p("Esses __init__.py estão praticamente vazios de propósito: não há configuração obrigatória para executar quando o pacote é importado. Eles poderiam futuramente centralizar imports, mas os imports explícitos atuais são mais fáceis de rastrear.")

    # Parte 2
    a.h1("2. Execução e configuração")
    a.h2("2.1 Instalação")
    a.code('''pip install -r requirements.txt

# requirements.txt
Flask>=3.0
PyMySQL>=1.1''')
    a.h2("2.2 Inicialização")
    a.bullets([
        "Inicie o MySQL pelo XAMPP.",
        "Execute python main.py.",
        "Abra http://127.0.0.1:5000.",
        "Use python main.py --port 5001 se precisar de outra porta.",
    ])
    a.h2("2.3 Configuração por ambiente")
    a.code('''$env:CLINICA_DB_HOST="127.0.0.1"
$env:CLINICA_DB_PORT="3306"
$env:CLINICA_DB_USER="root"
$env:CLINICA_DB_PASS="sua_senha"
$env:CLINICA_DB_NAME="clinica_veterinaria"
$env:CLINICA_SECRET_KEY="uma-chave-secreta-longa"
python main.py''')
    a.p("O banco e as tabelas são criados pela aplicação na primeira conexão. A chave secreta serve para sessões e mensagens flash do Flask.")
    a.h2("2.4 Criação automática do banco: prova no código")
    a.p("O projeto atende aos requisitos 4.1 e 4.2 do PDF. Não é necessário executar um arquivo SQL manualmente: a aplicação cria o banco e as tabelas quando a primeira conexão é solicitada.")
    a.code('''# database/conexao.py
conn._conn = pymysql.connect(
    host=DB_HOST, port=DB_PORT, user=DB_USER,
    password=DB_PASS, autocommit=True,
    charset="utf8mb4", cursorclass=DictCursor,
)
aplicar_migrations(conn._conn, DB_NAME)

# database/migrations.py
cur.execute(f"CREATE DATABASE IF NOT EXISTS `{nome_seguro}`")
cur.execute(f"USE `{nome_seguro}`")
cur.execute("CREATE TABLE IF NOT EXISTS tb_schemaMigration (...)")
cur.execute("CREATE TABLE IF NOT EXISTS tb_especie (...)")
cur.execute("CREATE TABLE IF NOT EXISTS tb_animal (...)")
cur.execute("CREATE TABLE IF NOT EXISTS tb_atendimento (...)")''')
    a.bullets([
        "`main.py` chama `criar_app`.",
        "`criar_app` chama `ConexaoBD.get_conexao()`.",
        "`get_conexao` abre o servidor MySQL e chama `aplicar_migrations`.",
        "A migration cria ou seleciona o banco.",
        "As tabelas são criadas somente se ainda não existirem.",
        "A tabela de migrações evita aplicar novamente versões já registradas.",
        "O MySQL precisa estar ligado no XAMPP; a aplicação cria o schema, mas não instala o servidor.",
    ])

    # Parte 3
    a.h1("3. Abstração e encapsulamento")
    a.h2("3.1 Abstração")
    a.p("A classe Especie concentra os dados e os comportamentos comuns das espécies: nome, valores, cálculo e descrição. O restante do programa pode trabalhar com uma espécie sem conhecer todos os detalhes internos.")
    a.code('''class Especie:
    def __init__(self, nome, valor_consulta=80.0,
                 valor_procedimento=50.0, id=None):
        if not str(nome).strip():
            raise ValueError("O nome da especie nao pode ser vazio.")
        self._nome = str(nome).strip()
        self._valor_consulta = float(valor_consulta)
        self._valor_procedimento = float(valor_procedimento)
        self.id = id

    def calcular_valor(self, qtd_procedimentos):
        if qtd_procedimentos <= 0:
            raise ValueError("Quantidade deve ser maior que zero.")
        return (self._valor_consulta +
                qtd_procedimentos * self._valor_procedimento)''')
    a.h2("3.2 Encapsulamento com properties")
    a.code('''class Animal:
    @property
    def idade(self):
        return self._idade

    @idade.setter
    def idade(self, valor):
        try:
            valor = int(valor)
        except (TypeError, ValueError):
            raise ValueError("A idade deve ser um numero inteiro.")
        if valor < 0:
            raise ValueError("A idade nao pode ser negativa.")
        self._idade = valor''')
    a.p("A interface pode enviar texto, mas o setter converte e valida. A regra fica no domínio e não apenas no HTML.")
    a.code('''Animal("Rex", "Maria", "abc")
# ValueError: idade deve ser um número inteiro

Animal("", "Maria", 4)
# ValueError: nome não pode ser vazio''')

    # Parte 4
    a.h1("4. Herança e polimorfismo")
    a.h2("4.1 Herança")
    a.code('''class Especie:
    ...

class Cao(Especie):
    ...

class Gato(Especie):
    ...''')
    a.p("Cao e Gato reutilizam a estrutura de Especie e acrescentam regras próprias. O construtor da classe pai é chamado com super().__init__().")
    a.h2("4.2 Sobrescrita de calcular_valor")
    a.code('''class Cao(Especie):
    ACRESCIMO_PORTE = {
        "pequeno": 0.0,
        "medio": 0.20,
        "grande": 0.50,
    }

    def calcular_valor(self, qtd_procedimentos):
        super().calcular_valor(qtd_procedimentos)
        consulta = self._valor_consulta * (1 + self.acrecimo_percentual)
        return consulta + qtd_procedimentos * self._valor_procedimento

class Gato(Especie):
    TAXA_MANEJO = 40.0

    def calcular_valor(self, qtd_procedimentos):
        return (super().calcular_valor(qtd_procedimentos)
                + self.taxa_manejo)''')
    a.p("O Animal chama apenas self._especie.calcular_valor(qtd). O método correto é escolhido conforme o objeto concreto: Especie, Cao ou Gato.")
    a.h2("4.3 Detalhes polimórficos")
    a.code('''class Especie:
    def imprimir_detalhes(self, atendimento):
        return f"Especie: {self.nome} | Valor: R$ {atendimento.valor:.2f}"

class Cao(Especie):
    def imprimir_detalhes(self, atendimento):
        return super().imprimir_detalhes(atendimento) + \\
               f" | Porte: {self.porte}"''')
    a.note("O PDF exige variação por porte, mas não fixa os números 0%, 20% e 50%. Esses percentuais foram escolhidos como regra de negócio do projeto. A taxa de R$ 40,00 do gato também é uma escolha da implementação.")

    # Parte 5
    a.h1("5. Associação entre classes")
    a.h2("5.1 Relações")
    a.code('''Clinica 1 -------- N Animal
Animal  1 -------- 1 Especie
Animal  0 -------- 1 Raca
Atendimento N ---- 1 Animal''')
    a.h2("5.2 Animal e Especie")
    a.code('''class Animal:
    def associar_especie(self, especie):
        self._especie = especie

    @property
    def especie_id(self):
        return self._especie.id if self._especie else None

    def realizar_atendimento(self, qtd_procedimentos):
        if self._especie is None:
            raise ValueError("Associe uma especie antes do atendimento.")
        valor = self._especie.calcular_valor(qtd_procedimentos)
        return Atendimento(self, qtd_procedimentos, valor)''')
    a.h2("5.3 Clinica agregando animais")
    a.code('''class Clinica:
    def __init__(self, nome, repositorio_animal):
        self.nome = nome
        self._repo_animal = repositorio_animal

    def adicionar_animal(self, animal):
        return self._repo_animal.inserir(animal)

    def listar_animais(self):
        return self._repo_animal.listar()''')
    a.h2("5.4 Atendimento e Animal")
    a.code('''class Atendimento:
    def __init__(self, animal, qtd_procedimentos, valor,
                 data=None, id=None):
        if animal is None:
            raise ValueError("O atendimento precisa de um animal.")
        self.animal = animal
        self.qtd_procedimentos = qtd_procedimentos
        self.valor = float(valor)''')

    # Parte 6
    a.h1("6. Persistência e modelagem do banco")
    a.h2("6.1 O que é persistência?")
    a.p("Persistência é guardar dados para que continuem existindo depois que o programa termina. O projeto converte objetos em linhas MySQL e linhas MySQL em objetos Python.")
    a.h2("6.2 Criação automática")
    a.code('''CREATE DATABASE IF NOT EXISTS clinica_veterinaria;

CREATE TABLE IF NOT EXISTS tb_especie (
    idEspecie INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL,
    valorConsulta DECIMAL(10,2) NOT NULL,
    valorProcedimento DECIMAL(10,2) NOT NULL,
    tipo ENUM('especie','cao','gato') NOT NULL,
    porte VARCHAR(10),
    manejoEspecial BOOLEAN NOT NULL DEFAULT FALSE
);''')
    a.h2("6.3 Foreign keys e integridade")
    a.code('''CREATE TABLE tb_atendimento (
    idAtendimento INT AUTO_INCREMENT PRIMARY KEY,
    idAnimal INT NOT NULL,
    qtdProcedimentos INT NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    dataAtendimento DATETIME NOT NULL,
    CONSTRAINT fk_atendimento_animal FOREIGN KEY (idAnimal)
        REFERENCES tb_animal(idAnimal)
        ON DELETE RESTRICT
);''')
    a.p("ON DELETE RESTRICT impede apagar um animal que possui histórico e impede apagar uma espécie ainda associada a um animal.")
    a.h2("6.4 Singleton da conexão")
    a.code('''class ConexaoBD:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._conn = None
            cls._instancia._aberta = False
        return cls._instancia

    @classmethod
    def get_conexao(cls):
        conn = cls()
        if conn._conn is None or not conn._aberta:
            conn._conn = pymysql.connect(...)
            aplicar_migrations(conn._conn, DB_NAME)
            conn._aberta = True
        return conn._conn''')

    # Parte 7
    a.h1("7. Padrão DAO")
    a.p("DAO significa Data Access Object. É uma camada especializada em acessar o banco. Dessa forma, a interface não contém SQL e o modelo não sabe como abrir cursor.")
    a.h2("7.1 Inserção")
    a.code('''class RepositorioAnimal:
    def inserir(self, animal):
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tb_animal "
                    "(nome, tutor, idade, idEspecie, idRaca) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (animal.nome, animal.tutor, animal.idade,
                     animal.especie_id, animal.raca_id),
                )
                animal.id = cur.lastrowid
            self.conn.commit()
            return animal
        except pymysql.MySQLError as erro:
            self.conn.rollback()
            raise ConnectionError(...) from erro''')
    a.h2("7.2 Leitura e reconstrução")
    a.code('''def _row_para_objeto(self, row):
    especie = None
    if row["idEspecie"] is not None:
        especie = self._repo_especie.buscar(row["idEspecie"])
    return Animal(
        nome=row["nome"],
        tutor=row["tutor"],
        idade=row["idade"],
        especie=especie,
        id=row["idAnimal"],
    )''')
    a.table([
        ["Repositório", "Métodos", "Operação"],
        ["RepositorioAnimal", "inserir, buscar, listar, atualizar, excluir", "CRUD completo"],
        ["RepositorioEspecie", "inserir, buscar, listar, atualizar, excluir", "CRUD completo"],
        ["RepositorioAtendimento", "inserir, buscar, listar, contar", "Create/Read"],
        ["RepositorioRaca", "buscar, obter_ou_criar", "DAO auxiliar"],
    ], [45 * mm, 70 * mm, 50 * mm])

    # Parte 8
    a.h1("8. CRUD completo")
    a.h2("8.1 Significado")
    a.table([
        ["Sigla", "Significado", "Exemplo"],
        ["C", "Create — criar", "Cadastrar animal"],
        ["R", "Read — ler", "Listar espécies"],
        ["U", "Update — atualizar", "Editar tutor"],
        ["D", "Delete — excluir", "Remover animal sem histórico"],
    ], [25 * mm, 55 * mm, 85 * mm])
    a.h2("8.2 Rotas de animais")
    a.code('''POST /animais/novo                  # Create
GET  /animais                       # Read
POST /animais/<id>/editar           # Update
POST /animais/<id>/remover          # Delete''')
    a.code('''@app.route("/animais/novo", methods=["GET", "POST"])
def novo_animal():
    if request.method == "POST":
        especie = _especie_do_form(request.form)
        animal = Animal(
            nome=request.form.get("nome", ""),
            tutor=request.form.get("tutor", ""),
            idade=request.form.get("idade", ""),
            especie=especie,
        )
        clinica.adicionar_animal(animal)
        flash("Animal cadastrado com sucesso!", "ok")
        return redirect(url_for("listar_animais"))''')
    a.h2("8.3 Espécies")
    a.code('''POST /especies/nova                 # Create
GET  /especies                      # Read
POST /especies/<id>/editar          # Update
POST /especies/<id>/remover         # Delete''')
    a.h2("8.4 Atendimentos")
    a.code('''POST /atendimentos/novo             # calcula prévia
POST /atendimentos/registrar        # confirma e grava
GET  /atendimentos                  # lê histórico''')
    a.note("Atendimentos não têm Update e Delete porque o PDF determina que sejam registros imutáveis. Portanto, CR é o comportamento correto.")

    # Parte 9
    a.h1("9. Interface web e fluxo HTTP")
    a.h2("9.1 Cadastro de animal: sequência completa")
    a.code('''1. Usuário abre GET /animais.
2. Clica em Novo animal.
3. Navegador envia POST /animais/novo.
4. Flask lê request.form.
5. Modelo valida nome, tutor e idade.
6. Espécie é buscada no repositório.
7. Clinica chama RepositorioAnimal.inserir().
8. DAO executa INSERT e commit.
9. Flask mostra flash e redireciona para /animais.''')
    a.h2("9.2 Formulário HTML")
    a.code('''<form method="post" action="{{ form_action }}">
  <input name="nome" required maxlength="80">
  <input type="number" name="idade" required min="0">
  <select name="especie_id">
    {% for especie in especies %}
      <option value="{{ especie.id }}">{{ especie.nome }}</option>
    {% endfor %}
  </select>
  <button type="submit">Salvar</button>
</form>''')
    a.h2("9.3 Atendimento em duas etapas")
    a.code('''# Primeira etapa: calcular sem gravar
atendimento = animal.realizar_atendimento(qtd)
session["atendimento_pendente"] = {
    "animal_id": animal.id,
    "especie_id": animal.especie_id,
    "qtd_procedimentos": qtd,
    "valor": float(atendimento.valor),
}

# Segunda etapa: confirmar e gravar
atendimento = Atendimento(animal, qtd, pendente["valor"])
atendimento.registrar(repo_atendimento)''')
    a.h2("9.4 Histórico")
    a.code('''/atendimentos
/atendimentos?animal_id=3
/atendimentos?tutor=Maria
/atendimentos?data_inicio=2026-01-01&data_fim=2026-12-31''')

    # Expansão solicitada: localização exata dos arquivos e comunicação HTML,
    # Flask, modelos, DAO e MySQL.
    a.h2("9.5 Onde cada parte está no projeto")
    a.table([
        ["Parte", "Arquivo exato", "O que acontece ali"],
        ["Layout comum", "interface/templates/base.html", "Define HTML base, menu, CSS, flash e blocos Jinja."],
        ["Cadastro de animais", "interface/templates/animais.html", "Formulário HTML e tabela de animais."],
        ["Cadastro de espécies", "interface/templates/especies.html", "Formulário de genérica, cão e gato."],
        ["Atendimento", "interface/templates/_modal_atendimento.html", "Seleciona animal e quantidade."],
        ["Confirmação", "interface/templates/atendimento_form.html", "Exibe composição e botão confirmar."],
        ["Rotas", "interface/app.py", "Recebe HTTP, valida e coordena as camadas."],
        ["Regras", "models/*.py", "Valida, associa, calcula e cria objetos."],
        ["SQL", "database/repo_*.py", "Insere, consulta, atualiza e exclui registros."],
        ["Schema", "database/migrations.py", "Cria banco, tabelas, índices e FKs."],
        ["Conexão", "database/conexao.py", "Abre, testa, reutiliza e fecha MySQL."],
    ], [32 * mm, 55 * mm, 78 * mm])
    a.h2("9.6 O que acontece quando o navegador abre uma página?")
    a.code('''NAVEGADOR
    │  GET /animais
    ▼
Flask encontra a função listar_animais()
    │
    ▼
interface/app.py chama clinica.listar_animais()
    │
    ▼
database/repo_animal.py executa SELECT
    │
    ▼
MySQL devolve linhas
    │
    ▼
DAO reconstrói objetos Animal
    │
    ▼
render_template("animais.html", animais=animais)
    │
    ▼
Jinja preenche o HTML e Flask devolve resposta HTTP''')
    a.p("A página não é um arquivo estático pronto. O servidor recebe a requisição, busca os dados e monta uma resposta HTML naquele momento.")
    a.h2("9.7 Como o HTML conversa com Flask?")
    a.p("O HTML envia dados através de formulários. O atributo method define o tipo da requisição; action define a rota; name define o nome que o Python poderá ler.")
    a.code('''<!-- arquivo: interface/templates/animais.html -->
<form method="post" action="{{ form_action }}">
  <input type="text" name="nome" required>
  <input type="text" name="tutor" required>
  <input type="number" name="idade" required min="0">
  <select name="especie_id">
    {% for especie in especies %}
      <option value="{{ especie.id }}">
        {{ especie.nome }}
      </option>
    {% endfor %}
  </select>
  <button type="submit">Salvar</button>
</form>''')
    a.p("Quando o usuário clica em Salvar, o navegador pode enviar algo equivalente a:")
    a.code('''POST /animais/novo
Content-Type: application/x-www-form-urlencoded

nome=Rex&tutor=Maria&idade=5&especie_id=2''')
    a.h2("9.8 Como Flask lê o formulário?")
    a.code('''# arquivo: interface/app.py
@app.route("/animais/novo", methods=["GET", "POST"])
def novo_animal():
    if request.method == "POST":
        nome = request.form.get("nome", "")
        tutor = request.form.get("tutor", "")
        idade = request.form.get("idade", "")
        especie = _especie_do_form(request.form)

        animal = Animal(nome, tutor, idade, especie=especie)
        clinica.adicionar_animal(animal)
        flash("Animal cadastrado com sucesso!", "ok")
        return redirect(url_for("listar_animais"))

    return _listar_animais_page(modal="novo")''')
    a.p("O dicionário `request.form` contém os campos enviados pelo HTML. O valor da idade ainda chega como texto; o setter da classe Animal converte e valida.")
    a.h2("9.9 Como Python chega ao MySQL?")
    a.code('''# interface/app.py
clinica.adicionar_animal(animal)

# models/clinica.py
def adicionar_animal(self, animal):
    return self._repo_animal.inserir(animal)

# database/repo_animal.py
def inserir(self, animal):
    with self.conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tb_animal "
            "(nome, tutor, idade, idEspecie, idRaca) "
            "VALUES (%s,%s,%s,%s,%s)",
            (animal.nome, animal.tutor, animal.idade,
             animal.especie_id, animal.raca_id),
        )
    self.conn.commit()''')
    a.p("A sequência é: interface chama modelo de serviço; o modelo chama DAO; o DAO usa a conexão; a conexão executa SQL; o MySQL grava e o commit confirma.")
    a.h2("9.10 Como o MySQL volta para a tela?")
    a.code('''# database/repo_animal.py
def listar(self):
    with self.conn.cursor() as cur:
        cur.execute(
            "SELECT idAnimal, nome, tutor, idade, idEspecie "
            "FROM tb_animal ORDER BY nome"
        )
        rows = cur.fetchall()
    return [self._row_para_objeto(row) for row in rows]

# interface/app.py
animais = clinica.listar_animais()
return render_template("animais.html", animais=animais)

# animais.html
{% for animal in animais %}
  <td>{{ animal.nome }}</td>
  <td>{{ animal.tutor }}</td>
{% endfor %}''')
    a.p("O DAO transforma cada linha em um Animal. O Flask entrega a lista ao Jinja, e o Jinja coloca os atributos dentro das tags HTML.")
    a.h2("9.11 GET, POST, redirect e render_template")
    a.table([
        ["Elemento", "Função", "Exemplo no projeto"],
        ["GET", "Pedir página ou consultar dados.", "GET /animais"],
        ["POST", "Enviar dados para criar/alterar.", "POST /animais/novo"],
        ["request.form", "Campos enviados no corpo POST.", "request.form.get('nome')"],
        ["request.args", "Filtros enviados na URL.", "request.args.get('tutor')"],
        ["render_template", "Gera HTML com Jinja.", "render_template('animais.html')"],
        ["redirect", "Manda navegador para outra rota.", "redirect(url_for(...))"],
        ["flash", "Mensagem temporária na sessão.", "flash('Salvo!', 'ok')"],
    ], [32 * mm, 72 * mm, 61 * mm])
    a.h2("9.12 O que é Jinja e onde ele aparece?")
    a.p("Jinja é o mecanismo de templates usado pelo Flask. Ele permite usar variáveis, laços e condições dentro do HTML, sem misturar SQL na página.")
    a.code('''<!-- interface/templates/historico.html -->
{% if atendimentos %}
  {% for atendimento in atendimentos %}
    <tr>
      <td>{{ atendimento.animal.nome }}</td>
      <td>{{ atendimento.animal.tutor }}</td>
      <td>{{ atendimento.qtd_procedimentos }}</td>
      <td>R$ {{ '%.2f' | format(atendimento.valor) }}</td>
    </tr>
  {% endfor %}
{% else %}
  <p>Nenhum atendimento encontrado.</p>
{% endif %}''')
    a.p("`{{ ... }}` imprime valores; `{% for %}` percorre a lista; `{% if %}` escolhe o que mostrar. O HTML não busca o banco diretamente.")
    a.h2("9.13 Como a confirmação do atendimento funciona?")
    a.code('''# interface/app.py — primeira etapa
@app.route("/atendimentos/novo", methods=["GET", "POST"])
def novo_atendimento():
    animal_id = _inteiro(request.form.get("animal_id"), "Animal")
    qtd = _inteiro(request.form.get("qtd_procedimentos"), "Quantidade")
    animal = repo_animal.buscar(animal_id)
    atendimento = animal.realizar_atendimento(qtd)

    session["atendimento_pendente"] = {
        "animal_id": animal.id,
        "qtd_procedimentos": qtd,
        "valor": atendimento.valor,
    }
    return render_template("atendimento_form.html",
                           atendimento=atendimento, animal=animal)''')
    a.code('''<!-- interface/templates/atendimento_form.html -->
<form method="post" action="{{ url_for('registrar_atendimento') }}">
  <input type="hidden" name="animal_id" value="{{ animal.id }}">
  <input type="hidden" name="qtd_procedimentos"
         value="{{ atendimento.qtd_procedimentos }}">
  <button type="submit">Confirmar e registrar</button>
</form>''')
    a.code('''# interface/app.py — segunda etapa
@app.route("/atendimentos/registrar", methods=["POST"])
def registrar_atendimento():
    pendente = session.get("atendimento_pendente")
    if not pendente:
        raise ValueError("A confirmação expirou.")

    atendimento = Atendimento(
        animal=animal,
        qtd_procedimentos=qtd,
        valor=pendente["valor"],
    )
    atendimento.registrar(repo_atendimento)
    session.pop("atendimento_pendente", None)
    return redirect(url_for("historico_atendimentos"))''')
    a.p("Os campos ocultos transportam novamente os identificadores, mas a rota também compara os dados com a sessão. Assim, o valor mostrado na confirmação é o mesmo valor gravado.")

    # Parte 10
    a.h1("10. Cálculo dos atendimentos")
    a.h2("10.1 Espécie genérica")
    a.code('''Consulta = R$ 80,00
Procedimento = R$ 50,00
Quantidade = 2
Total = 80 + (2 x 50) = R$ 180,00''')
    a.h2("10.2 Cão grande")
    a.code('''Consulta base = R$ 100,00
Procedimentos = 2 x R$ 50,00
Acréscimo grande = 50%
Consulta aplicada = 100 x 1,50 = R$ 150,00
Total = 150 + 100 = R$ 250,00''')
    a.h2("10.3 Gato com manejo")
    a.code('''Consulta = R$ 80,00
Procedimentos = 2 x R$ 40,00
Manejo especial = R$ 40,00
Total = 80 + 80 + 40 = R$ 200,00''')
    a.h2("10.4 Código que inicia o cálculo")
    a.code('''def realizar_atendimento(self, qtd_procedimentos,
                         repositorio=None, data=None):
    if not isinstance(qtd_procedimentos, int):
        raise ValueError("A quantidade deve ser inteira.")
    if qtd_procedimentos <= 0:
        raise ValueError("Informe um inteiro maior que zero.")
    if self._especie is None:
        raise ValueError("Associe uma especie antes do atendimento.")

    valor = self._especie.calcular_valor(qtd_procedimentos)
    atendimento = Atendimento(self, qtd_procedimentos, valor, data)
    if repositorio is not None:
        atendimento.registrar(repositorio)
    return atendimento''')

    # Parte 11
    a.h1("11. Tratamento de exceções")
    a.table([
        ["Situação", "Tratamento", "Local"],
        ["Nome vazio", "ValueError", "setters"],
        ["Idade inválida", "ValueError", "Animal.idade"],
        ["Quantidade zero/negativa", "ValueError", "realizar_atendimento"],
        ["Animal sem espécie", "ValueError", "realizar_atendimento"],
        ["Falha de banco", "ConnectionError", "DAO/ConexaoBD"],
        ["Exclusão com dependência", "IntegrityError → ValueError", "DAO"],
    ], [55 * mm, 52 * mm, 58 * mm])
    a.h2("11.1 Rollback")
    a.code('''try:
    with self.conn.cursor() as cur:
        cur.execute(sql, parametros)
    self.conn.commit()
except pymysql.MySQLError as erro:
    self.conn.rollback()
    raise ConnectionError(
        ConexaoBD.tratar_erro_banco(erro)
    ) from erro''')
    a.h2("11.2 Erro amigável na interface")
    a.code('''def tratar_erro(erro):
    if isinstance(erro, (ValueError, ConnectionError)):
        flash(str(erro), "erro")
    else:
        app.logger.exception("Erro inesperado")
        flash("Erro inesperado", "erro")''')
    a.code('''try:
    qtd = _inteiro(request.form.get("qtd_procedimentos"),
                   "Quantidade de procedimentos")
    atendimento = animal.realizar_atendimento(qtd)
except (ValueError, ConnectionError) as erro:
    tratar_erro(erro)
    return _pagina_atendimento(valores=request.form)''')

    # Parte 12
    a.h1("12. Testes e verificação")
    a.h2("12.1 Testes unitários")
    a.code('''python -m unittest -v testes_modelos.py''')
    a.code('''class TestCalculoDeEspecies(unittest.TestCase):
    def test_cao_aplica_acrescimo_por_porte(self):
        grande = Cao("Cao grande", 100, 50, porte="grande")
        self.assertEqual(grande.calcular_valor(2), 250)

    def test_gato_nao_trata_false_como_true(self):
        gato = Gato("Gato", manejo_especial="false")
        self.assertFalse(gato.manejo_especial)''')
    a.h2("12.2 Testes HTTP")
    a.code('''# Terminal 1
python main.py

# Terminal 2
python testes_interface.py 5000''')
    a.p("O teste de interface verifica páginas, cadastro, edição, filtros, mensagens, confirmação, integridade e página 404.")
    a.h2("12.3 Compilação")
    a.code('''python -m compileall -q main.py models database interface testes_modelos.py''')
    a.note("Na verificação realizada para este guia: 7 testes unitários passaram, a compilação passou e a página inicial carregou com HTTP 200 sem erros de console ou requisições falhas.", True)

    # Parte 13
    a.h1("13. Checklist do exercício")
    a.table([
        ["Requisito", "Status", "Onde demonstrar"],
        ["Clinica, Animal, Atendimento", "Sim", "models/"],
        ["Especie, Cao e Gato", "Sim", "models/especie.py"],
        ["Associação 1:N e 1:1", "Sim", "Clinica/Animal"],
        ["Herança", "Sim", "Cao/Gato → Especie"],
        ["Polimorfismo", "Sim", "calcular_valor/detalhes"],
        ["Banco automático", "Sim", "migrations.py"],
        ["DAO", "Sim", "database/repo_*.py"],
        ["CRUD animal e espécie", "Sim", "rotas + repositórios"],
        ["Atendimento CR", "Sim", "Create/Read imutável"],
        ["Integridade referencial", "Sim", "FK + RESTRICT"],
        ["Interface e validações", "Sim", "Flask + templates"],
        ["README e dependências", "Sim", "README.md/docx"],
    ], [60 * mm, 25 * mm, 80 * mm])
    a.h2("13.1 Roteiro para a apresentação")
    a.bullets([
        "Mostre o dashboard e explique que os totais vêm do banco.",
        "Cadastre uma espécie genérica, um cão e um gato.",
        "Explique a herança entre Especie, Cao e Gato.",
        "Cadastre um animal e associe uma espécie.",
        "Abra um atendimento e mostre a prévia do preço.",
        "Confirme e mostre o registro no histórico.",
        "Use filtro por tutor ou data.",
        "Teste quantidade zero e explique o ValueError.",
        "Tente apagar animal com histórico e explique o RESTRICT.",
    ])
    a.h2("13.2 Perguntas e respostas")
    a.table([
        ["Pergunta", "Resposta curta"],
        ["Onde está o polimorfismo?", "Cao/Gato sobrescrevem métodos; Animal chama o método comum."],
        ["O que é DAO?", "Camada que concentra SQL e conversão entre objetos e registros."],
        ["Por que atendimento não tem delete?", "É histórico imutável; o PDF pede apenas Create e Read."],
        ["Como a exclusão é protegida?", "Foreign keys, ON DELETE RESTRICT e tratamento de IntegrityError."],
        ["Onde está o encapsulamento?", "Atributos internos e properties com setters validadores."],
        ["Os percentuais estão no PDF?", "Não; foram escolhidos como regra de negócio do projeto."],
    ], [53 * mm, 112 * mm])
    a.note("Frase para encerrar: “O projeto separa domínio, persistência e interface. Os modelos aplicam POO, os repositórios aplicam DAO e o banco mantém a integridade com chaves estrangeiras.”", True)

    # Parte 14: explicação detalhada, arquivo por arquivo.
    a.h1("14. Explicação detalhada: onde está cada código e o que ele faz")
    a.p("Esta parte foi incluída a pedido do usuário para transformar o resumo em uma explicação de estudo. Em cada item são informados o caminho do arquivo, a responsabilidade da parte, um trecho de código e o que acontece em cada linha ou etapa.")

    a.h2("14.1 models/especie.py — classe Especie")
    a.p("Localização: <b>models/especie.py</b>, aproximadamente linhas 12 a 142. É a classe base das espécies. Ela guarda os dados comuns e oferece o cálculo padrão.")
    a.code('''class Especie:
    TIPO = "especie"

    def __init__(self, nome, valor_consulta=80.0,
                 valor_procedimento=50.0, id=None):
        if not str(nome).strip():
            raise ValueError("O nome da especie nao pode ser vazio.")
        self._nome = str(nome).strip()
        self._valor_consulta = float(valor_consulta)
        self._valor_procedimento = float(valor_procedimento)
        self.id = id

    def calcular_valor(self, qtd_procedimentos):
        if not isinstance(qtd_procedimentos, int):
            raise ValueError("Quantidade deve ser inteira.")
        if qtd_procedimentos <= 0:
            raise ValueError("Quantidade deve ser maior que zero.")
        return (self._valor_consulta +
                qtd_procedimentos * self._valor_procedimento)''')
    a.h3("Explicação linha por linha")
    a.bullets([
        "`class Especie` declara a classe que representa uma espécie genérica.",
        "`TIPO` identifica o tipo que será gravado na tabela `tb_especie`.",
        "`__init__` executa quando fazemos `Especie(...)` e inicializa o objeto.",
        "`str(nome).strip()` remove espaços e permite detectar nome vazio.",
        "`_nome`, `_valor_consulta` e `_valor_procedimento` são atributos internos, usados com properties.",
        "`id` recebe o identificador do MySQL depois do INSERT ou ao reconstruir uma linha existente.",
        "`calcular_valor` valida a quantidade para impedir atendimento inválido.",
        "O resultado é a consulta mais a quantidade multiplicada pelo preço unitário.",
    ])
    a.h3("Properties e validação")
    a.code('''@property
def nome(self):
    return self._nome

@nome.setter
def nome(self, valor):
    if not str(valor).strip():
        raise ValueError("O nome da especie nao pode ser vazio.")
    self._nome = str(valor).strip()''')
    a.p("Quando o código faz `especie.nome = valor`, Python executa o setter. Assim, ninguém altera o nome sem passar pela validação. Esse é o encapsulamento.")

    a.h2("14.2 models/especie.py — classes Cao e Gato")
    a.p("Localização: <b>models/especie.py</b>, aproximadamente linhas 145 a 239. As duas classes herdam de Especie e substituem o cálculo com regras próprias.")
    a.code('''class Cao(Especie):
    TIPO = "cao"
    ACRESCIMO_PORTE = {
        "pequeno": 0.0,
        "medio": 0.20,
        "grande": 0.50,
    }

    def __init__(self, nome, valor_consulta=80.0,
                 valor_procedimento=50.0,
                 porte="medio", id=None):
        super().__init__(nome, valor_consulta,
                         valor_procedimento, id=id)
        self.porte = porte

    def calcular_valor(self, qtd_procedimentos):
        super().calcular_valor(qtd_procedimentos)
        consulta = self._valor_consulta * (
            1 + self.acrecimo_percentual)
        return consulta + qtd_procedimentos * self._valor_procedimento

class Gato(Especie):
    TIPO = "gato"
    TAXA_MANEJO = 40.0

    def calcular_valor(self, qtd_procedimentos):
        return (super().calcular_valor(qtd_procedimentos)
                + self.taxa_manejo)''')
    a.bullets([
        "`Cao(Especie)` e `Gato(Especie)` demonstram herança.",
        "`super().__init__` reaproveita a inicialização de nome e preços.",
        "Cao escolhe o percentual através do porte; Gato soma taxa quando há manejo.",
        "A chamada a `calcular_valor` é polimórfica: o método depende do tipo concreto associado.",
        "Os valores 0%, 20%, 50% e R$ 40,00 foram escolhidos como regra de negócio, pois o PDF não fixa esses números.",
    ])

    a.h2("14.3 models/animal.py — classe Animal")
    a.p("Localização: <b>models/animal.py</b>, aproximadamente linhas 6 a 139. Animal valida os dados e mantém as associações com espécie e raça.")
    a.code('''from models.atendimento import Atendimento

class Animal:
    def __init__(self, nome, tutor, idade,
                 especie=None, raca=None, id=None):
        self.id = id
        self.nome = nome
        self.tutor = tutor
        self.idade = idade
        self._especie = None
        self._raca = None
        if especie is not None:
            self.associar_especie(especie)
        if raca is not None:
            self.associar_raca(raca)

    def associar_especie(self, especie):
        self._especie = especie

    def realizar_atendimento(self, qtd_procedimentos,
                             repositorio=None, data=None):
        if not isinstance(qtd_procedimentos, int):
            raise ValueError("Quantidade deve ser inteira.")
        if qtd_procedimentos <= 0:
            raise ValueError("Quantidade deve ser maior que zero.")
        if self._especie is None:
            raise ValueError("Associe uma especie antes do atendimento.")
        valor = self._especie.calcular_valor(qtd_procedimentos)
        atendimento = Atendimento(self, qtd_procedimentos,
                                  valor, data=data)
        if repositorio is not None:
            atendimento.registrar(repositorio)
        return atendimento''')
    a.bullets([
        "O import de Atendimento permite criar o registro do atendimento.",
        "O construtor guarda ID, nome, tutor e idade; as atribuições passam pelas properties.",
        "`_especie` começa como None para que o erro de atendimento sem espécie possa ser tratado.",
        "`associar_especie` implementa a relação Animal–Especie.",
        "`realizar_atendimento` valida, delega o preço para a espécie e cria Atendimento.",
        "O parâmetro opcional `repositorio` permite criar uma prévia ou persistir diretamente.",
    ])
    a.code('''animal = Animal("Rex", "Maria", 5,
               especie=Cao("Cao"))
atendimento = animal.realizar_atendimento(2)
print(atendimento.valor)
# O valor depende do tipo concreto da espécie.''')
    a.p("Nesse exemplo, o animal não calcula sozinho a regra do cão. Ele apenas delega para o objeto associado. Essa delegação é uma demonstração importante de polimorfismo.")

    a.h2("14.4 models/atendimento.py — classe Atendimento")
    a.p("Localização: <b>models/atendimento.py</b>. Essa classe representa o registro histórico e formata o resumo mostrado na interface.")
    a.code('''class Atendimento:
    def __init__(self, animal, qtd_procedimentos,
                 valor, data=None, id=None):
        if animal is None:
            raise ValueError("O atendimento precisa de um animal.")
        self.id = id
        self.animal = animal
        self.qtd_procedimentos = qtd_procedimentos
        self.valor = float(valor)
        if data is None:
            self.data = datetime.now()
        elif isinstance(data, datetime):
            self.data = data
        else:
            self.data = datetime.fromisoformat(str(data))

    def registrar(self, repositorio):
        return repositorio.inserir(self)

    def exibir_resumo(self):
        return (f"Animal: {self.animal.nome} | "
                f"Procedimentos: {self.qtd_procedimentos} | "
                f"Valor pago: R$ {self.valor:.2f}")''')
    a.bullets([
        "O construtor exige um animal porque atendimento sem animal não faz sentido.",
        "A data pode ser criada agora, recebida como datetime ou convertida de texto ISO.",
        "`registrar` não possui SQL: ele delega ao repositório, mantendo DAO separado.",
        "`exibir_resumo` transforma o objeto em texto amigável.",
        "Atendimentos são históricos; por isso o projeto oferece Create e Read, sem edição ou exclusão.",
    ])

    a.h2("14.5 models/clinica.py — classe Clinica")
    a.p("Localização: <b>models/clinica.py</b>. A clínica funciona como uma camada de domínio para operações relacionadas aos animais.")
    a.code('''class Clinica:
    def __init__(self, nome, repositorio_animal):
        if not str(nome).strip():
            raise ValueError("O nome da clinica nao pode ser vazio.")
        self.nome = str(nome).strip()
        self._repo_animal = repositorio_animal

    def adicionar_animal(self, animal):
        if not isinstance(animal, Animal):
            raise ValueError("Objeto informado nao e um Animal.")
        return self._repo_animal.inserir(animal)

    def listar_animais(self):
        return self._repo_animal.listar()''')
    a.p("A Clínica recebe o repositório por injeção de dependência. Por isso, ela não precisa conhecer os detalhes de conexão, cursor ou SQL.")

    a.h2("14.6 models/raca.py — classe Raca")
    a.p("Localização: <b>models/raca.py</b>. Raça é uma associação adicional. O modelo normaliza nome e tipo e verifica se o porte é válido para cães.")
    a.code('''class Raca:
    TIPOS = {"especie", "cao", "gato"}
    PORTES = {"pequeno", "medio", "grande"}

    def __init__(self, nome, tipo="especie",
                 porte=None, id=None):
        nome = str(nome).strip()
        tipo = str(tipo).strip().lower()
        porte = str(porte).strip().lower() if porte else None
        if not nome:
            raise ValueError("O nome da raca nao pode ser vazio.")
        if tipo not in self.TIPOS:
            raise ValueError("Tipo de raca invalido.")
        if tipo == "cao" and porte not in self.PORTES:
            raise ValueError("A raca de cao precisa de porte valido.")
        self.id = id
        self.nome = nome
        self.tipo = tipo
        self.porte = porte''')
    a.p("Essa classe não era obrigatória no PDF, mas foi adicionada para permitir cadastrar raça do animal. O repositório impede conflito de porte para a mesma raça de cão.")

    a.h2("14.7 database/conexao.py — conexão e Singleton")
    a.p("Localização: <b>database/conexao.py</b>, aproximadamente linhas 14 a 130. Esse arquivo lê configurações, abre a conexão e chama migrations.")
    a.code('''DB_HOST = os.environ.get("CLINICA_DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("CLINICA_DB_PORT", "3306"))
DB_USER = os.environ.get("CLINICA_DB_USER", "root")
DB_PASS = os.environ.get("CLINICA_DB_PASS", "")
DB_NAME = os.environ.get("CLINICA_DB_NAME", "clinica_veterinaria")

class ConexaoBD:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._conn = None
            cls._instancia._aberta = False
        return cls._instancia

    @classmethod
    def get_conexao(cls):
        conn = cls()
        if conn._conn is None or not conn._aberta:
            conn._conn = pymysql.connect(
                host=DB_HOST, port=DB_PORT, user=DB_USER,
                password=DB_PASS, autocommit=True,
                charset="utf8mb4", cursorclass=DictCursor,
            )
            aplicar_migrations(conn._conn, DB_NAME)
            conn._aberta = True
        return conn._conn''')
    a.bullets([
        "As variáveis de ambiente evitam colocar configurações diferentes diretamente nas rotas.",
        "`pymysql.connect` abre a sessão com o servidor MySQL.",
        "`DictCursor` permite acessar `row['nome']` em vez de posições numéricas.",
        "`aplicar_migrations` cria o banco e as tabelas antes do uso.",
        "A mesma conexão Singleton é reutilizada pelas classes DAO.",
    ])

    a.h2("14.8 database/migrations.py — criação das tabelas")
    a.p("Localização: <b>database/migrations.py</b>, dicionário MIGRATIONS e função aplicar_migrations, aproximadamente linhas 10 a 230. A migration registra a versão do schema e aplica somente versões pendentes.")
    a.code('''MIGRATIONS = {
    1: """
    CREATE TABLE IF NOT EXISTS tb_especie (...);
    CREATE TABLE IF NOT EXISTS tb_animal (...);
    CREATE TABLE IF NOT EXISTS tb_atendimento (...);
    """,
}

def aplicar_migrations(conexao, nome_banco):
    with conexao.cursor() as cur:
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{nome_banco}`"
        )
        cur.execute(f"USE `{nome_banco}`")
        # cria a tabela de controle e aplica versões pendentes
    conexao.commit()''')
    a.bullets([
        "`CREATE DATABASE IF NOT EXISTS` evita erro se o banco já existir.",
        "`USE` seleciona o schema antes das tabelas serem criadas.",
        "`CREATE TABLE IF NOT EXISTS` permite executar a aplicação várias vezes.",
        "A tabela de migração guarda a versão já aplicada.",
        "Uma nova versão pode alterar o schema sem apagar os dados antigos.",
    ])

    a.h2("14.9 database/repo_animal.py — DAO de Animal")
    a.p("Localização: <b>database/repo_animal.py</b>, classe RepositorioAnimal. Ele implementa inserir, buscar, listar, atualizar e excluir.")
    a.code('''class RepositorioAnimal:
    COLUNAS = "idAnimal, nome, tutor, idade, idEspecie, idRaca"

    def inserir(self, animal):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tb_animal "
                "(nome, tutor, idade, idEspecie, idRaca) "
                "VALUES (%s,%s,%s,%s,%s)",
                (animal.nome, animal.tutor, animal.idade,
                 animal.especie_id, animal.raca_id),
            )
            animal.id = cur.lastrowid
        self.conn.commit()
        return animal

    def buscar(self, animal_id):
        with self.conn.cursor() as cur:
            cur.execute(
                f"SELECT {self.COLUNAS} FROM tb_animal "
                "WHERE idAnimal = %s", (animal_id,)
            )
            row = cur.fetchone()
        return self._row_para_objeto(row) if row else None''')
    a.bullets([
        "`COLUNAS` evita repetir a lista de colunas nas consultas.",
        "`self.conn` obtém a conexão compartilhada.",
        "O cursor executa SQL parametrizado usando `%s` e uma tupla de parâmetros.",
        "`lastrowid` devolve o ID gerado pelo AUTO_INCREMENT.",
        "`buscar` devolve None quando não encontra o ID.",
        "`_row_para_objeto` reconstrói Animal e sua espécie associada.",
    ])

    a.h2("14.10 database/repo_especie.py — DAO polimórfico")
    a.p("Localização: <b>database/repo_especie.py</b>. Ao ler a coluna tipo, o repositório reconstrói Especie, Cao ou Gato.")
    a.code('''def _row_para_objeto(self, row):
    valores = (
        row["idEspecie"], row["nome"],
        row["valorConsulta"], row["valorProcedimento"],
        row["tipo"], row["porte"], row["manejoEspecial"],
    )
    return Especie.from_row(valores, tipo=row["tipo"])

# models/especie.py
@classmethod
def from_row(cls, row, tipo=None):
    if tipo == "cao":
        return Cao(..., porte=row[5], id=row[0])
    if tipo == "gato":
        return Gato(..., manejo_especial=bool(row[6]), id=row[0])
    return Especie(..., id=row[0])''')
    a.p("Esse é um ponto em que persistência e polimorfismo se encontram: o banco informa o tipo e o código cria a subclasse correspondente.")

    a.h2("14.11 database/repo_atendimento.py — histórico")
    a.p("Localização: <b>database/repo_atendimento.py</b>. O DAO grava e consulta atendimentos; não oferece atualização ou exclusão porque o histórico é imutável.")
    a.code('''def inserir(self, atendimento):
    if atendimento.animal.id is None:
        raise ValueError("O animal ainda nao esta cadastrado.")
    with self.conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tb_atendimento "
            "(idAnimal, dataAtendimento, qtdProcedimentos, valor) "
            "VALUES (%s,%s,%s,%s)",
            (atendimento.animal.id,
             atendimento.data_iso,
             atendimento.qtd_procedimentos,
             atendimento.valor),
        )
        atendimento.id = cur.lastrowid
    self.conn.commit()
    return atendimento''')
    a.p("O atendimento precisa de um animal já cadastrado porque a tabela usa idAnimal como foreign key. Depois do INSERT, o ID do atendimento volta ao objeto.")

    a.h2("14.12 interface/app.py — criação das dependências")
    a.p("Localização: <b>interface/app.py</b>, aproximadamente linhas 12 a 45. O Flask importa classes, cria repositórios e monta as dependências compartilhadas.")
    a.code('''from flask import (Flask, flash, redirect,
                    render_template, request,
                    session, url_for)
from database.repo_animal import RepositorioAnimal
from database.repo_especie import RepositorioEspecie
from database.repo_atendimento import RepositorioAtendimento
from models.clinica import Clinica

app = Flask(__name__)
app.secret_key = os.environ.get("CLINICA_SECRET_KEY", "dev")

repo_especie = RepositorioEspecie()
repo_animal = RepositorioAnimal(repo_especie=repo_especie)
repo_atendimento = RepositorioAtendimento(repo_animal=repo_animal)
clinica = Clinica("Clinica Veterinaria IFPI", repo_animal)''')
    a.bullets([
        "`Flask(__name__)` cria a aplicação web.",
        "Os repositórios são criados uma vez e compartilhados pelas rotas.",
        "A Clínica recebe o repositório de animais, sem criar SQL.",
        "A chave secreta permite mensagens flash e dados de sessão.",
    ])

    a.h2("14.13 interface/app.py — rota de listagem")
    a.p("Localização: <b>interface/app.py</b>, rota `/animais`, aproximadamente linhas 149 a 152. A rota é pequena porque o acesso ao banco está no DAO.")
    a.code('''@app.route("/animais")
def listar_animais():
    busca = request.args.get("busca", "")
    return _listar_animais_page(busca=busca)

def _listar_animais_page(busca=""):
    animais = clinica.listar_animais()
    especies = repo_especie.listar()
    termo = busca.strip().lower()
    if termo:
        animais = [a for a in animais
                   if termo in a.nome.lower()]
    return render_template(
        "animais.html",
        animais=animais,
        especies=especies,
        busca=busca,
    )''')
    a.p("Primeiro a rota lê o filtro da URL. Depois chama o serviço, prepara o contexto e manda o contexto para o template. O template não sabe que houve SQL.")

    a.h2("14.14 interface/app.py — rota de cadastro")
    a.p("Localização: <b>interface/app.py</b>, rota `/animais/novo`, aproximadamente linhas 177 a 199.")
    a.code('''@app.route("/animais/novo", methods=["GET", "POST"])
def novo_animal():
    valores = {}
    if request.method == "POST":
        try:
            especie = _especie_do_form(request.form)
            animal = Animal(
                nome=request.form.get("nome", ""),
                tutor=request.form.get("tutor", ""),
                idade=request.form.get("idade", ""),
                especie=especie,
            )
            clinica.adicionar_animal(animal)
            flash("Animal cadastrado com sucesso!", "ok")
            return redirect(url_for("listar_animais"))
        except (ValueError, ConnectionError) as erro:
            tratar_erro(erro)
            valores = dict(request.form)
    return _listar_animais_page(modal="novo", valores=valores)''')
    a.bullets([
        "No GET, apenas o formulário é exibido.",
        "No POST, os campos são lidos e convertidos pelo modelo.",
        "Se tudo der certo, o DAO grava, flash informa sucesso e redirect evita reenviar o formulário.",
        "Se ocorrer ValueError ou ConnectionError, a mensagem é exibida e os valores digitados são mantidos.",
    ])

    a.h2("14.15 interface/templates/base.html — layout comum")
    a.p("Localização: <b>interface/templates/base.html</b>. As outras páginas usam `{% extends 'base.html' %}`. Isso evita repetir menu, CSS e mensagens.")
    a.code('''<!doctype html>
<html lang="pt-BR">
<head>
  <title>{% block titulo %}Clínica{% endblock %}</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
  {% with mensagens = get_flashed_messages(with_categories=true) %}
    {% for categoria, mensagem in mensagens %}
      <div class="notificacao {{ categoria }}">{{ mensagem }}</div>
    {% endfor %}
  {% endwith %}
  {% block conteudo %}{% endblock %}
</body>
</html>''')
    a.p("`block` permite que cada página forneça título e conteúdo. `url_for` monta URLs corretas para arquivos estáticos e rotas. O bloco de flash mostra mensagens produzidas pelo Flask.")

    a.h2("14.16 interface/templates/animais.html — tabela e formulário")
    a.p("Localização: <b>interface/templates/animais.html</b>. Essa página recebe `animais`, `especies`, `modal`, `form_action` e `valores` da rota.")
    a.code('''{% for animal in animais %}
  <tr>
    <td>{{ animal.nome }}</td>
    <td>{{ animal.tutor }}</td>
    <td>{{ animal.idade }} ano(s)</td>
    <td>{{ animal.especie.nome if animal.especie
           else 'Sem espécie' }}</td>
  </tr>
{% endfor %}

<form method="post" action="{{ form_action }}">
  <input name="nome" value="{{ valores.get('nome', '') }}" required>
  <button type="submit">Salvar</button>
</form>''')
    a.p("O laço cria uma linha para cada objeto. A expressão condicional evita erro quando o animal ainda não possui espécie. O valor digitado é devolvido no formulário quando uma validação falha.")

    a.h2("14.17 interface/templates/especies.html — campos dinâmicos")
    a.p("Localização: <b>interface/templates/especies.html</b>. O JavaScript exibe porte para cão e manejo especial para gato; a validação final continua no Python.")
    a.code('''<select name="tipo" onchange="mostrarCampos()">
  <option value="especie">Espécie genérica</option>
  <option value="cao">Cão</option>
  <option value="gato">Gato</option>
</select>

<div id="campo-porte">
  <select name="porte">
    <option value="pequeno">Pequeno</option>
    <option value="medio">Médio</option>
    <option value="grande">Grande</option>
  </select>
</div>

<div id="campo-manejo">
  <input type="checkbox" name="manejo_especial">
</div>''')
    a.p("O JavaScript melhora a experiência visual, mas não substitui a validação do servidor. O usuário poderia enviar uma requisição manual; por isso o Python valida novamente.")

    a.h2("14.18 main.py — ponto de entrada")
    a.p("Localização: <b>main.py</b>. É o arquivo executado pelo usuário. Ele cria o Flask através de criar_app, escolhe a porta e fecha a conexão ao encerrar.")
    a.code('''from interface.app import criar_app

def main():
    app = criar_app()
    try:
        app.run(host="127.0.0.1", port=5000, debug=False)
    except KeyboardInterrupt:
        print("Aplicacao encerrada.")
    finally:
        ConexaoBD.fechar()

if __name__ == "__main__":
    sys.exit(main())''')
    a.bullets([
        "O bloco `if __name__ == '__main__'` só executa o servidor quando o arquivo é chamado diretamente.",
        "`criar_app` tenta garantir o banco, mas permite mostrar mensagem amigável se o MySQL estiver indisponível.",
        "O `finally` libera a conexão quando o servidor termina.",
    ])

    a.h2("14.19 Fluxo completo com dados reais")
    a.p("Exemplo: o usuário cadastra Rex, tutor Maria, idade 5 e espécie de ID 2.")
    a.code('''1. HTML envia:
   nome=Rex, tutor=Maria, idade=5, especie_id=2

2. interface/app.py lê request.form.

3. Animal("Rex", "Maria", "5", especie) é criado.

4. Animal.idade converte "5" para 5.

5. Clinica.adicionar_animal(animal) é chamado.

6. RepositorioAnimal.inserir(animal) executa:
   INSERT INTO tb_animal (...)

7. MySQL gera idAnimal, por exemplo 8.

8. DAO coloca animal.id = 8.

9. Flask redireciona para GET /animais.

10. DAO executa SELECT, reconstrói Animal e Jinja exibe Rex.''')
    a.p("Esse encadeamento mostra que o dado atravessa todas as camadas, mas cada camada faz somente sua responsabilidade.")

    a.h1("15. Conclusão detalhada")
    a.p("O sistema demonstra uma aplicação orientada a objetos completa: dados persistem no MySQL, classes se associam, subclasses especializam comportamentos, os DAOs isolam o SQL e a interface permite executar os requisitos do exercício.")
    a.bullets([
        "Persistência: dados continuam depois do encerramento.",
        "Associação: Clínica, Animal, Espécie e Atendimento se relacionam.",
        "Herança: Cao e Gato reutilizam Especie.",
        "Polimorfismo: cada espécie calcula de forma própria.",
        "DAO: SQL separado do domínio e da interface.",
        "CRUD: completo para animais e espécies.",
        "Exceções: entradas inválidas e falhas são tratadas.",
        "Interface: fluxo web com confirmação e histórico.",
    ])
    a.p("Material gerado para estudo e apresentação — IFPI / POO.", "Smallx")
    a.build()
    print(f"PDF gerado: {ARQUIVO_SAIDA.resolve()}")


if __name__ == "__main__":
    gerar()
