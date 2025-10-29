import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os
import time

# --- Configuración de la Página ---
st.set_page_config(layout="wide", page_title="Dashboard Ambiental IoT")

# --- Función de Carga y Limpieza de Datos ---
@st.cache_data
def load_data(filename="IoTProcessed_Data.csv"):
    """
    Carga y pre-procesa los datos del archivo CSV de IoT.
    """
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(script_dir, filename)
        if not os.path.exists(file_path):
            st.error(f"Error: No se pudo encontrar el archivo en la ruta esperada.")
            st.error(f"Ruta que se intentó revisar: {file_path}")
            st.info(f"Por favor, confirma que el archivo '{filename}' esté guardado en la misma carpeta que tu script de Python.")
            return None
    except NameError:
        st.warning("No se pudo determinar la ruta del script. Intentando cargar con ruta relativa.")
        file_path = filename
        if not os.path.exists(file_path):
            st.error(f"Error: No se encontró el archivo '{filename}' en la carpeta de trabajo actual.")
            return None

    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        st.error(f"Error al leer el archivo CSV en la ruta: {file_path}. Error: {e}")
        return None

    if 'tempreature' in df.columns:
        df = df.rename(columns={'tempreature': 'temperature'})
    else:
        if 'temperature' not in df.columns:
            st.error("No se encontró la columna 'tempreature' ni 'temperature'. Verifica el archivo.")
            return None
    
    try:
        df['date'] = pd.to_datetime(df['date'])
    except Exception as e:
        st.error(f"Error al convertir la columna 'date'. Verifica el formato. Error: {e}")
        return None
        
    df = df.set_index('date')
    df = df.sort_index()
    
    return df

# --- Carga de Datos ---
with st.spinner('Cargando y procesando datos del sensor...'):
    df = load_data()

if df is None:
    st.stop()

# --- Título del Dashboard ---
# TÍTULO MODIFICADO
st.title("🌡️ Dashboard de Monitoreo Ambiental (IoT)")
st.markdown(f"Análisis de los datos del sensor desde **{df.index.min().strftime('%Y-%m-%d %H:%M')}** hasta **{df.index.max().strftime('%Y-%m-%d %H:%M')}**.")

# ==============================================================================
# --- BARRA LATERAL (SIDEBAR) - FILTROS ---
# ==============================================================================
st.sidebar.header("Filtros de Visualización")

min_date = df.index.min().date()
max_date = df.index.max().date()

start_date = st.sidebar.date_input("Fecha de Inicio", 
                                   value=min_date, 
                                   min_value=min_date, 
                                   max_value=max_date)

end_date = st.sidebar.date_input("Fecha de Fin", 
                                 value=max_date, 
                                 min_value=start_date, 
                                 max_value=max_date)

start_datetime = pd.to_datetime(start_date)
end_datetime = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

# --- Filtrar el DataFrame ---
df_filtered = df[(df.index >= start_datetime) & (df.index <= end_datetime)]

if df_filtered.empty:
    st.warning("No hay datos disponibles para el rango de fechas seleccionado.")
    st.stop()

# ==============================================================================
# --- PÁGINA PRINCIPAL (MAIN) - DASHBOARD ---
# ==============================================================================

# --- Sección 1: Métricas Clave (KPIs) ---
# SECCIÓN MODIFICADA: Reducida a 3 métricas
st.header("Métricas Clave (Último Registro del Periodo)")

latest_data = df_filtered.iloc[-1]
# Reducido de 5 a 3 columnas
kpi1, kpi2, kpi3 = st.columns(3) 

kpi1.metric(
    label="🌡️ Temperatura",
    value=f"{latest_data['temperature']:.1f} °C"
)
kpi2.metric(
    label="💧 Humedad",
    value=f"{latest_data['humidity']:.0f} %"
)
fan_status = "🟢 ENCENDIDO" if latest_data['Fan_actuator_ON'] == 1 else "🔴 APAGADO"
kpi3.metric(
    label="🌬️ Ventilador",
    value=fan_status
)

st.markdown("---")

# --- Sección 2: Gráficos de Series Temporales ---
# SECCIÓN MODIFICADA: Eliminados los gráficos de NPK y Nivel de Agua
st.header("Análisis Ambiental a lo Largo del Tiempo")

st.subheader("Temperatura y Humedad")
# Gráfico ahora usa el ancho completo (ya no está dentro de 'with chart_col1:')
fig_temp_hum = px.line(df_filtered.reset_index(), 
                       x='date', 
                       y=['temperature', 'humidity'], 
                       title="Evolución de Temperatura y Humedad",
                       labels={'value': 'Valor', 'variable': 'Sensor', 'date': 'Fecha'})
st.plotly_chart(fig_temp_hum, use_container_width=True)

st.markdown("---")

# --- Sección 3: Análisis de Actuadores y Correlaciones ---
# SECCIÓN MODIFICADA: Enfocada solo en ambiente
st.header("Análisis de Actuadores y Correlaciones Ambientales")

col_act, col_corr = st.columns(2)
# Lista de sensores reducida
env_sensor_cols = ['temperature', 'humidity']

with col_act:
    st.subheader("Tiempo de Actividad del Ventilador")
    # Cálculo solo para el ventilador
    fan_on_pct = (df_filtered['Fan_actuator_ON'].mean() * 100)
    
    # Mostrado como una métrica en lugar de un gráfico de barras
    st.metric(label="% de Tiempo ENCENDIDO", value=f"{fan_on_pct:.1f} %")
    
    st.progress(int(fan_on_pct))
    

with col_corr:
    st.subheader("Correlación (Temp vs Humedad)")
    # Matriz de correlación solo para los sensores ambientales
    corr_matrix = df_filtered[env_sensor_cols].corr()
    
    fig_heatmap = px.imshow(corr_matrix, 
                            text_auto=True,
                            aspect="auto",
                            title="Mapa de Calor de Correlaciones",
                            color_continuous_scale='RdYlGn')
    st.plotly_chart(fig_heatmap, use_container_width=True)

# --- Sección 4: Simulación de Flujo de Datos en Tiempo Real ---
# SECCIÓN MODIFICADA: Opciones de simulación reducidas
st.markdown("---")
st.header("📡 Simulación de Flujo de Datos en Tiempo Real")
st.markdown("Utiliza los datos filtrados para simular la recepción de datos ambientales.")

# Opciones reducidas solo a sensores ambientales
selected_metric = st.selectbox(
    "Selecciona la métrica a simular",
    options=env_sensor_cols, # Usa la nueva lista de sensores
    key="sim_metric"
)

simulation_speed = st.slider(
    "Velocidad de simulación (segundos por dato)", 
    min_value=0.0, 
    max_value=0.5, 
    value=0.05,
    step=0.01,
    key="sim_speed"
)

if st.button("Iniciar Simulación 🚀", key="start_sim"):
    
    chart_placeholder = st.empty()
    df_sim = df_filtered.reset_index()
    
    st.info(f"Iniciando simulación para '{selected_metric}' con {len(df_sim)} puntos...")
    
    for i in range(1, len(df_sim) + 1):
        df_subset = df_sim.iloc[:i]
        fig_sim = px.line(
            df_subset, 
            x='date', 
            y=selected_metric,
            title=f"Simulación de {selected_metric} (Dato {i}/{len(df_sim)})"
        )
        chart_placeholder.plotly_chart(fig_sim, use_container_width=True)
        time.sleep(simulation_speed)
        
    st.success("Simulación completada.")

# --- Sección 5: Vista de Datos Crudos ---
st.markdown("---")
with st.expander("Ver Datos Crudos Filtrados"):
    st.dataframe(df_filtered)