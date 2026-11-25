# FILE:                  backend/app/voice_rag/intent.py
# PURPOSE:               Multilingual intent classifier routing user queries between deterministic safety/EO lookups and grounded RAG knowledge retrieval.
# FEATURES:              Voice assistant (F5), Safety Q&A on WhatsApp (F23)
# TECH:                  `scikit-learn` TF-IDF + LogisticRegression/LinearSVC pipeline trained from `backend/config/intent_training.yaml`, optional keyword guardrails.
# CONTENTS TO IMPLEMENT:
#   - `IntentLabel(str, Enum)`: `STATUS_CHECK`, `BLOOM_QUERY`, `FISH_ZONE_QUERY`, `SOS`, `SAFE_ROUTE`, `ACCOUNT_ACTION`, `GENERAL_RAG`
#   - `IntentPrediction(BaseModel)`: `intent: IntentLabel`, `confidence: float`, `extracted_site_hint: str | None`, `extracted_time_hint: str | None`
#   - `class IntentClassifier`:
#     * `load_model(artifact_path: Path)` (loads serialized scikit-learn pipeline; falls back to keyword/regex rules if artifact not yet trained)
#     * `predict(text: str, lang: str | None = None) -> IntentPrediction`
#     * `extract_site_and_time_entities(text: str, known_sites: Sequence[LandingSite]) -> tuple[UUID | None, datetime | None]`
# INPUTS:                Transcribed or typed user text (`kn`, Romanized `kn`, `en`, `hi`), trained model artifact from `scripts/train_intent_classifier.py`.
# OUTPUTS:               `IntentPrediction` used by `voice_rag/service.py` and `whatsapp/state_machine.py`.
# CONNECTS TO:           backend/config/intent_training.yaml, backend/scripts/train_intent_classifier.py, app/voice_rag/service.py, app/whatsapp/state_machine.py.
# DATA NOTES:            Must recognize sea-condition queries ("Can I go out at Malpe tomorrow 6 AM?") as `STATUS_CHECK` so they NEVER fall through to generative LLM guessing.
# GOTCHAS:               Emergency `SOS` keywords in `kn`/`en`/`hi` should use high-recall rule overrides alongside ML confidence thresholds.
# TODO:                  1) Implement model loader with keyword fallback 2) Implement `predict` and site/time slot entity extraction.
