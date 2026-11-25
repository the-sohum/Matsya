# FILE:                  backend/app/core/protocols.py
# PURPOSE:               Shared typing `Protocol` interfaces decoupling domain services from concrete external messaging, speech, translation, routing, and data providers.
# FEATURES:              Channel & provider abstraction for F3-F5, F16, F18-F20, F22-F26, Ingestion
# TECH:                  Python `typing.Protocol`, `runtime_checkable`, Pydantic/dataclass DTOs.
# CONTENTS TO IMPLEMENT:
#   - `class MessagingProvider(Protocol)`: `send_text(to, body)`, `send_interactive_buttons(...)`, `send_interactive_list(...)`, `send_template(to, template_name, lang, params)`, `send_audio(...)`
#   - `class STTProvider(Protocol)`: `transcribe(audio_bytes: bytes, mime_type: str, lang_hint: str | None) -> TranscriptResult`
#   - `class TTSProvider(Protocol)`: `synthesize(text: str, lang: str) -> AudioResult`
#   - `class TranslationProvider(Protocol)`: `translate(text: str, source_lang: str, target_lang: str) -> str`
#   - `class LandRouterProvider(Protocol)`: `compute_route(origin_lat, origin_lon, dest_lat, dest_lon) -> RouteGeometryResult`
#   - `class DataSourceAdapter(Protocol)`: `source_name: str`, `is_official: bool`, `fetch(...) -> Sequence[Any]`
# INPUTS:                Implemented by `whatsapp/client.py`, `voice_rag/speech.py`, `safety/routing.py`, and `ingestion/*.py`.
# OUTPUTS:               Swappable, mockable interfaces for production and `pytest` suites.
# CONNECTS TO:           app/whatsapp/client.py, app/voice_rag/speech.py, app/safety/routing.py, app/ingestion/base.py, tests/conftest.py.
# DATA NOTES:            All `DataSourceAdapter` outputs must carry `source` and `is_official` metadata.
# GOTCHAS:               Keep protocols asynchronous (`async def`) so network-bound clients never block the FastAPI event loop.
# TODO:                  1) Define minimal input/output DTOs and `Protocol` classes for all 6 external provider boundaries.
