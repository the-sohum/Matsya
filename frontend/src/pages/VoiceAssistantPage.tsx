import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  CloudSun,
  Compass,
  MapPin,
  Mic,
  Send,
  ShieldAlert,
  Square,
  Volume2,
  BookOpen,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import {
  askAssistantText,
  askAssistantVoice,
  extractApiError,
  fetchLandingSites,
  getBrowserPosition,
  resolveBackendAudioUrl,
  synthesizeAssistantSpeech,
  type ChatAnswerOut,
} from '../services/api';

interface ChatTurn {
  id: string;
  userText: string;
  response: ChatAnswerOut;
}

export const VoiceAssistantPage: React.FC = () => {
  const { lang, t, speakText } = useLanguage();
  const [recording, setRecording] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [siteId, setSiteId] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [textInput, setTextInput] = useState('');
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [latestPrompt, setLatestPrompt] = useState<string>('');
  const [latestReply, setLatestReply] = useState<string>(t.promptPlaceholder);
  const [latestAudioUrl, setLatestAudioUrl] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    let cancelled = false;
    getBrowserPosition()
      .then((pos) => fetchLandingSites({ lat: pos.lat, lon: pos.lon }))
      .then((sites) => {
        if (!cancelled && sites.length > 0) {
          setSiteId(sites[0].id);
        }
      })
      .catch(() => {
        // Optional site context; assistant works without site_id too
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const playResponseAudio = async (replyText: string, backendAudioUrl?: string | null) => {
    const resolved = resolveBackendAudioUrl(backendAudioUrl);
    if (resolved) {
      try {
        await new Audio(resolved).play();
        return;
      } catch {
        // Fall through to browser TTS
      }
    }
    try {
      const tts = await synthesizeAssistantSpeech(replyText, lang);
      const url = resolveBackendAudioUrl(tts.audio_url);
      if (url) {
        await new Audio(url).play();
        return;
      }
    } catch {
      // Fall through to browser speechSynthesis
    }
    speakText(replyText);
  };

  const submitTextQuery = async (queryText: string) => {
    const trimmed = queryText.trim();
    if (!trimmed) return;
    setProcessing(true);
    setErrorMsg(null);
    setLatestPrompt(trimmed);

    try {
      const answer = await askAssistantText({
        query: trimmed,
        language: lang,
        site_id: siteId,
        session_id: sessionId,
      });
      setSessionId(answer.session_id);
      setLatestReply(answer.answer);
      setLatestAudioUrl(answer.audio_url ?? null);
      setTurns((prev) => [{ id: `${Date.now()}`, userText: trimmed, response: answer }, ...prev]);
      speakText(answer.answer);
    } catch (err) {
      setErrorMsg(extractApiError(err));
    } finally {
      setProcessing(false);
    }
  };

  const handleToggleMic = async () => {
    if (recording && mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setRecording(false);
      return;
    }

    setErrorMsg(null);
    if (typeof navigator === 'undefined' || !navigator.mediaDevices?.getUserMedia) {
      setErrorMsg('Microphone recording unavailable in this browser. Type a question or tap a quick command below.');
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      audioChunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) {
          audioChunksRef.current.push(ev.data);
        }
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        const blob = new Blob(audioChunksRef.current, { type: recorder.mimeType || 'audio/webm' });
        if (blob.size === 0) return;
        setProcessing(true);
        setLatestPrompt('[Voice Recording]');
        try {
          const answer = await askAssistantVoice({
            audioBlob: blob,
            langHint: lang,
            siteId,
            sessionId,
            wantTtsReply: true,
          });
          setSessionId(answer.session_id);
          setLatestReply(answer.answer);
          setLatestAudioUrl(answer.audio_url ?? null);
          setTurns((prev) => [
            { id: `${Date.now()}`, userText: 'Voice query', response: answer },
            ...prev,
          ]);
          await playResponseAudio(answer.answer, answer.audio_url);
        } catch (err) {
          setErrorMsg(extractApiError(err));
        } finally {
          setProcessing(false);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      setErrorMsg('Microphone permission denied or unavailable. Use quick commands or type below.');
    }
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = textInput;
    setTextInput('');
    submitTextQuery(q);
  };

  const quickCommands = [
    {
      label: t.q1,
      query: 'How far is the restricted border from Karwar coast?',
      icon: MapPin,
      tone: 'bg-surface-container-lowest border-outline-variant hover:border-primary text-primary',
    },
    {
      label: t.q2,
      query: 'What are the sea wave and wind conditions today?',
      icon: CloudSun,
      tone: 'bg-surface-container-lowest border-outline-variant hover:border-primary text-caution',
    },
    {
      label: t.q3,
      query: 'Which is the nearest safe harbour and rescue helpline?',
      icon: Compass,
      tone: 'bg-surface-container-lowest border-outline-variant hover:border-primary text-safe',
    },
  ];

  return (
    <div className="max-w-4xl mx-auto px-gutter-md pt-gutter-lg space-y-gutter-lg">
      {/* Large Tap-to-Speak Microphone Hero */}
      <div className="bg-surface-container-lowest border-2 border-outline-variant rounded-xl p-8 text-center shadow-sm flex flex-col items-center">
        <h1 className="font-display text-headline-lg font-extrabold text-primary">
          {t.voiceHeroTitle}
        </h1>
        <p className="text-body-md text-on-surface-variant font-medium mt-1">{t.voiceHeroSub}</p>

        <button
          type="button"
          onClick={handleToggleMic}
          disabled={processing}
          aria-pressed={recording}
          aria-label={recording ? t.micRecording : t.micIdle}
          className={`mt-6 w-28 h-28 rounded-full shadow-xl flex items-center justify-center border-4 border-primary-container transition active:scale-95 ${
            recording
              ? 'bg-crimson-danger text-on-error animate-pulse'
              : processing
                ? 'bg-secondary text-on-secondary'
                : 'bg-primary text-on-primary hover:bg-slate-800'
          }`}
        >
          {recording ? (
            <Square className="w-10 h-10" aria-hidden="true" />
          ) : (
            <Mic className="w-12 h-12" aria-hidden="true" />
          )}
        </button>

        <p className="text-title-md font-bold text-primary mt-4">
          {recording ? t.micRecording : processing ? t.micProcessing : t.micIdle}
        </p>

        {/* Text Query Form Fallback / Quick Typing */}
        <form onSubmit={handleFormSubmit} className="w-full max-w-xl mt-6 flex gap-2">
          <input
            type="text"
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder={t.promptPlaceholder}
            className="flex-1 min-h-[48px] px-4 py-2 rounded-lg border-2 border-outline-variant bg-background text-body-md font-medium focus:outline-none focus:border-primary"
          />
          <button
            type="submit"
            disabled={processing || !textInput.trim()}
            className="min-h-[48px] px-5 py-2 rounded-lg bg-primary text-on-primary font-label font-bold flex items-center gap-2 hover:bg-slate-800 disabled:opacity-50"
          >
            <Send className="w-4 h-4" aria-hidden="true" />
            <span>{t.sendTextBtn}</span>
          </button>
        </form>
      </div>

      {errorMsg && (
        <div className="p-3.5 rounded-lg bg-caution-container text-on-caution-container border border-amber-caution text-body-md font-semibold">
          {errorMsg}
        </div>
      )}

      {/* Latest Prompt & Grounded Response Box */}
      <div className="bg-secondary-container border border-outline-variant rounded-xl p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="text-label-md uppercase font-bold text-on-secondary-container">
            {t.promptLabel}
          </p>
          <button
            type="button"
            onClick={() => playResponseAudio(latestReply, latestAudioUrl)}
            className="inline-flex items-center gap-1.5 min-h-[40px] px-3 py-1.5 rounded-md bg-primary text-on-primary text-label-md font-bold hover:bg-slate-800"
          >
            <Volume2 className="w-4 h-4" aria-hidden="true" />
            <span>{t.playAudioBtn}</span>
          </button>
        </div>

        {latestPrompt && (
          <div className="bg-white/80 rounded-lg px-4 py-2 text-body-md font-semibold text-primary">
            &ldquo;{latestPrompt}&rdquo;
          </div>
        )}

        <p className="text-title-lg font-bold text-on-secondary-container whitespace-pre-line">
          {latestReply}
        </p>

        {turns[0]?.response?.citations?.length > 0 && (
          <div className="pt-2 border-t border-outline-variant space-y-1.5">
            <p className="text-label-sm uppercase font-bold text-secondary flex items-center gap-1.5">
              <BookOpen className="w-4 h-4" aria-hidden="true" />
              <span>{t.citationsLabel}</span>
            </p>
            {turns[0].response.citations.map((cit, idx) => (
              <div
                key={`${cit.document_id}-${idx}`}
                className="text-body-md bg-white/90 rounded-md p-2.5 border border-outline-variant"
              >
                <span className="font-bold text-primary">{cit.title}</span>{' '}
                <span className="text-secondary">({cit.source_org})</span>
                <p className="text-on-surface-variant mt-0.5">{cit.excerpt}</p>
              </div>
            ))}
          </div>
        )}

        {turns[0]?.response?.disclaimer && (
          <p className="text-label-sm text-secondary font-medium">{turns[0].response.disclaimer}</p>
        )}
      </div>

      {/* 4 Quick Voice Command Cards */}
      <div>
        <h2 className="font-headline text-title-lg font-bold text-primary mb-3">
          {t.quickHeading}
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-gutter-md">
          {quickCommands.map((cmd) => {
            const IconComponent = cmd.icon;
            return (
              <button
                key={cmd.label}
                type="button"
                onClick={() => submitTextQuery(cmd.query)}
                className={`border-2 rounded-xl p-5 flex items-center gap-3 text-left transition min-h-[72px] ${cmd.tone}`}
              >
                <IconComponent className="w-7 h-7 shrink-0" aria-hidden="true" />
                <span className="text-title-md font-bold text-on-surface">{cmd.label}</span>
              </button>
            );
          })}

          <Link
            to="/emergency-sos"
            className="bg-error-container border-2 border-error hover:bg-red-100 rounded-xl p-5 flex items-center gap-3 text-left transition min-h-[72px]"
          >
            <ShieldAlert className="w-7 h-7 text-error shrink-0" aria-hidden="true" />
            <span className="text-title-md font-bold text-on-error-container">{t.q4}</span>
          </Link>
        </div>
      </div>
    </div>
  );
};
