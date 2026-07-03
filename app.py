import streamlit as st
import pandas as pd

st.set_page_config(page_title="Mundial de Clase", page_icon="🏆", layout="wide")
st.title("🏆 Fixture del Mundial de Clase")

# Inicializar estado para guardar los partidos si no existen
if 'partidos' not in st.session_state:
    st.session_state.partidos = pd.DataFrame({
        'Fase': ['Grupo A']*6 + ['Grupo B']*6,
        'Eq_1': ['Equipo 1', 'Equipo 1', 'Equipo 1', 'Equipo 2', 'Equipo 2', 'Equipo 3', 'Equipo 5', 'Equipo 5', 'Equipo 5', 'Equipo 6', 'Equipo 6', 'Equipo 7'],
        'Eq_2': ['Equipo 2', 'Equipo 3', 'Equipo 4', 'Equipo 3', 'Equipo 4', 'Equipo 4', 'Equipo 6', 'Equipo 7', 'Equipo 8', 'Equipo 7', 'Equipo 8', 'Equipo 8'],
        'Pts_Eq_1': [0]*12,
        'Pts_Eq_2': [0]*12
    })

col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("📝 Ingreso de Resultados")
    st.markdown("Edita los puntos del duelo de habilidad en vivo:")
    
    # Hacer la tabla editable para registrar resultados sobre la marcha
    st.session_state.partidos = st.data_editor(
        st.session_state.partidos, 
        hide_index=True,
        column_config={
            "Fase": st.column_config.TextColumn("Fase", disabled=True),
            "Eq_1": st.column_config.TextColumn("Local", disabled=True),
            "Eq_2": st.column_config.TextColumn("Visita", disabled=True),
            "Pts_Eq_1": st.column_config.NumberColumn("Pts Local", min_value=0),
            "Pts_Eq_2": st.column_config.NumberColumn("Pts Visita", min_value=0)
        }
    )

# Motor lógico para calcular posiciones
def calcular_posiciones(df_fase):
    resultados = []
    # Obtener los 4 equipos únicos de este grupo
    equipos = pd.concat([df_fase['Eq_1'], df_fase['Eq_2']]).unique()
    
    for eq in equipos:
        local = df_fase[df_fase['Eq_1'] == eq]
        visita = df_fase[df_fase['Eq_2'] == eq]
        
        # Puntos de torneo (3 por victoria, 1 por empate)
        pts = 0
        pts += (local['Pts_Eq_1'] > local['Pts_Eq_2']).sum() * 3
        pts += (local['Pts_Eq_1'] == local['Pts_Eq_2']).sum() * 1
        pts += (visita['Pts_Eq_2'] > visita['Pts_Eq_1']).sum() * 3
        pts += (visita['Pts_Eq_2'] == visita['Pts_Eq_1']).sum() * 1
        
        # Diferencia de puntos de habilidad
        p_favor = local['Pts_Eq_1'].sum() + visita['Pts_Eq_2'].sum()
        p_contra = local['Pts_Eq_2'].sum() + visita['Pts_Eq_1'].sum()
        
        resultados.append({
            'Equipo': eq,
            'PTS': pts,
            'DIF': p_favor - p_contra
        })
        
    return pd.DataFrame(resultados).sort_values(by=['PTS', 'DIF'], ascending=[False, False]).reset_index(drop=True)

with col2:
    st.subheader("📊 Tablas de Posiciones")
    df_a = calcular_posiciones(st.session_state.partidos[st.session_state.partidos['Fase'] == 'Grupo A'])
    df_b = calcular_posiciones(st.session_state.partidos[st.session_state.partidos['Fase'] == 'Grupo B'])
    
    c_a, c_b = st.columns(2)
    with c_a:
        st.markdown("**Grupo A**")
        st.dataframe(df_a, use_container_width=True, hide_index=True)
    with c_b:
        st.markdown("**Grupo B**")
        st.dataframe(df_b, use_container_width=True, hide_index=True)

st.divider()
st.subheader("⚔️ Semifinales (Cálculo Automático)")
st.markdown("Estas llaves se arman solas según quién lidera la tabla:")

s1, s2 = st.columns(2)
s1.success(f"**Semi 1:** {df_a.iloc[0]['Equipo']} (1° Grupo A) vs {df_b.iloc[1]['Equipo']} (2° Grupo B)")
s2.info(f"**Semi 2:** {df_b.iloc[0]['Equipo']} (1° Grupo B) vs {df_a.iloc[1]['Equipo']} (2° Grupo A)")