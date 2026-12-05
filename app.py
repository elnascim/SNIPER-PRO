# streamlit_app.py - SNIPER-PRO / APP PADRÕES - VERSÃO COMPLETA
# Estudo estatístico de resultados históricos. Não garante acerto.
import streamlit as st
from collections import Counter, defaultdict
from datetime import datetime

st.set_page_config(page_title="SNIPER-PRO", page_icon="🎯", layout="centered")
st.title("🎯 SNIPER-PRO")
st.caption("Puxadas, grupos, milhares, centenas, dezenas, linhas, cruzado entre bancas")

BANCAS = ["FEDERAL","NACIONAL","LOOK","SP","RIO","BOA_SORTE","MALUQUINHA_RIO","LOTEP","LOTECE","CAPITAL","BAHIA","BAHIA_MALUCA"]
GRUPOS = {1:"Avestruz",2:"Águia",3:"Burro",4:"Borboleta",5:"Cachorro",6:"Cabra",7:"Carneiro",8:"Camelo",9:"Cobra",10:"Coelho",11:"Cavalo",12:"Elefante",13:"Galo",14:"Gato",15:"Jacaré",16:"Leão",17:"Macaco",18:"Porco",19:"Pavão",20:"Peru",21:"Touro",22:"Tigre",23:"Urso",24:"Veado",25:"Vaca"}

def milhar_para_grupo(milhar: str):
    dezena = int(milhar[-2:])
    if dezena == 0: dezena = 100
    return (dezena - 1) // 4 + 1
def milhar_para_centena(m): return m[-3:]
def milhar_para_dezena(m): return m[-2:]
def distancia_visual(m1,m2): return sum(1 for a,b in zip(m1,m2) if a!=b)

if "resultados" not in st.session_state:
    st.session_state.resultados = []
    # Exemplos iniciais
    st.session_state.resultados = [
        {"banca":"NACIONAL","horario":"10h","data":"exemplo","premios":["0386","1234","5678","9012","3456"]},
        {"banca":"LOOK","horario":"11h","data":"exemplo","premios":["0336","7890","2345","6789","0123"]},
        {"banca":"NACIONAL","horario":"12h","data":"exemplo","premios":["0346","4567","8901","2345","6789"]},
    ]

st.divider()
st.subheader("1. Abastecer - Manual")
banca = st.selectbox("Banca", BANCAS)
horario = st.text_input("Horário", value="14h")
premios_txt = st.text_input("Prêmios separados por vírgula", placeholder="Ex: 0386,1234,5678,9012,3456")
if st.button("Abastecer"):
    premios = [p.strip().zfill(4) for p in premios_txt.split(",") if p.strip()!=""]
    if len(premios) >= 1:
        st.session_state.resultados.append({"banca":banca,"horario":horario,"data":datetime.now().isoformat(),"premios":premios})
        st.success(f"Abastecido! Total: {len(st.session_state.resultados)} sorteios")
    else:
        st.error("Digite pelo menos 1 milhar")

st.divider()
st.subheader("2. Análise")
banca_analise = st.selectbox("Analisar banca", ["TODAS"] + BANCAS)
ultimos = st.slider("Últimos sorteios", 10, 500, 100)
alvo = st.text_input("Milhar alvo para puxada / cruzado", value="0386").zfill(4)

filtrados = [r for r in st.session_state.resultados if banca_analise=="TODAS" or r["banca"]==banca_analise][-ultimos:]

if filtrados:
    milhares, centenas, dezenas, grupos = [],[],[],[]
    for r in filtrados:
        for p in r["premios"]:
            milhares.append(p); centenas.append(milhar_para_centena(p)); dezenas.append(milhar_para_dezena(p)); grupos.append(milhar_para_grupo(p))
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Milhares viciados**")
        for m,c in Counter(milhares).most_common(5): st.write(f"{m} - {c}x")
        st.write("**Grupos viciados**")
        for g,c in Counter(grupos).most_common(5): st.write(f"{g} {GRUPOS[g]} - {c}x")
    with col2:
        st.write("**Centenas viciadas**")
        for m,c in Counter(centenas).most_common(5): st.write(f"{m} - {c}x")
        st.write("**Dezenas viciadas**")
        for m,c in Counter(dezenas).most_common(5): st.write(f"{m} - {c}x")

    st.divider()
    st.subheader("3. Cruzado - O que vem depois do alvo?")
    proximos = []
    todos = st.session_state.resultados
    for i in range(len(todos)-1):
        if alvo in todos[i]["premios"]:
            proximos.extend(todos[i+1]["premios"])
    if proximos:
        for m,c in Counter(proximos).most_common(10): st.write(f"{m} - {c}x - Visual dist: {distancia_visual(alvo,m)}")
    else:
        st.info("Ainda sem puxada registrada para esse milhar.")

    st.divider()
    st.subheader("4. Ranking - Vizinhos visuais + viciados")
    candidatos = set([m for m,_ in Counter(milhares).most_common(10)])
    for pos in range(4):
        for delta in [-2,-1,1,2]:
            lista = list(alvo); lista[pos]=str((int(lista[pos])+delta)%10); candidatos.add("".join(lista))
    ranking=[]
    for cand in candidatos:
        pontos=0; motivos=[]
        if distancia_visual(alvo,cand)==1:
            pontos+=20; motivos.append(f"Visual: só 1 dígito diferente de {alvo}")
        if cand in [m for m,_ in Counter(milhares).most_common(10)]:
            pontos+=15; motivos.append("Viciado")
        ranking.append({"milhar":cand,"grupo":milhar_para_grupo(cand),"nome":GRUPOS[milhar_para_grupo(cand)],"nota":min(100,pontos),"motivos":", ".join(motivos)})
    ranking=sorted(ranking,key=lambda x:x["nota"],reverse=True)[:10]
    for r in ranking:
        st.write(f"**{r['milhar']}** - Grupo {r['grupo']} {r['nome']} - Nota {r['nota']} - {r['motivos']}")
else:
    st.info("Sem resultados ainda. Abasteça acima.")

st.divider()
st.caption("SNIPER-PRO - Estudo estatístico. Cada sorteio é independente.")
