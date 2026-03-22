import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- CONFIGURACIÓN DE BASE DE DATOS ---
def conectar():
    conn = sqlite3.connect('contabilidad.db', check_same_thread=False)
    return conn

def crear_tablas():
    conn = conectar()
    c = conn.cursor()
    # Tabla para ingresos (pagos de clientes)
    c.execute('''CREATE TABLE IF NOT EXISTS ingresos 
                 (id INTEGER PRIMARY KEY, concepto TEXT, monto REAL, fecha TEXT, mes TEXT)''')
    # Tabla para gastos (luz, renta, materiales, etc.)
    c.execute('''CREATE TABLE IF NOT EXISTS gastos 
                 (id INTEGER PRIMARY KEY, concepto TEXT, monto REAL, fecha TEXT, mes TEXT)''')
    conn.commit()

crear_tablas()

# --- INTERFAZ ---
st.set_page_config(page_title="Control de Ganancias", layout="wide")
st.title("💰 Resumen de Ganancias y Caja")

# Sidebar para registrar movimientos rápidos
st.sidebar.header("Registrar Movimiento")
tipo = st.sidebar.selectbox("Tipo", ["Ingreso (Pago)", "Gasto"])
concepto = st.sidebar.text_input("Concepto (ej: Pago Juan / Renta)")
monto = st.sidebar.number_input("Monto $", min_value=0.0)
mes_actual = datetime.now().strftime('%B %Y')

if st.sidebar.button("Guardar Registro"):
    conn = conectar()
    c = conn.cursor()
    tabla = "ingresos" if tipo == "Ingreso (Pago)" else "gastos"
    c.execute(f"INSERT INTO {tabla} (concepto, monto, fecha, mes) VALUES (?, ?, ?, ?)",
              (concepto, monto, datetime.now().strftime('%Y-%m-%d'), mes_actual))
    conn.commit()
    st.sidebar.success("¡Guardado!")

# --- CÁLCULOS ---
conn = conectar()
df_ingresos = pd.read_sql(f"SELECT * FROM ingresos WHERE mes = '{mes_actual}'", conn)
df_gastos = pd.read_sql(f"SELECT * FROM gastos WHERE mes = '{mes_actual}'", conn)

total_ingresos = df_ingresos['monto'].sum()
total_gastos = df_gastos['monto'].sum()
ganancia_neta = total_ingresos - total_gastos

# --- DISEÑO DEL DASHBOARD ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Ingresos", f"${total_ingresos:,.2f}")
with col2:
    st.metric("Total Gastos", f"-${total_gastos:,.2f}", delta_color="inverse")
with col3:
    st.metric("Ganancia Neta", f"${ganancia_neta:,.2f}")

st.divider()

# Gráfica comparativa
if not df_ingresos.empty or not df_gastos.empty:
    st.subheader(f"Análisis de {mes_actual}")
    datos_grafica = pd.DataFrame({
        'Categoría': ['Ingresos', 'Gastos'],
        'Total': [total_ingresos, total_gastos]
    })
    st.bar_chart(data=datos_grafica, x='Categoría', y='Total')

    # Tablas de detalle
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**Detalle de Ingresos**")
        st.dataframe(df_ingresos[['concepto', 'monto', 'fecha']], use_container_width=True)
    with col_b:
        st.write("**Detalle de Gastos**")
        st.dataframe(df_gastos[['concepto', 'monto', 'fecha']], use_container_width=True)
else:
    st.info("Aún no hay movimientos registrados este mes.")
