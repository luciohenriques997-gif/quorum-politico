"""
Dashboard — Atividade legislativa por partido (Assembleia da República, XIII a XVII).

Como abrir (a partir da pasta do projeto):
    py -m streamlit run app.py

Este ficheiro só cria o menu com as páginas. As páginas estão na pasta paginas/
e o código partilhado em comum.py.
"""

import streamlit as st

st.set_page_config(page_title="Quórum Político", layout="wide")

menu = st.navigation([
    st.Page("paginas/painel.py", title="Painel", icon=":material/dashboard:", default=True),
    st.Page("paginas/estatisticas.py", title="Estatísticas", icon=":material/bar_chart:"),
    st.Page("paginas/programas.py", title="Programas eleitorais", icon=":material/menu_book:"),
    st.Page("paginas/quiz.py", title="Quiz OE2027", icon=":material/how_to_vote:"),
])
menu.run()
