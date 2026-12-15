from src.models.planos import AssinaturaAnual, AssinaturaMensal
from src.services.conversor import ConversorMoeda
from src.services.repositorio import RepositorioAssinaturas


def exibir_relatorio(assinaturas: list, conversor: ConversorMoeda) -> None:
    """Lista todas as assinaturas numeradas e mostra o resumo financeiro em BRL."""
    print("\n" + "=" * 55)
    print(" 📊 RELATÓRIO DE ASSINATURAS (SUBTRACK)")
    print("=" * 55)

    if not assinaturas:
        print("Nenhuma assinatura cadastrada ainda.")
        return

    total_mensal_brl = 0.0
    total_anual_brl = 0.0

    for indice, item in enumerate(assinaturas, start=1):
        status = "ATIVA" if item.ativa else "CANCELADA"
        tipo = "Anual" if isinstance(item, AssinaturaAnual) else "Mensal"

        # Polimorfismo: cada plano calcula seu custo mensal/anual na moeda original
        custo_mensal_brl = conversor.converter_para_brl(
            item.calcular_custo_mensal(), item.moeda
        )
        custo_anual_brl = conversor.converter_para_brl(
            item.calcular_custo_anual(), item.moeda
        )

        total_mensal_brl += custo_mensal_brl
        total_anual_brl += custo_anual_brl

        print(
            f"[{indice}] {item.nome} ({tipo} | {status}) - "
            f"Original: {item.moeda} {item.valor:.2f} -> "
            f"Mensal: R$ {custo_mensal_brl:.2f}"
        )

    print("-" * 55)
    print(f"💰 Custo Mensal Estimado (ativas): R$ {total_mensal_brl:.2f}")
    print(f"📅 Custo Anual Estimado  (ativas): R$ {total_anual_brl:.2f}")
    print("=" * 55)


def cadastrar_assinatura(assinaturas: list, repo: RepositorioAssinaturas) -> None:
    """Coleta dados no terminal, cria o objeto validado e salva no JSON."""
    print("\n--- Nova Assinatura ---")
    nome = input("Nome do serviço (ex: Netflix): ").strip()
    tipo = input("Tipo de plano [1 = Mensal | 2 = Anual]: ").strip()
    moeda = input("Moeda [BRL, USD, EUR] (Enter para BRL): ").strip().upper() or "BRL"
    texto_valor = input("Valor cobrado (ex: 59,90): ").strip().replace(",", ".")

    try:
        valor = float(texto_valor)

        if tipo == "1":
            nova = AssinaturaMensal(nome=nome, valor=valor, moeda=moeda)
        elif tipo == "2":
            mes = int(input("Mês de renovação [1 a 12]: ").strip())
            nova = AssinaturaAnual(
                nome=nome, valor=valor, mes_renovacao=mes, moeda=moeda
            )
        else:
            print("❌ Opção de tipo inválida. Escolha 1 para Mensal ou 2 para Anual.")
            return

        assinaturas.append(nova)
        repo.salvar(assinaturas)
        print(f"✅ '{nova.nome}' cadastrada e salva em disco com sucesso!")

    except ValueError as erro:
        print(f"❌ Dados inválidos: {erro}")


def alternar_status_assinatura(
    assinaturas: list, repo: RepositorioAssinaturas
) -> None:
    """Permite cancelar uma assinatura ativa ou reativar uma cancelada."""
    if not assinaturas:
        print("\nNenhuma assinatura cadastrada para alterar.")
        return

    print("\n--- Cancelar / Reativar Assinatura ---")
    for indice, item in enumerate(assinaturas, start=1):
        status = "ATIVA" if item.ativa else "CANCELADA"
        print(f"[{indice}] {item.nome} ({status})")

    try:
        escolha = int(input("Digite o número da assinatura: ").strip())
        if escolha < 1 or escolha > len(assinaturas):
            print("❌ Número fora da lista.")
            return

        selecionada = assinaturas[escolha - 1]
        if selecionada.ativa:
            selecionada.cancelar()
            acao = "cancelada"
        else:
            selecionada.reativar()
            acao = "reativada"

        repo.salvar(assinaturas)
        print(f"✅ Assinatura '{selecionada.nome}' foi {acao} e salva no JSON!")

    except ValueError:
        print("❌ Digite apenas um número válido.")

def remover_assinatura(
    assinaturas: list, repo: RepositorioAssinaturas
) -> None:
    """Remove permanentemente uma assinatura da lista e atualiza o JSON."""
    if not assinaturas:
        print("\nNenhuma assinatura cadastrada para remover.")
        return

    print("\n--- Remover Assinatura ---")
    for indice, item in enumerate(assinaturas, start=1):
        status = "ATIVA" if item.ativa else "CANCELADA"
        print(f"[{indice}] {item.nome} ({item.moeda} {item.valor:.2f} | {status})")

    try:
        escolha = int(input("Digite o número da assinatura para excluir: ").strip())
        if escolha < 1 or escolha > len(assinaturas):
            print("❌ Número fora da lista.")
            return

        alvo = assinaturas[escolha - 1]
        confirmacao = (
            input(f"⚠️ Tem certeza que deseja excluir '{alvo.nome}' permanentemente? [S/N]: ")
            .strip()
            .upper()
        )

        if confirmacao == "S":
            removida = assinaturas.pop(escolha - 1)
            repo.salvar(assinaturas)
            print(f"🗑️ Assinatura '{removida.nome}' removida com sucesso!")
        else:
            print("Operação cancelada. Nenhum dado foi apagado.")

    except ValueError:
        print("❌ Digite apenas um número válido.")

def main() -> None:
    repo = RepositorioAssinaturas()
    conversor = ConversorMoeda()

    # Carrega do disco tudo o que já estava salvo anteriormente
    assinaturas = repo.carregar()

    while True:
        print("\n=== MENU SUBTRACK ===")
        print("1 - Ver relatório e gastos em R$")
        print("2 - Cadastrar nova assinatura")
        print("3 - Cancelar / Reativar assinatura")
        print("4 - Remover assinatura permanentemente")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            exibir_relatorio(assinaturas, conversor)
        elif opcao == "2":
            cadastrar_assinatura(assinaturas, repo)
        elif opcao == "3":
            alternar_status_assinatura(assinaturas, repo)
        elif opcao == "4":
            remover_assinatura(assinaturas, repo)
        elif opcao == "0":
            print("Até logo! Seus dados estão salvos.")
            break
        else:
            print("❌ Opção inválida, tente novamente.")


if __name__ == "__main__":
    main()