import streamlit as st

from src.models.planos import AssinaturaAnual, AssinaturaMensal
from src.services.conversor import ConversorMoeda
from src.services.repositorio import RepositorioAssinaturas

# 1. Configuração básica da aba do navegador
st.set_page_config(page_title="Multisub - Gerenciador de Assinaturas", page_icon="💳", layout="wide")


@st.cache_resource
def obter_conversor() -> ConversorMoeda:
    """Mantém uma única instância do conversor (e seu cache de moedas) na memória."""
    return ConversorMoeda()


def main() -> None:
    repo = RepositorioAssinaturas()
    conversor = obter_conversor()
    assinaturas = repo.carregar()

    st.title("💳 Multisub - Gerenciador de Assinaturas")
    st.caption("Controle de gastos recorrentes com conversão automática para BRL")

    # =========================================================
    # BARRA LATERAL: Formulário de Cadastro
    # =========================================================
    st.sidebar.header("➕ Nova Assinatura")

    # Fica fora do form para atualizar a tela na hora se trocar entre Mensal e Anual
    tipo_plano = st.sidebar.radio("Tipo de plano", ["Mensal", "Anual"], horizontal=True)

    with st.sidebar.form("form_cadastro", clear_on_submit=True):
        nome = st.text_input("Nome do serviço", placeholder="Ex: Netflix, ChatGPT...")
        moeda = st.selectbox("Moeda original", ["BRL", "USD", "EUR"])
        valor = st.number_input("Valor cobrado", min_value=0.01, step=1.00, format="%.2f")

        mes_renovacao = 1
        if tipo_plano == "Anual":
            mes_renovacao = st.number_input(
                "Mês de renovação (1 a 12)", min_value=1, max_value=12, value=1, step=1
            )

        clicou_salvar = st.form_submit_button("Cadastrar Assinatura", use_container_width=True)

        if clicou_salvar:
            try:
                if tipo_plano == "Mensal":
                    nova = AssinaturaMensal(nome=nome, valor=valor, moeda=moeda)
                else:
                    nova = AssinaturaAnual(
                        nome=nome,
                        valor=valor,
                        mes_renovacao=int(mes_renovacao),
                        moeda=moeda,
                    )

                assinaturas.append(nova)
                repo.salvar(assinaturas)
                st.rerun()
            except ValueError as erro:
                st.error(f"Erro ao cadastrar: {erro}")

    # =========================================================
    # ÁREA PRINCIPAL: Cálculos e Cartões de Resumo
    # =========================================================
    total_mensal_brl = 0.0
    total_anual_brl = 0.0
    qtd_ativas = 0

    for item in assinaturas:
        if item.ativa:
            qtd_ativas += 1
        total_mensal_brl += conversor.converter_para_brl(
            item.calcular_custo_mensal(), item.moeda
        )
        total_anual_brl += conversor.converter_para_brl(
            item.calcular_custo_anual(), item.moeda
        )

    # Divide o topo em 3 colunas iguais para exibir os indicadores (KPIs)
    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Custo Mensal (Ativas)", f"R$ {total_mensal_brl:.2f}")
    col2.metric("📅 Custo Anual Estimado", f"R$ {total_anual_brl:.2f}")
    col3.metric("✅ Assinaturas Ativas", f"{qtd_ativas} de {len(assinaturas)}")

    st.divider()

    # =========================================================
    # LISTA INTERATIVA DE ASSINATURAS
    # =========================================================
    st.subheader("📋 Suas Assinaturas")

    if not assinaturas:
        st.info("Nenhuma assinatura cadastrada ainda. Use o menu lateral para adicionar!")
        return

    for indice, item in enumerate(assinaturas):
        tipo_texto = (
            f"Anual (mês {item.mes_renovacao})"
            if isinstance(item, AssinaturaAnual)
            else "Mensal"
        )
        status_badge = "🟢 Ativa" if item.ativa else "🔴 Cancelada"
        mensal_brl = conversor.converter_para_brl(
            item.calcular_custo_mensal(), item.moeda
        )

        # Cria um cartão visual com borda para cada assinatura
        with st.container(border=True):
            c_info, c_valores, c_acoes = st.columns([3, 2, 2])

            with c_info:
                st.markdown(f"**{item.nome}**")
                st.caption(f"{tipo_texto} • {status_badge}")

            with c_valores:
                st.write(f"Original: `{item.moeda} {item.valor:.2f}`")
                st.write(f"Mensal: **R$ {mensal_brl:.2f}**")

            with c_acoes:
                b1, b2 = st.columns(2)
                texto_toggle = "Cancelar" if item.ativa else "Reativar"

                if b1.button(texto_toggle, key=f"toggle_{indice}", use_container_width=True):
                    if item.ativa:
                        item.cancelar()
                    else:
                        item.reativar()
                    repo.salvar(assinaturas)
                    st.rerun()

                if b2.button("🗑️ Excluir", key=f"remover_{indice}", use_container_width=True):
                    assinaturas.pop(indice)
                    repo.salvar(assinaturas)
                    st.rerun()


if __name__ == "__main__":
    main()