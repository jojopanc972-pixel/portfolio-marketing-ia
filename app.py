# ============================================================
#  Projet Streamlit — Johany Pancrate (Efrei Paris)
#  Bachelor Marketing Digital, Data & IA
#
#  Lancer l'application dans le terminal de VS Code :
#      python -m streamlit run app.py
#
#  Dans le même dossier que ce fichier :
#   - campagnes_marketing_digital.xlsx   (le jeu de données)
#   - logo_efrei.png                     (le logo de l'école)
#   - photo.jpg                          (ma photo — facultatif)
#   - .streamlit/config.toml             (les couleurs de la page — facultatif)
#
#  La page est organisée en 3 parties :
#   Partie 1 — Mon CV (portfolio)
#   Partie 2 — Mon dataset : dashboard, analyse de marché, stratégies,
#              IA (analyse rédigée par Claude + modèle de machine learning)
#   Partie 3 — Chatbot (LLM Claude) pour explorer mon profil et mon projet
#
#  IA : l'application utilise Claude, le LLM d'Anthropic.
#   - Avec une clé API (ANTHROPIC_API_KEY) : le chatbot et l'analyse sont faits par Claude.
#   - Sans clé : tout fonctionne quand même (chatbot par mots-clés + analyse automatique).
# ============================================================

# ------------------------------------------------------------
# 1) LES BIBLIOTHÈQUES
# ------------------------------------------------------------
import os                                       # pour vérifier si un fichier existe
import base64                                   # pour afficher la photo en rond
import re                                       # pour chercher des mots entiers (chatbot)
import unicodedata                              # pour enlever les accents (chatbot)
import streamlit as st                          # pour créer la page web
import pandas as pd                             # pour lire et manipuler le tableau
import plotly.express as px                     # graphiques Plotly
import altair as alt                            # graphiques Altair
import holoviews as hv                          # graphiques HoloViews
from bokeh.embed import file_html               # HoloViews dessine avec Bokeh -> on le transforme en page HTML
from bokeh.resources import INLINE                # INLINE = les fichiers de Bokeh sont mis DANS la page (marche même sans internet)
from bokeh.themes import built_in_themes        # pour le thème sombre des graphiques Bokeh
import streamlit.components.v1 as components    # pour afficher cette page HTML dans Streamlit

# Intelligence artificielle
from sklearn.ensemble import RandomForestRegressor         # le modèle de machine learning (forêt aléatoire)
from sklearn.model_selection import train_test_split       # pour séparer données d'entraînement / de test
from sklearn.metrics import r2_score, mean_absolute_error  # pour mesurer la qualité du modèle
try:
    import anthropic                            # la bibliothèque officielle pour parler à Claude (LLM)
except ImportError:                             # si elle n'est pas installée, l'appli marche quand même sans LLM
    anthropic = None

# On dit à HoloViews de dessiner ses graphiques avec Bokeh
hv.extension("bokeh")

# On se place dans le dossier de app.py : ainsi le fichier Excel et le logo sont toujours trouvés,
# même si l'application est lancée depuis un autre dossier
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Réglages de l'onglet du navigateur : titre, petite icône, et page en pleine largeur (wide)
# ⚠️ Cette ligne doit être la toute première commande Streamlit du fichier
st.set_page_config(page_title="Johany Pancrate — Marketing Digital", page_icon="📱", layout="wide")


# ------------------------------------------------------------
# 2) LE STYLE DE LA PAGE
# ------------------------------------------------------------
# Les couleurs sont écrites en code hexadécimal : # + 6 caractères (rouge, vert, bleu)
# On les range dans des variables pour pouvoir les réutiliser partout
BLEU_NUIT = "#13335A"     # le bleu de l'Efrei et de mon CV
BLEU_CLAIR = "#5B9BE6"    # un bleu plus lumineux, bien visible sur le fond sombre
ORANGE = "#F2A541"        # la couleur d'accent

# Chaque canal garde toujours la même couleur dans tous les graphiques
COULEURS_CANAL = {
    "Google Ads": "#5B9BE6", "Facebook": "#2F6DB5", "LinkedIn": "#A9C8F0",
    "Email": "#F2A541", "SEO": "#4CC38A", "Instagram": "#F0644A", "TikTok": "#C3CCD8",
}

# Un peu de CSS (le langage qui gère l'apparence d'une page web)
# st.markdown(..., unsafe_allow_html=True) permet d'injecter du HTML/CSS dans la page.
# Le CSS est entre <style> et </style>. Dedans, les commentaires s'écrivent /* ... */ (pas avec #).
# Principe du CSS : « sélecteur { propriété: valeur; } »
#   - .nom        -> vise les éléments qui ont la classe « nom » (ex : .carte-icone)
#   - [data-testid="stMetric"] -> vise un élément précis de Streamlit (ici les chiffres clés)
#   - :hover      -> le style quand la souris passe dessus
# Palette du thème sombre : fond #0B1220, cartes #131C2E, bordures #24324A, accent orange #F2A541
st.markdown("""
<style>
    /* --- Police : Poppins pour les titres, Inter pour le texte --- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@600;700;800&display=swap');
    .stApp, .stApp p, .stApp li, .stApp label, .stApp input { font-family: 'Inter', sans-serif; }
    h1, h2, h3, h4 { font-family: 'Poppins', sans-serif !important; color: #F1F5FB; letter-spacing: -0.01em; }

    /* --- Page plus aérée --- */
    .block-container { padding-top: 2rem; padding-bottom: 4rem; max-width: 1300px; }
    .stAppDeployButton, #MainMenu, footer { display: none; }
    header[data-testid="stHeader"] { background: transparent; }

    /* --- Bannière d'en-tête --- */
    .banniere {
        background: linear-gradient(120deg, #0E2744 0%, #13335A 55%, #2B5A8C 100%);
        border-radius: 22px; padding: 34px 40px; color: white; border-bottom: 5px solid #F2A541;
        display: flex; align-items: center; gap: 32px;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
        border: 1px solid #24324A;
        position: relative; overflow: hidden; margin-bottom: 1.6rem;
    }
    .banniere .texte { flex: 1; position: relative; z-index: 1; }
    .banniere h1 { color: white; font-size: 2.6rem; margin: 0; padding: 0; line-height: 1.15; }
    .banniere .sous-titre { color: #F2A541; font-weight: 600; font-size: 1.1rem; margin: 6px 0 14px 0; }
    .banniere .puce { background: rgba(255, 255, 255, 0.12); color: white;
                      border: 1px solid rgba(255, 255, 255, 0.18); }
    .banniere .puce a { color: white; text-decoration: none; }
    .banniere .logo { height: 78px; border-radius: 12px; position: relative; z-index: 1;
                      border: 1px solid rgba(255, 255, 255, 0.25); }
    .avatar {
        width: 120px; height: 120px; min-width: 120px; border-radius: 50%; object-fit: cover;
        border: 4px solid #F2A541; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
        display: flex; align-items: center; justify-content: center;
        background: #F2A541; color: #13335A; font-family: 'Poppins', sans-serif;
        font-size: 42px; font-weight: 800; position: relative; z-index: 1;
    }

    /* --- Étiquettes arrondies --- */
    .puce {
        display: inline-block; padding: 5px 14px; margin: 4px 6px 4px 0;
        border-radius: 999px; background: rgba(91, 155, 230, 0.15); color: #CFE0F7;
        font-size: 0.9rem; font-weight: 500;
    }

    /* --- Grands onglets (Partie 1, 2, 3) en forme de boutons --- */
    .stTabs [role="tablist"] { gap: 8px; border: none; box-shadow: none; flex-wrap: wrap; }
    .stTabs [role="tab"] > div:not([data-testid]) { display: none; }
    .stTabs [role="tab"] {
        background: #131C2E; border: 1px solid #24324A; border-radius: 999px;
        padding: 8px 20px; height: auto; font-size: 1rem; font-weight: 600; color: #A9B6C8;
        transition: all 0.2s;
    }
    .stTabs [role="tab"]:hover { border-color: #F2A541; color: #F1F5FB; }
    .stTabs [aria-selected="true"] { background: #F2A541 !important; color: #0B1220 !important;
                                     border-color: #F2A541 !important; }
    .stTabs [aria-selected="true"] p { color: #0B1220 !important; font-weight: 700; }

    /* --- Cartes (blocs avec bordure) : fond blanc + légère ombre --- */
    [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {
        background: #131C2E;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px; transition: box-shadow 0.2s, transform 0.2s;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
    }

    /* --- Chiffres clés --- */
    [data-testid="stMetric"] {
        background: #131C2E; border: 1px solid #24324A; border-top: 4px solid #F2A541;
        border-radius: 16px; padding: 16px 20px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    [data-testid="stMetricValue"] { font-family: 'Poppins', sans-serif; font-weight: 700; color: #FFFFFF;
                                    font-size: 1.75rem; }
    [data-testid="stMetricLabel"] p { font-weight: 600; color: #8FA1BA; text-transform: uppercase;
                                      font-size: 0.78rem; letter-spacing: 0.05em; }

    /* --- Titres de section avec une petite barre orange --- */
    h4 { border-left: 5px solid #F2A541; padding-left: 12px !important; margin-top: 1.4rem;
         font-size: 1.25rem !important; }

    /* --- Tableaux arrondis --- */
    [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden;
                                  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25); }

    /* --- Barre latérale --- */
    [data-testid="stSidebar"] { border-right: 1px solid #24324A; }
    [data-testid="stSidebar"] h2 { font-size: 1.05rem; text-transform: uppercase; letter-spacing: 0.06em;
                                   color: #8FA1BA; }
    .marque { font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 1.3rem; color: #F1F5FB; }
    .marque span { color: #F2A541; }

    /* --- Boutons --- */
    .stButton button, .stDownloadButton button {
        border-radius: 999px; font-weight: 600; border: 1px solid #24324A; transition: all 0.2s;
    }
    .stButton button:hover, .stDownloadButton button:hover { border-color: #F2A541; color: #F2A541;
                                                             background: rgba(242, 165, 65, 0.08); }

    /* --- Chatbot : bulles de conversation --- */
    [data-testid="stChatMessage"] { background: #131C2E; border: 1px solid #24324A; border-radius: 18px;
                                    padding: 14px 18px; margin-bottom: 10px; }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: #1A2A44; border-color: #2E4366; margin-left: 15%;
    }

    /* --- Cartes illustrées (une grande icône + un chiffre) --- */
    .grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(125px, 1fr));
              gap: 14px; margin: 8px 0 22px 0; }
    .carte-icone {
        background: #131C2E; border: 1px solid #24324A; border-radius: 16px;
        padding: 18px 12px 14px 12px; text-align: center;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25); transition: transform 0.2s, box-shadow 0.2s;
    }
    .carte-icone:hover { border-color: rgba(242, 165, 65, 0.6); transform: translateY(-4px); box-shadow: 0 12px 26px rgba(242, 165, 65, 0.18); }
    .carte-icone .icone { font-size: 2.4rem; line-height: 1; margin-bottom: 10px; }
    .carte-icone .titre { font-weight: 600; color: #E6ECF5; font-size: 0.98rem; }
    .carte-icone .valeur { font-family: 'Poppins', sans-serif; font-weight: 700; color: #FFFFFF;
                           font-size: 1.12rem; margin: 4px 0 2px 0; line-height: 1.3; }
    .carte-icone .detail { color: #8FA1BA; font-size: 0.82rem; }
    .carte-icone .badge { display: inline-block; margin-top: 8px; padding: 2px 10px; border-radius: 999px;
                          font-size: 0.78rem; font-weight: 600; }
    .badge.vert { background: rgba(76, 195, 138, 0.15); color: #5FD39B; }
    .badge.rouge { background: rgba(240, 100, 74, 0.15); color: #FF8A73; }
    .badge.orange { background: rgba(242, 165, 65, 0.15); color: #F7BC6A; }

    /* --- Pied de page --- */
    .pied { text-align: center; color: #6F819B; font-size: 0.85rem; margin-top: 3rem; }
</style>
""", unsafe_allow_html=True)


# Une icône pour chaque canal, chaque tranche d'âge et chaque appareil
# Ce sont des dictionnaires : { clé: valeur }. Exemple : ICONES_CANAL["TikTok"] donne "🎵".
# On s'en sert pour mettre automatiquement la bonne icône sur chaque carte.
ICONES_CANAL = {"Google Ads": "🔍", "Facebook": "👍", "Instagram": "📸", "TikTok": "🎵",
                "LinkedIn": "💼", "Email": "📧", "SEO": "🌐"}
ICONES_AGE = {"18-24 ans": "🧑‍🎓", "25-34 ans": "👩‍💻", "35-49 ans": "👨‍👩‍👧", "50 ans et +": "👵"}
ICONES_APPAREIL = {"Mobile": "📱", "Ordinateur": "💻", "Tablette": "📲"}


# Petite fonction pour écrire un montant joliment en euros
def euros(nombre):
    """12345.6 -> '12 346 €'"""
    return f"{nombre:,.0f} €".replace(",", " ")   # :,.0f = séparateur de milliers + 0 décimale ; puis on remplace la virgule par un espace


# Fonction qui fabrique UNE carte illustrée (comme sur la capture d'exemple).
# Elle ne l'affiche pas : elle renvoie seulement son code HTML (du texte).
#   icone         -> l'émoji en grand (ex : "🎵")
#   titre         -> le nom (ex : "TikTok")
#   valeur        -> le chiffre mis en avant (ex : "658 227 €")
#   detail        -> une petite phrase grise en dessous (facultatif)
#   badge         -> une étiquette colorée en bas, ex : "ROI 72 %" (facultatif)
#   couleur_badge -> "vert", "orange" ou "rouge"
def carte_icone(icone, titre, valeur, detail="", badge="", couleur_badge="vert"):
    """Le code HTML d'une carte illustrée : une grosse icône, un titre, un chiffre et un détail."""
    html_badge = f'<div class="badge {couleur_badge}">{badge}</div>' if badge else ""   # pas de badge demandé -> texte vide
    # On assemble les morceaux de HTML ; les classes (carte-icone, icone, titre...) sont stylées dans le CSS plus haut
    return (f'<div class="carte-icone"><div class="icone">{icone}</div>'
            f'<div class="titre">{titre}</div><div class="valeur">{valeur}</div>'
            f'<div class="detail">{detail}</div>{html_badge}</div>')


# Fonction qui affiche plusieurs cartes côte à côte.
# La classe CSS « grille » range automatiquement les cartes en colonnes (et passe à la ligne si besoin).
# Exemple : afficher_cartes([carte_icone("🎯", "Titre", "12 %"), carte_icone(...)])
def afficher_cartes(cartes):
    """Affiche une liste de cartes illustrées côte à côte."""
    st.markdown('<div class="grille">' + "".join(cartes) + "</div>", unsafe_allow_html=True)   # "".join(...) colle toutes les cartes les unes après les autres


# Fonction qui transforme une liste de mots en « pastilles » arrondies (utilisée pour les compétences)
def puces(liste):
    """Transforme une liste de mots en petites étiquettes arrondies."""
    return "".join(f'<span class="puce">{mot}</span>' for mot in liste)


# ------------------------------------------------------------
# 3) CHARGER ET PRÉPARER LES DONNÉES (une seule fois, en haut)
# ------------------------------------------------------------
st.sidebar.markdown('<p class="marque">Johany<span>.</span> Dashboard</p>', unsafe_allow_html=True)   # le petit « logo texte » en haut de la barre latérale
st.sidebar.header("Fichier")   # st.sidebar = tout ce qui s'affiche dans la barre de gauche
fichier = st.sidebar.file_uploader("Choisis un autre fichier Excel (facultatif)", type=["xlsx"])   # bouton pour charger un fichier ; renvoie None si rien n'est chargé
# Si l'utilisateur n'a rien chargé, on utilise le fichier Excel du dossier
if fichier is None:
    fichier = "campagnes_marketing_digital.xlsx"   # par défaut : le fichier du dossier

# Si ce fichier n'existe pas non plus, on affiche une erreur et on arrête tout (st.stop)
if isinstance(fichier, str) and not os.path.exists(fichier):
    st.error("Le fichier campagnes_marketing_digital.xlsx est introuvable : "
             "mets-le dans le même dossier que app.py.")
    st.stop()

df = pd.read_excel(fichier)   # lit la 1re feuille ("Campagnes")

# Nettoyage
# On compte les lignes AVANT le nettoyage, pour l'afficher dans la barre latérale
lignes_avant = len(df)
df = df.dropna(subset=["Budget"])                           # budgets vides
df = df[df["Budget"] < 100000]                              # budgets impossibles (999 999)
df = df.drop_duplicates()                                   # lignes en double
df["Canal"] = df["Canal"].replace("facebook", "Facebook")   # écriture corrigée

# Nouvelles colonnes : les KPIs du marketing digital
# (chaque calcul se fait sur toutes les lignes du tableau d'un coup)
df["CTR"] = df["Clics"] / df["Impressions"] * 100                          # taux de clic (%)
df["Taux_conversion"] = df["Conversions"] / df["Clics"] * 100              # % de clics qui achètent
df["ROI"] = (df["Chiffre_affaires"] - df["Budget"]) / df["Budget"] * 100   # rentabilité (%)
df["Mois"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m")              # "2025-03-14" -> "2025-03"

df_complet = df.copy()   # on garde une copie SANS filtre (utilisée par le chatbot)

# Filtres (barre latérale)
st.sidebar.header("Filtres")
# Chaque filtre fonctionne pareil :
#   1) on affiche une liste de choix (par défaut : tout est coché)
#   2) on garde seulement les lignes du tableau qui correspondent aux choix
# multiselect = plusieurs choix possibles ; sorted(...unique()) = liste des valeurs sans doublon, triée
choix_canaux = st.sidebar.multiselect("Canaux", sorted(df["Canal"].unique()),
                                      default=sorted(df["Canal"].unique()))
df = df[df["Canal"].isin(choix_canaux)]   # .isin(...) = « fait partie de la liste choisie »

choix_ages = st.sidebar.multiselect("Tranches d'âge", sorted(df["Tranche_age"].unique()),
                                    default=sorted(df["Tranche_age"].unique()))
df = df[df["Tranche_age"].isin(choix_ages)]

genre = st.sidebar.selectbox("Genre", ["Tous"] + sorted(df["Genre"].unique()))   # selectbox = un seul choix dans une liste déroulante
if genre != "Tous":   # si on a choisi « Tous », on ne filtre pas
    df = df[df["Genre"] == genre]

region = st.sidebar.selectbox("Région", ["Toutes"] + sorted(df["Region"].unique()))
if region != "Toutes":
    df = df[df["Region"] == region]

st.sidebar.caption(f"Lignes avant nettoyage : {lignes_avant}  \nCampagnes sélectionnées : {len(df)}")

# ------------------------------------------------------------
# IA : CONNEXION À CLAUDE (le LLM d'Anthropic)
# ------------------------------------------------------------
MODELE_CLAUDE = "claude-haiku-5-5"   # le modèle utilisé : Haiku = rapide et peu coûteux


def lire_cle_api():
    """Cherche la clé API : d'abord dans les « secrets » de Streamlit (utile en ligne),
    puis dans les variables d'environnement de l'ordinateur."""
    try:
        if "ANTHROPIC_API_KEY" in st.secrets:   # fichier .streamlit/secrets.toml ou réglages de Streamlit Cloud
            return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:                            # pas de fichier secrets.toml : ce n'est pas grave
        pass
    return os.environ.get("ANTHROPIC_API_KEY", "")   # sinon, la variable d'environnement (ou rien)


st.sidebar.header("IA — Claude")
cle_api = lire_cle_api()
if not cle_api:   # aucune clé trouvée -> on propose de la coller (type="password" cache les caractères)
    cle_api = st.sidebar.text_input("Clé API Anthropic (facultatif)", type="password",
                                    help="Crée une clé sur console.anthropic.com. "
                                         "Sans clé, l'application fonctionne quand même, sans LLM.")
IA_ACTIVE = bool(cle_api) and anthropic is not None   # True seulement si on a une clé ET la bibliothèque
if IA_ACTIVE:
    st.sidebar.success(f"Claude est activé ✅  \n({MODELE_CLAUDE})")
else:
    st.sidebar.caption("⚪ Sans clé : chatbot par mots-clés et analyse automatique.")


def claude_stream(systeme, messages, max_tokens=900):
    """Envoie une conversation à Claude et renvoie sa réponse morceau par morceau (« streaming »),
    pour qu'elle s'écrive en direct à l'écran avec st.write_stream.
      systeme  -> les consignes données à Claude (son rôle, ce qu'il sait)
      messages -> la conversation : [{"role": "user", "content": "..."}, ...]"""
    try:
        client = anthropic.Anthropic(api_key=cle_api)   # on se connecte avec la clé
        with client.messages.stream(model=MODELE_CLAUDE, max_tokens=max_tokens,
                                    system=systeme, messages=messages) as flux:
            for morceau in flux.text_stream:   # chaque petit bout de texte, dès qu'il arrive
                yield morceau                  # yield = on le renvoie tout de suite (fonction « générateur »)
    except anthropic.AuthenticationError:
        yield "⚠️ La clé API n'est pas valide. Vérifie-la dans la barre latérale."
    except anthropic.APIStatusError as erreur:
        yield f"⚠️ Claude a renvoyé une erreur ({erreur.status_code}). Vérifie le crédit de ton compte Anthropic."
    except Exception as erreur:   # pas d'internet, etc.
        yield f"⚠️ Impossible de joindre Claude ({type(erreur).__name__}). Vérifie ta connexion internet."   # \n (avec 2 espaces avant) = retour à la ligne en Markdown


def resume(donnees, colonnes):
    """Résumé par groupe. Exemple : resume(df, ["Canal"]) -> une ligne par canal."""
    # groupby = « regrouper par » (ex : par canal), puis agg = calculer pour chaque groupe :
    #   Nom_de_la_colonne=("colonne d'origine", "opération") -> count = compter, sum = additionner
    tableau = donnees.groupby(colonnes).agg(
        Campagnes=("ID_Campagne", "count"),
        Budget=("Budget", "sum"),
        Chiffre_affaires=("Chiffre_affaires", "sum"),
        Impressions=("Impressions", "sum"),
        Clics=("Clics", "sum"),
        Conversions=("Conversions", "sum"),
    ).reset_index()   # reset_index() remet le nom du groupe (ex : Canal) en colonne normale
    # On recalcule les KPIs sur les TOTAUX du groupe (plus juste que faire la moyenne des pourcentages)
    tableau["ROI"] = (tableau["Chiffre_affaires"] - tableau["Budget"]) / tableau["Budget"] * 100
    tableau["Taux_conversion"] = tableau["Conversions"] / tableau["Clics"] * 100
    tableau["CTR"] = tableau["Clics"] / tableau["Impressions"] * 100
    return tableau


def meilleurs_par(donnees, groupe, critere="ROI", minimum=5):
    """Pour chaque valeur de `groupe` (ex : chaque tranche d'âge), trouve le meilleur canal + appareil.
    On ignore les combinaisons avec moins de `minimum` campagnes (pas assez fiables)."""
    t = resume(donnees, [groupe, "Canal", "Appareil"])
    t = t[t["Campagnes"] >= minimum]   # on enlève les petits groupes, trop peu fiables
    # On trie du meilleur au moins bon, puis on garde la 1re ligne (head(1)) de chaque groupe
    return t.sort_values(critere, ascending=False).groupby(groupe).head(1).sort_values(groupe)


def contexte_donnees(donnees):
    """Résume les données en texte, pour les donner à lire à Claude.
    (Un LLM ne lit pas un fichier Excel : on lui envoie les chiffres importants sous forme de texte.)"""
    colonnes = ["Campagnes", "Budget", "Chiffre_affaires", "ROI", "Taux_conversion", "CTR"]
    budget, ca = donnees["Budget"].sum(), donnees["Chiffre_affaires"].sum()
    texte = (f"Nombre de campagnes : {len(donnees)} | Budget total : {budget:,.0f} € | "
             f"Chiffre d'affaires : {ca:,.0f} € | ROI global : {(ca - budget) / budget * 100:.0f} %\n")
    for groupe in ["Canal", "Tranche_age", "Appareil", "Region"]:
        tableau = resume(donnees, [groupe])[[groupe] + colonnes].round(1)
        texte += f"\nRésultats par {groupe} :\n" + tableau.to_string(index=False) + "\n"   # to_string = le tableau en texte
    meilleurs = meilleurs_par(donnees, "Tranche_age")
    if len(meilleurs) > 0:
        texte += "\nMeilleure combinaison canal + appareil (ROI) par tranche d'âge :\n"
        texte += meilleurs[["Tranche_age", "Canal", "Appareil", "Campagnes", "ROI"]].round(1).to_string(index=False)
    return texte


def analyse_automatique(donnees):
    """Analyse « de secours » quand Claude n'est pas disponible : des phrases construites avec des règles simples."""
    canaux = resume(donnees, ["Canal"]).sort_values("ROI", ascending=False)
    regions = resume(donnees, ["Region"]).sort_values("ROI", ascending=False)
    appareils = resume(donnees, ["Appareil"]).sort_values("ROI", ascending=False)
    lignes = [f"- **Canal le plus rentable** : {canaux.iloc[0]['Canal']} (ROI {canaux.iloc[0]['ROI']:.0f} %) ; "
              f"**le moins rentable** : {canaux.iloc[-1]['Canal']} (ROI {canaux.iloc[-1]['ROI']:.0f} %).",
              f"- **Meilleure région** : {regions.iloc[0]['Region']} (ROI {regions.iloc[0]['ROI']:.0f} %) ; "
              f"**à retravailler** : {regions.iloc[-1]['Region']} (ROI {regions.iloc[-1]['ROI']:.0f} %).",
              f"- **Meilleur appareil** : {appareils.iloc[0]['Appareil']} (ROI {appareils.iloc[0]['ROI']:.0f} %)."]
    for _, ligne in meilleurs_par(donnees, "Tranche_age").iterrows():
        lignes.append(f"- **{ligne['Tranche_age']}** → {ligne['Canal']} sur {ligne['Appareil'].lower()} "
                      f"(ROI {ligne['ROI']:.0f} %).")
    negatifs = canaux[canaux["ROI"] < 0]["Canal"].tolist()
    if negatifs:
        lignes.append(f"- ⚠️ **Canaux qui perdent de l'argent** : {', '.join(negatifs)} → réduire leur budget.")
    return "\n".join(lignes)


# ------------------------------------------------------------
# IA : MODÈLE DE MACHINE LEARNING (prédire le chiffre d'affaires d'une campagne)
# ------------------------------------------------------------
COLONNES_MODELE = ["Canal", "Objectif", "Appareil", "Region", "Tranche_age", "Genre"]   # les informations utilisées


def preparer_X(donnees, colonnes_attendues=None):
    """Transforme le texte en chiffres pour le modèle (« one-hot encoding ») :
    la colonne Canal devient Canal_TikTok = 1 ou 0, Canal_SEO = 1 ou 0, etc."""
    X = pd.get_dummies(donnees[COLONNES_MODELE + ["Budget"]], columns=COLONNES_MODELE)
    if colonnes_attendues is not None:   # pour une prédiction : mêmes colonnes que pendant l'entraînement
        X = X.reindex(columns=colonnes_attendues, fill_value=0)
    return X


@st.cache_resource   # le modèle est entraîné UNE seule fois, puis gardé en mémoire (plus rapide)
def entrainer_modele(donnees):
    """Entraîne une forêt aléatoire (Random Forest) qui apprend à prédire le chiffre d'affaires."""
    X = preparer_X(donnees)
    y = donnees["Chiffre_affaires"]   # ce qu'on veut prédire
    # 80 % des campagnes pour apprendre, 20 % gardées de côté pour vérifier le modèle
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    modele = RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1)
    modele.fit(X_train, y_train)          # fit = l'apprentissage
    predictions = modele.predict(X_test)  # on teste sur des campagnes que le modèle n'a jamais vues
    r2 = r2_score(y_test, predictions)                      # 1 = parfait, 0 = inutile
    erreur = mean_absolute_error(y_test, predictions)       # erreur moyenne en euros
    # Importance de chaque information (on regroupe Canal_TikTok, Canal_SEO... sous « Canal »)
    importances = pd.Series(modele.feature_importances_, index=X.columns)
    importances = importances.groupby(
        lambda col: next((c for c in COLONNES_MODELE if col.startswith(c + "_")), col)).sum()
    return modele, list(X.columns), r2, erreur, importances.sort_values()


# ------------------------------------------------------------
# 4) EN-TÊTE : ma photo, mon nom, le logo de l'Efrei
# ------------------------------------------------------------
# Pour mettre une image DANS du HTML, on la convertit en texte (base64)
def image_en_texte(chemin):
    """Transforme une image en texte (base64) pour pouvoir l'afficher dans du HTML."""
    with open(chemin, "rb") as f:   # « with » referme le fichier automatiquement après la lecture
        return base64.b64encode(f.read()).decode()


# Si une photo.jpg est dans le dossier, on l'affiche en rond ; sinon on affiche mes initiales « JP »
if os.path.exists("photo.jpg"):
    photo = f'<img class="avatar" src="data:image/jpeg;base64,{image_en_texte("photo.jpg")}">'
else:
    photo = '<div class="avatar">JP</div>'

# Même chose pour le logo de l'Efrei
if os.path.exists("logo_efrei.png"):
    logo = f'<img class="logo" src="data:image/png;base64,{image_en_texte("logo_efrei.png")}">'
else:
    logo = ""

# La bannière bleue en haut de page, écrite en HTML.
# Le f devant les guillemets permet d'insérer des variables Python entre { } (photo, logo, puces)
# Le style de la bannière est dans le CSS : .banniere
st.markdown(f"""
<div class="banniere">
    {photo}
    <div class="texte">
        <h1>Johany Pancrate</h1>
        <p class="sous-titre">Bachelor Marketing Digital, Data & IA — Efrei Paris</p>
        {puces(["📍 Choisy-le-Roi", "✉️ johany.pancrate@efrei.net",
                "🔗 linkedin.com/in/johany-pancrate", "🎯 Recherche d'alternance"])}
    </div>
    {logo}
</div>
""", unsafe_allow_html=True)

# Les 3 grandes parties de la page
# st.tabs crée des onglets ; on récupère une variable par onglet
# Ensuite, tout ce qu'on écrit dans « with partie_cv: » s'affiche dans le 1er onglet, etc.
partie_cv, partie_data, partie_chat = st.tabs(
    ["Partie 1 — Mon CV", "Partie 2 — Mon dataset", "Partie 3 — 🤖 Chatbot"])


# ============================================================
# PARTIE 1 : MON CV
# ============================================================
with partie_cv:
    st.write("")
    # 4 colonnes de même largeur pour les chiffres clés
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("💼 Expériences", "3", "dont 2 stages")   # metric(titre, valeur, petite phrase verte en dessous)
    k2.metric("🎓 Formations", "3", "dont 1 au Canada")
    k3.metric("📊 Projets data", "1", "ce dashboard Streamlit")
    k4.metric("🌍 Langues", "3", "Français · Créole · Anglais")

    # Mes points forts en cartes illustrées
    st.markdown("#### ✨ Ce que j'apporte")
    afficher_cartes([   # une carte = carte_icone(icône, titre, valeur, détail)
        carte_icone("📊", "Data", "Power BI", "Excel · Python · Streamlit"),
        carte_icone("🔎", "SEO / SEA", "Visibilité", "stage Maison des Travaux"),
        carte_icone("📱", "Réseaux sociaux", "Contenus", "tweets, posts, supports"),
        carte_icone("🎨", "Design", "Canva · Wix", "Photoshop · Illustrator"),
        carte_icone("🤖", "IA & LLM", "Claude", "chatbot + machine learning"),
        carte_icone("🌍", "International", "Toronto 🇨🇦", "cours en anglais (B2)"),
        carte_icone("⚽", "Esprit d'équipe", "Coach foot", "jeunes joueurs, Créteil"),
    ])

    gauche, droite = st.columns([1.3, 1], gap="large")   # 2 colonnes : celle de gauche un peu plus large (1.3 contre 1)

    with gauche:
        st.subheader("Profil")
        st.write("Étudiante en Bachelor Marketing Digital, Data & IA à l'**Efrei Paris**, "
                 "je recherche une **alternance** (2 semaines en entreprise / 1 semaine à l'école). "
                 "Créative et curieuse, j'aime allier marketing, contenu et analyse de données.")

        st.subheader("Expériences")
        with st.container(border=True):   # container(border=True) = un bloc encadré (une « carte »)
            st.markdown("**Stage SEO / SEA — Maison des Travaux**")
            st.caption("Juin – Juillet 2026 · Charenton-le-Pont")   # caption = petit texte gris
            st.markdown("Actions SEO et SEA pour la visibilité dans la rénovation extérieure, "
                        "contenus réseaux sociaux et analyse de données pour orienter la stratégie.")
        with st.container(border=True):
            st.markdown("**Stage — SMABTP**")
            st.caption("2026 · Paris")
            st.markdown("Plannings sous Excel, conception de contenus (tweets, supports de communication), "
                        "analyse de la concurrence.")
        with st.container(border=True):
            st.markdown("**Entraîneuse de jeunes joueurs de football**")
            st.caption("2024 · Créteil")
            st.markdown("Développement des compétences sportives et de l'esprit d'équipe.")

        # Le projet de ce Streamlit fait partie de mon CV
        st.subheader("Projet")
        with st.container(border=True):
            st.markdown("**Dashboard Marketing Digital — Streamlit (Python)**")
            st.caption("Efrei · 2026 · voir Partie 2")
            st.markdown("Analyse de 3 000 campagnes digitales : nettoyage des données, KPIs (CTR, conversion, ROI), "
                        "ciblage par âge, appareil et région, stratégies marketing et chatbot.")

    with droite:
        st.subheader("Formations")
        with st.container(border=True):
            st.markdown("**Bachelor Marketing Digital, Data & IA**")
            st.caption("Efrei Paris · Villejuif · 2024 – 2027")
            st.progress(0.7, text="Avancement : 70 %")   # barre de progression : 0.7 = 70 %
        with st.container(border=True):
            st.markdown("**Échange académique — IIAC**")
            st.caption("Toronto, Canada · Avril – Juin 2026")
            st.markdown("Cours de marketing et de Power BI en anglais.")
        with st.container(border=True):
            st.markdown("**Bac SES / HGGSP, option Maths**")
            st.caption("Lycée Guillaume Apollinaire · Thiais · 2021 – 2024")

        st.subheader("Compétences")
        st.markdown("**Data**<br>" + puces(["Excel", "Power BI", "Python", "Streamlit"]),   # <br> = retour à la ligne en HTML
                    unsafe_allow_html=True)
        st.markdown("**Marketing digital**<br>" + puces(["SEO / SEA", "Réseaux sociaux",
                                                          "Création de contenu", "Analyse concurrence"]),
                    unsafe_allow_html=True)
        st.markdown("**Design**<br>" + puces(["Canva", "Wix", "Photoshop", "Illustrator"]),
                    unsafe_allow_html=True)
        st.markdown("**Centres d'intérêt**<br>" + puces(["⚽ Football", "🎨 Dessin", "📢 Publicité"]),
                    unsafe_allow_html=True)

    st.divider()   # une ligne horizontale de séparation

    # Frise de mon parcours (Plotly) — ⚠️ dates exactes à vérifier
    # On crée un petit tableau à la main : une ligne par étape (nom, début, fin, type)
    parcours = pd.DataFrame([
        ["Bac SES / HGGSP", "2021-09-01", "2024-07-01", "Formation"],
        ["Entraîneuse de football", "2024-01-01", "2024-12-31", "Expérience"],
        ["Bachelor Efrei", "2024-09-01", "2027-07-01", "Formation"],
        ["Stage SMABTP", "2026-01-05", "2026-03-31", "Expérience"],
        ["Échange IIAC Toronto", "2026-04-20", "2026-06-01", "Formation"],
        ["Stage Maison des Travaux", "2026-06-08", "2026-07-17", "Expérience"],
    ], columns=["Etape", "Debut", "Fin", "Type"])
    fig = px.timeline(parcours, x_start="Debut", x_end="Fin", y="Etape", color="Type",   # timeline = diagramme de Gantt (des barres entre 2 dates)
                      title="Mon parcours", color_discrete_map={"Formation": BLEU_CLAIR, "Expérience": ORANGE},
                      category_orders={"Etape": list(parcours["Etape"])})
    fig.update_yaxes(title=None)
    fig.update_layout(legend_title=None, height=340)
    st.plotly_chart(fig, width="stretch")   # width="stretch" = le graphique prend toute la largeur

    c1, c2 = st.columns([3, 1], gap="large")

    # Carte de mes compétences (Altair) : où j'ai utilisé chaque compétence
    # Pour chaque lieu, la liste des compétences que j'y ai utilisées
    usages = {
        "Maison Travaux": ["SEO / SEA", "Réseaux sociaux", "Création de contenu",
                           "Analyse de données", "Marketing digital"],
        "SMABTP": ["Création de contenu", "Analyse concurrence", "Excel", "Marketing digital"],
        "IIAC Toronto": ["Power BI", "Marketing digital"],
        "Efrei": ["Analyse de données", "Excel", "Power BI", "Python / Streamlit", "Marketing digital"],
        "Ce projet": ["Analyse de données", "Python / Streamlit", "Marketing digital", "Analyse concurrence"],
        "Football": ["Esprit d'équipe"],
    }
    ordre = ["SEO / SEA", "Réseaux sociaux", "Création de contenu", "Marketing digital",
             "Analyse concurrence", "Analyse de données", "Excel", "Power BI",
             "Python / Streamlit", "Esprit d'équipe"]
    # On construit toutes les cases du tableau : pour chaque lieu ET chaque compétence -> "Oui" ou "Non"
    cases = []
    for lieu in usages:
        for comp in ordre:
            cases.append([lieu, comp, "Oui" if comp in usages[lieu] else "Non"])
    carte = pd.DataFrame(cases, columns=["Lieu", "Compétence", "Utilisée"])
    # Altair : Chart(tableau) + mark_rect = des carrés ; encode dit quelle colonne va sur x, y et la couleur
    # :N = donnée « nominale » (du texte), :Q = donnée « quantitative » (un nombre)
    chart = alt.Chart(carte).mark_rect(stroke="#0B1220", strokeWidth=3, cornerRadius=4).encode(
        x=alt.X("Lieu:N", sort=list(usages), title=None,
                axis=alt.Axis(labelAngle=0, orient="top", labelOverlap=False)),
        y=alt.Y("Compétence:N", sort=ordre, title=None, axis=alt.Axis(labelLimit=200)),
        color=alt.Color("Utilisée:N", scale=alt.Scale(domain=["Oui", "Non"],
                                                      range=[BLEU_CLAIR, "#1E2A3E"]), legend=None),
        tooltip=["Lieu", "Compétence", "Utilisée"]
    ).properties(title="Où j'ai utilisé chaque compétence", height=360)
    c1.altair_chart(chart, width="stretch")

    # Mes langues (Plotly)
    echelle = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}   # on transforme les niveaux de langue en nombres pour pouvoir tracer des barres
    langues = pd.DataFrame({"Langue": ["Français", "Créole", "Anglais"], "Niveau": ["C2", "C1", "B2"]})
    langues["Score"] = langues["Niveau"].map(echelle)   # .map(...) remplace chaque niveau par son nombre ("B2" -> 4)
    fig = px.bar(langues, x="Score", y="Langue", orientation="h", text="Niveau",
                 title="Mes langues", range_x=[0, 6.4], color_discrete_sequence=[ORANGE])
    fig.update_xaxes(tickvals=list(echelle.values()), ticktext=list(echelle.keys()), title=None)   # on réaffiche A1, A2... sur l'axe au lieu de 1, 2...
    fig.update_yaxes(title=None)
    fig.update_layout(height=360)
    c2.plotly_chart(fig, width="stretch")
    c2.caption("Français : langue maternelle (affichée au niveau C2).")

    st.info("🤖 Une question sur mon profil ? Pose-la au chatbot dans la **Partie 3**.")


# ============================================================
# PARTIE 2 : MON DATASET
# ============================================================
with partie_data:
    st.write("")
    st.subheader("Dashboard Marketing Digital")
    st.write("**3 000 campagnes digitales** (Google Ads, réseaux sociaux, e-mail, SEO) "
             "lancées entre janvier 2025 et juin 2026 · données fictives créées pour le projet.")

    with st.expander("Présentation du dataset et de la méthode"):   # expander = un bloc qu'on peut ouvrir / fermer
        st.markdown("""
            - **Canal** : Google Ads, Facebook, Instagram, TikTok, LinkedIn, Email, SEO
            - **Population ciblée** : **Tranche_age** (18-24, 25-34, 35-49, 50 et +) et **Genre**
            - **Appareil** (Mobile, Ordinateur, Tablette) · **Région** · **Objectif**
            - **Budget** (€) · **Impressions** · **Clics** · **Conversions** · **Chiffre d'affaires** (€)
            - **Nettoyage** : budgets vides ou impossibles, doublons et « facebook » mal écrit sont corrigés.
            - **KPIs calculés** : **CTR** (taux de clic), **taux de conversion**, **ROI** (rentabilité).
            - **Méthode** : charger → nettoyer → calculer les KPIs → filtrer → visualiser → recommander.
            - **IA** : un modèle de machine learning (Random Forest) prédit le chiffre d'affaires, et Claude (LLM) rédige l'analyse.
        """)

    # Si les filtres ne laissent aucune ligne, on prévient au lieu d'afficher les graphiques (ils planteraient)
    if len(df) == 0:
        st.warning("Aucune campagne avec ces filtres : coche au moins un canal et une tranche d'âge dans la barre de gauche.")
    else:   # sinon (il reste des campagnes), on affiche tout le dashboard

        # Chiffres clés
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📣 Campagnes", len(df))
        col2.metric("💰 Budget total", f"{df['Budget'].sum():,.0f} €".replace(",", " "))
        col3.metric("💶 Chiffre d'affaires", f"{df['Chiffre_affaires'].sum():,.0f} €".replace(",", " "))
        roi_global = (df["Chiffre_affaires"].sum() - df["Budget"].sum()) / df["Budget"].sum() * 100   # ROI = (gain - dépense) / dépense x 100
        col4.metric("📈 ROI global", f"{roi_global:.0f} %")

        par_canal = resume(df, ["Canal"])   # un tableau résumé avec une ligne par canal (réutilisé dans plusieurs graphiques)

        # Les canaux en un coup d'œil : une carte illustrée par canal
        st.markdown("#### 📣 Les canaux en un coup d'œil")
        ca_total = par_canal["Chiffre_affaires"].sum()   # le chiffre d'affaires total, pour calculer la part de chaque canal
        cartes = []
        for _, ligne in par_canal.sort_values("Chiffre_affaires", ascending=False).iterrows():   # iterrows() parcourt le tableau ligne par ligne
            part = ligne["Chiffre_affaires"] / ca_total * 100
            couleur = "vert" if ligne["ROI"] >= 100 else ("orange" if ligne["ROI"] >= 0 else "rouge")   # couleur du badge : vert si ROI ≥ 100 %, orange si ≥ 0 %, rouge si négatif
            cartes.append(carte_icone(ICONES_CANAL.get(ligne["Canal"], "📢"), ligne["Canal"],   # .get(canal, "📢") = l'icône du canal, ou 📢 si le canal est inconnu
                                      euros(ligne["Chiffre_affaires"]), f"{part:.1f} % du chiffre d'affaires",
                                      f"ROI {ligne['ROI']:.0f} %", couleur))
        afficher_cartes(cartes)

        echelle_canal = alt.Scale(domain=list(COULEURS_CANAL), range=list(COULEURS_CANAL.values()))   # pour qu'Altair utilise les mêmes couleurs de canal que Plotly

        tab_marche, tab_strategies, tab_ia, tab_graph, tab_stats, tab_data = st.tabs(
            ["🎯 Analyse de marché", "💡 Stratégies", "🤖 IA & Prédiction", "📊 Exploration",
             "📐 Statistiques", "🗂️ Données"])

        # ------------------------------------------------------------
        # 🎯 ANALYSE DE MARCHÉ
        # ------------------------------------------------------------
        with tab_marche:
            st.info("**Question d'analyse de marché :** sur le marché du marketing digital, "
                    "**quel canal (et quel appareil) faut-il privilégier pour toucher chaque type de population, "
                    "et quelles régions sont les plus rentables ?**")

            critere = st.radio("Le « meilleur » canal, c'est celui qui a le meilleur :",   # radio = boutons ronds, un seul choix possible
                               ["ROI", "Taux_conversion"], horizontal=True,
                               format_func=lambda x: "ROI (rentabilité)" if x == "ROI" else "Taux de conversion")   # format_func change seulement le texte affiché (la valeur reste "ROI" ou "Taux_conversion")
            nom_critere = critere.replace("_", " ")   # "Taux_conversion" -> "Taux conversion" (plus joli dans les titres)
            MIN = 5   # on ignore les combinaisons avec moins de 5 campagnes

            # 1) Parts de marché : quel canal pèse le plus dans les ventes de chaque population ?
            st.markdown("#### 1. Le poids de chaque canal dans les ventes, par population")
            parts = resume(df, ["Tranche_age", "Canal"])
            fig = px.histogram(parts, x="Tranche_age", y="Chiffre_affaires", color="Canal",
                               barnorm="percent", color_discrete_map=COULEURS_CANAL,   # barnorm="percent" : chaque barre fait 100 %
                               title="Part du chiffre d'affaires de chaque canal (%)")
            fig.update_layout(yaxis_title="% du chiffre d'affaires", xaxis_title=None, legend_title=None)
            st.plotly_chart(fig, width="stretch")

            # 2) Meilleur canal + appareil pour chaque tranche d'âge
            st.markdown("#### 2. Quel canal et quel appareil pour chaque tranche d'âge ?")
            meilleurs = meilleurs_par(df, "Tranche_age", critere, MIN)
            cartes = []   # on prépare une liste vide, qu'on remplit carte par carte dans la boucle
            for _, ligne in meilleurs.iterrows():   # une carte par tranche d'âge
                cartes.append(carte_icone(
                    ICONES_AGE.get(ligne["Tranche_age"], "👤"), ligne["Tranche_age"],
                    f"{ICONES_CANAL.get(ligne['Canal'], '📢')} {ligne['Canal']}",
                    f"{ICONES_APPAREIL.get(ligne['Appareil'], '')} sur {ligne['Appareil'].lower()}",
                    f"{nom_critere} {ligne[critere]:.0f} %"))
            afficher_cartes(cartes)

            # Carte de chaleur Altair : des cases colorées + le chiffre écrit dedans
            t = resume(df, ["Tranche_age", "Canal"])
            base = alt.Chart(t).encode(   # « base » = ce qui est commun aux cases et aux textes
                x=alt.X("Tranche_age:N", title=None, axis=alt.Axis(labelAngle=0, orient="top")),
                y=alt.Y("Canal:N", title=None))
            cases = base.mark_rect(stroke="#0B1220", strokeWidth=3, cornerRadius=4).encode(
                color=alt.Color(f"{critere}:Q", scale=alt.Scale(scheme="blues"), title=f"{nom_critere} (%)"),
                tooltip=["Canal", "Tranche_age", "Campagnes", alt.Tooltip(f"{critere}:Q", format=".0f")])
            textes = base.mark_text(fontWeight="bold").encode(   # le chiffre dans chaque case
                text=alt.Text(f"{critere}:Q", format=".0f"),
                color=alt.condition(f"datum.{critere} > {t[critere].median()}",   # texte blanc sur les cases foncées, noir sur les cases claires
                                    alt.value("white"), alt.value("black")))
            st.altair_chart((cases + textes).properties(   # cases + textes = on superpose les deux couches
                title=f"{nom_critere} (%) par canal et par tranche d'âge", height=330), width="stretch")

            # 3) Quel appareil pour quel canal ?
            st.markdown("#### 3. Quel appareil fonctionne le mieux pour chaque canal ?")
            par_appareil = resume(df, ["Appareil"]).sort_values(critere, ascending=False)
            cartes = []
            for rang, (_, ligne) in enumerate(par_appareil.iterrows()):   # enumerate donne aussi le rang : 0 = le meilleur
                cartes.append(carte_icone(
                    ICONES_APPAREIL.get(ligne["Appareil"], "🖥️"), ligne["Appareil"],
                    f"{ligne[critere]:.1f} %", f"{nom_critere} · {ligne['Campagnes']} campagnes",
                    "🏆 Le meilleur" if rang == 0 else "", "orange"))
            afficher_cartes(cartes)
            grille = resume(df, ["Canal", "Appareil"]).pivot(index="Canal", columns="Appareil", values=critere)   # pivot = canaux en lignes, appareils en colonnes
            fig = px.imshow(grille, text_auto=".0f", color_continuous_scale="Blues", aspect="auto",   # imshow = carte de chaleur Plotly ; text_auto écrit les valeurs dans les cases
                            title=f"{nom_critere} (%) par canal et appareil")
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig, width="stretch")

            # 4) Classement des régions
            st.markdown("#### 4. Classement des régions")
            population = st.selectbox("Pour quelle population ?",
                                      ["Toutes les tranches d'âge"] + sorted(df["Tranche_age"].unique()))
            d = df if population == "Toutes les tranches d'âge" else df[df["Tranche_age"] == population]   # d = toutes les données, ou seulement la tranche d'âge choisie

            # On construit le classement en 3 morceaux : le résumé par région, le meilleur canal, le meilleur appareil
            regions = resume(d, ["Region"])
            t = resume(d, ["Region", "Canal"])
            t = t[t["Campagnes"] >= MIN]
            top = t.sort_values(critere, ascending=False).groupby("Region").head(1)
            top = top[["Region", "Canal", critere]].rename(
                columns={"Canal": "Meilleur canal", critere: f"{nom_critere} du meilleur canal (%)"})
            t = resume(d, ["Region", "Appareil"])
            top_app = t.sort_values(critere, ascending=False).groupby("Region").head(1)[["Region", "Appareil"]]
            top_app = top_app.rename(columns={"Appareil": "Meilleur appareil"})

            classement = regions[["Region", "Campagnes", critere]].merge(top, on="Region").merge(top_app, on="Region")   # merge = on colle les tableaux ensemble grâce à la colonne Region
            classement = classement.sort_values(critere, ascending=False).reset_index(drop=True)
            classement.index = classement.index + 1   # pour que le rang commence à 1 (et pas à 0)
            classement.index.name = "Rang"

            # Avec des filtres très précis, il peut ne rester aucune région avec assez de campagnes
            if len(classement) == 0:
                st.info("Pas assez de campagnes avec ces filtres pour classer les régions "
                        "(il faut au moins 5 campagnes pour un canal dans une région).")
            else:
                # Le podium des régions
                medailles = ["🥇", "🥈", "🥉"]   # médailles des 3 premières régions
                cartes = []
                for rang, (_, ligne) in enumerate(classement.head(3).iterrows()):   # head(3) = les 3 premières lignes
                    cartes.append(carte_icone(medailles[rang], ligne["Region"], f"{ligne[critere]:.0f} %",
                                              f"{nom_critere} · {ligne['Campagnes']} campagnes",
                                              f"{ICONES_CANAL.get(ligne['Meilleur canal'], '📢')} {ligne['Meilleur canal']}"))
                if len(classement) > 3:   # la carte ⚠️ seulement s'il reste des régions après le podium
                    dernier = classement.iloc[-1]   # iloc[-1] = la dernière ligne (la région la moins performante)
                    cartes.append(carte_icone("⚠️", dernier["Region"], f"{dernier[critere]:.0f} %",
                                              "la moins performante", "à retravailler", "rouge"))
                afficher_cartes(cartes)

                c1, c2 = st.columns(2, gap="large")
                c1.dataframe(classement.round(1), width="stretch")
                fig = px.bar(classement, x=critere, y="Region", orientation="h", text_auto=".0f",
                             color="Meilleur canal", color_discrete_map=COULEURS_CANAL,
                             title=f"Régions classées par {nom_critere} (%)",
                             category_orders={"Region": list(classement["Region"])})   # garde l'ordre du classement (la meilleure en haut)
                fig.update_yaxes(title=None)
                c2.plotly_chart(fig, width="stretch")

            # Réponse à la question
            # st.success = un encadré vert
            st.success("""
                **Réponse à la question (sur toutes les données) :**
                - **18-24 ans** → **TikTok sur mobile** (Instagram mobile juste derrière).
                - **25-34 ans** → **LinkedIn sur ordinateur**, puis Google Ads.
                - **35-49 ans** → **LinkedIn sur ordinateur** et **Facebook**.
                - **50 ans et +** → **E-mail sur ordinateur** ; TikTok et Instagram y perdent de l'argent.
                - **Régions** : l'**Île-de-France** est la plus rentable, l'**Occitanie** la moins rentable.
            """)

        # ------------------------------------------------------------
        # 💡 STRATÉGIES MARKETING
        # ------------------------------------------------------------
        with tab_strategies:
            st.markdown("#### Stratégies pour mieux toucher chaque population")
            s1, s2 = st.columns(2, gap="large")
            with s1:
                with st.container(border=True):
                    st.markdown("**👟 18-24 ans — miser sur la vidéo courte**")
                    st.markdown("- Budget prioritaire sur **TikTok et Instagram, en mobile**.\n"
                                "- Formats courts (Reels, TikTok), contenus créés par des utilisateurs, micro-influenceurs.\n"
                                "- **Arrêter LinkedIn et l'e-mail** pour cette cible : très peu rentables.")
                with st.container(border=True):
                    st.markdown("**💼 25-34 ans — expertise et recherche**")
                    st.markdown("- **LinkedIn sur ordinateur** pour les contenus experts.\n"
                                "- **Google Ads** pour capter les personnes qui cherchent déjà un produit.\n"
                                "- Relancer les visiteurs (retargeting) qui n'ont pas acheté.")
            with s2:
                with st.container(border=True):
                    st.markdown("**🏡 35-49 ans — LinkedIn + Facebook**")
                    st.markdown("- Combiner **LinkedIn** (ordinateur) et **publicités Facebook** ciblées.\n"
                                "- **Réduire TikTok et Instagram** : ROI négatif ou faible.\n"
                                "- Adapter par région : Facebook marche très bien en Occitanie.")
                with st.container(border=True):
                    st.markdown("**📩 50 ans et + — fidéliser par e-mail**")
                    st.markdown("- **Newsletters personnalisées**, lues sur ordinateur.\n"
                                "- Compléter avec **Facebook**, apprécié de cette cible.\n"
                                "- **Ne plus investir sur TikTok et Instagram** pour cette cible.")

            with st.container(border=True):
                st.markdown("**🗺️ Régions et appareils**")
                st.markdown("- **Renforcer l'Île-de-France** (meilleur ROI) et adapter le mix canal à chaque région "
                            "grâce au classement de l'onglet *Analyse de marché*.\n"
                            "- **Tester de nouvelles approches en Occitanie et en PACA**, les régions les moins rentables.\n"
                            "- Des **pages mobiles rapides** pour TikTok/Instagram, des **pages ordinateur soignées** "
                            "pour LinkedIn et l'e-mail.")

            # Simulateur : que se passe-t-il si on déplace du budget vers le meilleur canal ?
            st.markdown("#### 🧮 Simulateur : déplacer du budget vers le meilleur canal")
            st.caption("Pour chaque tranche d'âge, on déplace une partie du budget des canaux moins rentables "
                       "vers le canal le plus rentable de cette tranche. "
                       "Hypothèse simple : le ROI de chaque canal reste le même.")
            pourcentage = st.slider("Part du budget à déplacer (%)", 0, 50, 20, step=5)   # slider = curseur : de 0 à 50 %, 20 % au départ, par pas de 5

            t = resume(df, ["Tranche_age", "Canal"])
            t = t[t["Campagnes"] >= MIN]
            lignes = []
            for age in t["Tranche_age"].unique():   # on refait le calcul pour chaque tranche d'âge
                canaux_age = t[t["Tranche_age"] == age]
                meilleur = canaux_age.sort_values("ROI", ascending=False).iloc[0]   # le canal le plus rentable de cette tranche
                autres = canaux_age[canaux_age["Canal"] != meilleur["Canal"]]   # tous les autres canaux (ceux à qui on prend du budget)
                budget_deplace = (autres["Budget"] * pourcentage / 100).sum()   # le budget retiré aux autres canaux
                # gain = budget déplacé x (ROI du meilleur canal - ROI de l'ancien canal)
                gain = (autres["Budget"] * pourcentage / 100 * (meilleur["ROI"] - autres["ROI"]) / 100).sum()
                lignes.append([age, meilleur["Canal"], budget_deplace, gain])   # une ligne du tableau de résultats
            simulation = pd.DataFrame(lignes, columns=["Tranche d'âge", "Canal renforcé",
                                                       "Budget déplacé (€)", "Chiffre d'affaires en plus (€)"])

            m1, m2 = st.columns(2)
            m1.metric("Budget déplacé", f"{simulation['Budget déplacé (€)'].sum():,.0f} €".replace(",", " "))
            m2.metric("Chiffre d'affaires en plus (estimé)",
                      f"{simulation.iloc[:, 3].sum():,.0f} €".replace(",", " "),   # iloc[:, 3] = la 4e colonne (chiffre d'affaires en plus)
                      "à budget total identique")
            st.dataframe(simulation.round(0), width="stretch", hide_index=True)

        # ------------------------------------------------------------
        # 🤖 IA & PRÉDICTION
        # ------------------------------------------------------------
        with tab_ia:
            # --- 1) Analyse rédigée par Claude (LLM) ---
            st.markdown("#### 🧠 1. Analyse marketing rédigée par l'IA (Claude)")
            st.caption("Claude lit les chiffres des campagnes sélectionnées (filtres de la barre latérale) "
                       "et rédige une analyse avec des recommandations.")
            if IA_ACTIVE:
                if st.button("✨ Générer l'analyse avec Claude", type="primary"):
                    consignes = ("Tu es un expert en marketing digital et en analyse de données. "
                                 "Réponds en français, de façon claire et structurée, en Markdown.")
                    demande = ("Voici les résultats de campagnes de marketing digital :\n\n"
                               + contexte_donnees(df) +
                               "\n\nRédige une analyse courte (250 mots maximum) avec : "
                               "1) les 3 enseignements clés, 2) les risques ou points faibles, "
                               "3) 3 recommandations concrètes pour mieux répartir le budget. "
                               "Appuie-toi uniquement sur ces chiffres.")
                    with st.container(border=True):
                        st.session_state.analyse_ia = st.write_stream(   # le texte s'affiche en direct
                            claude_stream(consignes, [{"role": "user", "content": demande}]))
                elif "analyse_ia" in st.session_state:   # on réaffiche la dernière analyse générée
                    with st.container(border=True):
                        st.markdown(st.session_state.analyse_ia)
            else:
                st.info("🔑 Ajoute une clé API Anthropic dans la barre latérale pour que Claude rédige l'analyse. "
                        "En attendant, voici l'analyse automatique (règles simples) :")
                with st.container(border=True):
                    st.markdown(analyse_automatique(df))

            # --- 2) Modèle de machine learning ---
            st.markdown("#### 🌲 2. Modèle prédictif (machine learning)")
            st.caption("Une forêt aléatoire (Random Forest, scikit-learn) apprend sur toutes les campagnes "
                       "à prédire le chiffre d'affaires à partir du canal, de la cible, de l'appareil, "
                       "de la région, de l'objectif et du budget.")
            modele, colonnes_modele, r2, erreur, importances = entrainer_modele(df_complet)
            afficher_cartes([
                carte_icone("🎯", "Précision (R²)", f"{r2:.2f}", "1 = parfait · 0 = inutile",
                            "bon modèle" if r2 >= 0.6 else "modèle moyen", "vert" if r2 >= 0.6 else "orange"),
                carte_icone("📏", "Erreur moyenne", euros(erreur), "par campagne (sur des données de test)"),
                carte_icone("🧪", "Données de test", f"{int(len(df_complet) * 0.2)}", "campagnes jamais vues par le modèle"),
                carte_icone("🏆", "Facteur n°1", importances.index[-1], "ce qui influence le plus le CA"),
            ])
            fig = px.bar(x=importances.values * 100, y=importances.index, orientation="h",
                         text=[f"{v * 100:.0f} %" for v in importances.values],
                         color_discrete_sequence=[ORANGE], title="Ce qui influence le plus le chiffre d'affaires")
            fig.update_layout(xaxis_title="Importance (%)", yaxis_title=None, height=330)
            st.plotly_chart(fig, width="stretch")

            # --- 3) Simulateur : l'IA prédit le résultat d'une nouvelle campagne ---
            st.markdown("#### 🔮 3. Simuler une nouvelle campagne")
            st.caption("Choisis une cible et un budget : le modèle prédit le chiffre d'affaires "
                       "pour chaque canal et chaque appareil, et recommande la meilleure combinaison.")
            p1, p2, p3 = st.columns(3)
            age_choisi = p1.selectbox("Tranche d'âge", sorted(df_complet["Tranche_age"].unique()), key="ia_age")
            region_choisie = p2.selectbox("Région", sorted(df_complet["Region"].unique()), key="ia_region")
            objectif_choisi = p3.selectbox("Objectif", sorted(df_complet["Objectif"].unique()), key="ia_objectif")
            p4, p5 = st.columns(2)
            genre_choisi = p4.selectbox("Genre", sorted(df_complet["Genre"].unique()), key="ia_genre")
            budget_choisi = p5.number_input("Budget (€)", min_value=50, max_value=20000, value=1000, step=50)

            # On crée toutes les combinaisons possibles canal x appareil pour cette cible
            essais = pd.DataFrame([{"Canal": canal, "Appareil": appareil, "Tranche_age": age_choisi,
                                    "Region": region_choisie, "Objectif": objectif_choisi,
                                    "Genre": genre_choisi, "Budget": budget_choisi}
                                   for canal in sorted(df_complet["Canal"].unique())
                                   for appareil in sorted(df_complet["Appareil"].unique())])
            essais["CA prédit (€)"] = modele.predict(preparer_X(essais, colonnes_modele))   # la prédiction
            essais["ROI prédit (%)"] = (essais["CA prédit (€)"] - budget_choisi) / budget_choisi * 100
            essais = essais.sort_values("CA prédit (€)", ascending=False)
            top = essais.iloc[0]   # la meilleure combinaison

            afficher_cartes([
                carte_icone(ICONES_CANAL.get(top["Canal"], "📢"), "Canal recommandé", top["Canal"],
                            f"{ICONES_APPAREIL.get(top['Appareil'], '')} sur {top['Appareil'].lower()}"),
                carte_icone("💶", "Chiffre d'affaires prédit", euros(top["CA prédit (€)"]), f"pour {euros(budget_choisi)} investis"),
                carte_icone("📈", "ROI prédit", f"{top['ROI prédit (%)']:.0f} %", "rentabilité estimée",
                            "rentable" if top["ROI prédit (%)"] > 0 else "non rentable",
                            "vert" if top["ROI prédit (%)"] > 0 else "rouge"),
            ])
            essais["Combinaison"] = essais["Canal"] + " · " + essais["Appareil"]
            fig = px.bar(essais.head(10).iloc[::-1], x="ROI prédit (%)", y="Combinaison", orientation="h",
                         color="Canal", color_discrete_map=COULEURS_CANAL, text_auto=".0f",
                         title=f"Top 10 des combinaisons prédites — {age_choisi}, {region_choisie}")
            fig.update_layout(yaxis_title=None, showlegend=False, height=420)
            st.plotly_chart(fig, width="stretch")
            st.caption("⚠️ Une prédiction est une estimation : elle se base sur les campagnes passées du dataset.")

        # ------------------------------------------------------------
        # 📊 EXPLORATION (une bibliothèque par sous-onglet)
        # ------------------------------------------------------------
        with tab_graph:
            sous_plotly, sous_altair, sous_holoviews = st.tabs(["Plotly", "Altair", "HoloViews"])   # des sous-onglets : un par bibliothèque de graphiques

            with sous_plotly:
                c1, c2 = st.columns(2)
                fig = px.bar(par_canal.sort_values("Chiffre_affaires", ascending=False),
                             x="Canal", y="Chiffre_affaires", color="Canal", text_auto=".2s",
                             color_discrete_map=COULEURS_CANAL, title="Chiffre d'affaires par canal (€)")
                fig.update_layout(showlegend=False)
                c1.plotly_chart(fig, width="stretch")

                fig = px.pie(par_canal, names="Canal", values="Budget", hole=0.55, color="Canal",   # pie = camembert ; hole=0.55 en fait un « donut »
                             color_discrete_map=COULEURS_CANAL, title="Répartition du budget par canal")
                c2.plotly_chart(fig, width="stretch")

                par_mois = df.groupby("Mois")[["Budget", "Chiffre_affaires"]].sum().reset_index()   # total du budget et du chiffre d'affaires pour chaque mois
                fig = px.line(par_mois, x="Mois", y=["Budget", "Chiffre_affaires"], markers=True,
                              color_discrete_sequence=[ORANGE, BLEU_CLAIR],
                              title="Budget vs chiffre d'affaires par mois (€)")
                fig.update_layout(legend_title=None)
                st.plotly_chart(fig, width="stretch")

            with sous_altair:
                c1, c2 = st.columns(2)
                chart = alt.Chart(par_canal).mark_bar(cornerRadiusEnd=4).encode(
                    x=alt.X("ROI:Q", title="ROI (%)"),
                    y=alt.Y("Canal:N", sort="-x", title=None),
                    color=alt.Color("Canal:N", scale=echelle_canal, legend=None),
                    tooltip=["Canal", alt.Tooltip("ROI:Q", format=".0f")]
                ).properties(title="ROI par canal", height=300)
                c1.altair_chart(chart, width="stretch")

                chart = alt.Chart(par_canal).mark_bar(cornerRadiusEnd=4).encode(
                    x=alt.X("Canal:N", sort="-y", title=None),
                    y=alt.Y("CTR:Q", title="CTR (%)"),
                    color=alt.Color("Canal:N", scale=echelle_canal, legend=None),
                    tooltip=["Canal", alt.Tooltip("CTR:Q", format=".2f")]
                ).properties(title="Taux de clic (CTR) par canal", height=300)
                c2.altair_chart(chart, width="stretch")

                selection = alt.selection_interval()   # permet de sélectionner une zone à la souris
                chart = alt.Chart(df).mark_circle(size=40, opacity=0.6).encode(
                    x=alt.X("Budget:Q", title="Budget (€)"),
                    y=alt.Y("Chiffre_affaires:Q", title="Chiffre d'affaires (€)"),
                    color=alt.condition(selection, alt.Color("Canal:N", scale=echelle_canal), alt.value("lightgray")),   # points en couleur dans la zone choisie, en gris ailleurs
                    tooltip=["ID_Campagne", "Canal", "Tranche_age", "Region", "Budget", "Chiffre_affaires"]
                ).add_params(selection).properties(
                    title="Budget vs chiffre d'affaires (sélectionne une zone à la souris)", height=400)
                st.altair_chart(chart, width="stretch")

            def afficher_holoviews(graphique, hauteur=450):
                """Transforme un graphique HoloViews en page HTML et l'affiche."""
                html = file_html(hv.render(graphique, backend="bokeh"), INLINE,
                                 theme=built_in_themes["dark_minimal"])        # thème sombre
                html = html.replace("<body>", '<body style="background:#131C2E; margin:0;">')
                # HoloViews ajoute un lien vers un fichier de Panel qui n'existe pas dans Streamlit
                # (cela créait une erreur dans la console du navigateur) : on retire cette ligne
                html = re.sub(r'<script[^>]*src="static/extensions/panel[^"]*"[^>]*></script>', "", html)   # fond foncé autour du graphique (thème sombre)
                if hasattr(st, "iframe"):   # selon la version de Streamlit, on n'utilise pas la même fonction
                    st.iframe(html, height=hauteur)
                else:
                    components.html(html, height=hauteur)

            with sous_holoviews:
                par_region = df.groupby("Region")["Conversions"].sum().reset_index()
                barres = hv.Bars(par_region, kdims="Region", vdims="Conversions").opts(   # kdims = l'axe des catégories, vdims = la valeur mesurée
                    title="Conversions par région", color=BLEU_CLAIR, tools=["hover"], width=900, height=380)
                afficher_holoviews(barres)

                par_appareil = resume(df, ["Appareil"])
                barres = hv.Bars(par_appareil, kdims="Appareil", vdims="Taux_conversion").opts(
                    title="Taux de conversion selon l'appareil (%)", color=ORANGE,
                    tools=["hover"], width=900, height=380)
                afficher_holoviews(barres)

        # ------------------------------------------------------------
        # 📐 STATISTIQUES
        # ------------------------------------------------------------
        with tab_stats:
            indicateurs = ["Budget", "Clics", "Conversions", "Chiffre_affaires", "CTR", "Taux_conversion", "ROI"]

            st.markdown("#### Statistiques descriptives")
            st.caption("Moyenne = valeur typique · Écart-type = à quel point les valeurs sont dispersées · "
                       "Médiane = la valeur du milieu")
            stats = df[indicateurs].describe().round(1)   # describe() calcule d'un coup moyenne, écart-type, min, max...
            stats.index = ["Nombre", "Moyenne", "Écart-type", "Minimum", "25 %", "Médiane", "75 %", "Maximum"]   # on traduit les noms des lignes en français
            st.dataframe(stats, width="stretch")

            st.markdown("#### ROI (%) par canal")
            roi_canal = df.groupby("Canal")["ROI"].agg(["count", "mean", "median", "std", "min", "max"]).round(1)   # plusieurs statistiques du ROI, pour chaque canal
            roi_canal.columns = ["Campagnes", "Moyenne", "Médiane", "Écart-type", "Minimum", "Maximum"]
            st.dataframe(roi_canal.sort_values("Moyenne", ascending=False), width="stretch")

            c1, c2 = st.columns(2)
            fig = px.box(df, x="Canal", y="ROI", color="Canal", color_discrete_map=COULEURS_CANAL,   # box = boîte à moustaches (montre comment les valeurs sont réparties)
                         title="Répartition du ROI par canal")
            fig.update_layout(showlegend=False)
            c1.plotly_chart(fig, width="stretch")
            c1.caption("La boîte contient la moitié des campagnes ; le trait au milieu est la médiane.")

            correlations = df[indicateurs].corr().round(2)   # corr() mesure si deux indicateurs évoluent ensemble (-1 à 1)
            fig = px.imshow(correlations, text_auto=True, color_continuous_scale="RdBu",
                            zmin=-1, zmax=1, title="Corrélations entre les indicateurs")
            c2.plotly_chart(fig, width="stretch")
            c2.caption("Proche de 1 : les deux montent ensemble · proche de 0 : aucun lien.")

        # ------------------------------------------------------------
        # 🗂️ DONNÉES
        # ------------------------------------------------------------
        with tab_data:
            st.dataframe(df)
            st.caption(f"Taille : {df.shape[0]} lignes × {df.shape[1]} colonnes")
            st.download_button("Télécharger les données filtrées (CSV)",   # bouton pour télécharger le tableau filtré
                               df.to_csv(index=False).encode("utf-8"), "campagnes_filtrees.csv", "text/csv")   # on transforme le tableau en fichier CSV

        if st.button("Envoyer des ballons ! 🎈"):
            st.balloons()   # petite animation de ballons 🎈


# ============================================================
# PARTIE 3 : LE CHATBOT
# ============================================================
# Un chatbot simple "par mots-clés" : il cherche des mots dans la question
# et répond avec mon CV ou avec les résultats calculés sur le dataset.

def sans_accents(texte):
    """'Expérience' -> 'experience' : plus facile pour chercher des mots-clés."""
    texte = unicodedata.normalize("NFD", texte.lower())   # lower() met en minuscules ; NFD sépare la lettre de son accent
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")   # on garde tout sauf les accents (catégorie « Mn »)


def mot_present(mot, question):
    """Vrai si un mot de la question COMMENCE par `mot`.
    Exemple : « ile » est trouvé dans « ile-de-france » mais PAS dans « mobile »."""
    return re.search(r"\b" + re.escape(mot), question) is not None   # \b = « début de mot »


def contient(question, mots):
    """Vrai si la question contient au moins un des mots de la liste."""
    return any(mot_present(mot, question) for mot in mots)   # any = vrai si AU MOINS UN mot est trouvé


# Le « cerveau » du chatbot : on teste les mots-clés un par un, dans l'ordre.
# Dès qu'un test est vrai, on renvoie (return) la réponse et la fonction s'arrête.
def repondre(question):
    q = sans_accents(question)   # on simplifie la question : minuscules, sans accents

    # --- Questions sur le dataset ---
    tranches = {"18": "18-24 ans", "jeune": "18-24 ans", "25": "25-34 ans", "30": "25-34 ans",   # mot trouvé dans la question -> tranche d'âge correspondante
                "35": "35-49 ans", "40": "35-49 ans", "50": "50 ans et +", "senior": "50 ans et +"}
    for mot, tranche in tranches.items():
        if mot_present(mot, q) and not mot_present(mot + "0", q):   # « 25 » oui, mais pas « 250 »
            m = meilleurs_par(df_complet, "Tranche_age")   # on utilise df_complet : le chatbot répond sur TOUTES les données, pas les données filtrées
            m = m[m["Tranche_age"] == tranche]
            if len(m) == 0:   # tranche absente du fichier -> on passe au mot suivant
                continue
            ligne = m.iloc[0]   # la ligne de cette tranche d'âge
            return (f"Pour les **{tranche}**, le meilleur choix est **{ligne['Canal']} sur "
                    f"{ligne['Appareil'].lower()}**, avec un ROI de **{ligne['ROI']:.0f} %**. "
                    "Tu trouveras le détail dans *Partie 2 → Analyse de marché*.")

    for nom_region in df_complet["Region"].unique():   # on regarde si une région est citée dans la question
        if mot_present(sans_accents(nom_region).split("-")[0], q):   # ex : « Île-de-France » -> on cherche juste « ile »
            d = df_complet[df_complet["Region"] == nom_region]
            classement = resume(df_complet, ["Region"]).sort_values("ROI", ascending=False).reset_index(drop=True)
            rang = classement.index[classement["Region"] == nom_region][0] + 1   # +1 car Python compte à partir de 0
            t = resume(d, ["Canal"]).sort_values("ROI", ascending=False).iloc[0]
            return (f"**{nom_region}** est classée **{rang}e sur 6** en rentabilité. "
                    f"Son canal le plus rentable est **{t['Canal']}** (ROI {t['ROI']:.0f} %).")

    if contient(q, ["region"]):
        classement = resume(df_complet, ["Region"]).sort_values("ROI", ascending=False)
        liste = "\n".join(f"{i}. {r} — ROI {v:.0f} %"
                          for i, (r, v) in enumerate(zip(classement["Region"], classement["ROI"]), 1))
        return "Voici le classement des régions par ROI :\n\n" + liste

    if contient(q, ["strategie", "recommand", "conseil", "ameliorer"]):
        return ("Mes recommandations : **TikTok/Instagram mobile** pour les 18-24 ans, **LinkedIn** "
                "et **Google Ads** pour les 25-49 ans, **l'e-mail** pour les 50 ans et +, et renforcer "
                "l'**Île-de-France**. Le simulateur de l'onglet *Stratégies* estime le gain si on "
                "déplace du budget vers les meilleurs canaux.")

    if contient(q, ["meilleur canal", "canal", "roi", "rentable"]):
        t = resume(df_complet, ["Canal"]).sort_values("ROI", ascending=False)
        return (f"Sur l'ensemble des données, le canal le plus rentable est **{t.iloc[0]['Canal']}** "
                f"(ROI {t.iloc[0]['ROI']:.0f} %) et le moins rentable est **{t.iloc[-1]['Canal']}** "
                f"(ROI {t.iloc[-1]['ROI']:.0f} %). Mais le meilleur canal **dépend de l'âge** : "
                "demande-moi par exemple « meilleur canal pour les 18-24 ans ».")

    if contient(q, ["appareil", "mobile", "ordinateur", "tablette"]):
        return ("Le **mobile** est le meilleur appareil pour TikTok et Instagram, l'**ordinateur** "
                "pour LinkedIn, Google Ads et l'e-mail.")

    if contient(q, ["dataset", "donnees", "projet", "dashboard", "question"]):
        return ("Mon projet analyse **3 000 campagnes de marketing digital** (7 canaux, 6 régions, "
                "4 tranches d'âge). Ma question : *quel canal et quel appareil privilégier pour chaque "
                "population, et quelles régions sont les plus rentables ?* Tout est dans la **Partie 2**.")

    # --- Questions sur le CV ---
    # Si aucune question sur les données n'a été reconnue, on teste les questions sur mon CV
    if contient(q, ["experience", "stage", "travail", "maison", "smabtp"]):
        return ("J'ai 3 expériences :\n\n"
                "- **Stage SEO / SEA — Maison des Travaux** (juin-juillet 2026, Charenton-le-Pont)\n"
                "- **Stage — SMABTP** (2026, Paris) : Excel, contenus, analyse de la concurrence\n"
                "- **Entraîneuse de jeunes joueurs de football** (2024, Créteil)")

    if contient(q, ["formation", "etude", "efrei", "ecole", "bac", "toronto", "canada", "iiac"]):
        return ("- **Bachelor Marketing Digital, Data & IA** — Efrei Paris (2024-2027)\n"
                "- **Échange académique à l'IIAC**, Toronto (avril-juin 2026) : marketing et Power BI\n"
                "- **Bac SES / HGGSP, option Maths** — Lycée Guillaume Apollinaire, Thiais")

    if contient(q, ["competence", "outil", "logiciel", "excel", "power bi", "python", "canva", "equipe"]):
        return ("**Data** : Excel, Power BI, Python, Streamlit · **Marketing** : SEO/SEA, réseaux sociaux, "
                "création de contenu, analyse de la concurrence · **Design** : Canva, Wix, Photoshop, Illustrator.")

    if contient(q, ["langue", "anglais", "creole"]):
        return "Je parle **français** (langue maternelle), **créole** (C1) et **anglais** (B2)."

    if contient(q, ["alternance", "rythme", "disponib", "recrut"]):
        return ("Je recherche une **alternance** avec un rythme de **2 semaines en entreprise / "
                "1 semaine à l'école**. N'hésitez pas à me contacter !")

    if contient(q, ["contact", "mail", "email", "linkedin", "joindre"]):
        return ("✉️ **johany.pancrate@efrei.net** · 🔗 linkedin.com/in/johany-pancrate · "
                "📍 Choisy-le-Roi")

    if contient(q, ["interet", "loisir", "passion", "hobby", "football", "dessin"]):
        return "Mes centres d'intérêt : ⚽ **football**, 🎨 **dessin** et 📢 **publicité**."

    if contient(q, ["qui", "presente", "profil", "toi"]):
        return ("Je suis **Johany Pancrate**, étudiante en Bachelor Marketing Digital, Data & IA à "
                "l'Efrei Paris. Je recherche une alternance et j'aime allier marketing, contenu et data.")

    if contient(q, ["bonjour", "salut", "hello", "coucou"]):
        return "Bonjour ! 👋 Pose-moi une question sur mon parcours ou sur mon projet de données."

    # Aucun mot-clé reconnu -> réponse par défaut avec des exemples
    return ("Je n'ai pas compris 🤔. Essaie avec des mots comme : **expériences**, **formations**, "
            "**compétences**, **contact**, **meilleur canal pour les 18-24 ans**, **Île-de-France**, "
            "**stratégies**.")


# Les consignes données à Claude pour le chatbot : qui il est, ce qu'il sait, comment répondre
PROFIL_TEXTE = """
Johany Pancrate — étudiante en Bachelor Marketing Digital, Data & IA à l'Efrei Paris (Villejuif, 2024-2027).
Recherche une alternance (rythme : 2 semaines en entreprise / 1 semaine à l'école). Habite à Choisy-le-Roi.
Contact : johany.pancrate@efrei.net · linkedin.com/in/johany-pancrate
Expériences :
- Stage SEO / SEA — Maison des Travaux (juin-juillet 2026, Charenton-le-Pont) : actions SEO et SEA pour la
  visibilité dans la rénovation extérieure, contenus réseaux sociaux, analyse de données.
- Stage — SMABTP (2026, Paris) : plannings sous Excel, contenus (tweets, supports de communication), analyse de la concurrence.
- Entraîneuse de jeunes joueurs de football (2024, Créteil).
Formations : Bachelor Efrei (2024-2027) ; échange académique à l'IIAC, Toronto, Canada (avril-juin 2026,
marketing et Power BI en anglais) ; Bac SES / HGGSP option Maths, Lycée Guillaume Apollinaire, Thiais (2021-2024).
Compétences : Excel, Power BI, Python, Streamlit, SEO/SEA, réseaux sociaux, création de contenu, analyse de la
concurrence, Canva, Wix, Photoshop, Illustrator. Langues : français (maternelle), créole (C1), anglais (B2).
Centres d'intérêt : football, dessin, publicité.
Projet : ce dashboard Streamlit qui analyse 3 000 campagnes de marketing digital (données fictives créées pour
le projet) pour répondre à la question : quel canal et quel appareil privilégier pour chaque population,
et quelles régions sont les plus rentables ? Il contient aussi un modèle de machine learning (Random Forest).
"""

CONSIGNES_CHATBOT = ("Tu es l'assistant du portfolio de Johany Pancrate. Tu réponds aux visiteurs (recruteurs, "
                     "professeurs) en français, de façon chaleureuse, claire et courte (5 phrases maximum, "
                     "Markdown autorisé). Tu parles de Johany à la 3e personne, ou à la 1re si on s'adresse à elle. "
                     "N'invente rien : si une information n'est pas ci-dessous, dis-le simplement.\n\n"
                     "PROFIL :\n" + PROFIL_TEXTE +
                     "\nRÉSULTATS DU DATASET (toutes les campagnes) :\n" + contexte_donnees(df_complet))


with partie_chat:
    st.write("")
    st.subheader("🤖 Explore mon profil et mon projet")
    if IA_ACTIVE:
        st.caption("Pose une question sur mon CV ou sur les résultats de mon analyse. "
                   f"Le chatbot est propulsé par **Claude** (LLM d'Anthropic, modèle {MODELE_CLAUDE}).")
    else:
        st.caption("Pose une question sur mon CV ou sur les résultats de mon analyse. "
                   "Mode sans clé API : le chatbot répond par mots-clés. "
                   "Ajoute une clé Anthropic dans la barre latérale pour activer Claude.")

    # La mémoire de la conversation (elle reste quand la page se recharge)
    if "messages" not in st.session_state:   # session_state = la mémoire de Streamlit (elle garde les messages quand la page se recharge)
        st.session_state.messages = [{"role": "assistant",
                                      "content": "Bonjour ! 👋 Je suis le chatbot de Johany. "
                                                 "Que veux-tu savoir ?"}]

    # Des boutons de questions rapides
    suggestions = ["Quelles sont tes expériences ?", "Meilleur canal pour les 18-24 ans ?",
                   "Classement des régions", "Quelles stratégies proposes-tu ?"]
    question_bouton = None   # par défaut, aucun bouton n'a été cliqué
    boutons = st.columns(len(suggestions))
    for bouton, texte in zip(boutons, suggestions):
        if bouton.button(texte, width="stretch"):   # button(...) renvoie True au moment du clic
            question_bouton = texte

    # La zone où l'on écrit sa question
    question = st.chat_input("Écris ta question ici…") or question_bouton   # or = si rien n'est écrit, on prend la question du bouton cliqué

    # On affiche d'abord toute la conversation déjà mémorisée
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):   # une bulle : « user » (moi) ou « assistant » (le chatbot)
            st.markdown(message["content"])

    if question:
        st.session_state.messages.append({"role": "user", "content": question})   # on mémorise la question…
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            if IA_ACTIVE:
                # Claude (LLM) : on lui donne mon profil + les résultats du dataset, puis la conversation
                historique = [m for m in st.session_state.messages if m["role"] in ("user", "assistant")]
                while historique and historique[0]["role"] == "assistant":   # Claude veut commencer par un message « user »
                    historique.pop(0)
                reponse = st.write_stream(claude_stream(CONSIGNES_CHATBOT, historique[-12:]))   # 12 derniers messages
            else:
                reponse = repondre(question)   # mode sans clé : le chatbot par mots-clés
                st.markdown(reponse)
        st.session_state.messages.append({"role": "assistant", "content": reponse})   # …et la réponse du chatbot

# Pied de page, affiché tout en bas
st.markdown('<p class="pied">Réalisé par Johany Pancrate · Efrei Paris · Python, Streamlit, scikit-learn & Claude (Anthropic)</p>',
            unsafe_allow_html=True)
