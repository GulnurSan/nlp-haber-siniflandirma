"""
model_egitimi.py
Üç ön işleme yöntemi (yok/stem/zeyrek) için Naive Bayes ve Logistic Regression
modellerini eğitir. Her model için:
  1) Cross-validation ile genel performansı güvenilir şekilde ölçer
  2) GridSearchCV ile en iyi hiperparametreyi sistematik olarak arar
  3) En iyi modeli tüm eğitim verisiyle yeniden eğitip test setinde dener
  4) Eğitilmiş modelleri ileride (API ve detaylı değerlendirme için) kaydeder

NEDEN CROSS-VALIDATION?
Tek bir train/test bölünmesi "şansa" bağlı olabilir - farklı bir bölünmede
farklı bir sonuç çıkabilirdi. Cross-validation, eğitim verisini K parçaya
bölüp her seferinde farklı bir parçayı doğrulama (validation) seti olarak
kullanarak K farklı performans ölçümü alır ve ortalamasını verir - bu,
"şans eseri iyi/kötü çıkma" riskini azaltan çok daha güvenilir bir ölçüm.

NEDEN GRIDSEARCHCV?
Naive Bayes'in alpha (Laplace smoothing) değeri ve Logistic Regression'ın
C (regularizasyon gücü) değeri gibi hiperparametreler, "doğru" değeri
önceden bilinmeyen ayarlardır. GridSearchCV, belirlediğimiz bir değer
listesini sistematik olarak dener (her biri için cross-validation yaparak)
ve en iyi performansı veren değeri bulur - elle tek tek denemek yerine.
"""
import pickle
import warnings
import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.metrics import accuracy_score

warnings.filterwarnings("ignore")  # LogisticRegression bazı ayarlarda uyarı verebilir, sonucu etkilemiyor

METHODS = ["yok", "stem", "zeyrek"]
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

# Hiperparametre arama uzayları
NB_PARAM_GRID = {"alpha": [0.01, 0.1, 0.5, 1.0, 2.0]}
LR_PARAM_GRID = {"C": [0.01, 0.1, 1.0, 10.0, 100.0]}

results = {}

for method in METHODS:
    print(f"\n{'='*70}")
    print(f"YÖNTEM: {method}")
    print(f"{'='*70}")

    with open(f"../data/tfidf_{method}.pkl", "rb") as f:
        data = pickle.load(f)
    X_train, X_test = data["X_train"], data["X_test"]
    y_train, y_test = data["y_train"], data["y_test"]

    results[method] = {}

    # -----------------------------------------------------------------
    # NAIVE BAYES
    # -----------------------------------------------------------------
    print("\n--- Naive Bayes (MultinomialNB) ---")

    # Önce varsayılan parametrelerle basit cross-validation
    nb_default = MultinomialNB()
    cv_scores = cross_val_score(nb_default, X_train, y_train, cv=CV, scoring="accuracy")
    print(f"Varsayılan alpha=1.0 ile 5-fold CV doğruluğu: "
          f"{cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    print(f"  Fold bazında sonuçlar: {np.round(cv_scores, 4)}")

    # GridSearchCV ile en iyi alpha'yı ara
    nb_grid = GridSearchCV(MultinomialNB(), NB_PARAM_GRID, cv=CV, scoring="accuracy")
    nb_grid.fit(X_train, y_train)
    print(f"En iyi alpha: {nb_grid.best_params_['alpha']} "
          f"(CV doğruluğu: {nb_grid.best_score_:.4f})")

    # En iyi modeli test setinde dene
    nb_best = nb_grid.best_estimator_
    nb_test_acc = accuracy_score(y_test, nb_best.predict(X_test))
    print(f"Test seti doğruluğu (en iyi model): {nb_test_acc:.4f}")

    results[method]["naive_bayes"] = {
        "model": nb_best,
        "cv_score": nb_grid.best_score_,
        "test_accuracy": nb_test_acc,
        "best_params": nb_grid.best_params_,
    }

    # -----------------------------------------------------------------
    # LOGISTIC REGRESSION
    # -----------------------------------------------------------------
    print("\n--- Logistic Regression ---")

    lr_default = LogisticRegression(max_iter=1000)
    cv_scores = cross_val_score(lr_default, X_train, y_train, cv=CV, scoring="accuracy")
    print(f"Varsayılan C=1.0 ile 5-fold CV doğruluğu: "
          f"{cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    print(f"  Fold bazında sonuçlar: {np.round(cv_scores, 4)}")

    lr_grid = GridSearchCV(
        LogisticRegression(max_iter=1000), LR_PARAM_GRID, cv=CV, scoring="accuracy"
    )
    lr_grid.fit(X_train, y_train)
    print(f"En iyi C: {lr_grid.best_params_['C']} "
          f"(CV doğruluğu: {lr_grid.best_score_:.4f})")

    lr_best = lr_grid.best_estimator_
    lr_test_acc = accuracy_score(y_test, lr_best.predict(X_test))
    print(f"Test seti doğruluğu (en iyi model): {lr_test_acc:.4f}")

    results[method]["logistic_regression"] = {
        "model": lr_best,
        "cv_score": lr_grid.best_score_,
        "test_accuracy": lr_test_acc,
        "best_params": lr_grid.best_params_,
    }

    # Eğitilmiş modelleri kaydet (Gün 6 detaylı değerlendirme ve Gün 8 API için)
    with open(f"../data/models_{method}.pkl", "wb") as f:
        pickle.dump({
            "naive_bayes": nb_best,
            "logistic_regression": lr_best,
            "vectorizer": data["vectorizer"],
        }, f)

# ---------------------------------------------------------------------------
# TÜM SONUÇLARI ÖZET TABLO OLARAK GÖSTER
# ---------------------------------------------------------------------------
print(f"\n\n{'='*70}")
print("ÖZET TABLO - TÜM YÖNTEM VE MODEL KOMBİNASYONLARI")
print(f"{'='*70}")
print(f"{'Yöntem':<10} {'Model':<22} {'CV Skoru':<12} {'Test Skoru':<12} {'En İyi Parametre'}")
print("-" * 80)
for method in METHODS:
    for model_name in ["naive_bayes", "logistic_regression"]:
        r = results[method][model_name]
        print(f"{method:<10} {model_name:<22} {r['cv_score']:<12.4f} "
              f"{r['test_accuracy']:<12.4f} {r['best_params']}")