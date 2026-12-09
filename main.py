"""Sistema de Gerenciamento de Clinica Veterinaria - ponto de entrada.

Uso:
    python main.py            # inicia a aplicacao web (Flask)
    python main.py --port 8000  # inicia em outra porta

Requisitos: MySQL/XAMPP rodando (padrao 127.0.0.1:3306, root sem senha).
O banco e as tabelas sao criados automaticamente na primeira execucao.

Este arquivo apenas "liga" o sistema: cria a aplicação Flask (definida em
interface/app.py), escolhe uma porta livre e sobe o servidor local.
"""

import sys

from database.conexao import ConexaoBD


def main():
    """Inicia o servidor web da clínica.

    Fluxo:
      1. Cria a aplicação Flask (isso já conecta ao MySQL e roda as migrações).
      2. Lê a porta opcional passada por ``--port`` (padrão 5000).
      3. Tenta subir o servidor; se a porta estiver ocupada, tenta as
         próximas (até 10 portas).
      4. Ao encerrar (Ctrl+C ou erro), fecha a conexão com o banco.

    Retorno: código de saída do programa (0 = sucesso, 1 = falha ao
    conectar ao banco).
    """
    # Importação feita aqui dentro (e não no topo) para que erros de conexão
    # ocorridos ao criar o app possam ser tratados pelo try/except abaixo.
    from interface.app import criar_app
    try:
        app = criar_app()
    except ConnectionError as erro:
        # MySQL desligado ou inacessível: mostra instrução amigável.
        print(f"Nao foi possivel iniciar a aplicacao: {erro}")
        print("Inicie o MySQL pelo XAMPP e tente novamente.")
        return 1

    # porta configuravel; se a 5000 estiver ocupada, tenta a seguinte
    porta = 5000
    if "--port" in sys.argv:
        porta = int(sys.argv[sys.argv.index("--port") + 1])

    try:
        for tentativa in range(porta, porta + 10):
            try:
                print("=" * 52)
                print("  Clinica Veterinaria - IFPI / POO")
                print(f"  Aplicacao web: http://127.0.0.1:{tentativa}")
                print("  (encerrar: Ctrl+C no terminal)")
                print("=" * 52)
                app.run(host="127.0.0.1", port=tentativa, debug=False)
                break
            except OSError as erro:
                # 10048 é o código do Windows para "porta já em uso";
                # nesse caso o laço tenta a próxima porta.
                if "10048" in str(erro) or "in use" in str(erro).lower():
                    print(f"Porta {tentativa} ocupada, tentando "
                          f"{tentativa + 1}...")
                    continue
                raise  # qualquer outro erro de rede deve aparecer
    except KeyboardInterrupt:
        print("\nAplicacao encerrada.")
    finally:
        # Sempre libera a conexão com o MySQL, mesmo se houver erro.
        ConexaoBD.fechar()
    return 0


# Só executa quando o arquivo é rodado diretamente (python main.py),
# e não quando é importado por outro módulo.
if __name__ == "__main__":
    sys.exit(main())
