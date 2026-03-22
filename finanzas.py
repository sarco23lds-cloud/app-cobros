import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# 1. CONFIGURACIÓN DE LA BASE DE DATOS
def conectar():
    # Creamos la base de datos localmente
    conn = sqlite3.connect('contabilidad_negocio.db', check_same_thread=False)
    return conn

def crear_tablas():
    conn = conectar()
    c = conn.cursor()
    # Tabla única para registrar todo tipo de movimientos
    c.execute('''CREATE TABLE IF NOT EXISTS movimientos 
                 (id INTEGER PRIMARY KEY, tipo TEXT, concepto TEXT, monto REAL, fecha TEXT, mes TEXT)''')
    conn.commit()

crear_tablas()

# 2. DISEÑO DE LA APLICACIÓN
st.set_page_config(page_title="Mi Control de Ganancias", layout="wide")
st.title("💰 Control de Pagos y Ganancias")

# 3. FORMULARIO PARA REGISTRAR (Barra lateral)
st.sidebar.header("Nuevo Registro")
tipo = st.sidebar.selectbox("¿Qué vas a registrar?", ["Ingreso (Pago de cliente)", "Gasto (Pago que tú hiciste)"])
concepto = st.sidebar.text_input("Concepto (ej: Pago de Juan / Renta del local)")
monto = st.sidebar.number_input("Monto total $", min_value=0.0)
mes_actual = datetime.now().strftime('%B %Y')

if st.sidebar.button("Guardar en mi cuenta"):
    if concepto and monto > 0:
        conn = conectar()
        c = conn.cursor()
        c.execute("INSERT INTO movimientos (tipo, concepto, monto, fecha, mes) VALUES (?, ?, ?, ?, ?)",
                  (tipo, concepto, monto, datetime.now().strftime('%Y-%m-%d'), mes_actual))
        conn.commit()
        st.sidebar.success("✅ ¡Guardado correctamente!")
    else:
        st.sidebar.error("Por favor, llena el concepto y el monto.")

# 4. CÁLCULOS DE DINERO
conn = conectar()
# Leemos los datos guardados para el mes actual
df = pd.read_sql(f"SELECT * FROM movimientos WHERE mes = '{mes_actual}'", conn)

if not df.empty:
    total_ingresos = df[df['tipo'] == "Ingreso (Pago de cliente)"]['monto'].sum()
    total_gastos = df[df['tipo'] == "Gasto (Pago que tú hiciste)"]['monto'].sum()
    ganancia_real = total_ingresos - total_gastos

    # Mostramos los números grandes (Métricas)
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Ingresos", f"${total_ingresos:,.2f}")
    col2.metric("Total Gastos", f"-${total_gastos:,.2f}", delta_color="inverse")
    col3.metric("Ganancia Neta", f"${ganancia_real:,.2f}")

    st.divider()
    st.subheader(f"Lista detallada de: {mes_actual}")
    # Mostramos la tabla de lo que ha pasado en el mes
    st.dataframe(df[['tipo', 'concepto', 'monto', 'fecha']], use_container_width=True)
else:
    st.info("👋 ¡Bienvenido! Todavía no hay registros este mes. Usa la barra de la izquierda para empezar.")
