import { useEffect, useState } from 'react';
import {
  Activity,
  ArrowUpRight,
  Check,
  CheckCheck,
  ChevronDown,
  CircleAlert,
  CircleCheck,
  Cloud,
  Command,
  Copy,
  KeyRound,
  LoaderCircle,
  MapPin,
  Play,
  Plus,
  RefreshCw,
  Send,
  ShieldCheck,
  TerminalSquare,
  X,
} from 'lucide-react';

const examples = [
  'Create a storage account in eastus',
  'Create a VM in westus2',
  'Create a resource group and storage account in eastus',
  'Create a function app in eastus',
];

function quoteArgument(value) {
  return /\s/.test(value) ? `'${value.replaceAll("'", "'\\''")}'` : value;
}

function commandText(command = []) {
  return command.map(quoteArgument).join(' ');
}

async function apiRequest(path, { token, ...options } = {}) {
  const headers = new Headers(options.headers || {});
  if (options.body) headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', `Bearer ${token}`);

  const response = await fetch(path, { ...options, headers });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.detail || `Request failed (${response.status})`);
  }
  return body;
}

function App() {
  const [apiState, setApiState] = useState('checking');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [plan, setPlan] = useState(null);
  const [approval, setApproval] = useState(null);
  const [execution, setExecution] = useState(null);
  const [approvalKey, setApprovalKey] = useState('');
  const [keyOpen, setKeyOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    let active = true;
    const check = async () => {
      try {
        await apiRequest('/health');
        if (active) setApiState('online');
      } catch {
        if (active) setApiState('offline');
      }
    };
    check();
    const timer = window.setInterval(check, 12000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, []);

  async function createPlan(text = message) {
    if (!text.trim() || busy) return;
    setBusy('planning');
    setError('');
    setApproval(null);
    setExecution(null);
    setPlan(null);
    try {
      const result = await apiRequest('/chat', {
        method: 'POST',
        body: JSON.stringify({ message: text.trim() }),
      });
      if (result.validation?.valid === false) {
        throw new Error(`Plan needs more detail: ${(result.validation.errors || []).map((item) => item.msg).join(', ')}`);
      }
      setPlan(result);
      setMessage(text.trim());
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy('');
    }
  }

  async function requestApproval() {
    if (!plan || !approvalKey || busy) {
      if (!approvalKey) setKeyOpen(true);
      return;
    }
    setBusy('staging');
    setError('');
    try {
      const result = await apiRequest('/chat/approvals', {
        method: 'POST',
        token: approvalKey,
        body: JSON.stringify({ plan: { request: plan.request, actions: plan.actions } }),
      });
      setApproval(result);
    } catch (requestError) {
      setError(requestError.message);
      if (requestError.message.toLowerCase().includes('approval')) setKeyOpen(true);
    } finally {
      setBusy('');
    }
  }

  async function approveAction() {
    if (!approval || !approvalKey || busy) return;
    setBusy('approving');
    setError('');
    try {
      const result = await apiRequest(
        `/chat/approvals/${approval.approval_id}/approve`,
        { method: 'POST', token: approvalKey },
      );
      setApproval(result);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy('');
    }
  }

  async function executeAction() {
    if (!approval || !approvalKey || busy) return;
    setConfirmOpen(false);
    setBusy('executing');
    setError('');
    try {
      const result = await apiRequest('/chat/execute', {
        method: 'POST',
        token: approvalKey,
        body: JSON.stringify({ approval_id: approval.approval_id }),
      });
      setExecution(result.execution);
      setApproval((current) => ({
        ...current,
        status: result.execution.success ? 'SUCCEEDED' : 'FAILED',
      }));
    } catch (requestError) {
      setError(requestError.message);
      setApproval((current) => current && ({ ...current, status: 'FAILED' }));
    } finally {
      setBusy('');
    }
  }

  async function copyCommand(command) {
    if (!command?.length) return;
    await navigator.clipboard.writeText(commandText(command));
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  function resetWorkspace() {
    setPlan(null);
    setApproval(null);
    setExecution(null);
    setError('');
    setMessage('');
  }

  const isApproved = approval?.status === 'APPROVED';
  const isFinished = ['SUCCEEDED', 'FAILED', 'EXPIRED'].includes(approval?.status);
  const actions = plan?.actions || [];
  const action = actions[0];

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Azure Operations home" onClick={(event) => event.preventDefault()}>
          <span className="brand-mark"><Cloud size={19} strokeWidth={2.2} /></span>
          <span className="brand-copy"><strong>Cloudshift</strong><small>AZURE OPERATIONS</small></span>
        </a>
        <div className="topbar-center"><span className="crumb">Workspace</span><span className="crumb-sep">/</span><strong>Change console</strong></div>
        <div className="topbar-actions">
          <span className={`service-state ${apiState}`}><i />{apiState === 'online' ? 'API connected' : apiState === 'offline' ? 'API offline' : 'Checking API'}</span>
          <button className={`key-button ${approvalKey ? 'key-ready' : ''}`} onClick={() => setKeyOpen(true)} title="Configure approval key">
            <KeyRound size={16} /><span>{approvalKey ? 'Approval key set' : 'Approval key'}</span><ChevronDown size={14} />
          </button>
          <span className="avatar" title="Local operator">LO</span>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar">
          <div className="workspace-picker">
            <span className="workspace-icon"><Command size={17} /></span>
            <span><strong>Infrastructure</strong><small>Local workspace</small></span>
            <ChevronDown size={15} />
          </div>
          <div className="side-label">OPERATIONS</div>
          <button className="nav-item active"><TerminalSquare size={17} /><span>Change console</span><span className="nav-dot" /></button>
          <button className="nav-item" onClick={resetWorkspace}><Plus size={17} /><span>New request</span></button>
          <div className="side-label activity-label">CURRENT SESSION</div>
          {plan ? (
            <div className="recent-item">
              <span className="recent-mark"><Activity size={14} /></span>
              <span className="recent-text"><strong>{actions.length > 1 ? `${actions.length} planned actions` : action?.resource_name || action?.service}</strong><small>{message}</small></span>
            </div>
          ) : <p className="empty-recent">No requests in this session</p>}
          <div className="sidebar-foot"><ShieldCheck size={15} /><span>Execution is gated</span></div>
        </aside>

        <main className="main-panel">
          <div className="page-heading">
            <div>
              <div className="eyebrow"><span className="eyebrow-line" /> INFRASTRUCTURE WORKFLOW</div>
              <h1>Change console</h1>
              <p>Review and approve ordered Azure actions as one change.</p>
            </div>
            <button className="icon-button new-button" onClick={resetWorkspace} title="Start a new request"><Plus size={18} /><span>New request</span></button>
          </div>

          <div className="console-grid">
            <section className="request-column" aria-label="Azure request workflow">
              <div className="request-card">
                <div className="card-kicker"><span className="step-number">01</span><span>REQUEST</span><span className="step-rule" /></div>
                <form className="request-form" onSubmit={(event) => { event.preventDefault(); createPlan(); }}>
                  <label htmlFor="request" className="request-label">What would you like to provision?</label>
                  <textarea
                    id="request"
                    value={message}
                    onChange={(event) => setMessage(event.target.value)}
                    placeholder="e.g. Create a storage account in eastus"
                    rows={3}
                    maxLength={1000}
                    disabled={Boolean(busy)}
                  />
                  <div className="composer-bottom">
                    <span className="char-count">{message.length}/1000</span>
                    <button className="primary-button" type="submit" disabled={!message.trim() || Boolean(busy)}>
                      {busy === 'planning' ? <LoaderCircle className="spin" size={16} /> : <Send size={15} />}
                      {busy === 'planning' ? 'Planning…' : 'Generate plan'}
                    </button>
                  </div>
                </form>
                {!plan && <div className="examples"><span>TRY</span>{examples.map((example) => <button key={example} onClick={() => createPlan(example)} disabled={Boolean(busy)}>{example}<ArrowUpRight size={13} /></button>)}</div>}
              </div>

              {error && <div className="error-banner" role="alert"><CircleAlert size={18} /><span>{error}</span><button onClick={() => setError('')} aria-label="Dismiss error"><X size={16} /></button></div>}

              {plan && (
                <section className="plan-card" aria-live="polite">
                  <div className="card-kicker"><span className="step-number">02</span><span>PLAN REVIEW</span><span className="step-rule" />{approval && <StatusBadge status={approval.status} />}</div>
                  <div className="plan-title-row">
                    <div><h2>{actions.length} planned action{actions.length === 1 ? '' : 's'}</h2><p>{plan.request || message}</p></div>
                    <span className="plan-icon"><Cloud size={21} /></span>
                  </div>
                  {actions.map((item, index) => {
                    const command = plan.command_previews?.[index] || [];
                    return (
                      <div className="plan-step" key={`${item.service}-${item.resource_name}-${index}`}>
                        <div className="step-heading"><span className="step-number">{String(index + 1).padStart(2, '0')}</span><strong>{item.service.replaceAll('_', ' ')} / {item.action}</strong></div>
                        <div className="resource-grid">
                          <Detail icon={<Command size={14} />} label="RESOURCE" value={item.resource_name} />
                          <Detail icon={<Layers3Icon />} label="RESOURCE GROUP" value={item.resource_group} />
                          <Detail icon={<MapPin size={14} />} label="REGION" value={item.location} />
                          <Detail icon={<Activity size={14} />} label="SUBSCRIPTION" value={plan.subscription_id || 'Not configured'} />
                        </div>
                        <div className="command-block">
                          <div className="command-head"><span><TerminalSquare size={14} /> AZURE CLI · STEP {index + 1}/{actions.length}</span><button onClick={() => copyCommand(command)} title="Copy command"><Copy size={14} />{copied ? 'Copied' : 'Copy'}</button></div>
                          <code>{commandText(command)}</code>
                        </div>
                      </div>
                    );
                  })}
                  <div className="plan-actions">
                    {!approval && <button className="primary-button" onClick={requestApproval} disabled={Boolean(busy)}>{busy === 'staging' ? <LoaderCircle className="spin" size={16} /> : <ShieldCheck size={16} />}{busy === 'staging' ? 'Submitting…' : 'Submit for approval'}</button>}
                    {approval?.status === 'PENDING' && <button className="primary-button approve-button" onClick={approveAction} disabled={Boolean(busy)}>{busy === 'approving' ? <LoaderCircle className="spin" size={16} /> : <Check size={16} />}{busy === 'approving' ? 'Approving…' : 'Approve exact action'}</button>}
                    {isApproved && <button className="execute-button" onClick={() => setConfirmOpen(true)} disabled={Boolean(busy)}>{busy === 'executing' ? <LoaderCircle className="spin" size={16} /> : <Play size={15} fill="currentColor" />}{busy === 'executing' ? 'Executing…' : 'Execute approved change'}</button>}
                    {isFinished && <span className={`completion-note ${approval.status.toLowerCase()}`}><CheckCheck size={16} />{approval.status === 'SUCCEEDED' ? 'Change completed' : `Approval ${approval.status.toLowerCase()}`}</span>}
                    {!approval && <button className="text-button" onClick={resetWorkspace}>Discard</button>}
                  </div>
                  {approval && <div className="approval-meta"><span>Approval ID <code>{approval.approval_id}</code></span><span>Expires {new Date(approval.expires_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>{approval.approved_by && <span>Approval label: {approval.approved_by}</span>}</div>}
                  {execution && <ExecutionOutput execution={execution} />}
                </section>
              )}
            </section>

            <aside className="detail-column">
              <section className="side-panel subscription-panel">
                <div className="panel-heading"><span>ACTIVE TARGET</span><span className={`target-dot ${plan?.subscription_id ? 'configured' : ''}`} /></div>
                <h3>{plan?.subscription_id ? 'Subscription selected' : 'No subscription selected'}</h3>
                <p>{plan?.subscription_id || 'The backend must be configured with an Azure subscription ID before execution is available.'}</p>
                <div className="target-footer"><span><MapPin size={14} /> {action?.location || 'Region from request'}</span><span className="local-chip">LOCAL</span></div>
              </section>

              <section className="side-panel guardrail-panel">
                <div className="panel-heading"><span>EXECUTION GATES</span><ShieldCheck size={16} /></div>
                <Guardrail done={Boolean(plan)} label="Request parsed" />
                <Guardrail done={Boolean(plan)} label="Command preview available" />
                <Guardrail done={Boolean(approval && approval.status !== 'PENDING')} label="Approval gate" active={approval?.status === 'PENDING'} />
                <Guardrail done={approval?.status === 'SUCCEEDED'} label="Azure execution" active={isApproved} />
              </section>

              <div className="notice-panel"><CircleAlert size={16} /><p>Review the target and command before approval. A shared bearer token gates approval; it does not identify an individual approver. The token stays in page memory only.</p></div>
              <div className="build-stamp"><span>API</span><i className={apiState} />{apiState === 'online' ? 'Connected to local backend' : apiState === 'offline' ? 'Backend unavailable' : 'Checking connection'}</div>
            </aside>
          </div>
          <footer className="page-footer"><span>AZURE OPERATIONS</span><span>CONTROLLED INFRASTRUCTURE CHANGES</span></footer>
        </main>
      </div>

      {keyOpen && <KeyDialog value={approvalKey} onChange={setApprovalKey} onClose={() => setKeyOpen(false)} />}
      {confirmOpen && <ConfirmDialog plan={plan} onCancel={() => setConfirmOpen(false)} onConfirm={executeAction} />}
    </div>
  );
}

function Layers3Icon() {
  return <span className="layer-icon">RG</span>;
}

function Detail({ icon, label, value }) {
  return <div className="detail-cell"><span className="detail-label">{icon}{label}</span><strong title={value}>{value || '—'}</strong></div>;
}

function Guardrail({ done, label, active = false }) {
  return <div className={`guardrail ${done ? 'done' : ''} ${active ? 'active' : ''}`}><span className="guardrail-mark">{done ? <Check size={12} /> : active ? <LoaderCircle className="spin" size={12} /> : null}</span><span>{label}</span>{active && <small>NOW</small>}</div>;
}

function StatusBadge({ status }) {
  const tone = status === 'APPROVED' || status === 'SUCCEEDED' ? 'good' : status === 'FAILED' || status === 'EXPIRED' ? 'bad' : 'pending';
  return <span className={`status-badge ${tone}`}><i />{status?.toLowerCase()}</span>;
}

function ExecutionOutput({ execution }) {
  return (
    <div className={`execution-output ${execution.success ? 'success' : 'failure'}`}>
      {(execution.results || []).map((result) => (
        <div className="step-result" key={result.step}>
          <div className="output-heading">{result.success ? <CircleCheck size={16} /> : <CircleAlert size={16} />}<strong>Step {result.step}: {result.action?.resource_name || result.action?.service}</strong><span>exit {result.return_code ?? 'timeout'}</span></div>
          {(result.stdout || result.stderr) && <pre>{result.stdout || result.stderr}</pre>}
        </div>
      ))}
      {execution.recovery && (
        <div className="recovery-panel">
          <strong>Reasoning-model diagnosis</strong>
          <p>{execution.recovery.diagnosis}</p>
          {execution.recovery.suggested_actions?.length > 0 && (
            <>
              <p>Suggested corrections are review-only. Submit a fresh plan for approval; nothing was retried automatically.</p>
              {execution.recovery.suggested_actions.map((action, index) => (
                <div className="recovery-suggestion" key={`${action.service}-${action.resource_name}-${index}`}>
                  <span>{action.service} / {action.action} · {action.resource_name} · {action.location}</span>
                  {execution.recovery.command_previews?.[index] && <code>{commandText(execution.recovery.command_previews[index])}</code>}
                </div>
              ))}
            </>
          )}
        </div>
      )}
    </div>
  );
}

function KeyDialog({ value, onChange, onClose }) {
  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <section className="modal key-modal" role="dialog" aria-modal="true" aria-labelledby="key-title">
        <button className="modal-close" onClick={onClose} aria-label="Close"><X size={18} /></button>
        <div className="modal-icon"><KeyRound size={19} /></div>
        <div className="eyebrow">APPROVAL CREDENTIAL</div>
        <h2 id="key-title">Connect approver key</h2>
        <p>Used only for approval API calls. It is not saved to local storage and clears when the page reloads.</p>
        <label className="field-label" htmlFor="approval-key">Bearer token</label>
        <input id="approval-key" type="password" autoComplete="off" value={value} onChange={(event) => onChange(event.target.value)} placeholder="Paste approval token" onKeyDown={(event) => { if (event.key === 'Enter') onClose(); }} />
        <div className="modal-actions"><button className="text-button" onClick={() => { onChange(''); onClose(); }}>Clear</button><button className="primary-button" onClick={onClose}>Use for this session <ArrowUpRight size={15} /></button></div>
      </section>
    </div>
  );
}

function ConfirmDialog({ plan, onCancel, onConfirm }) {
  const commands = plan?.command_previews || [];
  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onCancel(); }}>
      <section className="modal confirm-modal" role="dialog" aria-modal="true" aria-labelledby="confirm-title">
        <button className="modal-close" onClick={onCancel} aria-label="Close"><X size={18} /></button>
        <div className="modal-icon warning"><Play size={18} /></div>
        <div className="eyebrow">FINAL CONFIRMATION</div>
        <h2 id="confirm-title">Execute this Azure plan?</h2>
        <p>This runs the approved commands in order in the configured subscription. Azure resources may incur charges.</p>
        <div className="confirm-target"><span>SUBSCRIPTION</span><strong>{plan?.subscription_id || 'Not configured'}</strong></div>
        <pre>{commands.map((command, index) => `${index + 1}. ${commandText(command)}`).join('\n')}</pre>
        <div className="modal-actions"><button className="text-button" onClick={onCancel}>Cancel</button><button className="execute-button" onClick={onConfirm}><Play size={14} fill="currentColor" />Execute now</button></div>
      </section>
    </div>
  );
}

export default App;