from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from agent import investigate_incident, execute_approved_remediation
from data import SYSTEM_STATE

app = FastAPI()

class AlertInput(BaseModel):
    text: str

@app.post("/api/investigate")
def api_investigate(payload: AlertInput):
    result = investigate_incident(payload.text)
    return {"diagnosis": result, "system_state": SYSTEM_STATE}

@app.post("/api/approve")
def api_approve():
    return execute_approved_remediation()

@app.post("/api/reset")
def api_reset():
    SYSTEM_STATE["job_status"] = "FAILED"
    SYSTEM_STATE["retry_count"] = 0
    SYSTEM_STATE["audit_trail"] = []
    return {"system_state": SYSTEM_STATE}

@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html>
<head>
  <title>Voice-Driven Incident Co-Pilot</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0b132b; color: #f8fafc; margin: 0; padding: 24px; }
    .container { max-width: 960px; margin: auto; }
    .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 16px; }
    .badge { padding: 6px 14px; border-radius: 20px; font-weight: bold; }
    .FAILED { background: #991b1b; color: #fecaca; }
    .SUCCESS { background: #166534; color: #bbf7d0; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }
    .card { background: #1c2541; padding: 20px; border-radius: 12px; border: 1px solid #334155; }
    button { background: #2563eb; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; margin: 4px 4px 4px 0; }
    button:hover { background: #1d4ed8; }
    button.mic { background: #0d9488; }
    button.approve { background: #16a34a; }
    button.reset { background: #475569; }
    input { width: 100%; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: white; margin-bottom: 10px; box-sizing: border-box; }
    .audit-item { border-left: 3px solid #38bdf8; padding-left: 10px; margin-bottom: 10px; font-size: 14px; }
    .hidden { display: none; }
  </style>
</head>
<body>
<div class="container">
  <div class="header">
    <div>
      <h2 style="margin:0;">Voice-Driven Agentic Incident Co-Pilot</h2>
      <small style="color:#94a3b8;">Team AI Sky • Powered by Google Gemini & Vertex AI</small>
    </div>
    <div>
      <span>Job Status: </span>
      <span id="statusBadge" class="badge FAILED">FAILED</span>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>1. Voice / Email Incident Intake</h3>
      <input id="alertInput" placeholder="Speak or type: Investigate the failed daily policy report" />
      <div>
        <button class="mic" onclick="startVoice()">🎙️ Speak Command</button>
        <button onclick="sendAlert()">Send to Gemini Agent</button>
      </div>
      <div style="margin-top:12px;">
        <small style="color:#94a3b8;">Quick Demo Triggers:</small><br/>
        <button class="reset" onclick="triggerSample()">📧 Simulate Email: "Daily policy report failed"</button>
        <button class="reset" onclick="resetDemo()">↻ Reset Demo</button>
      </div>
    </div>

    <div class="card">
      <h3>2. AI Diagnosis & Approval Gate</h3>
      <div id="diagnosisBox" style="color:#cbd5e1; font-size:14px;">Waiting for incident input...</div>
      <div id="approvalControls" class="hidden" style="margin-top:16px; padding-top:12px; border-top:1px solid #334155;">
        <p style="color:#fbbf24; margin:0 0 10px 0;">⚠️ Human Approval Required (or say "Proceed")</p>
        <button class="approve" onclick="approveAction()">✅ Approve & Run Allow-Listed Retry</button>
      </div>
    </div>
  </div>

  <div class="card" style="margin-top:20px;">
    <h3>3. Live Governance & Audit Trail</h3>
    <div id="auditBox" style="color:#94a3b8;">No events recorded yet.</div>
  </div>
</div>

<script>
function speak(text) {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
    const msg = new SpeechSynthesisUtterance(text);
    window.speechSynthesis.speak(msg);
  }
}

function startVoice() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) { alert("Use Chrome for voice input."); return; }
  const rec = new SpeechRecognition();
  rec.lang = 'en-US';
  rec.onresult = (e) => {
    const transcript = e.results[0][0].transcript;
    document.getElementById('alertInput').value = transcript;
    if (transcript.toLowerCase().includes('proceed') || transcript.toLowerCase().includes('approve')) {
      approveAction();
    } else {
      sendAlert();
    }
  };
  rec.start();
}

function triggerSample() {
  document.getElementById('alertInput').value = "Email Alert: Daily policy report failed";
  sendAlert();
}

async function sendAlert() {
  const text = document.getElementById('alertInput').value;
  if (!text) return;
  document.getElementById('diagnosisBox').innerHTML = "⏳ Gemini correlating logs & runbooks...";
  const res = await fetch('/api/investigate', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text})
  });
  const data = await res.json();
  const d = data.diagnosis;
  document.getElementById('diagnosisBox').innerHTML = `
    <b>Service:</b> ${d.service} | <b>Severity:</b> ${d.severity}<br/>
    <b>Root Cause:</b> ${d.root_cause}<br/>
    <b>Matched Runbook:</b> ${d.matched_runbook}<br/>
    <b>Pre-Checks Passed:</b> ${d.pre_check_passed ? '✅ YES' : '❌ NO'}<br/><br/>
    <i>"${d.spoken_summary}"</i>
  `;
  document.getElementById('approvalControls').classList.remove('hidden');
  updateUI(data.system_state);
  speak(d.spoken_summary);
}

async function approveAction() {
  const res = await fetch('/api/approve', {method: 'POST'});
  const data = await res.json();
  document.getElementById('approvalControls').classList.add('hidden');
  document.getElementById('diagnosisBox').innerHTML += `<p style="color:#4ade80;"><b>✅ ${data.spoken_summary}</b></p>`;
  updateUI(data.system_state);
  speak(data.spoken_summary);
}

async function resetDemo() {
  const res = await fetch('/api/reset', {method: 'POST'});
  const data = await res.json();
  document.getElementById('diagnosisBox').innerHTML = "Waiting for incident input...";
  document.getElementById('approvalControls').classList.add('hidden');
  updateUI(data.system_state);
}

function updateUI(state) {
  const badge = document.getElementById('statusBadge');
  badge.innerText = state.job_status;
  badge.className = 'badge ' + state.job_status;
  const auditHtml = state.audit_trail.map(a =>
    `<div class="audit-item"><b>[${a.time}] ${a.step}:</b> ${a.detail}</div>`
  ).join('');
  document.getElementById('auditBox').innerHTML = auditHtml || "No events recorded yet.";
}
</script>
</body>
</html>
"""
