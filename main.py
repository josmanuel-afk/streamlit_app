import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(
    page_title="Explorador de la Pokédex Enriquecida",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data(file_path):
    """Carga y realiza el preprocesamiento inicial de los datos."""
    df = pd.read_csv(file_path)

    all_types = set()
    for types_str in df['Tipo'].dropna():
        for t in types_str.split('/'):
            all_types.add(t.strip())
    
  
    country_map = {
        'Colombia': 'COL', 'Vietnam': 'VNM', 'Egipto': 'EGY', 'España': 'ESP', 
        'China': 'CHN', 'Francia': 'FRA', 'Alemania': 'DEU', 'Filipinas': 'PHL', 
        'Congo': 'COG', 'Costa Rica': 'CRI', 'México': 'MEX', 'EE. UU.': 'USA', 
        'Canadá': 'CAN', 'Japón': 'JPN', 'India': 'IND', 'Argentina': 'ARG',
        'Brasil': 'BRA', 'Perú': 'PER' 
    }
    df['ISO_Code'] = df['País'].map(country_map).fillna('N/A')

    return df, sorted(list(all_types))


try:
    df, unique_types = load_data("pokedex_enriquecida.csv")
except FileNotFoundError:
    st.error("Error: El archivo 'pokedex_enriquecida.csv' no se encontró. Asegúrate de haberlo cargado correctamente.")
    st.stop()
except Exception as e:
    st.error(f"Error al cargar o procesar los datos: {e}")
    st.stop()


st.sidebar.title("Controles de la Pokédex")

vista_seleccionada = st.sidebar.selectbox(
    "Selecciona el Dashboard:",
    ("Explorador de Combate", "Geografía Pokémon")
)

st.sidebar.markdown("---")
st.sidebar.subheader("Filtros Globales de Pokémon")

paises = ['Todos'] + sorted(df['País'].unique().tolist())
pais_seleccionado = st.sidebar.multiselect(
    "Filtro por País",
    paises,
    default=['Todos']
)

tipos_seleccionados = st.sidebar.multiselect(
    "Filtro por Tipo",
    unique_types,
    default=[]
)

min_total, max_total = int(df['Total'].min()), int(df['Total'].max())
rango_total = st.sidebar.slider(
    "Rango de Estadísticas Totales (Total)",
    min_total,
    max_total,
    (min_total, max_total)
)

df_filtered = df.copy()

if 'Todos' not in pais_seleccionado:
    df_filtered = df_filtered[df_filtered['País'].isin(pais_seleccionado)]

if tipos_seleccionados:
    df_filtered = df_filtered[
        df_filtered['Tipo'].apply(
            lambda x: any(t in x.split('/') for t in tipos_seleccionados)
        )
    ]

df_filtered = df_filtered[
    (df_filtered['Total'] >= rango_total[0]) &
    (df_filtered['Total'] <= rango_total[1])
]

if df_filtered.empty:
    st.warning("No hay Pokémon que coincidan con los filtros seleccionados. Por favor, ajusta los parámetros.")
    st.stop()

if vista_seleccionada == "Explorador de Combate":
    st.title("🛡️ Explorador de Combate Pokémon")
    st.markdown("Análisis de las capacidades de batalla de los Pokémon filtrados.")

    st.header("Métricas Clave de Combate")
    
    max_total = df_filtered.loc[df_filtered['Total'].idxmax()]
    max_ataque = df_filtered.loc[df_filtered['Ataque'].idxmax()]
    max_velocidad = df_filtered.loc[df_filtered['Velocidad'].idxmax()]

    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Pokémon Más Fuerte (Total)", 
            value=f"{max_total['Nombre']} ({max_total['Total']})"
        )
    with col2:
        st.metric(
            label="Máximo Atacante (Ataque)", 
            value=f"{max_ataque['Nombre']} ({max_ataque['Ataque']})"
        )
    with col3:
        st.metric(
            label="Más Rápido (Velocidad)", 
            value=f"{max_velocidad['Nombre']} ({max_velocidad['Velocidad']})"
        )
    with col4:
        st.metric(
            label="Total Promedio de Stats",
            value=f"{df_filtered['Total'].mean():.2f}"
        )
    
    st.markdown("---")

    st.header("Ataque vs. Defensa (Dispersión)")
    fig_scatter = px.scatter(
        df_filtered,
        x='Ataque',
        y='Defensa',
        size='Total',
        color='Tipo',
        hover_data=['Nombre', 'País'],
        title='Relación entre Ataque y Defensa (Tamaño = Total Stats)'
    )
    fig_scatter.update_layout(xaxis_title="Puntos de Ataque", yaxis_title="Puntos de Defensa")
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("---")

    st.header("Distribución de Puntos de Salud (HP)")
    fig_hist = px.histogram(
        df_filtered,
        x='HP',
        nbins=20,
        color_discrete_sequence=['#FF4B4B'],
        title='Frecuencia de Puntos de Salud (HP)'
    )
    fig_hist.update_layout(xaxis_title="Puntos de Salud (HP)", yaxis_title="Número de Pokémon")
    st.plotly_chart(fig_hist, use_container_width=True)
    
    st.markdown("---")
    
    st.header("Tabla de Datos Filtrada")
    st.dataframe(
        df_filtered.drop(columns=['ISO_Code']), 
        use_container_width=True, 
        column_order=['ID', 'Nombre', 'Tipo', 'Total', 'HP', 'Ataque', 'Defensa', 'Sp. Atk', 'Sp. Def', 'Velocidad', 'País']
    )


elif vista_seleccionada == "Geografía Pokémon":
    st.title("🌍 Geografía Pokémon")
    st.markdown("Análisis de la distribución de poder y tipos por ubicación geográfica.")

    st.header("Fuerza Pokémon Promedio por País")
    
    df_geo_summary = df.groupby(['País', 'ISO_Code'])['Total'].mean().reset_index()
    df_geo_summary.columns = ['País', 'ISO_Code', 'Total Promedio']

    fig_map = px.choropleth(
        df_geo_summary,
        locations='ISO_Code',
        color='Total Promedio',
        hover_name='País',
        locationmode='ISO-3', 
        color_continuous_scale=px.colors.sequential.Plasma,
        title='Mapa Mundial de la Fuerza Pokémon Promedio (Total Promedio)'
    )
    fig_map.update_geos(
        showcoastlines=True, 
        coastlinecolor="Black", 
        showland=True, 
        landcolor="lightgray",
        showcountries=True
    )
    fig_map.update_layout(
        coloraxis_colorbar=dict(title='Total Promedio')
    )
    st.plotly_chart(fig_map, use_container_width=True)
    
    st.markdown("---")

    st.header("Análisis Detallado por País")
    
    country_for_detail = st.selectbox(
        "Selecciona un País para el Análisis Detallado:",
        sorted(df['País'].unique().tolist()),
        index=0 #
    )

    df_country = df[df['País'] == country_for_detail]
    
    col_geo1, col_geo2 = st.columns(2)
    
    with col_geo1:
        st.subheader(f"Distribución de Tipos en {country_for_detail}")
        
        type_counts = {}
        for types_str in df_country['Tipo'].dropna():
            for t in types_str.split('/'):
                t_stripped = t.strip()
                type_counts[t_stripped] = type_counts.get(t_stripped, 0) + 1
        
        df_types = pd.DataFrame(list(type_counts.items()), columns=['Tipo', 'Conteo'])

        if not df_types.empty:
            fig_types = px.pie(
                df_types, 
                values='Conteo', 
                names='Tipo', 
                title=f'Tipos Dominantes en {country_for_detail}',
                hole=.3
            )
            st.plotly_chart(fig_types, use_container_width=True)
        else:
            st.info(f"No hay datos de Tipos para {country_for_detail}.")


    with col_geo2:
        st.subheader(f"Top 10 Pokémon por Stats (Total) en {country_for_detail}")
        
        df_top_pokemon = df_country.sort_values(by='Total', ascending=False).head(10)
        
        fig_top = px.bar(
            df_top_pokemon,
            x='Total',
            y='Nombre',
            color='Tipo',
            orientation='h',
            title=f'Los 10 Pokémon Más Fuertes en {country_for_detail}',
            height=400
        )
        fig_top.update_layout(
            yaxis={'categoryorder':'total ascending'},
            xaxis_title="Total Stats",
            yaxis_title=""
        )
        st.plotly_chart(fig_top, use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.caption("Aplicación creada con Streamlit y Plotly.")