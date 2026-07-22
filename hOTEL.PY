import os
import sys
import json

ARQUIVO_JSON = "hotel_dados.json"

# --- ESTRUTURA E PERSISTÊNCIA DE DADOS ---

def carregar_dados():
    """Carrega os dados do hotel e histórico do arquivo JSON ou cria estrutura inicial."""
    if os.path.exists(ARQUIVO_JSON):
        try:
            with open(ARQUIVO_JSON, "r", encoding="utf-8") as file:
                dados = json.load(file)
                quartos = {int(q): info for q, info in dados.get("quartos", {}).items()}
                historico = dados.get("historico", [])
                return {"quartos": quartos, "historico": historico}
        except Exception as e:
            print(f"Erro ao carregar os dados: {e}")
            input("Pressione ENTER para criar um banco de dados limpo...")
    
    # Estrutura padrão inicial (30 quartos livres)
    quartos_iniciais = {
        quarto: {
            "status": "LIVRE",  # Pode ser: LIVRE, OCUPADO ou RESERVADO
            "hospede": None,
            "reservado_por": None,
            "cpf": None,
            "celular": None,
            "endereco": None
        } for quarto in range(1, 31)
    }
    return {"quartos": quartos_iniciais, "historico": []}


def salvar_dados(dados_hotel):
    """Salva a estrutura completa de quartos e histórico no JSON."""
    try:
        with open(ARQUIVO_JSON, "w", encoding="utf-8") as file:
            json.dump(dados_hotel, file, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Erro ao salvar os dados: {e}")


# --- CAPTURA DE TECLAS (NAVEGAÇÃO) ---

try:
    import readchar
    def getch():
        ch = readchar.readkey()
        if ch == readchar.key.UP or ch.lower() == 'w':
            return 'w'
        elif ch == readchar.key.DOWN or ch.lower() == 's':
            return 's'
        elif ch == readchar.key.ENTER or ch == '\r' or ch == '\n':
            return '\r'
        return ch
except ImportError:
    if os.name == 'nt':
        import msvcrt
        def getch():
            ch = msvcrt.getch()
            if ch in (b'\x00', b'\xe0'):
                ch = msvcrt.getch()
                if ch == b'H': return 'w'
                if ch == b'P': return 's'
            if ch == b'\r': return '\r'
            return ch.decode('latin1', errors='ignore').lower()
    else:
        import tty, termios
        def getch():
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            return ch.lower()


def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


# --- FUNÇÃO GENÉRICA PARA MENUS SELECIONÁVEIS ---

def criar_menu_interativo(titulo, opcoes):
    """Renderiza um menu com lista de opções selecionáveis via teclado (W/S e ENTER)."""
    posicao = 0
    while True:
        limpar_tela()
        print("\n" + "="*45)
        print(f"   {titulo.center(39)}   ")
        print("="*45 + "\n")
        
        for i, opcao in enumerate(opcoes):
            if i == posicao:
                print(f"\033[42m\033[30m ➜ {opcao:<35} \033[0m")
            else:
                print(f"    {opcao}")
        
        print("\n\033[33mUse W/S (ou setas) para navegar e ENTER para selecionar\033[0m")

        tecla = getch()

        if tecla == "w" and posicao > 0:
            posicao -= 1
        elif tecla == "s" and posicao < len(opcoes) - 1:
            posicao += 1
        elif tecla == "\r":
            return posicao


# --- MENUS DO SISTEMA ---

def menu_principal():
    opcoes = [
        "Cadastrar / Reservar Quarto",
        "Efetivar Check-in de Reserva",
        "Desocupar Quarto ou Cancelar Reserva",
        "Listar Status dos Quartos",
        "Pesquisar Hóspede",
        "Ver Histórico de Hospedagens",
        "\033[31mSair\033[0m"
    ]
    return criar_menu_interativo("SISTEMA DE HOSPEDAGEM", opcoes) + 1


def menu_selecao_tipo_cadastro():
    opcoes = [
        "Hospedar Agora (Ocupar Quarto)",
        "Fazer Reserva Futura",
        "\033[31mVoltar ao Menu Principal\033[0m"
    ]
    return criar_menu_interativo("TIPO DE REGISTRO", opcoes) + 1


# --- FUNÇÕES PRINCIPAIS ---

def cadastrar_ou_reservar(dados):
    opcao_tipo = menu_selecao_tipo_cadastro()
    if opcao_tipo == 3:
        return

    limpar_tela()
    quartos = dados["quartos"]
    
    titulo_tela = "HOSPEDAR AGORA" if opcao_tipo == 1 else "FAZER RESERVA"
    print(f"--- {titulo_tela} ---\n")
    
    try:
        num_quarto = int(input("Informe o número do quarto (1 a 30): "))
        
        if num_quarto < 1 or num_quarto > 30:
            print("\n❌ Número inválido! Escolha um quarto de 1 a 30.")
            input("\nPressione ENTER para voltar...")
            return

        quarto_atual = quartos[num_quarto]

        if quarto_atual["status"] != "LIVRE":
            print(f"\n❌ O Quarto {num_quarto} não está livre! Status atual: [{quarto_atual['status']}]")
            input("\nPressione ENTER para voltar...")
            return

        print("\n--- DADOS DO HÓSPEDE / CLIENTE ---")
        nome_hospede = input("Nome do Hóspede: ").strip()
        cpf = input("CPF: ").strip()
        celular = input("Celular: ").strip()
        endereco = input("Endereço: ").strip()

        if not nome_hospede:
            print("\n❌ O nome do hóspede é obrigatório.")
            input("\nPressione ENTER para voltar...")
            return

        if opcao_tipo == 1:
            reservado_por = input("Reservado por (deixe em branco se foi pelo próprio hóspede): ").strip()
            quartos[num_quarto] = {
                "status": "OCUPADO",
                "hospede": nome_hospede,
                "reservado_por": reservado_por if reservado_por else nome_hospede,
                "cpf": cpf,
                "celular": celular,
                "endereco": endereco
            }
            print(f"\n✅ Quarto {num_quarto} agora está OCUPADO por '{nome_hospede}'!")

        elif opcao_tipo == 2:
            reservado_por = input("Nome de quem está fazendo a reserva: ").strip()
            quartos[num_quarto] = {
                "status": "RESERVADO",
                "hospede": nome_hospede,
                "reservado_por": reservado_por if reservado_por else nome_hospede,
                "cpf": cpf,
                "celular": celular,
                "endereco": endereco
            }
            print(f"\n✅ Quarto {num_quarto} RESERVADO para '{nome_hospede}' (Reservado por: {quartos[num_quarto]['reservado_por']})!")

        salvar_dados(dados)
        print("💾 Dados salvos no arquivo JSON.")

    except ValueError:
        print("\n❌ Digite apenas números inteiros para o quarto.")
    
    input("\nPressione ENTER para continuar...")


def efetivar_reserva(dados):
    """Interface estilo menu para transformar uma reserva em hospedagem (OCUPADO)."""
    quartos = dados["quartos"]
    
    # Filtra os quartos que estão com status RESERVADO
    reservados = [q for q, info in sorted(quartos.items()) if info["status"] == "RESERVADO"]

    if not reservados:
        limpar_tela()
        print("--- EFETIVAR CHECK-IN DE RESERVA ---\n")
        print("ℹ️ Não há nenhum quarto com reserva pendente no momento.")
        input("\nPressione ENTER para voltar...")
        return

    # Monta a lista de opções interativa
    opcoes = []
    for q in reservados:
        info = quartos[q]
        opcoes.append(f"Quarto {q:02d} | Para: {info['hospede']} (Reservado por: {info['reservado_por']})")
    
    opcoes.append("\033[31mVoltar ao Menu Principal\033[0m")

    pos_selecionada = criar_menu_interativo("SELECIONE A RESERVA PARA FAZER CHECK-IN", opcoes)

    # Voltar
    if pos_selecionada == len(opcoes) - 1:
        return

    num_quarto = reservados[pos_selecionada]
    quartos[num_quarto]["status"] = "OCUPADO"
    salvar_dados(dados)

    limpar_tela()
    print("--- CHECK-IN CONFIRMADO ---\n")
    print(f"✅ Reserva do Quarto {num_quarto:02d} convertida para OCUPADO com sucesso!")
    print(f"Hóspede: {quartos[num_quarto]['hospede']}")
    print("💾 Alteração salva no arquivo JSON.")
    input("\nPressione ENTER para voltar...")


def desocupar_quarto_menu(dados):
    """Interface estilo menu para desocupar/cancelar quartos ocupados ou reservados."""
    quartos = dados["quartos"]
    
    # Filtra quartos que não estão LIVRES
    ocupados_ou_reservados = [q for q, info in sorted(quartos.items()) if info["status"] != "LIVRE"]

    if not ocupados_ou_reservados:
        limpar_tela()
        print("--- DESOCUPAR OU CANCELAR RESERVA ---\n")
        print("ℹ️ Todos os quartos já estão livres!")
        input("\nPressione ENTER para voltar...")
        return

    # Monta as opções interativas
    opcoes = []
    for q in ocupados_ou_reservados:
        info = quartos[q]
        opcoes.append(f"Quarto {q:02d} [{info['status']}] - {info['hospede']}")
    
    opcoes.append("\033[31mVoltar ao Menu Principal\033[0m")

    pos_selecionada = criar_menu_interativo("SELECIONE O QUARTO PARA DESOCUPAR/CANCELAR", opcoes)

    # Opção voltar selecionada
    if pos_selecionada == len(opcoes) - 1:
        return

    num_quarto = ocupados_ou_reservados[pos_selecionada]
    quarto_info = quartos[num_quarto]

    # Move para o histórico
    registro_historico = {
        "quarto": num_quarto,
        "status_final": quarto_info["status"],
        "hospede": quarto_info["hospede"],
        "reservado_por": quarto_info["reservado_por"],
        "cpf": quarto_info["cpf"],
        "celular": quarto_info["celular"],
        "endereco": quarto_info["endereco"]
    }
    dados["historico"].append(registro_historico)

    # Libera o quarto
    quartos[num_quarto] = {
        "status": "LIVRE",
        "hospede": None,
        "reservado_por": None,
        "cpf": None,
        "celular": None,
        "endereco": None
    }

    salvar_dados(dados)

    limpar_tela()
    print("--- REGISTRO ENCERRADO ---\n")
    print(f"✅ Quarto {num_quarto:02d} agora está LIVRE.")
    print(f"📜 O registro de '{registro_historico['hospede']}' foi gravado no Histórico do JSON.")
    input("\nPressione ENTER para voltar...")


def listar_quartos(dados):
    limpar_tela()
    quartos = dados["quartos"]
    print("--- STATUS DOS QUARTOS ---\n")
    
    for num_quarto, info in sorted(quartos.items()):
        status = info["status"]
        
        if status == "LIVRE":
            print(f"Quarto {num_quarto:02d}: \033[32mLIVRE\033[0m")
        elif status == "OCUPADO":
            detalhe_reserva = f" (Reservado por: {info['reservado_por']})" if info['reservado_por'] and info['reservado_por'] != info['hospede'] else ""
            print(f"Quarto {num_quarto:02d}: \033[31mOCUPADO\033[0m - Hóspede: {info['hospede']}{detalhe_reserva}")
        elif status == "RESERVADO":
            print(f"Quarto {num_quarto:02d}: \033[33mRESERVADO\033[0m - Para: {info['hospede']} | Reservado por: {info['reservado_por']}")

    input("\nPressione ENTER para voltar ao menu...")


def pesquisar_hospede(dados):
    limpar_tela()
    quartos = dados["quartos"]
    print("--- PESQUISAR HÓSPEDE (OCUPANTES E RESERVAS ATUAIS) ---\n")
    
    termo = input("Digite o nome, CPF ou celular para buscar: ").strip().lower()
    
    if not termo:
        print("\n❌ O termo de busca não pode ser vazio.")
        input("\nPressione ENTER para voltar...")
        return

    encontrados = []
    for num_quarto, info in quartos.items():
        if info["status"] != "LIVRE":
            if (termo in (info["hospede"] or "").lower() or
                termo in (info["reservado_por"] or "").lower() or
                termo in (info["cpf"] or "") or
                termo in (info["celular"] or "")):
                encontrados.append((num_quarto, info))

    if encontrados:
        print("\nResultados encontrados nos quartos atuais:\n")
        for num_quarto, info in encontrados:
            print(f"• Quarto {num_quarto:02d} [{info['status']}]")
            print(f"  Hóspede: {info['hospede']}")
            print(f"  Reservado por: {info['reservado_por']}")
            print(f"  CPF: {info['cpf']} | Celular: {info['celular']}")
            print(f"  Endereço: {info['endereco']}\n")
    else:
        print("\nNenhum registro ativo encontrado com esses dados.")
    
    input("\nPressione ENTER para voltar ao menu...")


def ver_historico(dados):
    limpar_tela()
    historico = dados["historico"]
    print("--- HISTÓRICO DE HÓSPEDES QUE JÁ PASSARAM PELO HOTEL ---\n")
    
    if not historico:
        print("Nenhum registro anterior no histórico.")
    else:
        for i, reg in enumerate(historico, 1):
            print(f"{i}. Quarto {reg['quarto']:02d} (Status: {reg['status_final']})")
            print(f"   Hóspede: {reg['hospede']} | Reservado por: {reg['reservado_por']}")
            print(f"   CPF: {reg['cpf']} | Celular: {reg['celular']}")
            print(f"   Endereço: {reg['endereco']}")
            print("-" * 50)
            
    input("\nPressione ENTER para voltar ao menu...")


def main():
    dados = carregar_dados()
    
    while True:
        opcao = menu_principal()
        
        if opcao == 1:
            cadastrar_ou_reservar(dados)
        elif opcao == 2:
            efetivar_reserva(dados)
        elif opcao == 3:
            desocupar_quarto_menu(dados)
        elif opcao == 4:
            listar_quartos(dados)
        elif opcao == 5:
            pesquisar_hospede(dados)
        elif opcao == 6:
            ver_historico(dados)
        elif opcao == 7:
            limpar_tela()
            print("Encerrando o sistema de hospedagem... Até logo!")
            break


if __name__ == "__main__":
    main()