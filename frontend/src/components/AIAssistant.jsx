import React, { useState, useEffect, useRef } from 'react';
import { Bot, Mic, MicOff, Send, X, Sparkles, Volume2, VolumeX, AlertCircle } from 'lucide-react';
import { queryAIAssistant } from '../services/api';

export default function AIAssistant({ datasetId, activePage, activeContext = {} }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! I am your College Data Intelligence Assistant. Click the mic icon to talk or type any question!' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [speechEnabled, setSpeechEnabled] = useState(true);
  const [micError, setMicError] = useState(null);
  const chatEndRef = useRef(null);
  const recognitionRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading, isListening]);

  // Voice Input via Browser Web Speech API with enhanced error handling
  const toggleListening = () => {
    setMicError(null);
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      const errMsg = 'Voice speech recognition is supported in Google Chrome & Microsoft Edge browsers. Please type your query or switch to Chrome/Edge.';
      setMicError(errMsg);
      setMessages(prev => [...prev, { role: 'assistant', text: errMsg }]);
      return;
    }

    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognitionRef.current = recognition;
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      recognition.onstart = () => {
        setIsListening(true);
        setMicError(null);
      };

      recognition.onresult = (event) => {
        let currentTranscript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          currentTranscript += event.results[i][0].transcript;
        }
        setInput(currentTranscript);
        if (event.results[0].isFinal) {
          setIsListening(false);
          handleSend(currentTranscript);
        }
      };

      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
        let errorHint = 'Microphone error occurred.';
        if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
          errorHint = 'Microphone access blocked. Please click the lock icon 🔒 next to the browser URL address bar and allow Microphone access.';
        } else if (event.error === 'no-speech') {
          errorHint = 'No speech detected. Please try speaking into your microphone again.';
        }
        setMicError(errorHint);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } catch (e) {
      console.error(e);
      setIsListening(false);
    }
  };

  // Text to Speech
  const speakText = (text) => {
    if (!speechEnabled || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    window.speechSynthesis.speak(utterance);
  };

  const handleSend = async (textToSend = input) => {
    if (!textToSend.trim() || !datasetId) return;
    const userMsg = { role: 'user', text: textToSend };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await queryAIAssistant(datasetId, textToSend, { page: activePage, ...activeContext });
      const botMsg = { role: 'assistant', text: res.response };
      setMessages(prev => [...prev, botMsg]);
      speakText(res.response);
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', text: 'Error connecting to data assistant engine.' }]);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 z-50 flex items-center gap-2.5 px-4 py-3 rounded-2xl bg-gradient-to-r from-indigo-600 via-indigo-500 to-purple-600 text-white shadow-2xl shadow-indigo-600/40 hover:scale-105 transition-all duration-200"
      >
        <Bot className="h-5 w-5 animate-bounce" />
        <span className="text-xs font-bold">Data AI Assistant</span>
        <span className="h-2 w-2 rounded-full bg-emerald-400" />
      </button>
    );
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 w-96 glass-panel rounded-2xl border border-slate-700/80 shadow-2xl overflow-hidden flex flex-col h-[520px]">
      {/* Header */}
      <div className="bg-slate-900/90 p-4 border-b border-slate-800 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
            <Bot className="h-4 w-4" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-white flex items-center gap-1.5">
              Data Intelligence Assistant
              <Sparkles className="h-3 w-3 text-indigo-400" />
            </h4>
            <p className="text-[10px] text-slate-400">Context: {activePage}</p>
          </div>
        </div>

        <div className="flex items-center gap-1 text-slate-400">
          <button onClick={() => setSpeechEnabled(!speechEnabled)} className="p-1.5 hover:text-white rounded-lg" title="Toggle Voice Output">
            {speechEnabled ? <Volume2 className="h-4 w-4 text-indigo-400" /> : <VolumeX className="h-4 w-4" />}
          </button>
          <button onClick={() => setIsOpen(false)} className="p-1.5 hover:text-white rounded-lg">
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Message Chat Body */}
      <div className="flex-1 p-4 overflow-y-auto space-y-3 bg-slate-950/40">
        {messages.map((m, idx) => (
          <div key={idx} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[85%] p-3 rounded-2xl text-xs leading-relaxed ${
                m.role === 'user'
                  ? 'bg-indigo-600 text-white rounded-br-none shadow-md'
                  : 'bg-slate-800/80 text-slate-200 border border-slate-700/80 rounded-bl-none'
              }`}
            >
              {m.text}
            </div>
          </div>
        ))}

        {/* Listening Indicator */}
        {isListening && (
          <div className="flex justify-start">
            <div className="bg-rose-500/10 border border-rose-500/30 p-3 rounded-2xl text-xs text-rose-300 flex items-center gap-2 animate-pulse">
              <Mic className="h-4 w-4 text-rose-400 animate-bounce" />
              <span>Listening... Speak your question into your microphone</span>
            </div>
          </div>
        )}

        {/* Mic Error Alert */}
        {micError && (
          <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-start gap-2">
            <AlertCircle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
            <span>{micError}</span>
          </div>
        )}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-slate-800/80 p-3 rounded-2xl text-xs text-indigo-400 animate-pulse">
              Calculating analytical query...
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Input Footer */}
      <div className="p-3 bg-slate-900 border-t border-slate-800 flex items-center gap-2">
        <button
          onClick={toggleListening}
          title={isListening ? "Stop Listening" : "Start Voice Listening"}
          className={`p-2.5 rounded-xl border transition ${
            isListening
              ? 'bg-rose-500 text-white border-rose-400 animate-pulse shadow-lg shadow-rose-500/40'
              : 'bg-slate-800 text-slate-400 border-slate-700 hover:text-white hover:border-slate-600'
          }`}
        >
          {isListening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
        </button>

        <input
          type="text"
          placeholder={isListening ? "Listening..." : "Ask a question (or speak)..."}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
        />

        <button
          onClick={() => handleSend()}
          className="p-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white shadow-md transition"
        >
          <Send className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
