"""
main.py
-------
Program entry point. This is where the user interacts with the system,
through a menu in the terminal. This file only handles the "conversation"
with the user (showing the menu, reading what they type) — the real work
is done by the functions in operacoes.py.

To run:
    python3 main.py
"""

import database
import operacoes


def limpar_tela():
    print("\n" * 2)


def pausar():
    input("\nPress ENTER to continue...")


def exibir_menu():
    print("=" * 50)
    print("   CONTAINER YARD CONTROL SYSTEM")
    print("=" * 50)
    print("1. Register new container")
    print("2. List containers")
    print("3. Search container by number")
    print("4. Update container status")
    print("5. Move container (block/row/tier)")
    print("6. Yard statistics")
    print("0. Exit")
    print("=" * 50)


def tela_cadastrar():
    print("\n--- REGISTER NEW CONTAINER ---")
    numero = input("Container number (e.g. MSKU1234567): ").strip()
    tipo = input("Type (e.g. 20' Dry, 40' Reefer, 40' HC): ").strip()
    cliente_navio = input("Client / Vessel: ").strip()
    bloco = input("Block (e.g. A, B, C): ").strip()
    fileira = input("Row (e.g. 01, 02): ").strip()
    andar = input("Tier (e.g. 1, 2, 3): ").strip()
    observacoes = input("Notes (optional): ").strip()

    if not numero or not tipo or not bloco:
        print("\n⚠ Number, type and block are required.")
        return

    sucesso, mensagem = operacoes.cadastrar_container(
        numero, tipo, cliente_navio, bloco, fileira, andar, observacoes
    )
    simbolo = "✔" if sucesso else "⚠"
    print(f"\n{simbolo} {mensagem}")


def imprimir_container(c):
    print("-" * 50)
    print(f"Number:        {c['numero_container']}")
    print(f"Type:          {c['tipo']}")
    print(f"Client/Vessel: {c['cliente_navio']}")
    print(f"Position:      Block {c['bloco']} / Row {c['fileira']} / Tier {c['andar']}")
    print(f"Status:        {c['status']}")
    print(f"Entry:         {c['data_entrada']}")
    print(f"Exit:          {c['data_saida'] or '-'}")
    if c["observacoes"]:
        print(f"Notes:         {c['observacoes']}")


def tela_listar():
    print("\n--- LIST CONTAINERS ---")
    print("Filter by status? (leave blank to list all)")
    print(f"Options: {', '.join(operacoes.STATUS_VALIDOS)}")
    status = input("Status: ").strip()
    status = status if status else None

    resultados = operacoes.listar_containers(status=status)

    if not resultados:
        print("\nNo containers found.")
        return

    print(f"\n{len(resultados)} container(s) found:")
    for c in resultados:
        imprimir_container(c)
    print("-" * 50)


def tela_buscar():
    print("\n--- SEARCH CONTAINER ---")
    numero = input("Container number: ").strip()
    resultado = operacoes.buscar_container(numero)

    if resultado is None:
        print(f"\n⚠ Container {numero.upper()} not found.")
        return

    print()
    imprimir_container(resultado)
    print("-" * 50)


def tela_atualizar_status():
    print("\n--- UPDATE STATUS ---")
    numero = input("Container number: ").strip()
    print(f"Available statuses: {', '.join(operacoes.STATUS_VALIDOS)}")
    novo_status = input("New status: ").strip()

    sucesso, mensagem = operacoes.atualizar_status(numero, novo_status)
    simbolo = "✔" if sucesso else "⚠"
    print(f"\n{simbolo} {mensagem}")


def tela_mover():
    print("\n--- MOVE CONTAINER ---")
    numero = input("Container number: ").strip()
    bloco = input("New block: ").strip()
    fileira = input("New row: ").strip()
    andar = input("New tier: ").strip()

    sucesso, mensagem = operacoes.atualizar_posicao(numero, bloco, fileira, andar)
    simbolo = "✔" if sucesso else "⚠"
    print(f"\n{simbolo} {mensagem}")


def tela_estatisticas():
    print("\n--- YARD STATISTICS ---")
    dados = operacoes.estatisticas()

    print(f"\nTotal registered containers: {dados['total']}")

    print("\nBy status:")
    for linha in dados["por_status"]:
        print(f"  {linha['status']:<20} {linha['quantidade']}")

    print("\nOccupancy by block (containers still in the yard):")
    if not dados["por_bloco"]:
        print("  No active containers in the yard.")
    for linha in dados["por_bloco"]:
        print(f"  Block {linha['bloco']:<10} {linha['quantidade']}")


def main():
    # Make sure the database and table exist before starting
    database.criar_tabela()

    while True:
        limpar_tela()
        exibir_menu()
        opcao = input("Choose an option: ").strip()

        if opcao == "1":
            tela_cadastrar()
            pausar()
        elif opcao == "2":
            tela_listar()
            pausar()
        elif opcao == "3":
            tela_buscar()
            pausar()
        elif opcao == "4":
            tela_atualizar_status()
            pausar()
        elif opcao == "5":
            tela_mover()
            pausar()
        elif opcao == "6":
            tela_estatisticas()
            pausar()
        elif opcao == "0":
            print("\nGoodbye! 👋")
            break
        else:
            print("\n⚠ Invalid option.")
            pausar()


if __name__ == "__main__":
    main()
