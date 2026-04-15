import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import re
import io
from pypdf import PdfReader

# Configuração da Página - DEVE ser a primeira instrução Streamlit
st.set_page_config(page_title="PIPA VOICE AI - Dashboard", layout="wide", initial_sidebar_state="collapsed")

# --- Controle de Fluxo Principal (Prioridade de Login) ---
# Inicializa o estado de autenticação antes de qualquer outra coisa
if 'autenticado' not in st.session_state:
    st.session_state['autenticado'] = True # Forçado para True para liberar o acesso
    st.session_state['user_email'] = 'admin@hcc.com'
    st.session_state['municipio'] = 'Pindamonhangaba'

# --- Estilos CSS Personalizados (Dark Mode) ---
st.markdown("""
    <style>
    .stApp {
        background-color: #0f172a; /* Slate 900 */
        color: #f8fafc; /* Slate 50 */
    }
    
    /* Inputs e Selects */
    .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
        background-color: #1e293b; /* Slate 800 */
        color: white;
        border-color: #334155; /* Slate 700 */
    }
    
    /* Login Container */
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2.5rem;
        background: #1e293b; /* Slate 800 */
        border-radius: 1rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
        text-align: center;
        border: 1px solid #334155;
    }
    
    /* Botão Google */
    .google-btn {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        padding: 12px;
        border: 1px solid #334155;
        border-radius: 8px;
        background: #0f172a;
        color: #e2e8f0;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s;
        margin-top: 1rem;
    }
    .google-btn:hover {
        background-color: #334155;
        border-color: #475569;
    }
    
    /* Footer */
    .footer-logo {
        margin-top: 4rem;
        opacity: 0.4;
        filter: grayscale(100%);
        transition: all 0.5s;
    }
    .footer-logo:hover {
        opacity: 1;
        filter: grayscale(0%);
    }
    
    /* Headings */
    h1, h2, h3 {
        color: #f8fafc !important;
    }
    p, label {
        color: #cbd5e1 !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: #0f172a;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #1e293b;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        color: #94a3b8;
    }
    .stTabs [aria-selected="true"] {
        background-color: #3b82f6;
        color: white;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1e293b;
        color: white;
    }
    .streamlit-expanderContent {
        background-color: #0f172a;
        color: #cbd5e1;
        border: 1px solid #334155;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #f8fafc;
    }
    [data-testid="stMetricLabel"] {
        color: #94a3b8;
    }
    
    /* Dataframe */
    [data-testid="stDataFrame"] {
        background-color: #1e293b;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1e293b;
        border-right: 1px solid #334155;
    }
    </style>
""", unsafe_allow_html=True)

# --- Dados Simulados (Mock Data) ---
def get_data():
    data = {
        'Escola': [
            'Escola Municipal André Franco Montoro', 'Escola Municipal Arantes Vasques', 
            'Escola Municipal Dulce Pedrosa', 'Escola Municipal Gilda Piorini',
            'Escola Municipal Maria Zara', 'Escola Municipal Moacyr de Almeida',
            'Escola Municipal Paulo Freire', 'Escola Municipal Augusto Cesar'
        ],
        'Municipio': ['Pindamonhangaba'] * 8,
        'N1': [10, 5, 20, 2, 15, 8, 12, 25],
        'N2': [15, 8, 25, 5, 18, 10, 14, 30],
        'Proficiencia': [250, 280, 210, 295, 230, 260, 245, 200]
    }
    return pd.DataFrame(data)

# --- Funções Auxiliares ---
def abbreviate_school_name(name):
    name = name.replace("Escola Municipal", "EM")
    name = name.replace("Professora", "PROFA")
    name = name.replace("Professor", "PROF")
    return name

def calculate_critical_index(row):
    return row['N1'] + row['N2']

# --- Componentes de UI ---

def render_header():
    st.markdown("""
        <div style="text-align: center; margin-bottom: 3rem;">
            <h1 style="font-size: 3rem; font-weight: 900; background: -webkit-linear-gradient(45deg, #3b82f6, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; letter-spacing: -0.05em;">PIPA VOICE AI</h1>
            <div style="display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: 0.5rem;">
                <span style="height: 1px; width: 30px; background: #475569;"></span>
                <p style="color: #94a3b8; font-weight: 700; font-size: 0.875rem; letter-spacing: 0.3em; text-transform: uppercase; margin: 0;">HCC SECURITY</p>
                <span style="height: 1px; width: 30px; background: #475569;"></span>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_footer():
    st.markdown("""
        <div style="display: flex; justify-content: center; margin-top: 5rem;" class="footer-logo">
            <div style="text-align: center;">
                <svg width="40" height="40" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M20 20H35V45H65V20H80V80H65V55H35V80H20V20Z" fill="#334155"/>
                    <path d="M10 10H90V90H10V10Z" stroke="#334155" stroke-width="4"/>
                </svg>
                <div style="font-size: 10px; font-weight: 900; letter-spacing: 0.3em; color: #475569; margin-top: 10px;">HCC SECURITY</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def login_screen():
    render_header()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        # Usando container nativo do Streamlit para o card de login
        with st.container(border=True):
            st.markdown("""
                <div style="text-align: center; margin-bottom: 2rem;">
                    <h3 style="color: #f8fafc; margin-bottom: 0.5rem; font-weight: 800;">Acesso Restrito</h3>
                    <p style="color: #94a3b8; font-size: 0.875rem;">Gestão Pedagógica & Validação de Fluência</p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown('<p style="font-size: 0.75rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem;">Chave de Acesso</p>', unsafe_allow_html=True)
            key = st.text_input("Chave de Acesso", placeholder="Digite sua chave", label_visibility="collapsed", key="login_key")
            
            st.markdown('<p style="font-size: 0.75rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; margin-top: 1rem;">Senha</p>', unsafe_allow_html=True)
            password = st.text_input("Senha", type="password", placeholder="••••", label_visibility="collapsed", key="login_pass")
            
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.button("ACESSAR DASHBOARD", type="primary", use_container_width=True)
            
            if submitted:
                # Limpeza de espaços em branco nas extremidades
                if key.strip() == "Fluencia@Pinda2026" and password.strip() == "4994":
                    st.session_state['autenticado'] = True
                    st.session_state['user_email'] = 'admin@hcc.com'
                    st.session_state['municipio'] = 'Pindamonhangaba'
                    try:
                        st.rerun()
                    except AttributeError:
                        st.experimental_rerun()
                else:
                    st.error("Credenciais inválidas. Tente novamente.")
                    st.info("Dica: Verifique se não há espaços extras. Chave: Fluencia@Pinda2026 | Senha: 4994")

        st.markdown("""
            <div style="display: flex; align-items: center; margin: 1.5rem 0;">
                <div style="flex-grow: 1; height: 1px; background: #334155;"></div>
                <span style="margin: 0 1rem; color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Ou acesse com</span>
                <div style="flex-grow: 1; height: 1px; background: #334155;"></div>
            </div>
        """, unsafe_allow_html=True)

        if st.button("Entrar com Google", key="google_login", use_container_width=True):
             # Simulação
            st.session_state['autenticado'] = True
            st.session_state['user_email'] = 'diretor@escola.com'
            st.session_state['municipio'] = 'Pindamonhangaba'
            try:
                st.rerun()
            except AttributeError:
                st.experimental_rerun()

    render_footer()

def render_gestao_gabaritos():
    st.subheader("⚙️ Gestão de Gabaritos")
    
    st.markdown("""
    <div style="background-color: #1e293b; padding: 1rem; border-radius: 0.5rem; border: 1px solid #334155; margin-bottom: 1rem;">
        <p style="margin:0; font-size: 0.9rem; color: #94a3b8;">
            <strong style="color: #3b82f6;">IA ATIVA:</strong> Faça o upload dos arquivos para análise automática de fluência e categorização segundo a Matriz HCC/ADE.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    # Matriz de Classificação Formatada (Footer)
    matrix_html = """
    <div style="margin-top: 2rem; opacity: 0.8;">
        <p style="font-size: 0.75rem; font-style: italic; color: #64748b; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.05em;">Critérios de Classificação (Matriz HCC/ADE):</p>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 0.5rem; font-size: 0.7rem; color: #94a3b8;">
            <div style="background: rgba(239, 68, 68, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(239, 68, 68, 0.2);"><strong style="color: #f87171;">N1:</strong> Não leitor</div>
            <div style="background: rgba(249, 115, 22, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(249, 115, 22, 0.2);"><strong style="color: #fb923c;">N2:</strong> Palavras isoladas</div>
            <div style="background: rgba(234, 179, 8, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(234, 179, 8, 0.2);"><strong style="color: #facc15;">N3:</strong> Frases simples</div>
            <div style="background: rgba(96, 165, 250, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(96, 165, 250, 0.2);"><strong style="color: #60a5fa;">N4:</strong> Frases fluentes</div>
            <div style="background: rgba(59, 130, 246, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(59, 130, 246, 0.2);"><strong style="color: #3b82f6;">Iniciante:</strong> Pequenos textos</div>
            <div style="background: rgba(74, 222, 128, 0.1); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(74, 222, 128, 0.2);"><strong style="color: #4ade80;">Fluente:</strong> Precisão e prosódia</div>
        </div>
    </div>
    """

    def render_column_content(column, title, key_suffix, session_key):
        with column:
            st.markdown(f"<h4 style='color: #e2e8f0; margin-bottom: 1rem; font-weight: 700; font-size: 1.1rem; text-align: center;'>{title}</h4>", unsafe_allow_html=True)
            
            uploaded_file = st.file_uploader("📤 Carregar Gabarito (PDF/TXT)", type=['txt', 'pdf'], key=key_suffix)
            
            if uploaded_file:
                content = ""
                if uploaded_file.type == "application/pdf":
                    try:
                        pdf_reader = PdfReader(uploaded_file)
                        for page in pdf_reader.pages:
                            content += page.extract_text() + "\\n"
                    except Exception as e:
                        st.error(f"Erro ao ler PDF: {e}")
                else: # text/plain
                    stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
                    content = stringio.read()
                
                # Persistir no session_state
                st.session_state[session_key] = content
            
            # Recuperar do session_state se existir
            if session_key in st.session_state:
                with st.expander("👁️ Validar Leitura da IA", expanded=True):
                    st.text_area("Conteúdo Extraído", value=st.session_state[session_key], height=200, disabled=True, key=f"text_{key_suffix}")
                    if st.button("✅ Confirmar Gabarito", key=f"btn_{key_suffix}", use_container_width=True):
                         st.success("Gabarito confirmado!")

    render_column_content(col1, "1. PALAVRAS", "up1", "gabarito_palavras")
    render_column_content(col2, "2. PSEUDOPALAVRAS", "up2", "gabarito_pseudopalavras")
    render_column_content(col3, "3. TEXTO", "up3", "gabarito_texto")
    
    st.markdown(matrix_html, unsafe_allow_html=True)

def render_painel_coleta():
    # --- Lógica de Dados ---
    df = get_data()
    user_email = st.session_state.get('user_email', '')
    
    municipio_usuario = st.session_state.get('municipio', 'Pindamonhangaba')
    df_filtered = df[df['Municipio'] == municipio_usuario].copy()
    
    df_filtered['N1_N2'] = df_filtered.apply(calculate_critical_index, axis=1)
    df_filtered['Escola_Abrev'] = df_filtered['Escola'].apply(abbreviate_school_name)
    
    media_municipal_n1n2 = df_filtered['N1_N2'].mean()

    # --- Header do Dashboard ---
    col_head1, col_head2 = st.columns([3, 1])
    with col_head1:
        st.markdown(f"<h2 style='margin:0;'>Painel de Coleta - {municipio_usuario}</h2>", unsafe_allow_html=True)
        st.caption(f"Usuário Logado: {user_email}")
    with col_head2:
        pass # Botão de sair desabilitado temporariamente

    st.divider()

    # --- Botão Erradicação ---
    col_metrics1, col_metrics2 = st.columns([1, 3])
    with col_metrics1:
        st.metric("Média Municipal (N1+N2)", f"{media_municipal_n1n2:.1f}%")
        
        st.markdown("###") # Spacer
        if st.button("🎯 Erradicação de N1+N2", type="primary", use_container_width=True):
            st.toast("Protocolo de intervenção ativado!", icon="🚀")

    # --- Gráfico Slim de Proficiência ---
    with col_metrics2:
        st.subheader("Evolução da Proficiência")
        
        colors = ['#f97316' if val > media_municipal_n1n2 else '#3b82f6' for val in df_filtered['N1_N2']]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df_filtered['Escola_Abrev'],
            y=df_filtered['Proficiencia'],
            mode='lines+markers',
            line=dict(width=3, color='#475569'), # Linha base
            marker=dict(
                size=10,
                color=colors,
                line=dict(width=2, color='#0f172a') # Borda escura para contraste
            ),
            name='Proficiência'
        ))

        fig.update_layout(
            template='plotly_dark', # Dark template
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            xaxis=dict(showgrid=False, tickangle=-45, color='#94a3b8'),
            yaxis=dict(showgrid=True, gridcolor='#334155', zeroline=False, color='#94a3b8'),
            hovermode="x unified"
        )
        
        st.plotly_chart(fig, use_container_width=True)

    # --- Tabela de Destaque ---
    st.subheader("Detalhamento por Escola")
    
    st.dataframe(
        df_filtered[['Escola_Abrev', 'N1', 'N2', 'N1_N2', 'Proficiencia']].sort_values('N1_N2', ascending=False),
        column_config={
            "Escola_Abrev": "Escola",
            "N1_N2": st.column_config.ProgressColumn(
                "Índice Crítico (N1+N2)",
                format="%.1f%%",
                min_value=0,
                max_value=100,
            ),
            "Proficiencia": st.column_config.NumberColumn(
                "Proficiência Média",
                format="%d pts"
            )
        },
        hide_index=True,
        use_container_width=True
    )
    
    # Exibir status dos gabaritos carregados (opcional, mas bom para feedback)
    st.divider()
    st.caption("Status dos Gabaritos:")
    col_status1, col_status2, col_status3 = st.columns(3)
    with col_status1:
        if 'gabarito_palavras' in st.session_state:
            st.success("✅ Palavras Carregado")
        else:
            st.warning("⚠️ Palavras Pendente")
    with col_status2:
        if 'gabarito_pseudopalavras' in st.session_state:
            st.success("✅ Pseudopalavras Carregado")
        else:
            st.warning("⚠️ Pseudopalavras Pendente")
    with col_status3:
        if 'gabarito_texto' in st.session_state:
            st.success("✅ Texto Carregado")
        else:
            st.warning("⚠️ Texto Pendente")


def main_app():
    # Sidebar Navigation
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <h2 style="font-weight: 900; color: #3b82f6;">PIPA VOICE</h2>
                <p style="font-size: 0.8rem; color: #94a3b8;">HCC SECURITY</p>
            </div>
        """, unsafe_allow_html=True)
        
        page = st.radio("Navegação", ["📊 Painel de Coleta", "⚙️ Gestão de Gabaritos"], label_visibility="collapsed")
        
        st.divider()
        st.caption("Versão 2.1.0")

    if page == "📊 Painel de Coleta":
        render_painel_coleta()
    else:
        render_gestao_gabaritos()

# --- Execução Principal ---
# Login desabilitado temporariamente a pedido do usuário
if __name__ == "__main__":
    main_app()
    # app.run() # Comentado conforme instruções de deploy Vercel
