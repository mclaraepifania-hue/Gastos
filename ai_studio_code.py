import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Configuração visual
st.set_page_config(page_title="IA Financeira Pro", layout="wide", initial_sidebar_state="expanded")

# --- CONEXÃO COM A PLANILHA ---
SHEET_ID = "1Cus3jFzQyhfVusscN2cNnaRszQVCP-X37Od_Gj0mkuY"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=300) # Atualiza a cada 5 minutos
def get_data():
    df = pd.read_csv(URL)
    # Limpeza básica de dados
    df.columns = [c.strip().capitalize() for c in df.columns]
    if 'Valor' in df.columns:
        df['Valor'] = df['Valor'].replace(r'[\R\$,]', '', regex=True).astype(float)
    if 'Data' in df.columns:
        df['Data'] = pd.to_datetime(df['Data'], errors='coerce')
    return df

# --- INTERFACE ---
st.title("💰 Inteligência de Otimização Financeira")
st.markdown("---")

try:
    data = get_data()
    
    # 1. MÉTRICAS NO TOPO
    total_gasto = data['Valor'].sum()
    qtd_transacoes = len(data)
    hoje = datetime.now()
    dias_no_mes = 30
    progresso_mes = hoje.day / dias_no_mes
    previsao_fim_mes = total_gasto / (hoje.day if hoje.day > 0 else 1) * dias_no_mes

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Gasto Total", f"R$ {total_gasto:,.2f}")
    col2.metric("Projeção Final", f"R$ {previsao_fim_mes:,.2f}")
    col3.metric("Transações", qtd_transacoes)
    col4.metric("Média por Item", f"R$ {total_gasto/qtd_transacoes:,.2f}")

    # 2. GRÁFICOS DE ANÁLISE
    tab1, tab2 = st.tabs(["📊 Distribuição de Gastos", "💡 Otimização e Sugestões"])
    
    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Gastos por Categoria")
            fig = px.pie(data, values='Valor', names='Categoria', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig, use_container_width=True)
        
        with c2:
            st.subheader("Histórico de Gastos")
            if 'Data' in data.columns:
                df_hist = data.groupby('Data')['Valor'].sum().reset_index()
                fig_line = px.line(df_hist, x='Data', y='Valor', markers=True)
                st.plotly_chart(fig_line, use_container_width=True)

    # 3. MÓDULO DE INTELIGÊNCIA (OTIMIZAÇÃO)
    with tab2:
        st.subheader("Análise de Eficiência")
        
        # Identificar o maior gasto
        gastos_por_cat = data.groupby('Categoria')['Valor'].sum().sort_values(ascending=False)
        top_categoria = gastos_por_cat.index[0]
        valor_top = gastos_por_cat.values[0]
        percentual = (valor_top / total_gasto) * 100

        col_a, col_b = st.columns(2)
        
        with col_a:
            st.info(f"🔍 **Diagnóstico:** Você gasta **{percentual:.1f}%** do seu dinheiro com **{top_categoria}**.")
            if percentual > 30:
                st.warning(f"Otimização Sugerida: Reduza gastos em '{top_categoria}' para baixar seu custo fixo.")
            else:
                st.success("Sua distribuição de gastos parece saudável!")

        with col_b:
            st.write("**Simulador de Economia:**")
            meta = st.slider("Se você economizar (%)", 5, 50, 10)
            economia_potencial = total_gasto * (meta/100)
            st.success(f"Economia estimada de **R$ {economia_potencial:,.2f}** por mês.")

    # 4. TABELA DE DADOS BRUTOS
    with st.expander("Ver Planilha Completa"):
        st.write(data)

except Exception as e:
    st.error("Erro ao carregar dados. Verifique se as colunas 'Valor', 'Categoria' e 'Data' existem na sua planilha.")
    st.info(f"Detalhes do erro: {e}")