import React, { useEffect, useMemo, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { AnimatePresence, motion } from 'framer-motion';
import { API_BASE_URL, fetchResearchHistory, saveResearchHistory, deleteResearchHistory, createResearchSession, fetchResearchSessions } from './services/api';
import {
  Activity, ArrowDownRight, ArrowLeft, ArrowRight, ArrowUpRight, AudioLines,
  BookOpen, Check, CheckCircle2, ChevronDown, CircleHelp, Clock3, Command,
  Compass, Copy, Cpu, FileText, Fingerprint, FlaskConical, Gauge, Github, Globe2,
  Layers3, Lightbulb, Menu, MessageSquareText, MoreHorizontal, Plus, Search,
  Settings2, ShieldCheck, Sparkles, SquareArrowOutUpRight, Target, Upload,
  Wallet, X, Zap
} from 'lucide-react';

const initialAgents = [
  { name: 'Researcher', role: 'Source discovery', icon: Compass, color: 'sage', detail: 'Collecting relevant sources and primary material.' },
  { name: 'Evidence analyst', role: 'Evidence mapping', icon: Layers3, color: 'blue', detail: 'Extracting claims and mapping supporting evidence.' },
  { name: 'Skeptic', role: 'Counter-analysis', icon: Fingerprint, color: 'amber', detail: 'Looking for contradictions and alternative explanations.' },
  { name: 'Verifier', role: 'Claim verification', icon: ShieldCheck, color: 'violet', detail: 'Checking whether evidence supports each claim.' },
  { name: 'Synthesizer', role: 'Final report', icon: AudioLines, color: 'sage', detail: 'Combining verified findings into a clear report.' },
];
const examples = ['Can AI agents be trusted with business decisions?', 'What are the limitations of solid-state batteries?', 'Does retrieval-augmented generation reduce hallucinations?'];

function ARSymbol({ intro = false }) {
  return (
    <svg
      className={intro ? "ar-symbol ar-symbol-intro" : "ar-symbol"}
      viewBox="0 0 140 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-label="AR monogram"
    >
      <g className="logo-letter-a">
        <path className="ar-stroke" d="M8 88 L38 12 L68 88" />
        <path className="ar-stroke" d="M23 57 H53" />
      </g>
      <g className="logo-letter-r">
        <path className="ar-stroke" d="M82 88 V12 H105 C122 12 130 22 130 36 C130 50 120 59 103 59 H82" />
        <path className="ar-stroke" d="M103 59 L132 88" />
      </g>
    </svg>
  );
}

function Logo({ compact = false }) {
  return <div className="brand"><div className="brand-mark-modern"><ARSymbol /></div>{!compact && <div className="brand-word">SYNTHORA<span>INTELLIGENCE, VERIFIED.</span></div>}</div>;
}
function Sidebar({ page, setPage, open, setOpen, researchSessions, onOpenHistory, onDeleteHistory, onNewResearch }) {
  const [expandedSessions, setExpandedSessions] = useState({});
  const links = [
    { id: 'workspace', label: 'Research workspace', icon: Sparkles },
    { id: 'evidence', label: 'Evidence explorer', icon: Layers3 },
    { id: 'evaluations', label: 'Evaluations', icon: Gauge },
  ];
  return <>
    {open && <div className="mobile-scrim" onClick={() => setOpen(false)} />}
    <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
      <div className="side-top"><Logo /><button className="icon-button mobile-close" onClick={() => setOpen(false)}><X size={18}/></button></div>
      <button className="new-research" onClick={() => {onNewResearch();setPage('workspace');setOpen(false);}}><Plus size={16}/> New research <span>⌘ K</span></button>
      <div className="nav-label">WORKSPACE</div>
      <nav>{links.map(({id,label,icon:Icon}) => <button key={id} className={`nav-item ${page===id?'active':''}`} onClick={() => {setPage(id);setOpen(false);}}><Icon size={17}/>{label}{id==='evaluations'&&<span className="nav-new">NEW</span>}</button>)}</nav>
      <div className="nav-label recent-label">RESEARCH SESSIONS</div>
      <div className="recent-list">
        {researchSessions.length === 0 ? (
          <p className="history-empty">Your research sessions will appear here.</p>
        ) : researchSessions.map(session => (
          <div className="history-session" key={session.id}>
            <button className="history-open history-session-toggle" title={session.title}
              onClick={() => setExpandedSessions(previous => ({
                ...previous, [session.id]: !previous[session.id]
              }))}>
              <span className="recent-dot"/>
              <span>{session.title}</span>
              <span className="history-count">{session.researches.length}</span>
              <ChevronDown size={14} className={expandedSessions[session.id] ? "history-chevron expanded" : "history-chevron"}/>
            </button>
            {expandedSessions[session.id] && session.researches.map(item => (
              <div className="history-item history-nested" key={item.id}>
                <button className="history-open" title={item.question} onClick={() => onOpenHistory(session)}>
                  <span>{item.question}</span>
                </button>
                <button className="history-delete" title="Delete question" onClick={() => onDeleteHistory(item.id)}>×</button>
              </div>
            ))}
          </div>
        ))}
      </div>
      <div className="sidebar-bottom"><div className="usage-card"><div className="usage-head"><span>RESEARCH CREDITS</span><span>DEMO</span></div><div className="usage-bar"><i/></div><p>Demo workspace · local preview</p></div><button className="nav-item" onClick={() => setPage('settings')}><Settings2 size={17}/> Settings</button><div className="profile"><div className="avatar">S</div><div><b>Synthora workspace</b><span>Personal workspace</span></div><MoreHorizontal size={18}/></div></div>
    </aside>
  </>;
}
function Topbar({ page, setOpen }) {
  const title = page === 'workspace' ? 'Research workspace' : page === 'evidence' ? 'Evidence explorer' : page === 'evaluations' ? 'Evaluation lab' : 'Settings';
  return <header className="topbar"><div className="top-left"><button className="icon-button menu-button" onClick={() => setOpen(true)}><Menu size={19}/></button><span className="breadcrumb">Workspace</span><span className="crumb-slash">/</span><b>{title}</b></div><div className="top-right"><div className="system-status"><i/> All systems operational</div><button className="icon-button help-button"><CircleHelp size={17}/></button><div className="top-avatar">S</div></div></header>;
}
function AgentOrbit({ active = false }) {
  return <div className={`orbit ${active?'orbit-active':''}`}><div className="orbit-ring ring-one"/><div className="orbit-ring ring-two"/><div className="orbit-ring ring-three"/><div className="orbit-core"><Logo compact/></div><span className="orbit-node node-a"/><span className="orbit-node node-b"/><span className="orbit-node node-c"/><span className="orbit-node node-d"/></div>;
}
function AgentStrip({ running, activeStep, completed }) {
  return (
    <div className="agent-status-strip">
      {initialAgents.map((agent, i) => {
        const done = completed || (running && i < activeStep);
        const current = running && i === activeStep;
        return (
          <div className={`agent-status-item ${done ? 'is-done' : ''} ${current ? 'is-working' : ''}`} key={agent.name}>
            <span className="agent-status-dot" />
            <span className="agent-status-name">{agent.name}</span>
            <span className="agent-status-label">{done ? 'Done' : current ? 'Working' : 'Ready'}</span>
          </div>
        );
      })}
    </div>
  );
}

function cleanPreviewText(value, limit = 170) {
  const text = String(value || '')
    .replace(/```[\s\S]*?```/g, '')
    .replace(/[#*_`>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  if (!text) return '';
  return text.length > limit ? `${text.slice(0, limit).trim()}…` : text;
}

function getCounterpointLines(value) {
  if (!value) return [];

  const extractText = (item, depth = 0) => {
    if (depth > 4 || item == null) return '';
    if (typeof item === 'string') return item;
    if (typeof item === 'number') return String(item);
    if (Array.isArray(item)) {
      return item.map(value => extractText(value, depth + 1)).filter(Boolean).join('\n');
    }
    if (typeof item === 'object') {
      const preferred = [
        'counterpoints', 'criticisms', 'challenges', 'limitations',
        'analysis', 'content', 'response', 'text', 'output'
      ];
      const keys = [
        ...preferred.filter(key => key in item),
        ...Object.keys(item).filter(key => !preferred.includes(key))
      ];
      return keys.map(key => extractText(item[key], depth + 1))
        .filter(Boolean).join('\n');
    }
    return '';
  };

  const text = extractText(value).replace(/```[\s\S]*?```/g, '').trim();
  if (!text) return [];

  const lines = text.split(/\n+/)
    .map(line => cleanPreviewText(line.replace(/^[-*•\d.)\s]+/, ''), 170))
    .filter(line => line.length > 25);

  if (lines.length >= 2) return lines.slice(0, 3);

  return text.split(/(?<=[.!?])\s+/)
    .map(line => cleanPreviewText(line, 170))
    .filter(line => line.length > 25)
    .slice(0, 3);
}

function PreviewList({ title, items, empty }) {
  return (
    <div className="answer-detail-preview">
      <b>{title}</b>
      {items.length ? (
        <ul>{items.map((item, index) => <li key={index}>{item}</li>)}</ul>
      ) : <p>{empty}</p>}
    </div>
  );
}

function getQuestionCorrection(value) {
  const corrections = [
    [/\bdono\b/gi, 'Dhoni'],
    [/\bdhono\b/gi, 'Dhoni'],
    [/\bvirat koli\b/gi, 'Virat Kohli'],
    [/\brohit sharmaa\b/gi, 'Rohit Sharma'],
  ];
  let corrected = value;
  for (const [pattern, replacement] of corrections) {
    corrected = corrected.replace(pattern, replacement);
  }
  return corrected !== value ? corrected : '';
}

function ResearchWorkspace({ setLatestResearch, initialResearch }) {
  const [question, setQuestion] = useState('');
  const [suggestedQuestion, setSuggestedQuestion] = useState('');
  const [running, setRunning] = useState(false);
  const submissionLockRef = useRef(false);
  const [activeStep, setActiveStep] = useState(0);
  const [activeDetail, setActiveDetail] = useState(null);
  const [copied, setCopied] = useState(null);
  const [conversationTurns, setConversationTurns] = useState([]);
  const [pendingQuestion, setPendingQuestion] = useState('');
  const [error, setError] = useState('');
  const [sourceMode, setSourceMode] = useState('combined');
  const [sourceMenuOpen, setSourceMenuOpen] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const fileInputRef = useRef(null);

  useEffect(() => {
    const turns = Array.isArray(initialResearch)
      ? [...initialResearch]
      : initialResearch ? [initialResearch] : [];

    turns.sort((a, b) =>
      new Date(a.savedAt || a.created_at || 0) -
      new Date(b.savedAt || b.created_at || 0)
    );

    setConversationTurns(turns);
    setQuestion('');
    setSuggestedQuestion('');
    setPendingQuestion('');
    setActiveDetail(null);
    setActiveStep(5);
    setError('');
  }, [initialResearch]);

  const handleSourceFiles = (event) => {
    const incoming = Array.from(event.target.files || []);
    const allowed = incoming.filter(file =>
      /\.(pdf|docx|txt)$/i.test(file.name) && file.size <= 10 * 1024 * 1024
    );

    if (allowed.length !== incoming.length) {
      setError('Only PDF, DOCX and TXT files up to 10 MB each are supported.');
    }

    setSelectedFiles(previous => {
      const combined = [...previous, ...allowed];
      return combined.filter((file, index, list) =>
        list.findIndex(item =>
          item.name === file.name &&
          item.size === file.size &&
          item.lastModified === file.lastModified
        ) === index
      ).slice(0, 5);
    });

    event.target.value = '';
  };

  const startResearch = async () => {
    if (!question.trim() || submissionLockRef.current) return;

    if (sourceMode === 'documents' && selectedFiles.length === 0) {
      setError('Please upload at least one document for document-only research.');
      return;
    }

    submissionLockRef.current = true;

    const submittedQuestion = question.trim();
    setQuestion('');
    setPendingQuestion(submittedQuestion);
    setRunning(true);
    setActiveStep(0);
    setError('');
    setActiveDetail(null);

    try {
      const formData = new FormData();
      formData.append('question', submittedQuestion);
      formData.append('source_mode', sourceMode);
      selectedFiles.forEach(file => formData.append('files', file));

      const response = await fetch(`${API_BASE_URL}/api/research`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.message || `Research request failed (${response.status})`);
      }

      // Show the answer immediately; history saving must not delay the UI.
      setConversationTurns(previous => [...previous, data]);
      setPendingQuestion('');
      setActiveStep(5);

      // Save this completed answer exactly once.
      setLatestResearch(data).catch(error => {
        console.error('Answer generated, but history saving failed:', error);
      });
    } catch (err) {
      setError(err.message || 'Unable to connect to SYNTHORA backend.');
    } finally {
      submissionLockRef.current = false;
      setRunning(false);
    }
  };

  return <div className="page-content workspace-page">
    {(running || conversationTurns.length > 0) && <motion.section
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="research-live conversation-layout"
    >
      <AgentStrip running={running} activeStep={activeStep} completed={!running && conversationTurns.length > 0} />

      <div className="conversation-thread">
        {conversationTurns.map((turn, index) => {
          const turnId = turn.id || `turn-${index}`;
          const detailKey = activeDetail?.turnId === turnId ? activeDetail.type : null;
          const sources = turn.sources || [];
          const evaluation = turn.evaluation || {};
          const retrieval = evaluation.retrieval || {};
          const workflow = evaluation.workflow || {};

          const evaluationItems = [];
          const count = retrieval.retrieved_sources ?? sources.length;
          const relevance = retrieval.average_relevance_percent;
          const coverage = retrieval.source_link_coverage_percent;
          const agents = workflow.completed_agents;
          const latency = workflow.latency_ms ?? evaluation.monitoring?.latency_ms;

          if (typeof count === 'number') evaluationItems.push(`${count} sources retrieved for this investigation.`);
          if (typeof relevance === 'number') evaluationItems.push(`Average retrieval relevance: ${Number(relevance).toFixed(1)}%. This is a retrieval score, not answer accuracy.`);
          if (typeof coverage === 'number') evaluationItems.push(`Source link coverage: ${Number(coverage).toFixed(1)}%.`);
          if (typeof agents === 'number') evaluationItems.push(`${agents} of ${workflow.total_agents ?? 5} agent stages completed.`);
          if (typeof latency === 'number') evaluationItems.push(`Workflow duration: ${(latency / 1000).toFixed(2)} seconds.`);

          const evidenceItems = sources.slice(0, 3).map(source => {
            const title = cleanPreviewText(source.title || source.domain || 'Retrieved source', 95);
            const content = cleanPreviewText(source.content, 150);
            return content ? `${title} — ${content}` : title;
          });

          const counterpointItems = getCounterpointLines(turn.agents?.skeptic);

          const toggleDetail = type => setActiveDetail(
            detailKey === type ? null : { turnId, type }
          );

          return <div className="conversation-turn" key={turnId}>
            <div className="conversation-question">
              <div className="conversation-avatar user-avatar">You</div>
              <div className="conversation-message">
                <span className="conversation-role">YOUR QUESTION</span>
                <p>{turn.question}</p>
              </div>
            </div>

            <div className="conversation-response">
              <div className="conversation-avatar synthora-avatar">S</div>
              <div className="conversation-response-content">
                <div className="answer-heading">
                  <span className="conversation-role">SYNTHORA</span>
                  <span className="answer-ready">Research complete</span>
                </div>

                <div className="conversation-answer">
                  <ReactMarkdown>{turn.answer || 'No answer available yet.'}</ReactMarkdown>
                </div>

                <div className="answer-detail-buttons">
                  {[
                    { id: 'evidence', label: 'Evidence', icon: <BookOpen size={14}/> },
                    { id: 'evaluation', label: 'Evaluation', icon: <Gauge size={14}/> },
                    { id: 'counterpoints', label: 'Counterpoints', icon: <ShieldCheck size={14}/> }
                  ].map(item => (
                    <button
                      key={item.id}
                      type="button"
                      className={detailKey === item.id ? 'detail-button selected' : 'detail-button'}
                      onClick={() => toggleDetail(item.id)}
                    >
                      {item.icon}{item.label}<ChevronDown size={13}/>
                    </button>
                  ))}
                </div>

                <AnimatePresence>
                  {detailKey === 'evidence' && <motion.div
                    initial={{opacity:0,y:-5}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-5}}
                  >
                    <PreviewList title="Supporting evidence" items={evidenceItems} empty="No source evidence was returned for this investigation." />
                    <button className="preview-navigation" type="button" onClick={() => window.dispatchEvent(new Event('synthora-open-evidence'))}>Open Evidence Explorer ↗</button>
                  </motion.div>}

                  {detailKey === 'evaluation' && <motion.div
                    initial={{opacity:0,y:-5}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-5}}
                  >
                    <PreviewList title="Evaluation snapshot" items={evaluationItems.slice(0, 3)} empty="No evaluation metrics were returned for this run." />
                    <p className="preview-footnote">Unmeasured benchmark scores are not presented as results. See Evaluations for the full breakdown.</p>
                  </motion.div>}

                  {detailKey === 'counterpoints' && <motion.div
                    initial={{opacity:0,y:-5}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-5}}
                  >
                    <PreviewList title="Skeptic's counter-analysis" items={counterpointItems} empty="The Skeptic agent did not return counter-analysis text for this run." />
                    <p className="preview-footnote">These points are drawn from the Skeptic agent's actual response.</p>
                  </motion.div>}
                </AnimatePresence>

                <button className="export-button" onClick={() => {
                  navigator.clipboard?.writeText(`SYNTHORA RESEARCH REPORT\n${turn.question}\n\n${turn.answer || ""}`);
                  setCopied(turnId);
                  setTimeout(() => setCopied(null), 1800);
                }}>
                  <Copy size={14}/>{copied === turnId ? 'Copied' : 'Copy response'}
                </button>
              </div>
            </div>
          </div>;
        })}

        {running && <div className="conversation-turn pending-turn">
          <div className="conversation-question">
            <div className="conversation-avatar user-avatar">You</div>
            <div className="conversation-message">
              <span className="conversation-role">YOUR QUESTION</span>
              <p>{pendingQuestion}</p>
            </div>
          </div>
          <div className="conversation-thinking">
            <div className="conversation-avatar synthora-avatar">S</div>
            <div>
              <span className="conversation-role">SYNTHORA</span>
              <p><span className="pulse-dot" /> {initialAgents[Math.min(activeStep, 4)].detail}</p>
            </div>
          </div>
        </div>}
      </div>
    </motion.section>}

    {error && <div className="demo-notice">{error}</div>}

    <div className="composer-dock">
      <section className="query-panel">
        <div className="query-panel-top">
          <div className="query-label"><Sparkles size={15}/> START AN INVESTIGATION</div>
          <span className="query-hint">Be curious. Ask anything.</span>
        </div>
        <textarea
          value={question}
          onChange={e => {
            const value = e.target.value;
            setQuestion(value);
            setSuggestedQuestion(getQuestionCorrection(value));
          }}
          onKeyDown={e => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              startResearch();
            }
          }}
          placeholder="Ask a follow-up or start a new investigation..."
          rows={2}
        />
        {suggestedQuestion && !running && <div className="spelling-suggestion">
          <span><Sparkles size={14}/> Did you mean?</span>
          <button type="button" onClick={() => {setQuestion(suggestedQuestion);setSuggestedQuestion('');}}>{suggestedQuestion}</button>
          <button type="button" className="keep-original" onClick={() => setSuggestedQuestion('')}>Keep original</button>
        </div>}
        <div className="query-bottom">
          <div className="query-tools">
            <div className="source-control-wrap">
              <button type="button" className="tool-pill" onClick={() => setSourceMenuOpen(open => !open)}>
                <Globe2 size={14}/>
                {sourceMode === 'web' ? 'Web search' : sourceMode === 'documents' ? 'Uploaded documents' : 'Web + uploaded docs'}
                <ChevronDown size={13}/>
              </button>
              {sourceMenuOpen && <div className="source-mode-menu">
                {[
                  ['web', 'Web search'],
                  ['documents', 'Uploaded documents'],
                  ['combined', 'Web + uploaded documents']
                ].map(([value, label]) => (
                  <button type="button" key={value}
                    className={`source-mode-option ${sourceMode === value ? 'selected' : ''}`}
                    onClick={() => { setSourceMode(value); setSourceMenuOpen(false); }}>
                    {label}
                    {sourceMode === value && <span>✓</span>}
                  </button>
                ))}
              </div>}
            </div>
            <button type="button" className="tool-pill" onClick={() => fileInputRef.current?.click()}>
              <FileText size={14}/> Add sources <Upload size={13}/>
            </button>
            <input ref={fileInputRef} type="file" accept=".pdf,.docx,.txt" multiple
              hidden onChange={handleSourceFiles}/>
          </div>
          {selectedFiles.length > 0 && <div className="selected-source-list">
            {selectedFiles.map((file, index) => (
              <div className="selected-source-item" key={`${file.name}-${file.size}-${file.lastModified}`}>
                <FileText size={12}/>
                <span>{file.name}</span>
                <button type="button" aria-label={`Remove ${file.name}`}
                  onClick={() => setSelectedFiles(previous => previous.filter((_, i) => i !== index))}>
                  <X size={12}/>
                </button>
              </div>
            ))}
          </div>}
          <div className="source-helper">PDF, DOCX or TXT · Up to 5 files · 10 MB each</div>
          <button className="run-button" disabled={!question.trim() || running} onClick={startResearch}>
            {running ? 'Investigating' : 'Start research'}{running ? <span className="button-spinner"/> : <ArrowUpRight size={16}/>}
          </button>
        </div>
      </section>
    </div>

    <div className="hero-row">
      <div>
        <h1>Go beyond the<br/><em>first answer.</em></h1>
        <p className="hero-sub">A research intelligence system that investigates, challenges and verifies information before it reaches you.</p>
      </div>
      <div className="hero-orbit-wrap">
        <AgentOrbit active={running}/>
        <span className="orbit-caption">{running ? 'AGENTS IN MOTION' : 'MULTI-AGENT ENGINE'}</span>
      </div>
    </div>

    {!running && conversationTurns.length === 0 && <div className="suggestions">
      <span>TRY ASKING</span>
      {examples.map(x => <button key={x} onClick={() => setQuestion(x)}>{x}<ArrowUpRight size={13}/></button>)}
    </div>}

    <div className="bottom-note">
      <ShieldCheck size={15}/>
      <span>Evidence first. Uncertainty acknowledged. No unsupported certainty.</span>
      <span className="bottom-note-right">BUILT FOR BETTER QUESTIONS <ArrowUpRight size={12}/></span>
    </div>
  </div>;
}

function EvidencePage({ researchResult, searchHistory = [] }) {
  console.log('[SYNTHORA DEBUG] EvidencePage received:', JSON.stringify(researchResult, null, 2));
  const [searchTerm, setSearchTerm] = useState('');

  const sources = (researchResult?.sources || []).map(source => ({
    ...source,
    researchQuestion: researchResult.question || 'Selected research'
  }));

  const latestQuestion = researchResult?.question;
  const filteredSources = sources.filter(source =>
    `${source.title || ''} ${source.content || ''} ${source.url || ''}`
      .toLowerCase()
      .includes(searchTerm.toLowerCase())
  );

  return (
    <div className="page-content secondary-page evidence-page">
      <div className="eyebrow"><span className="eyebrow-line"/> TRACEABLE KNOWLEDGE</div>
      <h1>Every claim has<br/><em>a source.</em></h1>
      <p className="hero-sub">
        Inspect the web sources retrieved for your latest investigation.
        Review their relevance, publication details and original content.
      </p>

      <div className="evidence-overview">
        <div><span className="section-kicker">LATEST INVESTIGATION</span>
          <h2>{latestQuestion || 'No investigation yet'}</h2>
        </div>
        <div className="evidence-total">
          <strong>{sources.length}</strong>
          <span>RETRIEVED SOURCES</span>
        </div>
      </div>

      {sources.length > 0 ? (
        <>
          <div className="evidence-toolbar">
            <div className="evidence-search">
              <Search size={17}/>
              <input
                value={searchTerm}
                onChange={event => setSearchTerm(event.target.value)}
                placeholder="Search source titles, content or URLs..."
              />
            </div>
            <span>{filteredSources.length} of {sources.length} sources</span>
          </div>

          <div className="evidence-list">
            {filteredSources.map((source, index) => (
              <motion.article
                className="evidence-card"
                key={source.url || index}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.04 }}
                whileHover={{ y: -3 }}
              >
                <div className="evidence-card-top">
                  <span className="result-label">SOURCE {index + 1}</span>
                  {typeof source.score === 'number' && (
                    <span className="evidence-score">
                      Relevance {(source.score * 100).toFixed(0)}%
                    </span>
                  )}
                </div>
                <h3>{source.title || 'Untitled source'}</h3>
                {source.published_date && (
                  <p className="evidence-date">
                    Published: {source.published_date}
                  </p>
                )}
                <div className="markdown-content">
                  <ReactMarkdown>
                    {source.content || 'No preview available.'}
                  </ReactMarkdown>
                </div>
                {source.url && (
                  <a href={source.url} target="_blank" rel="noopener noreferrer">
                    Open original source ↗
                  </a>
                )}
              </motion.article>
            ))}
            {filteredSources.length === 0 && (
              <div className="empty-evidence">
                <Search size={22}/>
                <b>No matching sources</b>
                <span>Try a different search term.</span>
              </div>
            )}
          </div>
        </>
      ) : (
        <div className="coming-card">
          <div className="coming-icon"><Layers3 size={22}/></div>
          <div>
            <span className="section-kicker">EVIDENCE EXPLORER</span>
            <h2>No research evidence yet.</h2>
            <p>Run an investigation in the Research Workspace. Its retrieved sources will appear here.</p>
          </div>
          <span className="coming-tag">AWAITING DATA</span>
        </div>
      )}

      <p className="evidence-disclaimer">
        Source relevance is the retrieval score supplied by the search provider.
        It does not establish source credibility or independently verify a claim.
      </p>
    </div>
  );
}
function EvaluationPage({ searchHistory = [], latestResearch = null } = {}) {
  const history = Array.isArray(searchHistory) ? searchHistory : [];
  const runs = latestResearch
    ? [latestResearch, ...history.filter(run => run.id !== latestResearch.id)]
    : history;
  const latest = latestResearch || runs[0] || null;

  const sources = latest?.sources || [];
  const evaluation = latest?.evaluation || {};
  const retrieval = evaluation.retrieval || {};
  const workflow = evaluation.workflow || {};
  const benchmarks = evaluation.benchmarks || {};
  const monitoring = evaluation.monitoring || {};
  const tokenUsage = monitoring.token_usage || {};

  const scoredSources = sources.filter(source => typeof source.score === 'number');
  const fallbackRelevance = scoredSources.length
    ? scoredSources.reduce((sum, source) => sum + source.score, 0) / scoredSources.length * 100
    : null;

  const relevance = retrieval.average_relevance_percent ?? fallbackRelevance;
  const completedAgents = workflow.completed_agents ??
    ['researcher', 'evidence_analyst', 'skeptic', 'verifier', 'synthesizer']
      .filter(name => Boolean(latest?.agents?.[name])).length;

  const linkCoverage = retrieval.source_link_coverage_percent ??
    (sources.length ? sources.filter(source => source.url).length / sources.length * 100 : null);

  const metrics = [
    {
      label: 'Retrieved sources',
      value: latest ? (retrieval.retrieved_sources ?? sources.length) : '—',
      detail: 'Sources returned by web retrieval',
      status: latest ? 'MEASURED' : 'NO DATA',
      icon: Search
    },
    {
      label: 'Average relevance',
      value: relevance !== null ? `${Number(relevance).toFixed(1)}%` : '—',
      detail: 'Average retrieval relevance score; not precision',
      status: relevance !== null ? 'MEASURED' : 'NO DATA',
      icon: Gauge
    },
    {
      label: 'Agent stages returned',
      value: latest ? `${completedAgents}/5` : '—',
      detail: 'Agent outputs present in the latest result',
      status: latest ? 'MEASURED' : 'NO DATA',
      icon: ShieldCheck
    },
    {
      label: 'Source link coverage',
      value: linkCoverage !== null ? `${Number(linkCoverage).toFixed(1)}%` : '—',
      detail: 'Retrieved sources with an original URL',
      status: linkCoverage !== null ? 'MEASURED' : 'NO DATA',
      icon: BookOpen
    },
    {
      label: 'Workflow latency',
      value: typeof monitoring.latency_ms === 'number'
        ? `${(monitoring.latency_ms / 1000).toFixed(2)} s`
        : typeof workflow.latency_ms === 'number'
          ? `${(workflow.latency_ms / 1000).toFixed(2)} s` : '—',
      detail: 'End-to-end research and evaluation duration',
      status: typeof monitoring.latency_ms === 'number' || typeof workflow.latency_ms === 'number'
        ? 'MEASURED' : 'NOT CAPTURED',
      icon: Clock3
    },
    {
      label: 'Gemini API calls',
      value: typeof tokenUsage.api_calls === 'number' ? tokenUsage.api_calls : '—',
      detail: 'Successful model responses recorded',
      status: typeof tokenUsage.api_calls === 'number' ? 'MEASURED' : 'NOT CAPTURED',
      icon: Activity
    },
    {
      label: 'Total tokens',
      value: typeof tokenUsage.total_tokens === 'number'
        ? tokenUsage.total_tokens.toLocaleString() : '—',
      detail: `Input: ${tokenUsage.input_tokens ?? 0} · Output: ${tokenUsage.output_tokens ?? 0}`,
      status: typeof tokenUsage.total_tokens === 'number' ? 'MEASURED' : 'NOT CAPTURED',
      icon: Cpu
    },
    {
      label: 'Estimated API cost',
      value: typeof tokenUsage.estimated_cost_usd === 'number'
        ? `$${tokenUsage.estimated_cost_usd.toFixed(6)}`
        : 'Not configured',
      detail: tokenUsage.cost_status === 'estimated_using_configured_rates'
        ? 'Estimated from configured Gemini token rates'
        : 'Configure Gemini pricing rates to estimate cost',
      status: typeof tokenUsage.estimated_cost_usd === 'number' ? 'ESTIMATED' : 'PENDING',
      icon: Wallet
    }
  ];

  const benchmarkItems = [
    ['Recall@K', benchmarks.recall_at_k, 'Needs a labelled set of relevant sources.'],
    ['Context precision', benchmarks.context_precision, 'Needs human-labelled relevance judgments.'],
    ['Faithfulness', benchmarks.faithfulness, 'Needs claim-level comparison against evidence.'],
    ['Citation accuracy', benchmarks.citation_accuracy, 'Needs claim-to-source citation mapping.'],
    ['Unsupported claim rate', benchmarks.unsupported_claim_rate, 'Needs claim extraction and evidence checks.']
  ];

  return (
    <div className="page-content secondary-page evaluation-page">
      <div className="eyebrow"><span className="eyebrow-line"/> QUALITY & RELIABILITY</div>
      <h1>Measure what<br/><em>matters.</em></h1>
      <p className="hero-sub">
        Track measurable research performance and identify the evaluations
        that still need benchmark data.
      </p>

      <div className="evaluation-section-heading">
        <div>
          <span className="section-kicker">LATEST RESEARCH RUN</span>
          <h2>{latest?.question || 'No research data yet'}</h2>
        </div>
        <span className="evaluation-run-count">{runs.length} SAVED RUNS</span>
      </div>

      <div className="eval-grid">
        {metrics.map(({label, value, detail, status, icon: Icon}) => (
          <div className="eval-card" key={label}>
            <Icon size={19}/>
            <span>{status}</span>
            <h3>{label}</h3>
            <strong className="evaluation-value">{value}</strong>
            <p>{detail}</p>
          </div>
        ))}
      </div>

      <div className="evaluation-section-heading">
        <div>
          <span className="section-kicker">BENCHMARK EVALUATIONS</span>
          <h2>Metrics under development</h2>
        </div>
      </div>

      <div className="evaluation-pending-list">
        {benchmarkItems.map(([label, benchmark, fallback]) => {
          const measured = benchmark?.status === 'measured';
          return (
            <div className="evaluation-pending-item" key={label}>
              <div>
                <b>{label}</b>
                <p>{benchmark?.reason || fallback}</p>
                {measured && benchmark.value !== undefined && (
                  <strong>{benchmark.value}</strong>
                )}
              </div>
              <span>{measured ? 'MEASURED' : 'NOT MEASURED'}</span>
            </div>
          );
        })}
      </div>

      <div className="evaluation-section-heading">
        <div>
          <span className="section-kicker">RESEARCH HISTORY</span>
          <h2>Previous evaluation runs</h2>
        </div>
      </div>

      {runs.length ? (
        <div className="evaluation-history">
          {runs.map((run, index) => (
            <div className="evaluation-history-item" key={run.id || `${run.question}-${index}`}>
              <div>
                <b>{run.question || 'Untitled research'}</b>
                <span>{(run.sources || []).length} sources · {run.savedAt ? new Date(run.savedAt).toLocaleString() : 'Saved research'}</span>
              </div>
              <span>{run.evaluation ? 'BACKEND EVALUATED' : run.agents ? 'AGENT DATA AVAILABLE' : 'PARTIAL DATA'}</span>
            </div>
          ))}
        </div>
      ) : (
        <div className="coming-card">
          <Clock3 size={22}/>
          <div><h2>No evaluation runs yet</h2>
            <p>Complete a successful research investigation to see its evaluation data here.</p>
          </div>
        </div>
      )}

      <p className="evaluation-disclaimer">
        Retrieval relevance and workflow completion describe system activity, not answer correctness.
        They do not independently establish source credibility. Benchmark metrics remain unavailable
        until their required evaluation data is collected.
      </p>
    </div>
  );
}
function SettingsPage(){return <div className="page-content secondary-page"><div className="eyebrow"><span className="eyebrow-line"/> PREFERENCES</div><h1>Make it<br/><em>yours.</em></h1><p className="hero-sub">Workspace settings and model configuration will be available here.</p><div className="coming-card"><Settings2 size={22}/><div><h2>Configuration centre</h2><p>Provider selection, research preferences, data controls and workspace settings.</p></div><span className="coming-tag">IN DEVELOPMENT</span></div></div>}

function IntroScreen() {
  const particles = [
    { left: "18%", top: "28%", delay: .2 },
    { left: "78%", top: "24%", delay: .8 },
    { left: "25%", top: "72%", delay: 1.1 },
    { left: "83%", top: "68%", delay: .5 },
    { left: "50%", top: "17%", delay: 1.4 },
    { left: "65%", top: "82%", delay: .9 },
    { left: "12%", top: "53%", delay: 1.7 },
    { left: "90%", top: "48%", delay: .3 }
  ];

  return (
    <motion.div
      className="intro-screen"
      initial={{ opacity: 1 }}
      exit={{ opacity: 0, scale: 1.025, filter: "blur(8px)" }}
      transition={{ duration: 1, ease: [0.7, 0, 0.2, 1] }}
    >
      <motion.div
        className="cinematic-aura"
        initial={{ opacity: 0, scale: .5 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 2, ease: "easeOut" }}
      />

      <motion.div
        className="cinematic-ring ring-one"
        initial={{ opacity: 0, scale: .65, rotate: -35 }}
        animate={{ opacity: .55, scale: 1, rotate: 0 }}
        transition={{ duration: 2.8, ease: "easeOut" }}
      />
      <motion.div
        className="cinematic-ring ring-two"
        initial={{ opacity: 0, scale: 1.3 }}
        animate={{ opacity: .25, scale: 1 }}
        transition={{ duration: 3.2, ease: "easeOut" }}
      />

      {particles.map((particle, index) => (
        <motion.span
          key={index}
          className="cinematic-particle"
          style={{ left: particle.left, top: particle.top }}
          initial={{ opacity: 0, scale: 0 }}
          animate={{ opacity: [.15, .9, .25], scale: [0, 1, .7], y: [10, -12, -25] }}
          transition={{ duration: 3.5, delay: particle.delay, repeat: Infinity, ease: "easeInOut" }}
        />
      ))}

      <motion.div
        className="cinematic-light"
        initial={{ x: "-120%", opacity: 0 }}
        animate={{ x: "120%", opacity: [0, .8, 0] }}
        transition={{ duration: 1.5, delay: .35, ease: "easeInOut" }}
      />

      <div className="intro-content cinematic-content">
        <motion.img
          className="intro-logo-clean cinematic-logo"
          src="/synthora-logo.webp"
          alt="SYNTHORA"
          initial={{ opacity: 0, scale: .78, filter: "blur(18px) brightness(1.8)" }}
          animate={{
            opacity: 1,
            scale: [ .78, 1.04, 1 ],
            filter: "blur(0px) brightness(1)"
          }}
          transition={{ duration: 1.35, delay: .15, ease: [0.16, 1, 0.3, 1] }}
        />

        <motion.div
          className="intro-text-line"
          initial={{ width: 0, opacity: 0 }}
          animate={{ width: 100, opacity: 1 }}
          transition={{ duration: .6, delay: 1.45 }}
        />

        <motion.p
          className="intro-description cinematic-description"
          initial={{ opacity: 0, y: 22, filter: "blur(8px)" }}
          animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
          transition={{ duration: .7, delay: 1.75, ease: "easeOut" }}
        >
          Research. Challenge. Verify.
          <span>Deliver trusted intelligence.</span>
        </motion.p>

        <motion.div
          className="cinematic-caption"
          initial={{ opacity: 0, letterSpacing: ".35em" }}
          animate={{ opacity: .7, letterSpacing: ".2em" }}
          transition={{ duration: .7, delay: 2.55 }}
        >
          COLLECTIVE INTELLIGENCE · VERIFIED OUTCOMES
        </motion.div>
      </div>
    </motion.div>
  );
}

function App() {
  const [page, setPage] = useState('workspace');
  const [workspaceKey, setWorkspaceKey] = useState(0);
  const [menuOpen, setMenuOpen] = useState(false);
  const [showIntro, setShowIntro] = useState(true);
  const [latestResearch, setLatestResearch] = useState(null);
  const [searchHistory, setSearchHistory] = useState([]);
  const [researchSessions, setResearchSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [selectedResearch, setSelectedResearch] = useState(null);

  useEffect(() => {
    if (!showIntro) return;
    const timer = window.setTimeout(() => setShowIntro(false), 4200);
    return () => window.clearTimeout(timer);
  }, [showIntro]);

  useEffect(() => {
    let active = true;

    fetchResearchHistory()
      .then(history => {
        if (active) setSearchHistory(history);
      })
      .catch(error => {
        console.error('Unable to load research history:', error);
      });

    fetchResearchSessions()
      .then(sessions => {
        if (!active) return;

        setResearchSessions(sessions);

        if (sessions.length > 0) {
          const latestSession = [...sessions].sort(
            (a, b) => new Date(b.updatedAt || b.createdAt || 0) -
                      new Date(a.updatedAt || a.createdAt || 0)
          )[0];

          setActiveSessionId(latestSession.id);

          const restoredTurns = [...(latestSession.researches || [])].sort(
            (a, b) => new Date(a.savedAt || a.created_at || 0) -
                      new Date(b.savedAt || b.created_at || 0)
          );

          setSelectedResearch(restoredTurns);
          if (restoredTurns.length) {
            setLatestResearch(restoredTurns[restoredTurns.length - 1]);
          }
        }
      })
      .catch(error => {
        console.error('Unable to load research sessions:', error);
      });

    return () => { active = false; };
  }, []);

  const saveResearch = async (result) => {
    console.log('[SYNTHORA DEBUG] API result entering saveResearch:', JSON.stringify(result, null, 2));
    setLatestResearch(result);
    try {
      let sessionId = activeSessionId;
      if (!sessionId) {
        const session = await createResearchSession();
        sessionId = session.id;
        setActiveSessionId(sessionId);
      }

      const entry = await saveResearchHistory({ ...result, session_id: sessionId });

      // Keep the complete API response even if a history response omits fields.
      const completeEntry = {
        ...result,
        ...entry,
        question: entry.question || result.question,
        answer: entry.answer || result.answer,
        sources: Array.isArray(entry.sources) && entry.sources.length
          ? entry.sources : (result.sources || []),
        agents: entry.agents && Object.keys(entry.agents).length
          ? { ...(result.agents || {}), ...entry.agents }
          : (result.agents || {}),
        evaluation: entry.evaluation && Object.keys(entry.evaluation).length
          ? { ...(result.evaluation || {}), ...entry.evaluation }
          : (result.evaluation || {})
      };

      console.log('[SYNTHORA DEBUG] Saved complete research:', JSON.stringify(completeEntry, null, 2));
      setLatestResearch(completeEntry);
      setSelectedResearch(previous => {
        const turns = Array.isArray(previous) ? previous : [];
        return [...turns.filter(item => item.id !== completeEntry.id), completeEntry];
      });
      setSearchHistory(previous =>
        [completeEntry, ...previous.filter(item => item.id !== completeEntry.id)].slice(0, 100)
      );
      setResearchSessions(await fetchResearchSessions());
      return completeEntry;
    } catch (error) {
      console.error('Unable to save history:', error);
      throw error;
    }
  };

  const openHistoryItem = (session) => {
    const turns = [...(session.researches || [])].sort(
      (a, b) => new Date(a.savedAt || a.created_at || 0) -
                new Date(b.savedAt || b.created_at || 0)
    );
    setSelectedResearch(turns);
    setLatestResearch(turns[turns.length - 1] || null);
    setActiveSessionId(session.id);
    setWorkspaceKey(key => key + 1);
    setPage('workspace');
    setMenuOpen(false);
  };

  const startNewResearch = async () => {
    try {
      const session = await createResearchSession();
      setActiveSessionId(session.id);
      setSelectedResearch([]);
      setLatestResearch(null);
      setResearchSessions(previous => [session, ...previous.filter(item => item.id !== session.id)]);
      setWorkspaceKey(key => key + 1);
      setPage('workspace');
      setMenuOpen(false);
    } catch (error) {
      console.error('Unable to create research session:', error);
    }
  };

  const deleteHistoryItem = async (id) => {
    try {
      await deleteResearchHistory(id);
      setSearchHistory(previous => previous.filter(item => item.id !== id));
      setResearchSessions(await fetchResearchSessions());
    } catch (error) {
      console.error('Unable to delete history:', error);
    }
  };

  useEffect(() => {
    const openEvidence = () => setPage('evidence');
    window.addEventListener('synthora-open-evidence', openEvidence);
    return () => window.removeEventListener('synthora-open-evidence', openEvidence);
  }, []);

  useEffect(() => {
    const selector = [
      '.hero-row h1',
      '.brand-word',
      '.nav-item',
      '.recent-list button',
      '.section-kicker',
      '.query-label',
      '.orbit-caption'
    ].join(',');

    const move = (event) => {
      const el = event.target.closest(selector);
      if (!el) return;

      const rect = el.getBoundingClientRect();
      el.classList.add('letter-light-target');
      el.style.setProperty('--letter-x', `${event.clientX - rect.left}px`);
      el.style.setProperty('--letter-y', `${event.clientY - rect.top}px`);
    };

    const leave = (event) => {
      const el = event.target.closest(selector);
      if (el) el.classList.remove('letter-light-target');
    };

    document.addEventListener('pointermove', move);
    document.addEventListener('pointerout', leave);

    return () => {
      document.removeEventListener('pointermove', move);
      document.removeEventListener('pointerout', leave);
    };
  }, []);

  useEffect(() => {
    const shell = document.querySelector('.app-shell');
    if (!shell) return;

    const selector = [
      '.brand', '.nav-item', '.recent-list button', '.new-research',
      '.agent-mini', '.evidence-card', '.usage-card', '.coming-card',
      '.research-live', '.result-panel', '.eval-card'
    ].join(',');

    let active = null;

    const onMove = (event) => {
      const el = event.target.closest(selector);

      if (active && active !== el) {
        active.classList.remove('cursor-light');
        active.style.removeProperty('--mx');
        active.style.removeProperty('--my');
        active.style.removeProperty('--rx');
        active.style.removeProperty('--ry');
      }

      active = el;
      if (!el || !shell.contains(el)) return;

      const r = el.getBoundingClientRect();
      const x = event.clientX - r.left;
      const y = event.clientY - r.top;

      el.classList.add('cursor-light');
      el.style.setProperty('--mx', `${x}px`);
      el.style.setProperty('--my', `${y}px`);

      if (el.matches('.nav-item, .recent-list button, .brand, .new-research')) {
        el.style.setProperty('--rx', `${(x / r.width - .5) * 7}px`);
        el.style.setProperty('--ry', `${(y / r.height - .5) * 7}px`);
      }
    };

    const onLeave = () => {
      if (!active) return;
      active.classList.remove('cursor-light');
      active.style.removeProperty('--mx');
      active.style.removeProperty('--my');
      active.style.removeProperty('--rx');
      active.style.removeProperty('--ry');
      active = null;
    };

    shell.addEventListener('pointermove', onMove);
    shell.addEventListener('pointerleave', onLeave);

    return () => {
      shell.removeEventListener('pointermove', onMove);
      shell.removeEventListener('pointerleave', onLeave);
      onLeave();
    };
  }, []);

  const activeResearch = Array.isArray(selectedResearch) ? selectedResearch : [];

  // The active session is authoritative for Evidence and Evaluation.
  const activeSessionLatest = activeResearch.length
    ? activeResearch[activeResearch.length - 1]
    : null;

  const evidenceResearch = latestResearch || activeSessionLatest || null;

  return <>
    <div className="app-shell">
      <div className="ambient ambient-one"/>
      <div className="ambient ambient-two"/>
      <Sidebar
        page={page}
        setPage={setPage}
        open={menuOpen}
        setOpen={setMenuOpen}
        researchSessions={researchSessions}
        onOpenHistory={openHistoryItem}
        onDeleteHistory={deleteHistoryItem}
        onNewResearch={startNewResearch}
      />
      <main className="main-area">
        <Topbar page={page} setOpen={setMenuOpen}/>
        <AnimatePresence mode="wait">
          <motion.div
            key={page}
            initial={{opacity:0,y:8}}
            animate={{opacity:1,y:0}}
            exit={{opacity:0,y:-6}}
            transition={{duration:.24,ease:'easeOut'}}
          >
            {page==='workspace'?<ResearchWorkspace key={workspaceKey} setLatestResearch={saveResearch} initialResearch={selectedResearch}/>:page==='evidence'?<EvidencePage researchResult={evidenceResearch}/>:page==='evaluations'?<EvaluationPage searchHistory={activeResearch} latestResearch={evidenceResearch}/>:<SettingsPage/>}
          </motion.div>
        </AnimatePresence>
        <footer className="app-footer">
          <span>© 2026 SYNTHORA</span>
          <span>AN EXPERIMENT IN EVIDENCE-DRIVEN INTELLIGENCE</span>
          <span className="footer-version">V 0.1.0 · PREVIEW</span>
        </footer>
      </main>
    </div>
    <AnimatePresence>
      {showIntro && <IntroScreen key="synthora-intro"/>}
    </AnimatePresence>
  </>;
}


export default App;
