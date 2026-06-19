import streamlit as st
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

# Configuración del título de la aplicación web
st.title("📺 Optimizador de Transmisión - TeleMundo Red")
st.markdown("Ajusta los recursos disponibles para calcular la programación óptima de canales.")

# --- PANEL LATERAL: CONTROLES INTERACTIVOS ---
st.sidebar.header("🎛️ Restricciones del Sistema")

# Controles deslizantes (sliders) para que el usuario cambie los límites en tiempo real
limite_banda = st.sidebar.slider("Límite de Ancho de Banda (Mbps)", min_value=100, max_value=600, value=350, step=10)
limite_energia = st.sidebar.slider("Cuota de Gasto Energético (Unidades)", min_value=100, max_value=800, value=450, step=10)
limite_tiempo = st.sidebar.slider("Tiempo Combinado Canales 1, 2 y 3 (Horas)", min_value=10, max_value=72, value=40, step=1)

# --- CONFIGURACIÓN DEL MODELO MATEMÁTICO ---
# Coeficientes de la función objetivo (negativos para maximizar)
c = [-1200, -800, -2000, -700, -400]

# Matriz de restricciones
A = [
    [12,  6, 25,  8,  5],  # Ancho de banda
    [15,  8, 25, 10,  6],  # Energía
    [ 1,  1,  1,  0,  0]   # Tiempo combinado
]

# Límites usando las variables de los sliders del usuario
bl = [-np.inf, -np.inf, -np.inf]
bu = [limite_banda, limite_energia, limite_tiempo]

constraints = LinearConstraint(A, bl, bu)

# Límites individuales por canal
limite_inferior = [0, 0, 0, 0, 0]
limite_superior = [24, 24, 24, 14, 12]
bounds = Bounds(limite_inferior, limite_superior)

# Forzar números enteros
integrality = [1, 1, 1, 1, 1]

# --- EJECUCIÓN Y DESPLIEGUE EN LA APP ---
if st.button("🚀 Calcular Programación Óptima"):
    res = milp(c=c, constraints=constraints, bounds=bounds, integrality=integrality)
    
    if res.success:
        st.success(f"### 💰 Beneficio Máximo Total: ${-res.fun:,.2f} USD al día")
        
        # Mostrar resultados en columnas bonitas
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1: st.metric("Canal 1", f"{int(res.x[0])} h")
        with col2: st.metric("Canal 2", f"{int(res.x[1])} h")
        with col3: st.metric("Canal 3", f"{int(res.x[2])} h")
        with col4: st.metric("Canal 4", f"{int(res.x[3])} h")
        with col5: st.metric("Canal 5", f"{int(res.x[4])} h")
    else:
        st.error("❌ No se encontró una solución viable con los límites seleccionados.")
