
import streamlit as st
import pandas as pd
import plotly.express as px

from api_client import (
    consultar_api,
    enviar_api,
    actualizar_api
)


# =====================================================
# 1. CONFIGURACION GENERAL
# =====================================================

st.set_page_config(
    page_title="Chiapa Inteligente",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

CATEGORIAS = [
    "Agua potable",
    "Alumbrado público",
    "Residuos sólidos",
    "Infraestructura vial",
    "Drenaje",
    "Espacios públicos"
]

PRIORIDADES = [
    "Alta",
    "Media",
    "Baja"
]

ESTADOS = [
    "Pendiente",
    "En revisión",
    "En proceso",
    "Atendida",
    "Cerrada"
]

COLORES_PRIORIDAD = {
    "Alta": "#DC2626",
    "Media": "#EAB308",
    "Baja": "#16A34A"
}


# =====================================================
# 2. ESTILOS PERSONALIZADOS
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FC;
}

[data-testid="stSidebar"] {
    background-color: #E8EFF8;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE5F0;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 3px 10px rgba(20,50,90,0.05);
}

.encabezado {
    background: linear-gradient(
        120deg, #102A43, #2563EB
    );
    color: white;
    padding: 28px;
    border-radius: 15px;
    margin-bottom: 22px;
}

.encabezado h1 {
    color: white;
    font-size: 32px;
    margin: 0;
}

.encabezado p {
    color: #E0EAFF;
    margin-top: 8px;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

div[data-testid="stDataFrame"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. MENU LATERAL
# =====================================================

with st.sidebar:

    st.title("🏛️ Chiapa Inteligente")

    st.caption("San José Chiapa, Puebla")

    st.divider()

    pagina = st.radio(
        "MENÚ PRINCIPAL",
        [
            "📊 Dashboard",
            "📝 Registrar queja",
            "📋 Gestión de quejas",
            "🕒 Historial",
            "🧠 Machine Learning",
            "ℹ️ Acerca del sistema"
        ]
    )

    st.divider()

    salud = consultar_api("/health")

    if salud and salud.get("status") == "ok":

        st.success("Servidor conectado")

        st.caption(
            f"Modelo: {salud['version_modelo']}"
        )

    else:

        st.error("Servidor no disponible")

    st.divider()

    st.caption("Proyecto académico 2026")

    st.caption("AWS EC2 · FastAPI · PostgreSQL")


# =====================================================
# 4. ENCABEZADO
# =====================================================

st.markdown("""
<div class="encabezado">
    <h1>Chiapa Inteligente</h1>
    <p>
        Sistema inteligente de clasificación y
        priorización de quejas ciudadanas
    </p>
</div>
""", unsafe_allow_html=True)

st.info(
    "Chiapa Inteligente es una plataforma que utiliza "
    "inteligencia artificial para clasificar, priorizar y "
    "gestionar quejas ciudadanas, facilitando su seguimiento "
    "y la toma de decisiones en San José Chiapa, Puebla.",
    icon="ℹ️"
)


# =====================================================
# 5. FUNCIONES AUXILIARES
# =====================================================

def cargar_quejas(parametros=None):

    filtros = dict(parametros or {})

    filtros["limite"] = 1000

    registros = []
    offset = 0

    while True:

        filtros["offset"] = offset

        datos = consultar_api(
            "/quejas",
            filtros
        )

        if datos is None:
            return None

        registros.extend(datos)

        if len(datos) < 1000:
            break

        offset += len(datos)

    return registros


def mostrar_tabla(datos):

    if not datos:

        st.info("No hay registros disponibles.")

        return

    df = pd.DataFrame(datos)

    columnas = {
        "id": "ID",
        "descripcion": "Descripción",
        "localidad": "Localidad",
        "categoria": "Categoría",
        "prioridad": "Prioridad",
        "estado_atencion": "Estado",
        "departamento": "Departamento sugerido",
        "revision_humana": "Revisión pendiente",
        "es_sintetico": "Registro de demostración",
        "fecha_registro": "Fecha"
    }

    seleccion = [
        c for c in columnas
        if c in df.columns
    ]

    st.dataframe(
        df[seleccion].rename(columns=columnas),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 6. DASHBOARD
# =====================================================

if pagina == "📊 Dashboard":

    st.header("Panel de atención ciudadana")

    estadisticas = consultar_api("/estadisticas")

    if estadisticas is not None:

        total = estadisticas["total_quejas"]

        altas = next(
            (
                p["total"]
                for p in estadisticas["por_prioridad"]
                if p["prioridad"] == "Alta"
            ),
            0
        )

        atendidas = sum(
            e["total"]
            for e in estadisticas["por_estado"]
            if e["estado"] in ["Atendida", "Cerrada"]
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total de quejas", total)

        c2.metric("Prioridad alta", altas)

        c3.metric(
            "Pendientes de revisión",
            estadisticas["pendientes_revision"]
        )

        c4.metric("Atendidas o cerradas", atendidas)

        st.caption(
            f"Registros de demostración: "
            f"{estadisticas['quejas_sinteticas']} | "
            f"Registros reales: "
            f"{estadisticas['quejas_reales']}"
        )

    st.divider()

    st.subheader("Filtros del dashboard")

    f1, f2, f3 = st.columns(3)

    categoria = f1.selectbox(
        "Categoría",
        ["Todas"] + CATEGORIAS
    )

    prioridad = f2.selectbox(
        "Prioridad",
        ["Todas"] + PRIORIDADES
    )

    estado = f3.selectbox(
        "Estado",
        ["Todos"] + ESTADOS
    )

    filtros = {}

    if categoria != "Todas":
        filtros["categoria"] = categoria

    if prioridad != "Todas":
        filtros["prioridad"] = prioridad

    if estado != "Todos":
        filtros["estado"] = estado

    datos = cargar_quejas(filtros)

    if datos:

        df = pd.DataFrame(datos)

        st.caption(
            f"Registros seleccionados: {len(df)}"
        )

        grafica1, grafica2 = st.columns(2)

        with grafica1:

            resumen = (
                df.groupby("categoria")
                .size()
                .reset_index(name="total")
            )

            fig = px.bar(
                resumen,
                x="total",
                y="categoria",
                orientation="h",
                color_discrete_sequence=["#2563EB"],
                title="Quejas por categoría",
                labels={
                    "total": "Cantidad",
                    "categoria": "Categoría"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with grafica2:

            resumen = (
                df.groupby("prioridad")
                .size()
                .reset_index(name="total")
            )

            fig = px.pie(
                resumen,
                names="prioridad",
                values="total",
                hole=0.55,
                color="prioridad",
                color_discrete_map=COLORES_PRIORIDAD,
                title="Distribución de prioridades"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        resumen = (
            df.groupby("estado_atencion")
            .size()
            .reset_index(name="total")
        )

        fig = px.bar(
            resumen,
            x="estado_atencion",
            y="total",
            color="estado_atencion",
            title="Estado de atención ciudadana",
            labels={
                "estado_atencion": "Estado",
                "total": "Cantidad"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Interpretación de resultados")

        principal = df["categoria"].value_counts().idxmax()

        cantidad = int(
            (df["categoria"] == principal).sum()
        )

        st.info(
            f"La categoría más frecuente en los registros "
            f"seleccionados es {principal}, con "
            f"{cantidad} queja(s). Estos resultados "
            f"describen únicamente los datos disponibles."
        )

        st.subheader("Registros de quejas")

        mostrar_tabla(datos)

        st.download_button(
            "Descargar registros filtrados",
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="quejas_chiapa.csv",
            mime="text/csv"
        )

    elif datos is not None:

        st.info(
            "No existen quejas con los filtros seleccionados."
        )


# =====================================================
# 7. REGISTRAR QUEJA
# =====================================================

elif pagina == "📝 Registrar queja":

    st.header("Registro inteligente de quejas")

    st.write(
        "Describe el problema para obtener una "
        "clasificación y prioridad sugeridas por IA."
    )

    st.caption(
        "No incluyas nombres, teléfonos, domicilios "
        "particulares ni otros datos personales."
    )

    descripcion = st.text_area(
        "Descripción de la queja",
        height=180,
        max_chars=2000,
        placeholder=(
            "Ejemplo: Existe una fuga de agua potable "
            "que está afectando a los vecinos."
        )
    )

    localidad = st.text_input(
        "Localidad",
        value="San José Chiapa",
        max_chars=150
    )

    if st.button(
        "🧠 Analizar con inteligencia artificial",
        type="primary"
    ):

        if len(descripcion.strip()) < 10:

            st.warning(
                "Escribe una descripción de al menos "
                "10 caracteres."
            )

        else:

            resultado = enviar_api(
                "/predecir",
                {"descripcion": descripcion}
            )

            if resultado:

                st.session_state["prediccion"] = resultado

                st.session_state["texto_analizado"] = (
                    descripcion
                )

    resultado = st.session_state.get("prediccion")

    if (
        resultado
        and st.session_state.get("texto_analizado")
        == descripcion
    ):

        st.divider()

        st.subheader("Resultado de la clasificación")

        c1, c2 = st.columns(2)

        c1.metric(
            "Categoría sugerida",
            resultado["categoria"]
        )

        c2.metric(
            "Prioridad sugerida",
            resultado["prioridad"]
        )

        st.write("Confianza estimada de categoría")

        st.progress(
            resultado["confianza_categoria"] / 100
        )

        st.caption(
            f"{resultado['confianza_categoria']:.2f}%"
        )

        st.write("Confianza estimada de prioridad")

        st.progress(
            resultado["confianza_prioridad"] / 100
        )

        st.caption(
            f"{resultado['confianza_prioridad']:.2f}%"
        )

        st.warning(
            "La clasificación es una sugerencia. "
            "Requiere revisión humana."
        )

        if st.button("Guardar queja de demostración"):

            registro = enviar_api(
                "/quejas",
                {
                    "descripcion": descripcion,
                    "localidad": localidad
                }
            )

            if registro:

                st.success(
                    f"Queja registrada correctamente. "
                    f"Folio: {registro['id']}"
                )

                st.session_state.pop(
                    "prediccion",
                    None
                )

                st.session_state.pop(
                    "texto_analizado",
                    None
                )


# =====================================================
# 8. GESTION DE QUEJAS
# =====================================================

elif pagina == "📋 Gestión de quejas":

    st.header("Gestión y seguimiento de quejas")

    datos = cargar_quejas()

    if datos:

        mostrar_tabla(datos)

        st.divider()

        st.subheader("Revisión humana")

        opciones = {
            q["id"]: (
                f"Folio {q['id']} - "
                f"{q['categoria']} - "
                f"{q['prioridad']}"
            )
            for q in datos
        }

        queja_id = st.selectbox(
            "Seleccionar queja",
            list(opciones),
            format_func=lambda x: opciones[x]
        )

        queja = consultar_api(
            f"/quejas/{queja_id}"
        )

        if queja:

            st.info(queja["descripcion"])

            with st.form(
                f"formulario_revision_{queja_id}"
            ):

                c1, c2, c3 = st.columns(3)

                categoria = c1.selectbox(
                    "Categoría",
                    CATEGORIAS,
                    index=CATEGORIAS.index(
                        queja["categoria"]
                    )
                )

                prioridad = c2.selectbox(
                    "Prioridad",
                    PRIORIDADES,
                    index=PRIORIDADES.index(
                        queja["prioridad"]
                    )
                )

                estado = c3.selectbox(
                    "Estado de atención",
                    ESTADOS,
                    index=ESTADOS.index(
                        queja["estado_atencion"]
                    )
                )

                responsable = st.text_input(
                    "Identificador del responsable",
                    max_chars=100
                )

                observaciones = st.text_area(
                    "Observaciones",
                    max_chars=1000
                )

                revision = st.checkbox(
                    "Confirmo que revisé la clasificación "
                    "y la prioridad de esta queja."
                )

                guardar = st.form_submit_button(
                    "Guardar actualización",
                    type="primary"
                )

                if guardar:

                    if not responsable.strip():

                        st.warning(
                            "Indica el identificador "
                            "del responsable."
                        )

                    elif not revision:

                        st.warning(
                            "Confirma la revisión humana."
                        )

                    else:

                        resultado = actualizar_api(
                            f"/quejas/{queja_id}",
                            {
                                "categoria": categoria,
                                "prioridad": prioridad,
                                "estado_atencion": estado,
                                "responsable": responsable,
                                "observaciones": observaciones,
                                "revision_confirmada": True
                            }
                        )

                        if resultado:

                            st.success(
                                "Queja actualizada correctamente."
                            )

                            st.write(
                                "Estado actual:",
                                resultado["estado_atencion"]
                            )

    elif datos is not None:

        st.info("No hay quejas registradas.")


# =====================================================
# 9. HISTORIAL
# =====================================================

elif pagina == "🕒 Historial":

    st.header("Historial y trazabilidad")

    datos = cargar_quejas()

    if datos:

        opciones = {
            q["id"]: (
                f"Folio {q['id']} - {q['categoria']}"
            )
            for q in datos
        }

        queja_id = st.selectbox(
            "Seleccionar folio",
            list(opciones),
            format_func=lambda x: opciones[x]
        )

        predicciones = consultar_api(
            f"/quejas/{queja_id}/predicciones"
        )

        atenciones = consultar_api(
            f"/quejas/{queja_id}/historial"
        )

        tab1, tab2 = st.tabs([
            "Predicciones de IA",
            "Historial de atención"
        ])

        with tab1:

            if predicciones:

                st.dataframe(
                    pd.DataFrame(predicciones),
                    use_container_width=True,
                    hide_index=True
                )

            elif predicciones is not None:

                st.info("Sin predicciones registradas.")

        with tab2:

            if atenciones:

                st.dataframe(
                    pd.DataFrame(atenciones),
                    use_container_width=True,
                    hide_index=True
                )

            elif atenciones is not None:

                st.info("Sin movimientos registrados.")


# =====================================================
# 10. MACHINE LEARNING
# =====================================================

elif pagina == "🧠 Machine Learning":

    st.header("Evaluación y versiones de modelos")

    modelos = consultar_api("/modelos")

    if modelos:

        for modelo in modelos:

            st.subheader(
                f"Versión {modelo['version']}"
            )

            st.write(
                "Origen de los datos:",
                modelo["origen_datos"]
            )

            st.write(
                "Registros de entrenamiento y evaluación:",
                modelo["numero_registros"]
            )

            st.write(
                "Estado:",
                "Activo" if modelo["activo"] else "Inactivo"
            )

            for titulo, clave in [
                ("Modelo de categoría", "metricas_categoria"),
                ("Modelo de prioridad", "metricas_prioridad")
            ]:

                st.subheader(titulo)

                metricas = modelo.get(clave) or {}

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Accuracy",
                    f"{metricas.get('accuracy', 0):.2%}"
                )

                c2.metric(
                    "Precisión macro",
                    f"{metricas.get('precision_macro', 0):.2%}"
                )

                c3.metric(
                    "Recall macro",
                    f"{metricas.get('recall_macro', 0):.2%}"
                )

                c4.metric(
                    "F1 macro",
                    f"{metricas.get('f1_macro', 0):.2%}"
                )

            st.info(modelo.get("observaciones", ""))

            st.divider()

    st.subheader("Metodología")

    st.markdown("""
    - Aprendizaje supervisado.
    - Representación de texto mediante TF-IDF.
    - Regresión logística y comparación con Naive Bayes.
    - Separación de entrenamiento y prueba por grupos.
    - Validación cruzada y ajuste de hiperparámetros.
    - Serialización de modelos mediante Joblib.
    - Almacenamiento de artefactos en AWS S3.
    """)

    st.warning(
        "Las métricas provisionales no demuestran "
        "rendimiento sobre quejas municipales reales."
    )


# =====================================================
# 11. ACERCA DEL SISTEMA
# =====================================================

elif pagina == "ℹ️ Acerca del sistema":

    st.header("Acerca de Chiapa Inteligente")

    st.subheader("Objetivo general")

    st.write(
        "Desarrollar una plataforma inteligente para "
        "clasificar y priorizar quejas ciudadanas "
        "de San José Chiapa, Puebla, mediante "
        "Machine Learning e infraestructura en la nube."
    )

    st.subheader("Arquitectura tecnológica")

    st.code(
        "Usuario\n"
        "   |\n"
        "Frontend Streamlit\n"
        "   |\n"
        "API REST FastAPI\n"
        "   |-------------------|\n"
        "PostgreSQL       Modelos ML\n"
        "                       |\n"
        "                     AWS S3\n"
        "\n"
        "Infraestructura: AWS EC2 Ubuntu",
        language="text"
    )

    st.subheader("Responsabilidad social")

    st.write(
        "El sistema busca contribuir a una atención "
        "ciudadana organizada, transparente y oportuna, "
        "sin sustituir las decisiones del personal "
        "responsable."
    )

    st.subheader("Innovación social")

    st.write(
        "Integra herramientas de inteligencia artificial "
        "para apoyar la clasificación de reportes "
        "ciudadanos y facilitar el análisis de necesidades "
        "de servicios públicos."
    )

    st.subheader("Gobernanza ética")

    st.markdown("""
    - Protección de datos personales.
    - Revisión humana de las predicciones.
    - Trazabilidad de decisiones.
    - Identificación del origen de los registros.
    - Evaluación y seguimiento de los modelos.
    - Transparencia sobre las limitaciones de la IA.
    """)

    st.info(
        "Prototipo académico. No constituye un canal "
        "oficial de atención del Ayuntamiento."
    )


# =====================================================
# 12. PIE DE PAGINA
# =====================================================

st.divider()

st.caption(
    "Chiapa Inteligente © 2026 | "
    "San José Chiapa, Puebla | "
    "Proyecto académico de Machine Learning"
)
