import streamlit as st
import pandas as pd

# 1. CARGA DE BASES DE DATOS (Tus archivos de Excel/CSV)
df_turnos = pd.read_csv('bd_maestra.xlsx - bd_turnos.csv')
df_operadores = pd.read_csv('bd_maestra.xlsx - bd_operador.csv')

st.set_page_config(page_title="Programación Fitosanitaria", layout="wide")

# Título principal de la App
st.title("🚜 Generador de Programación Diaria")

# --- SECCIÓN 1: CONFIGURACIÓN DEL HORARIO ---
# Aquí agregamos la opción que pediste para diferenciar Día y Noche
horario = st.sidebar.radio("Seleccione Horario de Trabajo", ["NOCHE", "DÍA"])
fecha = st.sidebar.date_input("Fecha de Aplicación")

# --- SECCIÓN 2: ENTRADA DE DATOS DEL CUADERNO ---
st.subheader(f"📝 Registro para Turno {horario}")

col1, col2 = st.columns(2)
with col1:
    turno_sel = st.selectbox("Lote / Turno", df_turnos['Turno'].unique())
    # Buscamos los datos fijos del turno seleccionado
    datos_t = df_turnos[df_turnos['Turno'] == turno_sel].iloc[0]
    
    tanques = st.number_input("Número de Tanques (Cuaderno)", min_value=0.1, value=4.2)

with col2:
    modo = st.radio("Tipo de Aplicación", ["Área Completa", "Desmanche (Surcos)"])
    operador_sel = st.selectbox("Operador Responsable", df_operadores['Nombre'].unique())

# --- SECCIÓN 3: LÓGICA DE CÁLCULO DE ÁREA Y VOLUMEN ---
factor_s = datos_t['Factor'] # Detecta automáticamente si es 34 o 40 surcos/ha
if modo == "Área Completa":
    area_final = datos_t['Area_ha']
else:
    surcos_input = st.number_input("Cantidad de Surcos Aplicados", min_value=1, value=20)
    # Fórmula de desmanche: Surcos / Factor del sector
    area_final = round(surcos_input / factor_s, 2)

# Fórmula: (Tanques * 2000 litros) / Área aplicada
volumen_ha = round((tanques * 2000) / area_final, 2)

# --- SECCIÓN 4: CÁLCULO DE PRODUCTOS ---
with st.expander("🧪 Detalle de Productos (Cuaderno)"):
    prod_nom = st.text_input("Nombre del Producto", value="ABSOLUTE")
    prod_total = st.number_input("Cantidad Total (L/Kg)", value=2.64)
    # Dosis por cilindro: Total / (Tanques * 10)
    dosis_cil = round(prod_total / (tanques * 10), 3)

# --- SECCIÓN 5: GENERACIÓN DE LA TABLA ESTILO EXCEL ---
# Usamos HTML/CSS para que la tabla se vea IGUAL a tu plantilla de Excel
st.markdown("---")
st.subheader("🖼️ Vista Previa del Reporte (Captura para WhatsApp)")

# Definimos el estilo visual (Colores del Excel)
header_color = "#002060" # Azul oscuro del Excel
row_color = "#E2EFDA"    # Verde claro del Excel

html_table = f"""
<div style="background-color: white; padding: 10px; border-radius: 5px;">
    <h3 style="text-align: center; color: black; margin-bottom: 0;">
        APLICACIÓN FITOSANITARIO TURNO {horario} {fecha.strftime('%d/%m/%y')}
    </h3>
    <table style="width:100%; border-collapse: collapse; margin-top: 10px; font-family: Arial;">
        <tr style="background-color: {header_color}; color: white; text-align: center; font-size: 12px;">
            <th style="border: 1px solid black;">MÁQUINA</th>
            <th style="border: 1px solid black;">TURNO</th>
            <th style="border: 1px solid black;">PRODUCTOS</th>
            <th style="border: 1px solid black;">DOSIS/CIL</th>
            <th style="border: 1px solid black;">VOLUMEN</th>
            <th style="border: 1px solid black;">ÁREA</th>
            <th style="border: 1px solid black;">PERSONAL</th>
        </tr>
        <tr style="background-color: {row_color}; color: black; text-align: center; font-size: 13px;">
            <td style="border: 1px solid black; padding: 10px;">{datos_t['Maquina_Asignada']}</td>
            <td style="border: 1px solid black;">{turno_sel}</td>
            <td style="border: 1px solid black;">{prod_nom}</td>
            <td style="border: 1px solid black;">{dosis_cil}</td>
            <td style="border: 1px solid black;">{volumen_ha}</td>
            <td style="border: 1px solid black;">{area_final}</td>
            <td style="border: 1px solid black;">{operador_sel}</td>
        </tr>
    </table>
</div>
"""

st.markdown(html_table, unsafe_content_allowed=True)
st.write("📌 *Instrucciones: Toma una captura a la tabla de arriba y envíala al grupo.*")