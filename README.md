# 📱 Portfolio & Dashboard Marketing Digital avec IA — Johany Pancrate

**Projet TP-PROJ — LLM & IA** · Bachelor Marketing Digital, Data & IA — Efrei Paris
Numéro étudiant : **20242059**

🔗 **Application en ligne : https://johany-pancrate-marketing-ia.streamlit.app**

Application **Streamlit** qui réunit mon portfolio interactif, l'analyse d'un jeu de données marketing
(3 000 campagnes digitales) et une **intelligence artificielle** : un LLM (**Claude**, d'Anthropic)
et un modèle de **machine learning** (Random Forest, scikit-learn).

---

## 🎯 Ce que contient l'application (correspondance avec la consigne)

| Consigne | Où le trouver dans l'application |
|---|---|
| **1. Portfolio interactif (LLM + Streamlit)** | **Partie 1 — Mon CV** : profil, expériences, formations, compétences, frise du parcours, carte des compétences. **Partie 3 — Chatbot** : un assistant propulsé par **Claude** répond aux questions sur mon profil et mon projet. |
| **2. Analyse de données marketing (Python + IA)** | **Partie 2 — Mon dataset** : nettoyage des données, calcul des KPIs (CTR, taux de conversion, ROI), analyse de marché (quel canal et quel appareil pour chaque population, classement des régions), statistiques descriptives et corrélations. |
| **3. Dashboard interactif** | **Partie 2** : filtres dans la barre latérale (canal, âge, genre, région), cartes de chiffres clés, graphiques **Plotly**, **Altair** et **HoloViews**, simulateur de budget, téléchargement des données filtrées. |
| **4. Intégration de l'IA / des LLM** | Onglet **🤖 IA & Prédiction** : (1) **Claude rédige une analyse marketing** des données filtrées avec des recommandations ; (2) un **modèle Random Forest** prédit le chiffre d'affaires d'une campagne (R² ≈ 0,72) et montre les facteurs les plus importants ; (3) un **simulateur** recommande le meilleur canal + appareil pour une cible et un budget. **Partie 3** : chatbot LLM. |

**Question d'analyse de marché :** *quel canal (et quel appareil) faut-il privilégier pour toucher chaque
type de population, et quelles régions sont les plus rentables ?*

---

## 📁 Contenu du dossier

```
20242059_Johany_Pancrate_LLMIA/
├── app.py                              # le code de l'application (entièrement commenté)
├── campagnes_marketing_digital.xlsx    # le jeu de données (feuilles « Campagnes » et « Dictionnaire »)
├── logo_efrei.png                      # le logo de l'école
├── requirements.txt                    # les bibliothèques Python à installer
├── README.md                           # ce fichier
├── .gitignore                          # empêche de publier la clé API sur GitHub
└── .streamlit/
    ├── config.toml                     # le thème sombre de l'application
    └── secrets.toml.example            # modèle pour ajouter sa clé API Anthropic
```

> ℹ️ Sur Windows, le dossier `.streamlit` peut être masqué (son nom commence par un point).
> Il doit rester à côté de `app.py` pour que le thème s'applique.

---

## ⚙️ Installation et lancement (en local)

**Prérequis :** Python 3.10 ou plus récent.

1. **Dézipper** le dossier, puis l'ouvrir dans un terminal (ou dans VS Code : *Fichier → Ouvrir le dossier*).

2. *(Conseillé)* Créer un environnement virtuel :
   ```bash
   python -m venv .venv
   # Windows :
   .venv\Scripts\activate
   # macOS / Linux :
   source .venv/bin/activate
   ```

3. **Installer les bibliothèques :**
   ```bash
   python -m pip install -r requirements.txt
   ```

4. **Lancer l'application :**
   ```bash
   python -m streamlit run app.py
   ```
   L'application s'ouvre sur **http://localhost:8501**. Pour l'arrêter : `Ctrl + C` dans le terminal.

> ⚠️ Une application Streamlit se lance avec `streamlit run app.py`, pas avec `python app.py`.

---

## 🤖 Activer le LLM Claude (facultatif)

L'application **fonctionne entièrement sans clé API** :
- le chatbot répond alors par mots-clés ;
- l'onglet IA affiche une analyse automatique (règles simples) ;
- le modèle de machine learning et le simulateur fonctionnent toujours (ils n'ont pas besoin d'internet).

Pour activer **Claude** (chatbot LLM + analyse rédigée par l'IA), il faut une clé API Anthropic
(à créer sur https://console.anthropic.com — l'API est payante, quelques centimes suffisent pour tester).
Trois façons de la donner à l'application, au choix :

- **Le plus simple :** coller la clé dans le champ **« Clé API Anthropic »** de la barre latérale.
- **Fichier secrets :** copier `.streamlit/secrets.toml.example` en `.streamlit/secrets.toml` et y mettre la clé.
- **Variable d'environnement :** `ANTHROPIC_API_KEY`.

Le modèle utilisé est `claude-haiku-5-5` (rapide et peu coûteux). Il se change dans `app.py`
(variable `MODELE_CLAUDE`).

---

## ☁️ Déploiement (Streamlit Community Cloud)

1. Créer un dépôt **GitHub** public et y envoyer tous les fichiers du dossier
   (le fichier `secrets.toml` n'est jamais envoyé grâce au `.gitignore`).
2. Se connecter sur **https://share.streamlit.io** avec son compte GitHub → **Create app**.
3. Choisir le dépôt, la branche `main` et le fichier principal **`app.py`**.
4. Dans **Advanced settings → Secrets**, coller :
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   ```
5. Cliquer sur **Deploy**. L'application obtient une adresse du type `https://xxxx.streamlit.app`.

---

## 🧠 Détails techniques

- **Données :** 3 012 lignes avant nettoyage (budgets vides ou impossibles, doublons et « facebook » mal écrit
  sont corrigés) → 2 974 campagnes. Données fictives créées pour le projet.
- **KPIs :** CTR = clics / impressions · Taux de conversion = conversions / clics ·
  ROI = (chiffre d'affaires − budget) / budget.
- **Machine learning :** `RandomForestRegressor` (200 arbres) entraîné sur 80 % des campagnes et testé sur 20 %.
  Variables : canal, objectif, appareil, région, tranche d'âge, genre, budget (encodage one-hot).
  Résultat sur les données de test : **R² ≈ 0,72**, erreur moyenne ≈ 706 € par campagne.
- **LLM :** Claude reçoit un résumé chiffré des données (tableaux par canal, âge, appareil, région)
  et mon profil, puis répond en streaming (`st.write_stream`).
- **Bibliothèques :** Streamlit, pandas, Plotly, Altair, HoloViews/Bokeh, scikit-learn, anthropic.

---

*Réalisé par Johany Pancrate — Efrei Paris, 2026.*
