# Choix du modèle

Validation croisée à 5 plis, stratifiée et groupée par thème, sur train.csv (549 textes).

| Modèle | F1 macro | Écart-type des plis | Français | Arabe | Arabizi |
|---|---:|---:|---:|---:|---:|
| TF-IDF caracteres, C=10 | 0.813 | 0.037 | 0.795 | 0.812 | 0.813 |
| TF-IDF mots_et_caracteres, C=10 | 0.813 | 0.038 | 0.829 | 0.770 | 0.818 |
| TF-IDF mots_et_caracteres, C=1 | 0.802 | 0.052 | 0.801 | 0.770 | 0.811 |
| TF-IDF caracteres, C=1 | 0.787 | 0.042 | 0.766 | 0.789 | 0.783 |
| Embeddings MiniLM, C=10 | 0.747 | 0.031 | 0.805 | 0.744 | 0.665 |
| Embeddings MiniLM, C=1 | 0.734 | 0.054 | 0.833 | 0.714 | 0.626 |
| TF-IDF mots, C=10 | 0.733 | 0.054 | 0.750 | 0.711 | 0.734 |
| TF-IDF mots, C=1 | 0.726 | 0.056 | 0.745 | 0.689 | 0.734 |
