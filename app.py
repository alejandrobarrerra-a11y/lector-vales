import streamlit as st
import google.generativeai as genai
import pandas as pd
import PIL.Image
import io

# Configuración de la página
st.set_page_config(page_title="Lector de Vales Atacama Kozan", layout="wide")
st.title("🚀 Extractor de Vales de Consumo")

# Aquí pediremos la API Key en la barra lateral para mayor seguridad
with st.sidebar:
    st.header("Configuración")
    api_key = st.text_input("Ingresa tu Gemini API Key:", type="password")
    if api_key:
        genai.configure(api_key=api_key)

st.write("Sube las fotos de tus vales y generaré un solo Excel con toda la información.")

# Subida de archivos
uploaded_files = st.file_uploader("Cargar fotos de vales (puedes subir varias)", type=['jpg', 'png', 'jpeg'], accept_multiple_files=True)

if uploaded_files and api_key:
    model = genai.GenerativeModel('gemini-1.5-flash')
    all_data = []

    if st.button("Procesar todos los vales"):
        for uploaded_file in uploaded_files:
            with st.spinner(f"Analizando {uploaded_file.name}..."):
                img = PIL.Image.open(uploaded_file)
                prompt = """
                Analiza este Vale de Consumo de Atacama Kozan. 
                Extrae: Fecha, Folio, Centro_Costo y la tabla de materiales.
                Devuelve SOLO un CSV con columnas: FECHA, FOLIO, CENTRO_COSTO, DESCRIPCION, UM, SOLICITA, DESPACHA.
                Repite los datos de cabecera en cada fila. No incluyas texto extra ni marcas ```.
                """
                response = model.generate_content([prompt, img], generation_config={"temperature": 0})
                
                try:
                    df_temp = pd.read_csv(io.StringIO(response.text.strip().replace('```csv', '').replace('```', '')))
                    all_data.append(df_temp)
                except:
                    st.error(f"No se pudo leer correctamente el archivo {uploaded_file.name}")

        if all_data:
            df_final = pd.concat(all_data, ignore_index=True)
            st.success("¡Procesamiento completo!")
            
            # Mostrar tabla editable
            st.subheader("Datos Extraídos (puedes revisarlos aquí):")
            edited_df = st.data_editor(df_final) # ¡Esto te permite corregir errores antes de bajar el Excel!

            # Botón para descargar Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                edited_df.to_excel(writer, index=False, sheet_name='Vales')
            
            st.download_button(
                label="📥 Descargar Excel Consolidado",
                data=output.getvalue(),
                file_name="consolidado_vales_diario.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
else:
    if not api_key:
        st.warning("Por favor, ingresa tu API Key en la barra lateral para comenzar.")
