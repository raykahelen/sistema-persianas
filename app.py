import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import streamlit.components.v1 as components

# Configuração da página
st.set_page_config(page_title="Sistema de Corte - Persianas", layout="wide")

# --- MÁGICA DO CSS PARA IMPRESSÃO EM 1 FOLHA ---
st.markdown("""
    <style>
    @media print {
        /* Esconde a barra lateral, o cabeçalho do site e os botões na hora de imprimir */
        [data-testid="stSidebar"] {display: none !important;}
        header {display: none !important;}
        button {display: none !important;}
        .stAlert {display: none !important;} /* Esconde a caixa azul de aviso */
        
        /* Tira as margens gigantes do Streamlit para caber tudo */
        .block-container {
            padding-top: 0cm !important;
            padding-bottom: 0cm !important;
            padding-left: 0.5cm !important;
            padding-right: 0.5cm !important;
            max-width: 100% !important;
        }
        
        /* Diminui um pouco a fonte das tabelas para economizar espaço */
        table {font-size: 12px !important;}
        h2 {font-size: 18px !important; margin-top: 0px !important; margin-bottom: 5px !important;}
        h3 {font-size: 14px !important; margin-bottom: 5px !important;}
        p {font-size: 12px !important; margin-bottom: 5px !important;}
        
        /* Evita que um item seja cortado no meio (metade numa folha, metade na outra) */
        table, img, div.element-container {
            page-break-inside: avoid !important;
            break-inside: avoid !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

# Inicializa a lista de pedidos
if 'pedidos' not in st.session_state:
    st.session_state['pedidos'] = []

# --- BARRA LATERAL PARA ENTRADA DE DADOS ---
st.sidebar.header("📦 Estoque Atual")
estoque_inicial = st.sidebar.number_input("Tamanho do Rolo na Fábrica (m)", min_value=1.0, value=100.0, step=1.0)

st.sidebar.divider()

st.sidebar.header("📝 Novo Pedido")
cliente = st.sidebar.text_input("Nome do Cliente")
ambiente = st.sidebar.text_input("Ambiente (ex: Sala)")
largura = st.sidebar.number_input("Largura do Cliente (m)", min_value=0.1, step=0.01, format="%.2f")
altura = st.sidebar.number_input("Altura do Cliente (m)", min_value=0.1, step=0.01, format="%.2f")

if st.sidebar.button("Adicionar à Lista"):
    if cliente and ambiente and largura > 0 and altura > 0:
        st.session_state['pedidos'].append({
            "Cliente": cliente,
            "Ambiente": ambiente,
            "Largura": largura,
            "Altura": altura
        })
        st.sidebar.success(f"Persiana de {cliente} adicionada!")
    else:
        st.sidebar.error("Preencha todos os campos corretamente.")

# --- TELA PRINCIPAL ---
if len(st.session_state['pedidos']) > 0:
    st.subheader("Lista de Persianas para Produzir")
    df_pedidos = pd.DataFrame(st.session_state['pedidos'])
    st.table(df_pedidos)
    
    if st.button("🗑️ Limpar Lista"):
        st.session_state['pedidos'] = []
        st.rerun()

    st.divider()

    if st.button("🚀 GERAR MAPA DE CORTE E OP"):
        
        # --- CABEÇALHO OFICIAL DA OP ---
        st.markdown("<h2 style='text-align: center;'>📄 ORDEM DE PRODUÇÃO (OP)</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'><b>Representante:</b> Thayla Galvão Vilela | <b>CNPJ:</b> 40.970.036/0001-12 | <b>Endereço:</b> Rua Eloi Pereira Lemos, 34<br><b>Garantia:</b> 24 meses | <b>Validade da OP:</b> 60 dias</p>", unsafe_allow_html=True)
        st.divider()

        # --- REGRAS DA FÁBRICA ---
        acresc_larg_tecido = 0.04
        acresc_alt_tecido = 0.20
        
        relatorio = []
        
        for p in st.session_state['pedidos']:
            larg_tecido = p["Largura"] + acresc_larg_tecido
            alt_tecido = p["Altura"] + acresc_alt_tecido
            comp_tubo = p["Largura"] + 0.02
            comp_base = larg_tecido
            
            relatorio.append({
                "Cliente": p["Cliente"],
                "Ambiente": p["Ambiente"],
                "Medida Cliente": f'{p["Largura"]:.2f} x {p["Altura"]:.2f}',
                "Corte TECIDO": f'{larg_tecido:.2f}m x {alt_tecido:.2f}m',
                "Corte TUBO": f'{comp_tubo:.2f}m',
                "Corte BASE": f'{comp_base:.2f}m'
            })
        
        st.subheader("📊 Medidas de Corte")
        st.table(pd.DataFrame(relatorio))
        
        # --- MAPA DE CORTE ---
        st.subheader("🗺️ Mapa de Corte Inteligente (Rolo de 6m)")
        # Reduzi de 12x6 para 10x4.5 para caber melhor na folha A4
        fig, ax = plt.subplots(figsize=(10, 4.5))
        largura_rolo = 6.00
        comprimento_exibido = 4.00 
        
        rolo = patches.Rectangle((0, 0), largura_rolo, comprimento_exibido, edgecolor='black', facecolor='lightgray')
        ax.add_patch(rolo)
        
        posicao_x = 0.0
        posicao_y = 0.0
        altura_da_linha = 0.0
        
        for i, p in enumerate(st.session_state['pedidos']):
            larg_corte = p["Largura"] + acresc_larg_tecido
            alt_corte = p["Altura"] + acresc_alt_tecido
            
            if posicao_x + larg_corte > largura_rolo:
                posicao_x = 0.0
                posicao_y += altura_da_linha
                altura_da_linha = 0.0
                
            if posicao_y + alt_corte > comprimento_exibido:
                comprimento_exibido = posicao_y + alt_corte + 1
                ax.set_ylim(-0.5, comprimento_exibido)
                rolo.set_height(comprimento_exibido)
                
            persiana = patches.Rectangle((posicao_x, posicao_y), larg_corte, alt_corte, linewidth=2, edgecolor='black', facecolor='skyblue')
            ax.add_patch(persiana)
            
            texto = f'{p["Ambiente"]}\n{larg_corte:.2f}m x {alt_corte:.2f}m'
            plt.text(posicao_x + larg_corte/2, posicao_y + alt_corte/2, texto, ha='center', va='center', fontsize=9, weight='bold')
            
            posicao_x += larg_corte
            if alt_corte > altura_da_linha:
                altura_da_linha = alt_corte
                
        comprimento_total_usado = posicao_y + altura_da_linha
        estoque_restante = estoque_inicial - comprimento_total_usado

        plt.xlim(-0.5, 6.5)
        plt.ylim(-0.5, comprimento_exibido + 0.5)
        plt.xlabel('Largura do Rolo (6 metros)')
        plt.ylabel('Comprimento desenrolado (metros)')
        plt.grid(True, linestyle='--', alpha=0.5)
        
        st.pyplot(fig)

        # --- GESTÃO DE ESTOQUE ---
        st.divider()
        st.subheader("📦 Relatório de Estoque do Rolo")
        col1, col2, col3 = st.columns(3)
        col1.metric("Estoque Inicial", f"{estoque_inicial:.2f} m")
        col2.metric("Metragem Consumida", f"{comprimento_total_usado:.2f} m", delta=f"-{comprimento_total_usado:.2f} m", delta_color="inverse")
        
        if estoque_restante < 0:
            col3.error(f"Faltam {abs(estoque_restante):.2f} m de tecido!")
        else:
            col3.metric("Saldo em Estoque", f"{estoque_restante:.2f} m")

        # --- BOTÃO MÁGICO DE IMPRIMIR / PDF ---
        components.html(
            """
            <script>
            function imprimir() {
                window.parent.print();
            }
            </script>
            <div style="text-align: center; margin-top: 10px;">
                <button onclick="imprimir()" style="padding: 12px 25px; background-color: #2E86C1; color: white; border: none; border-radius: 8px; font-size: 14px; font-weight: bold; cursor: pointer; box-shadow: 0 4px 6px rgba(0,0,0,0.2);">
                    🖨️ IMPRIMIR OP EM 1 FOLHA
                </button>
            </div>
            """,
            height=60
        )

else:
    st.info("👈 Adicione os pedidos na barra lateral esquerda para começar.")
