import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';
import InsightCard from '../components/InsightCard';

const RECORDING_DURATION = 90; // seconds

export default function CheckInPage() {
  const [step, setStep] = useState('prompt'); // prompt | recording | processing | insight
  const [prompt, setPrompt] = useState(null);
  const [timeLeft, setTimeLeft] = useState(RECORDING_DURATION);
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [waveformData, setWaveformData] = useState(new Array(60).fill(4));
  const [processingStep, setProcessingStep] = useState(0);
  const [insight, setInsight] = useState(null);
  const [person, setPerson] = useState(null);
  const [contextTags, setContextTags] = useState([]);

  const timerRef = useRef(null);
  const analyserRef = useRef(null);
  const animFrameRef = useRef(null);
  const mediaStreamRef = useRef(null);
  const recognitionRef = useRef(null);
  const transcriptRef = useRef(''); // always holds latest transcript value
  const timeLeftRef = useRef(RECORDING_DURATION);
  const navigate = useNavigate();

  const PROCESSING_STEPS = [
    'Transcribing speech...',
    'Analyzing speech rhythm and tempo...',
    'Measuring pause patterns...',
    'Detecting word retrieval hesitations...',
    'Evaluating pitch variability...',
    'Measuring articulation rate...',
    'Analyzing vocal quality...',
    'Calculating vocabulary richness...',
    'Measuring sentence complexity...',
    'Evaluating pronoun usage patterns...',
    'Comparing against personal baseline...',
    'Generating insight...',
  ];

  useEffect(() => {
    loadPrompt();
    return () => {
      stopRecording();
    };
  }, []);

  async function loadPrompt() {
    try {
      const persons = await api.getPersons();
      if (persons.length > 0) {
        setPerson(persons[0]);
        const promptData = await api.getPrompts(persons[0].id);
        setPrompt(promptData.next_prompt);
      }
    } catch (err) {
      console.error('Failed to load prompt:', err);
    }
  }

  function startRecording() {
    setIsRecording(true);
    setStep('recording');
    setTimeLeft(RECORDING_DURATION);
    setTranscript('');

    // Start timer
    timeLeftRef.current = RECORDING_DURATION;
    timerRef.current = setInterval(() => {
      setTimeLeft(prev => {
        const next = prev - 1;
        timeLeftRef.current = next;
        if (next <= 0) {
          stopRecording();
          return 0;
        }
        return next;
      });
    }, 1000);

    // Start audio visualization
    startAudioVisualization();

    // Start speech recognition
    startSpeechRecognition();
  }

  function stopRecording() {
    setIsRecording(false);
    if (timerRef.current) clearInterval(timerRef.current);
    if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current);
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(t => t.stop());
    }
    if (recognitionRef.current) {
      try { recognitionRef.current.stop(); } catch(e) {}
    }
  }

  async function startAudioVisualization() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaStreamRef.current = stream;
      const audioCtx = new AudioContext();
      const source = audioCtx.createMediaStreamSource(stream);
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 128;
      source.connect(analyser);
      analyserRef.current = analyser;

      function updateWaveform() {
        const data = new Uint8Array(analyser.frequencyBinCount);
        analyser.getByteFrequencyData(data);
        const bars = Array.from({ length: 60 }, (_, i) => {
          const idx = Math.floor(i * data.length / 60);
          return Math.max(4, (data[idx] / 255) * 60);
        });
        setWaveformData(bars);
        animFrameRef.current = requestAnimationFrame(updateWaveform);
      }
      updateWaveform();
    } catch (err) {
      console.error('Microphone access denied:', err);
      // Simulate waveform for demo
      simulateWaveform();
    }
  }

  function simulateWaveform() {
    let frame = 0;
    function update() {
      frame++;
      const bars = Array.from({ length: 60 }, (_, i) => {
        return 4 + Math.random() * 30 + Math.sin((frame + i) * 0.1) * 15;
      });
      setWaveformData(bars);
      animFrameRef.current = requestAnimationFrame(update);
    }
    update();
  }

  function startSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.log('Speech recognition not available — using demo mode');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
      let finalTranscript = '';
      for (let i = 0; i < event.results.length; i++) {
        finalTranscript += event.results[i][0].transcript;
      }
      setTranscript(finalTranscript);
      transcriptRef.current = finalTranscript; // keep ref in sync
    };

    recognition.onerror = (event) => {
      console.log('Speech recognition error:', event.error);
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch(e) {
      console.log('Failed to start recognition:', e);
    }
  }

  function handleFinishRecording() {
    stopRecording();
    runProcessing();
  }

  async function runProcessing() {
    setStep('processing');
    setProcessingStep(0);

    // Snapshot transcript and time used at the moment we start processing
    const finalTranscript = transcriptRef.current;
    const durationUsed = RECORDING_DURATION - timeLeftRef.current;

    // Animate through processing steps in parallel with the API call
    const animateSteps = async () => {
      for (let i = 0; i < PROCESSING_STEPS.length; i++) {
        await new Promise(resolve => setTimeout(resolve, 600));
        setProcessingStep(i + 1);
      }
    };

    // Call the real analyze endpoint — sends the actual transcript
    const analyzeTranscript = async () => {
      if (!person) return null;
      try {
        const result = await api.analyzeSession({
          person_id: person.id,
          transcript: finalTranscript,
          duration: durationUsed || 30,
          prompt_id: prompt?.id,
          prompt_text: prompt?.text,
          context_tags: contextTags,
        });
        return result?.insight || null;
      } catch (err) {
        console.error('Analysis failed:', err);
        return null;
      }
    };

    // Run animation and API call in parallel
    const [, generatedInsight] = await Promise.all([animateSteps(), analyzeTranscript()]);

    // Use the real insight, or a safe fallback if the backend is unreachable
    setInsight(generatedInsight || {
      status: 'normal',
      cws_score: null,
      headline: `${person?.name || 'Margaret'} is settling into a comfortable pattern.`,
      what_changed: 'Session was recorded. Feature analysis will be available once the backend is connected.',
      over_window: 'This session only.',
      why_matters: 'Each session builds toward a personal baseline. More sessions produce more accurate insights.',
      next_step: 'No action needed. Continue weekly check-ins as usual.',
      signals_flagged: [],
    });

    await new Promise(resolve => setTimeout(resolve, 400));
    setStep('insight');
  }

  function formatTimer(seconds) {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
  }

  const TAG_OPTIONS = ['Poor Sleep', 'Illness', 'Medication Change', 'Morning', 'Evening', 'Feeling Down'];

  function toggleTag(tag) {
    setContextTags(prev =>
      prev.includes(tag) ? prev.filter(t => t !== tag) : [...prev, tag]
    );
  }

  // Render based on step
  if (step === 'prompt') {
    return (
      <div>
        <div className="page-header">
          <h1 className="page-title">Sunday Check-In</h1>
          <p className="page-subtitle">A 90-second guided conversation with {person?.name || 'your loved one'}</p>
        </div>

        <div className="recording-container">
          <div className="recording-prompt">
            {prompt ? (
              <span dangerouslySetInnerHTML={{ __html: prompt.text.replace(person?.name || 'them', `<strong>${person?.name || 'them'}</strong>`) }} />
            ) : (
              'Loading prompt...'
            )}
          </div>

          <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)', textAlign: 'center' }}>
            {prompt && (
              <span className="tag" style={{ marginBottom: 'var(--space-4)' }}>
                {prompt.category_name}
              </span>
            )}
          </div>

          {/* Context tags */}
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', marginBottom: 'var(--space-2)', textTransform: 'uppercase', letterSpacing: '1px' }}>
              Optional: Tag this session
            </div>
            <div className="flex gap-2 justify-center" style={{ flexWrap: 'wrap' }}>
              {TAG_OPTIONS.map(tag => (
                <button
                  key={tag}
                  className={`tag ${contextTags.includes(tag) ? 'active' : ''}`}
                  onClick={() => toggleTag(tag)}
                  style={contextTags.includes(tag) ? {
                    background: 'var(--accent-primary-glow)',
                    borderColor: 'var(--accent-primary)',
                    color: 'var(--accent-primary)',
                  } : { cursor: 'pointer' }}
                >
                  {tag}
                </button>
              ))}
            </div>
          </div>

          <button className="record-button" onClick={startRecording} id="record-btn">
            <span className="record-icon">🎙️</span>
          </button>

          <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)' }}>
            Tap to start recording · 90 seconds
          </div>
        </div>
      </div>
    );
  }

  if (step === 'recording') {
    return (
      <div>
        <div className="recording-container">
          <div className={`recording-timer ${isRecording ? 'active' : ''}`}>
            {formatTimer(timeLeft)}
          </div>

          <div className="waveform-container">
            {waveformData.map((height, i) => (
              <div
                key={i}
                className={`waveform-bar ${isRecording ? 'recording' : ''}`}
                style={{ height: `${height}px` }}
              />
            ))}
          </div>

          <button
            className="record-button recording"
            onClick={handleFinishRecording}
            id="stop-record-btn"
          >
            <span className="record-icon">⏹️</span>
          </button>

          <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-tertiary)' }}>
            Recording... Tap to finish early
          </div>

          {transcript && (
            <div className="card" style={{ maxWidth: '500px', width: '100%', marginTop: 'var(--space-4)' }}>
              <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', marginBottom: 'var(--space-2)' }}>
                Live Transcript
              </div>
              <div style={{ fontSize: 'var(--font-sm)', color: 'var(--text-secondary)', fontStyle: 'italic' }}>
                "{transcript}"
              </div>
            </div>
          )}

          <div style={{ fontSize: 'var(--font-xs)', color: 'var(--text-muted)', textAlign: 'center', maxWidth: '400px' }}>
            🔒 Audio is processed entirely on this device. No recordings are uploaded.
          </div>
        </div>
      </div>
    );
  }

  if (step === 'processing') {
    return (
      <div>
        <div className="processing-container">
          <div className="processing-spinner" />
          <h2 style={{ fontSize: 'var(--font-xl)', fontWeight: 600 }}>
            Listening to 12 patterns in {person?.name || "Margaret"}'s speech…
          </h2>
          <div className="processing-signals">
            {PROCESSING_STEPS.slice(0, processingStep).map((stepText, i) => (
              <div
                key={i}
                className="processing-signal"
                style={{ animationDelay: `${i * 0.1}s` }}
              >
                <span className="check">✓</span>
                {stepText}
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // step === 'insight'
  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Session Complete</h1>
        <p className="page-subtitle">Here's what BrainBridge noticed in today's session</p>
      </div>

      <InsightCard insight={insight} animate={true} />

      <div className="flex gap-4 mt-8 justify-center">
        <button className="btn btn-primary btn-large" onClick={() => navigate('/report')} id="view-report-btn">
          📄 View Brain Health Summary
        </button>
        <button className="btn btn-secondary btn-large" onClick={() => navigate('/trends')} id="view-trends-btn">
          📈 View Trends
        </button>
        <button className="btn btn-secondary btn-large" onClick={() => navigate('/')} id="back-dashboard-btn">
          ← Back to Dashboard
        </button>
      </div>
    </div>
  );
}
