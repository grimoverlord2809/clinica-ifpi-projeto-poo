"""Sistema de Gerenciamento de Clinica Veterinaria - ponto de entrada.

Uso:
    python main.py            # inicia a aplicacao web (Flask)

Requisitos: MySQL/XAMPP rodando (padrao 127.0.0.1:3306, root sem senha).
O banco e as tabelas sao criados automaticamente na primeira execucao.
"""

import sys

from database.conexao import ConexaoBD


def main():
    from interface.app import criar_app
    try:
        app = criar_app()
    except ConnectionError as erro:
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
                if "10048" in str(erro) or "in use" in str(erro).lower():
                    print(f"Porta {tentativa} ocupada, tentando "
                          f"{tentativa + 1}...")
                    continue
                raise
    except KeyboardInterrupt:
        print("\nAplicacao encerrada.")
    finally:
        ConexaoBD.fechar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
