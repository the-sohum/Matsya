# FILE:                  backend/scripts/train_intent_classifier.py
# PURPOSE:               CLI script to train and serialize the local `scikit-learn` multilingual intent classifier from `intent_training.yaml`.
# FEATURES:              Voice assistant intent routing (F5), WhatsApp safety Q&A (F23)
# TECH:                  `PyYAML`, `scikit-learn` (`TfidfVectorizer` char/word n-grams + `LogisticRegression`/`CalibratedClassifierCV`), `joblib`.
# CONTENTS TO IMPLEMENT:
#   - `train_and_save(training_yaml: Path, output_path: Path) -> None`
#   - Evaluates cross-validation accuracy / per-intent recall (highlighting `sos` recall)
#   - `main()` CLI entrypoint (`python -m scripts.train_intent_classifier`)
# INPUTS:                `backend/config/intent_training.yaml`.
# OUTPUTS:               Serialized model artifact loaded at runtime by `app/voice_rag/intent.py`.
# CONNECTS TO:           backend/config/intent_training.yaml, app/voice_rag/intent.py.
# DATA NOTES:            Use character n-grams (`analyzer="char_wb"`) alongside word n-grams so Kannada script (`kn`), Hindi (`hi`), and Romanized Kannada generalize well.
# GOTCHAS:               Do not fail if training set is small during early hackathon dev; emit clear validation metrics to stdout.
# TODO:                  1) Load `intent_training.yaml` 2) Fit TF-IDF + classifier pipeline 3) Persist artifact and print classification report.
