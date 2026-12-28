"""
=============================================================
  EXPANDIR FRANQUIAS — Pipeline FINAL v2.0
  Random Forest + Matchmaking + LTV Real
=============================================================

COMO RODAR:
  1. Coloque este arquivo .py na mesma pasta que os .xltx
  2. pip install pandas openpyxl scikit-learn joblib
  3. python expandir_pipeline_FINAL.py

ARQUIVOS NECESSÁRIOS NA MESMA PASTA:
  - base_bruta_franquia_Clínica_da_Cidade_27_03__1_.xltx
  - 881_contatos_EXPANDIR_FRANQUIAS_SOLUÇÕES_DIVERSAS_SF.xltx

SAÍDA:
  - leads_scoring_FINAL.xlsx     → planilha ranqueada
  - modelo_rf_final.pkl          → modelo salvo
  - modelo_meta_final.json       → métricas para apresentação
=============================================================
"""

import os
import pandas as pd
import numpy as np
import re
import json
import joblib
import warnings
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import LabelEncoder

warnings.filterwarnings('ignore')

# =============================================================
# NOMES EXATOS DOS ARQUIVOS — ajuste aqui se necessário
# =============================================================
ARQUIVO_CDC  = "base bruta franquia Clínica da Cidade 27.03.xltx"
ARQUIVO_SOL  = "881 contatos EXPANDIR FRANQUIAS SOLUÇÕES DIVERSAS SF.xltx"

# Verifica se os arquivos existem antes de começar
for arq in [ARQUIVO_CDC, ARQUIVO_SOL]:
    if not os.path.exists(arq):
        print(f"\n❌ ERRO: Arquivo não encontrado → {arq}")
        print("   Certifique-se de que este script está na MESMA pasta que os arquivos .xltx")
        print("   Pasta atual:", os.getcwd())
        exit(1)

print("✅ Arquivos encontrados. Iniciando pipeline...\n")


# =============================================================
# BLOCO 0 — LTV REAL (extraído da planilha de formação de preço)
# =============================================================
# CDC — Fonte: aba "Página1", 1 unidade, faturamento médio R$100k/mês
#   Taxa de franquia: R$ 45.000 (entrada única)
#   Fee mensal:  2.5% × R$100k = R$ 2.500/mês
#   Mídia mensal:  2% × R$100k = R$ 2.000/mês
#   LTV 36m = 45.000 + (4.500 × 36) = R$ 207.000
#
# Cogni — valores ESTIMADOS (sem planilha equivalente disponível)

LTV_REAL = {
    'Clínica da Cidade': {
        'taxa_entrada':  45_000,
        'fee_mensal':     2_500,
        'midia_mensal':   2_000,
        'fat_medio':    100_000,
        'capital_min':  770_000,
        'capital_ideal': 900_000,
        'fonte': 'REAL — planilha Formação de Preço 2025, aba Página1',
    },
    'Cogni Academy': {
        'taxa_entrada':  25_000,
        'fee_mensal':     3_200,
        'midia_mensal':     800,
        'fat_medio':     40_000,
        'capital_min':   50_000,
        'capital_ideal': 150_000,
        'fonte': 'ESTIMADO — aguardando planilha real da Cogni',
    },
}

for nome, p in LTV_REAL.items():
    p['ltv_36m'] = p['taxa_entrada'] + (p['fee_mensal'] + p['midia_mensal']) * 36
    flag = "✅ REAL    " if "REAL" in p['fonte'] else "⚠️  ESTIMADO"
    print(f"{flag} LTV 36m {nome}: R${p['ltv_36m']:,.0f}")


# =============================================================
# BLOCO 1 — CARREGAR AS BASES
# =============================================================
print("\nCarregando bases...")

cdc = pd.read_excel(ARQUIVO_CDC, engine='openpyxl')
sol = pd.read_excel(ARQUIVO_SOL, engine='openpyxl')

print(f"  CDC (Clínica da Cidade): {len(cdc)} leads")
print(f"  Soluções/Cogni:          {len(sol)} leads")


# =============================================================
# BLOCO 2 — PADRONIZAR COLUNAS
# =============================================================
cdc_limpo = pd.DataFrame({
    'id':            cdc['ID'],
    'pipeline':      'CDC',
    'fase':          cdc['Fase'],
    'capital_texto': cdc['Faixas de Capital Disponível'],
    'estado':        cdc['Estado'],
    'tempo_abrir':   cdc['Em quanto tempo pretende abrir a sua franquia?'],
    'utm_source':    cdc['UTM Source'],
    'temperatura':   cdc['Temperatura'],
})

sol_limpo = pd.DataFrame({
    'id':            sol['ID'],
    'pipeline':      'Soluções',
    'fase':          sol['Fase'],
    'capital_texto': sol['Faixas de Capital Disponível (negócio)'],
    'estado':        sol['Estado (negócio)'],
    'tempo_abrir':   sol['Em quanto tempo pretende abrir a sua franquia? (negócio)'],
    'utm_source':    sol['UTM Source'],
    'temperatura':   sol['Temperatura'],
})

df = pd.concat([cdc_limpo, sol_limpo], ignore_index=True)
print(f"\nTotal unificado: {len(df)} leads")


# =============================================================
# BLOCO 3 — TARGET (o que o modelo aprende)
# =============================================================
# 1 = lead avançou no funil e não foi descartado
# 0 = lead foi perdido, descartado, ou ficou parado no início

FASES_POSITIVAS = [
    'REUNIÃO AGENDADA', 'REUNIÃO REALIZADA', 'REUNIÃO BP', 'REUNIÃO DRE',
    'ENVIO DE COF', 'WORKSHOP', 'SOLICITAÇÃO DE DOCUMENTOS',
    'PRÉ-QUALIFICADO', 'NEGÓCIOS FECHADOS', 'DECISÃO POR OUTRO INVESTIMENTO',
]

INDICADORES_PERDA = [
    'PERDIDO', 'DESCARTE', 'INACESSÍVEL', 'SEM FIT', 'SEM PERFIL',
    'NUNCA RESPONDEU', 'PAROU DE RESPONDER', 'DESENGAJAMENTO',
    'OBJEÇÃO', 'LEAD TESTE', 'DUPLICADO',
]

def definir_target(fase):
    fase_up = str(fase).upper()
    if any(p in fase_up for p in INDICADORES_PERDA):
        return 0
    if any(p in fase_up for p in FASES_POSITIVAS):
        return 1
    return 0

df['converteu'] = df['fase'].apply(definir_target)

total     = len(df)
positivos = int(df['converteu'].sum())
print(f"\nConvertidos (chegaram em fase avançada): {positivos} ({positivos/total:.1%})")
print(f"Não convertidos:                          {total - positivos} ({1 - positivos/total:.1%})")


# =============================================================
# BLOCO 4 — FEATURE ENGINEERING
# =============================================================

# Capital: extrai número do texto "R$ 770.000,00 (Setecentos...)"
def parse_capital(texto):
    texto = str(texto)
    if 'acima de 2' in texto.lower():
        return 2_500_000
    texto_num = texto.replace('.', '').replace(',', '.')
    for n in re.findall(r'\d+\.?\d*', texto_num):
        try:
            v = float(n)
            if 10_000 < v < 100_000_000:
                return v
        except:
            pass
    return np.nan

df['capital_num'] = df['capital_texto'].apply(parse_capital)
cap_mediana = df['capital_num'].median()
df['capital_num'] = df['capital_num'].fillna(cap_mediana)

# Tempo para abrir (urgência): 0 = urgente, 3 = distante
TEMPO_MAP = {
    '0 a 3 meses': 0, '3 a 6 meses': 1,
    '6 a 12 meses': 2, 'Acima de 1 ano': 3, 'acima de 1 ano': 3,
}
df['tempo_cod'] = df['tempo_abrir'].map(TEMPO_MAP).fillna(2)

# Temperatura: quente=2, morno=1, frio=0
def parse_temperatura(t):
    t = str(t).lower()
    if 'quente' in t: return 2
    if 'morno'  in t: return 1
    return 0

df['temp_cod'] = df['temperatura'].apply(parse_temperatura)

# Estado: normaliza variações ("São Paulo (SP)", "sp", "SP" → "SP")
def normalizar_estado(e):
    e_str = str(e)
    m = re.search(r'\(([A-Z]{2})\)', e_str.upper())
    if m:
        return m.group(1)
    e_low = e_str.strip().lower()
    MAPA = {
        'são paulo': 'SP', 'sao paulo': 'SP', 'sp': 'SP',
        'rio de janeiro': 'RJ', 'rj': 'RJ',
        'minas gerais': 'MG', 'mg': 'MG',
        'bahia': 'BA', 'ba': 'BA',
        'rio grande do sul': 'RS', 'rs': 'RS',
        'santa catarina': 'SC', 'sc': 'SC',
        'goiás': 'GO', 'go': 'GO',
        'paraná': 'PR', 'pr': 'PR',
        'espírito santo': 'ES', 'es': 'ES',
        'pará': 'PA', 'pa': 'PA',
        'ceará': 'CE', 'ce': 'CE',
        'pernambuco': 'PE', 'pe': 'PE',
        'piauí': 'PI', 'pi': 'PI',
        'na': 'NA',
    }
    return MAPA.get(e_low, e_str.upper()[:2] if len(e_str) >= 2 else 'XX')

df['estado_norm'] = df['estado'].apply(normalizar_estado)

# UTM Source: google / meta / outro
def normalizar_utm(u):
    u = str(u).lower()
    if 'google' in u: return 'google'
    if 'meta' in u or 'instagram' in u: return 'meta'
    return 'outro'

df['utm_norm'] = df['utm_source'].apply(normalizar_utm)

# Pipeline: CDC=1, Soluções=0
df['pipeline_cod'] = (df['pipeline'] == 'CDC').astype(int)

# Label encoding para estado e UTM
le_estado = LabelEncoder()
le_utm    = LabelEncoder()
df['estado_cod'] = le_estado.fit_transform(df['estado_norm'])
df['utm_cod']    = le_utm.fit_transform(df['utm_norm'])


# =============================================================
# BLOCO 5 — TREINAR O RANDOM FOREST
# =============================================================
FEATURES = ['capital_num', 'tempo_cod', 'temp_cod', 'estado_cod', 'utm_cod', 'pipeline_cod']

X = df[FEATURES]
y = df['converteu']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# class_weight='balanced' é essencial: só 7% dos leads converteram.
# Sem isso o modelo ignora os positivos e acerta sempre "não converte".
rf = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    min_samples_leaf=4,
    class_weight='balanced',
    random_state=42
)

print("\nTreinando Random Forest...")
rf.fit(X_train, y_train)

y_proba = rf.predict_proba(X_test)[:, 1]
y_pred  = rf.predict(X_test)
auc     = roc_auc_score(y_test, y_proba)

print(f"\n📊 AUC-ROC (teste): {auc:.3f}  |  1.0=perfeito  0.5=aleatório")
print("\nRelatório de classificação:")
print(classification_report(y_test, y_pred))

# Validação cruzada 5-fold — resultado mais confiável com ~1300 linhas
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_scores = cross_val_score(rf, X, y, cv=cv, scoring='roc_auc')
print(f"📊 Validação Cruzada 5-fold:")
print(f"   Scores: {[round(s, 3) for s in cv_scores]}")
print(f"   Média:  {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")

# Feature importance
fi = pd.Series(rf.feature_importances_, index=FEATURES).sort_values(ascending=False)
print("\n📊 O que mais influencia o score:")
for feat, peso in fi.items():
    print(f"   {feat:<15} {peso:.3f}  {'█' * int(peso * 40)}")


# =============================================================
# BLOCO 6 — SCORE 0-100 PARA TODOS OS LEADS
# =============================================================
df['score_rf'] = (rf.predict_proba(X)[:, 1] * 100).round(0).astype(int)

df['faixa_rf'] = pd.cut(
    df['score_rf'],
    bins=[0, 44, 69, 100],
    labels=['FRIO', 'MORNO', 'QUENTE']
)

print(f"\n📊 Distribuição de scores:")
print(df['faixa_rf'].value_counts().to_string())


# =============================================================
# BLOCO 7 — MATCHMAKING (lead × franquia)
# =============================================================
def encontrar_melhor_match(row):
    ordem = {'PERFEITO': 0, 'PARCIAL': 1, 'FORA': 2}
    melhor_marca = 'SEM MATCH'
    melhor_flag  = 'FORA'

    for nome, m in LTV_REAL.items():
        flag = 'PERFEITO'
        if row['capital_num'] < m['capital_min']:
            flag = 'FORA'
        elif row['capital_num'] < m['capital_ideal']:
            flag = 'PARCIAL'

        if ordem.get(flag, 2) < ordem.get(melhor_flag, 2):
            melhor_marca = nome
            melhor_flag  = flag

    return melhor_marca

df['melhor_match'] = df.apply(encontrar_melhor_match, axis=1)


# =============================================================
# BLOCO 8 — LTV E PRIORIDADE FINAL
# =============================================================
ltv_map = {nome: p['ltv_36m'] for nome, p in LTV_REAL.items()}
df['ltv_36m'] = df['melhor_match'].map(ltv_map).fillna(0)

# Prioridade = 70% score RF + 30% LTV normalizado
# Lead com score alto + LTV alto = mais valioso para a Expandir
ltv_max = df['ltv_36m'].max()
df['prioridade'] = (
    0.70 * (df['score_rf'] / 100) +
    0.30 * (df['ltv_36m'] / ltv_max)
) * 100


# =============================================================
# BLOCO 9 — EXPORTAR
# =============================================================
output = df[[
    'id', 'pipeline', 'fase', 'estado_norm', 'capital_num',
    'tempo_abrir', 'utm_norm', 'temperatura',
    'score_rf', 'faixa_rf', 'melhor_match', 'ltv_36m', 'prioridade'
]].copy()

output.columns = [
    'ID', 'Pipeline', 'Fase_Atual', 'Estado', 'Capital_R$',
    'Tempo_p_Abrir', 'UTM_Source', 'Temperatura',
    'Score_RF', 'Faixa', 'Melhor_Match', 'LTV_36m_R$', 'Prioridade'
]

output = output.sort_values('Prioridade', ascending=False)
output.to_excel('leads_scoring_FINAL.xlsx', index=False)
print(f"\n✅ Planilha salva: leads_scoring_FINAL.xlsx")

joblib.dump(rf, 'modelo_rf_final.pkl')
print("✅ Modelo salvo: modelo_rf_final.pkl")

meta = {
    'versao': 'FINAL',
    'features': FEATURES,
    'metricas': {
        'auc_teste': round(float(auc), 3),
        'cv_auc_media': round(float(cv_scores.mean()), 3),
        'cv_auc_std': round(float(cv_scores.std()), 3),
        'cv_scores': [round(float(s), 3) for s in cv_scores],
        'total_leads': total,
        'positivos': positivos,
        'taxa_conversao_pct': round(positivos / total * 100, 1),
    },
    'feature_importance': {k: round(float(v), 4) for k, v in fi.items()},
    'ltv': {nome: {'ltv_36m': p['ltv_36m'], 'fonte': p['fonte']} for nome, p in LTV_REAL.items()},
    'cap_mediana': float(cap_mediana),
    'le_estado_classes': list(le_estado.classes_),
    'le_utm_classes': list(le_utm.classes_),
}
with open('modelo_meta_final.json', 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("✅ Mapeamentos salvos: modelo_meta_final.json")

# Top 10
print("\n=== TOP 10 LEADS MAIS VALIOSOS ===")
cols = ['ID', 'Pipeline', 'Estado', 'Capital_R$', 'Score_RF', 'Faixa', 'Melhor_Match', 'LTV_36m_R$', 'Prioridade']
print(output[cols].head(10).to_string(index=False))

print(f"""
{'='*55}
RESUMO FINAL
{'='*55}
  Total de leads analisados : {total:,}
  🔴 QUENTE (score ≥ 70)    : {(output['Faixa']=='QUENTE').sum():,} leads
  🟡 MORNO  (45 a 69)       : {(output['Faixa']=='MORNO').sum():,} leads
  ⚪ FRIO   (< 45)          : {(output['Faixa']=='FRIO').sum():,} leads

  AUC-ROC (teste)           : {auc:.3f}
  AUC-ROC (5-fold média)    : {cv_scores.mean():.3f} ± {cv_scores.std():.3f}

  LTV CDC (dado REAL)       : R${LTV_REAL['Clínica da Cidade']['ltv_36m']:,.0f}
  LTV Cogni (ESTIMADO)      : R${LTV_REAL['Cogni Academy']['ltv_36m']:,.0f}
{'='*55}
""")
