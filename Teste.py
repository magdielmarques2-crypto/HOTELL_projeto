def menu_interativo():
    opcoes = [
        "Hospedar Agora (Ocupar Quarto)",
        "Fazer reservas"
        "\033[31mSair\033[0m"
    ]
    
    posicao = 0

    while True:
        limpar_tela()
        
        print("\n" + "="*40)
        print("--- CADASTRAR OU RESERVAR QUARTO ---")
        print("    Gerenciador Completo de Hotel")
        print("\nEscolha o tipo de registro:")
        print("="*40 + "\n")
        
        for i, opcao in enumerate(opcoes):
            if i == posicao:
                print(f"\033[42m\033[30m ➜ {opcao:<30} \033[0m")
            else:
                print(f"    {opcao}")
        
        print("\n\033[33mUse W/S (ou setas) para navegar e ENTER para selecionar\033[0m")

        tecla = getch()

        if tecla == "w" and posicao > 0:
            posicao -= 1
        elif tecla == "s" and posicao < len(opcoes) - 1:
            posicao += 1
        elif tecla == "\r":
            return posicao + 1

        menu_interativo()