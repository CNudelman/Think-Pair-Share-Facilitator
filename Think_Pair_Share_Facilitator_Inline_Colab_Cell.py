# Copy and paste this entire cell into Google Colab, then run it.
# The embedded app is byte-for-byte identical to the updated HTML file.

import hashlib
import http.server
import socketserver
import threading
from pathlib import Path

from google.colab import output

APP_DIRECTORY = Path("/content/think_pair_share_facilitator")
APP_DIRECTORY.mkdir(parents=True, exist_ok=True)
APP_FILE = APP_DIRECTORY / "index.html"

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Think-Pair-Share Classroom Facilitator - Identity Rules</title>
  <style>
    :root {
      --navy: #0b2e4f;
      --orange: #e85d04;
      --blue: #1565c0;
      --green: #2e7d32;
      --yellow: #fff3cd;
      --light: #f5f7fa;
      --border: #1f2937;
      --muted: #465363;
      --inactive: #d7dce2;
      --selected: #9be7a4;
      --preview: #ffe082;
      --danger: #b42318;
    }

    html { font-size: 18px; }
    * { box-sizing: border-box; border-radius: 0; }
    button, input, select, textarea { font-family: inherit; }

    body {
      margin: 0;
      background: #eef2f6;
      color: #111827;
      font-family: Garamond, "EB Garamond", "Times New Roman", serif;
      line-height: 1.45;
    }

    .app-shell {
      width: min(1500px, 100%);
      margin: 0 auto;
      padding: 16px;
    }

    .hero {
      background: var(--navy);
      color: white;
      border-radius: 0;
      padding: 18px 22px;
      box-shadow: 0 8px 25px rgba(11, 46, 79, 0.16);
    }

    .hero h1 {
      margin: 0 0 5px;
      font-size: clamp(1.9rem, 3.2vw, 2.8rem);
      font-weight: 800;
      line-height: 1.1;
    }

    .hero p { margin: 0; font-size: 1.05rem; }

    .top-actions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 12px;
    }

    .panel {
      background: white;
      border: 2px solid #d8dee7;
      border-radius: 0;
      padding: 16px;
      margin-top: 14px;
      box-shadow: 0 5px 16px rgba(17, 24, 39, 0.06);
    }

    .panel h2, .panel h3 { margin: 0 0 10px; color: var(--navy); font-weight: 800; }
    .panel h2 { font-size: 1.6rem; line-height: 1.2; }

    .settings-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 265px), 1fr));
      gap: 12px;
    }

    .setting-group {
      background: var(--light);
      border: 1px solid #d8dee7;
      border-radius: 0;
      padding: 12px;
    }

    .setting-group h3 { font-size: 1.28rem; line-height: 1.2; margin-bottom: 9px; }

    label {
      display: block;
      font-weight: 700;
      margin: 8px 0 4px;
    }

    input[type="number"], input[type="text"], select, textarea {
      width: 100%;
      min-height: 44px;
      border: 2px solid #9aa5b1;
      border-radius: 0;
      padding: 7px 9px;
      font: inherit;
      font-weight: 600;
      min-width: 0;
      background: white;
      color: #111827;
    }

    textarea { min-height: 104px; resize: vertical; }

    .inline-fields {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      gap: 8px;
    }

    .check-row {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      margin-top: 9px;
      font-weight: 700;
    }

    .check-row input { margin-top: 3px; transform: scale(1.2); }

    .hidden { display: none !important; }

    .sub-options {
      margin-top: 10px;
      padding-top: 10px;
      border-top: 2px solid #d8dee7;
    }

    .small-note {
      color: var(--muted);
      font-size: 0.9rem;
      margin: 6px 0 0;
    }

    button {
      border: 0;
      border-radius: 0;
      padding: 11px 15px;
      min-height: 44px;
      font-size: 1.08rem;
      font-weight: 800;
      line-height: 1.25;
      cursor: pointer;
      transition: transform 0.08s ease, filter 0.15s ease, opacity 0.15s ease;
    }

    button:hover:not(:disabled) { filter: brightness(1.06); }
    button:active:not(:disabled) { transform: translateY(1px); }
    button:focus-visible { outline: 4px solid #80bfff; outline-offset: 2px; }
    button:disabled { opacity: 0.45; cursor: not-allowed; }

    .btn-primary { background: var(--blue); color: white; }
    .btn-success { background: var(--green); color: white; }
    .btn-orange { background: var(--orange); color: white; }
    .btn-light { background: white; color: var(--navy); border: 2px solid white; }
    .btn-secondary { background: #e5e7eb; color: #111827; border: 2px solid #9ca3af; }
    .btn-danger { background: #fff1f0; color: var(--danger); border: 2px solid #f3a6a0; }

    .apply-row {
      display: flex;
      gap: 9px;
      flex-wrap: wrap;
      align-items: center;
      margin-top: 12px;
    }

    .workflow {
      display: grid;
      grid-template-columns: repeat(4, minmax(160px, 1fr));
      gap: 10px;
    }

    .workflow button { min-height: 64px; font-size: 1.2rem; font-weight: 800; }

    .reporter-card {
      margin-top: 14px;
      background: var(--yellow);
      border: 4px solid #111827;
      border-radius: 0;
      text-align: center;
      padding: 15px;
    }

    .reporter-card .eyebrow { font-size: 1.15rem; font-weight: 800; }
    .reporter-card .rule { font-size: clamp(1.6rem, 3.1vw, 2.4rem); font-weight: 900; margin-top: 5px; }
    .timers {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      margin-top: 12px;
    }

    .timer-card {
      text-align: center;
      border: 3px solid #111827;
      border-radius: 0;
      background: #f8fafc;
      padding: 11px;
    }

    .timer-card.active { background: #dcfce7; }
    .timer-label { font-size: 1.35rem; font-weight: 900; }
    .timer-value { font-size: clamp(3rem, 6.5vw, 5.2rem); font-weight: 900; line-height: 1; margin-top: 3px; font-variant-numeric: tabular-nums; }

    /* The timer cards themselves become the visual alert so the flashing
       cannot be hidden behind the timer display. */
    .timer-card.timer-alert {
      position: relative;
      z-index: 3;
      animation: timerLightPulse 0.45s step-end 12;
      transform-origin: center;
    }

    .timer-card.timer-alert .timer-label,
    .timer-card.timer-alert .timer-value {
      color: #111827;
      text-shadow: 0 1px 0 rgba(255, 255, 255, 0.85);
    }

    @keyframes timerLightPulse {
      0% {
        background: #ff4d6d;
        border-color: #111827;
        box-shadow: 0 0 0 8px rgba(255, 77, 109, 0.38), 0 0 34px rgba(255, 77, 109, 0.9);
        transform: scale(1.025);
      }
      20% {
        background: #ffd60a;
        border-color: #111827;
        box-shadow: 0 0 0 8px rgba(255, 214, 10, 0.38), 0 0 34px rgba(255, 214, 10, 0.9);
        transform: scale(1);
      }
      40% {
        background: #57e3cf;
        border-color: #111827;
        box-shadow: 0 0 0 8px rgba(87, 227, 207, 0.38), 0 0 34px rgba(87, 227, 207, 0.9);
        transform: scale(1.025);
      }
      60% {
        background: #c8a2ff;
        border-color: #111827;
        box-shadow: 0 0 0 8px rgba(200, 162, 255, 0.38), 0 0 34px rgba(200, 162, 255, 0.9);
        transform: scale(1);
      }
      80% {
        background: #ff9f1c;
        border-color: #111827;
        box-shadow: 0 0 0 8px rgba(255, 159, 28, 0.38), 0 0 34px rgba(255, 159, 28, 0.9);
        transform: scale(1.025);
      }
      100% {
        background: #ffffff;
        border-color: #111827;
        box-shadow: none;
        transform: scale(1);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .timer-card.timer-alert {
        animation: none;
        background: #ffd60a;
        border-width: 6px;
        box-shadow: 0 0 0 8px rgba(255, 214, 10, 0.42), 0 0 34px rgba(255, 159, 28, 0.75);
      }
    }

    .status {
      margin-top: 12px;
      border-left: 7px solid var(--blue);
      background: #edf6ff;
      border-radius: 0;
      padding: 11px 13px;
      font-weight: 800;
      min-height: 48px;
      font-size: 1.1rem;
    }

    .workspace {
      display: grid;
      grid-template-columns: minmax(0, 3fr) minmax(270px, 1fr);
      gap: 14px;
      align-items: start;
    }

    .classroom-wrap { min-width: 0; }

    .classroom-meta {
      display: flex;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 10px;
      font-weight: 800;
    }

    .classroom-grid {
      display: grid;
      gap: 8px;
      align-items: stretch;
      width: 100%;
    }

    .desk {
      min-width: 48px;
      min-height: 64px;
      padding: 5px;
      border: 2px solid #111827;
      border-radius: 0;
      background: white;
      color: #111827;
      font-size: 1.18rem;
      font-weight: 900;
      line-height: 1.15;
    }

    .desk.inactive {
      background: var(--inactive);
      color: #5d6672;
      border-style: dashed;
      opacity: 0.68;
    }

    .desk.preview { background: var(--preview); border-width: 4px; }
    .desk.selected { background: var(--selected); border-width: 4px; }

    .front-label {
      text-align: center;
      font-weight: 900;
      border-top: 4px solid #111827;
      margin-top: 14px;
      padding-top: 7px;
      letter-spacing: 0.04em;
    }

    .history {
      border: 2px solid #111827;
      border-radius: 0;
      background: #fafafa;
      padding: 12px;
      max-height: 720px;
      overflow-y: auto;
    }

    .history h3 { color: var(--navy); margin: 0 0 8px; font-size: 1.3rem; }
    .history ol { margin: 0; padding-left: 22px; }
    .history li { margin-bottom: 11px; padding-bottom: 9px; border-bottom: 1px solid #d6dbe2; }
    .history .history-pair { font-weight: 900; }
    .history .history-rule { color: #374151; font-size: 1rem; }

    details { margin-top: 8px; }
    summary { cursor: pointer; font-weight: 800; color: var(--navy); }

    .footer {
      color: #4b5563;
      font-size: 14px;
      font-weight: 400;
      line-height: 1.5;
      text-align: center;
      padding: 14px 4px 4px;
      overflow-wrap: anywhere;
    }

    .footer a { color: var(--navy); text-decoration: underline; }

    @media (max-width: 900px) {
      .workflow { grid-template-columns: 1fr 1fr; }
      .workspace { grid-template-columns: 1fr; }
      .history { max-height: 360px; }
    }

    @media (max-width: 560px) {
      html { font-size: 17px; }
      .app-shell { padding: 8px; }
      .workflow, .timers { grid-template-columns: 1fr; }
      .inline-fields { grid-template-columns: 1fr; }
      .desk { min-width: 40px; min-height: 54px; font-size: 1rem; }
    }
  </style>
</head>
<body>
  <main class="app-shell">
    <header class="hero">
      <h1>Think-Pair-Share Classroom Facilitator</h1>

      <div class="top-actions">
        <button id="fullscreenButton" class="btn-light" type="button">Open full screen</button>
        <button id="newRoundTopButton" class="btn-light" type="button">Start a new round</button>
      </div>
    </header>

    <section class="panel" aria-labelledby="setup-heading">
      <h2 id="setup-heading">Setup</h2>
      <div class="settings-grid">
        <div class="setting-group">
          <h3>Classroom</h3>
          <div class="inline-fields">
            <div>
              <label for="rowsInput">Rows</label>
              <input id="rowsInput" type="number" min="1" max="20" value="6" />
            </div>
            <div>
              <label for="colsInput">Desks per row</label>
              <input id="colsInput" type="number" min="1" max="20" value="6" />
            </div>
          </div>
          <label for="selectionType">What should be selected for SHARE?</label>
          <select id="selectionType">
            <option value="pair">An adjacent pair of students</option>
            <option value="single">A representative desk for a pair, trio, or other group</option>
          </select>


          <div id="pairOptions" class="sub-options">
            <label for="pairMode">Side-by-side pairing pattern</label>
            <select id="pairMode">
              <option value="fixed-horizontal">Fixed partners (Desks 1-2, 3-4, ...)</option>
              <option value="adjacent-horizontal">Any neighboring desks</option>
            </select>
            <label class="check-row" for="allowSideBySide">
              <input id="allowSideBySide" type="checkbox" checked />
              <span>Allow side-by-side pairs</span>
            </label>
            <label class="check-row" for="allowFrontBack">
              <input id="allowFrontBack" type="checkbox" />
              <span>Allow front-back pairs</span>
            </label>
            <p class="small-note">Front-back pairs are students in consecutive rows at the same desk position.</p>
          </div>
          <p class="small-note">After applying the layout, click any desk to mark it occupied or empty. In representative-desk mode, each occupied desk should be one desk that can identify a viable pair, trio, or other group.</p>
        </div>

        <div class="setting-group">
          <h3>Timers</h3>
          <div class="inline-fields">
            <div>
              <label for="thinkValue">THINK duration</label>
              <input id="thinkValue" type="number" min="1" max="999" value="30" />
              <select id="thinkUnit" aria-label="THINK timer unit">
                <option value="seconds">seconds</option>
                <option value="minutes">minutes</option>
              </select>
            </div>
            <div>
              <label for="pairValue">PAIR duration</label>
              <input id="pairValue" type="number" min="1" max="999" value="45" />
              <select id="pairUnit" aria-label="PAIR timer unit">
                <option value="seconds">seconds</option>
                <option value="minutes">minutes</option>
              </select>
            </div>
          </div>
        </div>

        <div class="setting-group">
          <h3>Audio and spoken cue</h3>
          <label class="check-row" for="audioEnabled">
            <input id="audioEnabled" type="checkbox" checked />
            <span>Use audio at the end of timers</span>
          </label>
          <label class="check-row" for="speakThinkCue">
            <input id="speakThinkCue" type="checkbox" checked />
            <span>Speak a cue after THINK</span>
          </label>
          <label for="thinkCueText">What the cue should say</label>
          <input id="thinkCueText" type="text" value="Say your rationale." maxlength="180" />

        </div>

        <div class="setting-group">
          <h3>Reporter rules</h3>
          <label class="check-row" for="useBuiltInRules">
            <input id="useBuiltInRules" type="checkbox" checked />
            <span>Use built-in objective rules</span>
          </label>
          <details>
            <summary>Add custom objective rules</summary>
            <label for="customRules">One rule per line</label>
            <textarea id="customRules" placeholder="Example: the person whose city of birth has more letters"></textarea>
          </details>

        </div>
      </div>

      <div class="apply-row">
        <button id="applySetupButton" class="btn-orange" type="button">Apply setup</button>
        <button id="occupyAllButton" class="btn-secondary" type="button">Mark all desks occupied</button>
        <button id="clearAllButton" class="btn-secondary" type="button">Mark all desks empty</button>
        <span id="setupSummary" class="small-note" aria-live="polite"></span>
      </div>
    </section>

    <section class="panel" aria-labelledby="workflow-heading">
      <h2 id="workflow-heading">Run Think-Pair-Share</h2>
      <div class="workflow">
        <button id="reporterButton" class="btn-primary" type="button">1. Pick reporter rule</button>
        <button id="thinkButton" class="btn-primary" type="button" disabled>2. Start THINK</button>
        <button id="pairButton" class="btn-primary" type="button">3. Start PAIR</button>
        <button id="shareButton" class="btn-success" type="button">4. Pick pair to SHARE</button>
      </div>

      <div id="reporterCard" class="reporter-card" aria-live="polite">
        <div class="eyebrow">Step 1: Reporter rule</div>
        <div id="reporterRule" class="rule">Click “Pick reporter rule” to begin.</div>
      </div>

      <div id="timerArea" class="timers" aria-live="polite">
        <div id="thinkTimerCard" class="timer-card">
          <div class="timer-label">THINK</div>
          <div id="thinkTimer" class="timer-value">0:30</div>
        </div>
        <div id="pairTimerCard" class="timer-card">
          <div class="timer-label">PAIR</div>
          <div id="pairTimer" class="timer-value">0:45</div>
        </div>
      </div>

      <div id="status" class="status" role="status" aria-live="polite">
        Choose a reporter rule, start PAIR, or pick a selection to SHARE.
      </div>

      <div class="apply-row">
        <button id="stopTimerButton" class="btn-secondary" type="button" disabled>Stop timer</button>
        <button id="newRoundButton" class="btn-secondary" type="button">New round</button>
        <button id="clearHistoryButton" class="btn-danger" type="button">Clear share history</button>
      </div>
    </section>

    <section class="panel workspace" aria-label="Classroom and selection history">
      <div class="classroom-wrap">
        <div class="classroom-meta">
          <span id="classroomTitle">6 × 6 classroom</span>
          <span id="eligiblePairs">Eligible pairs: 18</span>
        </div>
        <div id="classroomGrid" class="classroom-grid" aria-label="Interactive classroom desk layout"></div>
        <div class="front-label">FRONT OF CLASSROOM</div>
      </div>

      <aside class="history" aria-labelledby="history-heading">
        <h3 id="history-heading">Share history</h3>
        <div id="historyContent">No selections yet.</div>
      </aside>
    </section>

    <footer class="footer">
      The Think-Pair-Share Classroom Facilitator is an open educational tool developed by Charles Nudelman, ©2026, further research available at: <a href="https://charlesnudelman.com/" target="_blank" rel="noopener noreferrer">https://charlesnudelman.com/</a>
    </footer>
  </main>

  <script>
    "use strict";

    const BUILT_IN_RULES = [

    // =========================================================
    // PREFERRED NAME, LAST NAME, AND FULL NAME
    // =========================================================

    "the person whose first name has more letters",
    "the person whose first name has fewer letters",
    "the person whose last name has more letters",
    "the person whose last name has fewer letters",
    "the person whose full name has more total letters",
    "the person whose full name has fewer total letters",

    "the person whose first name has more vowels",
    "the person whose first name has fewer vowels",
    "the person whose first name has more consonants",
    "the person whose first name has fewer consonants",
    "the person whose last name has more vowels",
    "the person whose last name has fewer vowels",
    "the person whose last name has more consonants",
    "the person whose last name has fewer consonants",
    "the person whose full name has more vowels",
    "the person whose full name has fewer vowels",
    "the person whose full name has more consonants",
    "the person whose full name has fewer consonants",

    "the person whose full name contains more words",
    "the person whose full name contains fewer words",
    "the person with more initials",
    "the person with fewer initials",

    "the person whose first name has more syllables",
    "the person whose first name has fewer syllables",
    "the person whose last name has more syllables",
    "the person whose last name has fewer syllables",
    "the person whose full name has more syllables",
    "the person whose full name has fewer syllables",

    "the person whose first name has more different letters",
    "the person whose first name has fewer different letters",
    "the person whose last name has more different letters",
    "the person whose last name has fewer different letters",
    "the person whose full name has more different letters",
    "the person whose full name has fewer different letters",

    "the person whose first name has more letters that appear more than once",
    "the person whose first name has fewer letters that appear more than once",
    "the person whose last name has more letters that appear more than once",
    "the person whose last name has fewer letters that appear more than once",
    "the person whose full name has more letters that appear more than once",
    "the person whose full name has fewer letters that appear more than once",

    "the person whose first name comes first alphabetically",
    "the person whose first name comes last alphabetically",
    "the person whose last name comes first alphabetically",
    "the person whose last name comes last alphabetically",
    "the person whose full name comes first alphabetically",
    "the person whose full name comes last alphabetically",
    "the person whose initials come first alphabetically",
    "the person whose initials come last alphabetically",

    "the person whose first-name initial comes earlier in the alphabet",
    "the person whose first-name initial comes later in the alphabet",
    "the person whose last-name initial comes earlier in the alphabet",
    "the person whose last-name initial comes later in the alphabet",

    "the person whose first name ends with an earlier letter of the alphabet",
    "the person whose first name ends with a later letter of the alphabet",
    "the person whose last name ends with an earlier letter of the alphabet",
    "the person whose last name ends with a later letter of the alphabet",

    // =========================================================
    // ADDITIONAL NAME STRUCTURE
    // =========================================================

    "the person with more words in their first name",
    "the person with fewer words in their first name",
    "the person with more words before their last name",
    "the person with fewer words before their last name",

    "the person whose middle name has more letters",
    "the person whose middle name has fewer letters",
    "the person whose middle name has more vowels",
    "the person whose middle name has fewer vowels",
    "the person whose middle name has more consonants",
    "the person whose middle name has fewer consonants",
    "the person whose middle name comes first alphabetically",
    "the person whose middle name comes last alphabetically",

    "the person whose first and last names have the larger combined number of letters",
    "the person whose first and last names have the smaller combined number of letters",
    "the person whose first and last names differ more in length",
    "the person whose first and last names differ less in length",

    "the person whose first name contains more of the letters in their last name",
    "the person whose first name contains fewer of the letters in their last name",
    "the person whose first and last names begin with letters closer together in the alphabet",
    "the person whose first and last names begin with letters farther apart in the alphabet",

    // =========================================================
    // BIRTHDAY
    // =========================================================

    "the person whose birthday month comes earlier in the calendar year",
    "the person whose birthday month comes later in the calendar year",
    "the person whose birthday day is the smaller number",
    "the person whose birthday day is the larger number",
    "the person whose birthday occurs earlier in the calendar year",
    "the person whose birthday occurs later in the calendar year",
    "the person whose next birthday occurs sooner",
    "the person whose next birthday occurs later",

    "the person whose birthday month name has more letters",
    "the person whose birthday month name has fewer letters",
    "the person whose birthday month name has more vowels",
    "the person whose birthday month name has fewer vowels",
    "the person whose birthday month name has more consonants",
    "the person whose birthday month name has fewer consonants",
    "the person whose birthday month name has more different letters",
    "the person whose birthday month name has fewer different letters",
    "the person whose birthday month name comes first alphabetically",
    "the person whose birthday month name comes last alphabetically",

    "the person whose birthday day uses more digits",
    "the person whose birthday day uses fewer digits",
    "the person whose birthday month has more days",
    "the person whose birthday month has fewer days",
    "the person whose birthday month number plus birthday day gives the smaller total",
    "the person whose birthday month number plus birthday day gives the larger total",
    "the person whose birthday month number and birthday day are closer together",
    "the person whose birthday month number and birthday day are farther apart",

    // =========================================================
    // CITY OF BIRTH
    // =========================================================

    "the person whose city of birth has more letters",
    "the person whose city of birth has fewer letters",
    "the person whose city of birth has more words",
    "the person whose city of birth has fewer words",
    "the person whose city of birth has more vowels",
    "the person whose city of birth has fewer vowels",
    "the person whose city of birth has more consonants",
    "the person whose city of birth has fewer consonants",
    "the person whose city of birth has more different letters",
    "the person whose city of birth has fewer different letters",
    "the person whose city of birth comes first alphabetically",
    "the person whose city of birth comes last alphabetically",
    "the person whose city of birth begins with an earlier letter",
    "the person whose city of birth begins with a later letter",
    "the person whose city of birth ends with an earlier letter",
    "the person whose city of birth ends with a later letter",

    // =========================================================
    // STATE OF BIRTH
    // =========================================================

    "the person whose state of birth has more letters",
    "the person whose state of birth has fewer letters",
    "the person whose state of birth has more words",
    "the person whose state of birth has fewer words",
    "the person whose state of birth has more vowels",
    "the person whose state of birth has fewer vowels",
    "the person whose state of birth comes first alphabetically",
    "the person whose state of birth comes last alphabetically",


    // =========================================================
    // HOMETOWN
    // =========================================================

    "the person whose hometown name has more letters",
    "the person whose hometown name has fewer letters",
    "the person whose hometown name has more words",
    "the person whose hometown name has fewer words",
    "the person whose hometown name has more vowels",
    "the person whose hometown name has fewer vowels",
    "the person whose hometown name has more consonants",
    "the person whose hometown name has fewer consonants",
    "the person whose hometown name has more different letters",
    "the person whose hometown name has fewer different letters",
    "the person whose hometown name comes first alphabetically",
    "the person whose hometown name comes last alphabetically",

    // =========================================================
    // CURRENT STREET NAME
    // Students can compare only the requested count.
    // =========================================================

    "the person whose current street name has more letters",
    "the person whose current street name has fewer letters",
    "the person whose current street name has more words",
    "the person whose current street name has fewer words",
    "the person whose current street name has more vowels",
    "the person whose current street name has fewer vowels",
    "the person whose current street name has more consonants",
    "the person whose current street name has fewer consonants",
    "the person whose current street name has more different letters",
    "the person whose current street name has fewer different letters",
    "the person whose current street name comes first alphabetically",
    "the person whose current street name comes last alphabetically",

    // =========================================================
    // HOUSE NUMBER
    // Students do not need to state the complete number.
    // =========================================================

    "the person whose house number address is larger",
    "the person whose house number address is smaller",
    "the person whose house number address uses more digits",
    "the person whose house number address uses fewer digits",
    "the person whose house number address contains more even digits",
    "the person whose house number address contains more odd digits",
    "the person whose house number address contains more different digits",
    "the person whose house number address contains fewer different digits",

    // =========================================================
    // RESIDENCE FLOOR
    // =========================================================

    "the person who sleeps on the higher floor of their residence",
    "the person who sleeps on the lower floor of their residence",



    // =========================================================
    // DISTANCE FROM CURRENT RESIDENCE
    // =========================================================

    "the person who currently lives farther from campus",
    "the person who currently lives closer to campus",
    "the person whose current residence is farther from our classroom building",
    "the person whose current residence is closer to our classroom building",
    "the person whose usual trip to campus covers more miles",
    "the person whose usual trip to campus covers fewer miles",

    // =========================================================
    // TRAVEL HISTORY
    // =========================================================

    "the person who has visited more countries",
    "the person who has visited fewer countries",
    "the person who has visited more states, provinces, or territories",
    "the person who has visited fewer states, provinces, or territories",
    "the person who has traveled farther from their current residence",
    "the person who has visited more islands",
    "the person who has visited fewer islands",

    // =========================================================
    // HIGH SCHOOL OR EQUIVALENT SECONDARY SCHOOL NAME
    // =========================================================

    "the person whose high school name has more letters",
    "the person whose high school name has fewer letters",
    "the person whose high school name has more words",
    "the person whose high school name has fewer words",
    "the person whose high school name has more vowels",
    "the person whose high school name has fewer vowels",
    "the person whose high school name has more consonants",
    "the person whose high school name has fewer consonants",
    "the person whose high school name has more different letters",
    "the person whose high school name has fewer different letters",
    "the person whose high school name comes first alphabetically",
    "the person whose high school name comes last alphabetically",

    // =========================================================
    // HIGH SCHOOL LOCATION
    // =========================================================

    "the person whose high school was farther from campus",
    "the person whose high school was closer to campus",
    "the person whose high school city has more letters",
    "the person whose high school city has fewer letters",
    "the person whose high school city comes first alphabetically",
    "the person whose high school city comes last alphabetically",



    // =========================================================
    // HIGH SCHOOL MASCOT
    // =========================================================

    "the person whose high school mascot name has more letters",
    "the person whose high school mascot name has fewer letters",
    "the person whose high school mascot name has more vowels",
    "the person whose high school mascot name has fewer vowels",
    "the person whose high school mascot name comes first alphabetically",
    "the person whose high school mascot name comes last alphabetically",

    // =========================================================
    // HIGH SCHOOL COLORS
    // =========================================================

    "the person whose high school used more official school colors",
    "the person whose high school used fewer official school colors",
    "the person whose first-listed high school color has more letters",
    "the person whose first-listed high school color has fewer letters",
    "the person whose first-listed high school color comes first alphabetically",
    "the person whose first-listed high school color comes last alphabetically",


    // =========================================================
    // HIGH SCHOOL GRADUATING CLASS
    // =========================================================

    "the person whose high school graduating class had more students",
    "the person whose high school graduating class had fewer students",
    "the person whose high school graduating class size uses more digits",
    "the person whose high school graduating class size uses fewer digits",

    // =========================================================
    // PHONE NUMBER
    // Students should compare digits privately without sharing
    // the complete phone number.
    // =========================================================

    "the person whose phone number contains more even digits",
    "the person whose phone number contains fewer even digits",
    "the person whose phone number contains more odd digits",
    "the person whose phone number contains fewer odd digits",
    "the person whose phone number contains more zeros",
    "the person whose phone number contains fewer zeros",
    "the person whose phone number contains more different digits",
    "the person whose phone number contains fewer different digits",
    "the person whose phone number contains more repeated digits",
    "the person whose phone number contains fewer repeated digits",


    "the person whose first digit after the area code is larger",
    "the person whose first digit after the area code is smaller",
    "the person whose phone number ends with the larger digit",
    "the person whose phone number ends with the smaller digit",
    "the person whose area code begins with the larger digit",
    "the person whose area code begins with the smaller digit",
    "the person whose area code ends with the larger digit",
    "the person whose area code ends with the smaller digit",

    "the person whose final phone-number digit is even",
    "the person whose final phone-number digit is odd",
    "the person whose first digit after the area code is even",
    "the person whose first digit after the area code is odd",

    "the person whose phone number contains the digit 1 more times",
    "the person whose phone number contains the digit 1 fewer times",
    "the person whose phone number contains the digit 2 more times",
    "the person whose phone number contains the digit 2 fewer times",
    "the person whose phone number contains the digit 3 more times",
    "the person whose phone number contains the digit 3 fewer times",
    "the person whose phone number contains the digit 4 more times",
    "the person whose phone number contains the digit 4 fewer times",
    "the person whose phone number contains the digit 5 more times",
    "the person whose phone number contains the digit 5 fewer times",
    "the person whose phone number contains the digit 6 more times",
    "the person whose phone number contains the digit 6 fewer times",
    "the person whose phone number contains the digit 7 more times",
    "the person whose phone number contains the digit 7 fewer times",
    "the person whose phone number contains the digit 8 more times",
    "the person whose phone number contains the digit 8 fewer times",
    "the person whose phone number contains the digit 9 more times",
    "the person whose phone number contains the digit 9 fewer times",

    // =========================================================
    // EMAIL ADDRESS
    // Students can compare counts without sharing the address.
    // =========================================================

    "the person whose email address has more total characters",
    "the person whose email address has fewer total characters",
    "the person whose email username before the at symbol has more characters",
    "the person whose email username before the at symbol has fewer characters",
    "the person whose email username contains more letters",
    "the person whose email username contains fewer letters",
    "the person whose email username contains more numbers",
    "the person whose email username contains fewer numbers",
    "the person whose email username contains more vowels",
    "the person whose email username contains fewer vowels",
    "the person whose email username contains more consonants",
    "the person whose email username contains fewer consonants",
    "the person whose email username contains more different characters",
    "the person whose email username contains fewer different characters",
    "the person whose email username comes first alphabetically",
    "the person whose email username comes last alphabetically",
    "the person whose email domain has more letters",
    "the person whose email domain has fewer letters",
    "the person whose email address contains more periods",
    "the person whose email address contains fewer periods",


];

    const els = {};
    const ids = [
      "rowsInput", "colsInput", "selectionType", "pairOptions", "pairMode", "allowSideBySide", "allowFrontBack", "thinkValue", "thinkUnit", "pairValue", "pairUnit",
      "audioEnabled", "speakThinkCue", "thinkCueText", "useBuiltInRules", "customRules",
      "applySetupButton", "occupyAllButton", "clearAllButton", "setupSummary", "fullscreenButton",
      "newRoundTopButton", "reporterButton", "thinkButton", "pairButton", "shareButton",
      "reporterCard", "reporterRule", "timerArea", "thinkTimerCard", "pairTimerCard", "thinkTimer", "pairTimer",
      "status", "stopTimerButton", "newRoundButton", "clearHistoryButton", "classroomTitle",
      "eligiblePairs", "classroomGrid", "historyContent"
    ];
    ids.forEach(id => { els[id] = document.getElementById(id); });

    const state = {
      rows: 6,
      cols: 6,
      activeDesks: new Set(),
      currentReporterRule: null,
      reporterPool: [],
      usedReporterRules: new Set(),
      sharePool: [],
      selectedPair: null,
      previewPair: null,
      selectionRunId: 0,
      alertTimeoutId: null,
      history: [],
      timerId: null,
      timerType: null,
      timerEndAt: null,
      timerRemaining: null,
      audioContext: null
    };

    function deskKey(row, col) { return `${row},${col}`; }
    function clamp(value, min, max) { return Math.min(max, Math.max(min, value)); }

    function formatSeconds(totalSeconds) {
      const value = Math.max(0, Math.round(totalSeconds));
      const minutes = Math.floor(value / 60);
      const seconds = value % 60;
      return `${minutes}:${String(seconds).padStart(2, "0")}`;
    }

    function readDuration(valueEl, unitEl) {
      const raw = clamp(Number.parseInt(valueEl.value, 10) || 1, 1, 999);
      valueEl.value = raw;
      return unitEl.value === "minutes" ? raw * 60 : raw;
    }

    function getThinkSeconds() { return readDuration(els.thinkValue, els.thinkUnit); }
    function getPairSeconds() { return readDuration(els.pairValue, els.pairUnit); }

    function updateTimerDefaults() {
      if (state.timerType !== "think") els.thinkTimer.textContent = formatSeconds(getThinkSeconds());
      if (state.timerType !== "pair") els.pairTimer.textContent = formatSeconds(getPairSeconds());
    }

    function setStatus(message) { els.status.textContent = message; }

    function isSingleMode() { return els.selectionType.value === "single"; }

    function selectionNoun(count = 1) {
      if (isSingleMode()) return count === 1 ? "desk" : "desks";
      return count === 1 ? "pair" : "pairs";
    }

    function currentReporterDescription() {
      return state.currentReporterRule || "Not selected";
    }

    function refreshSelectionModeUI({ resetWorkflow = true } = {}) {
      const single = isSingleMode();
      els.pairOptions.classList.toggle("hidden", single);

      els.reporterButton.classList.remove("hidden");
      els.reporterCard.classList.remove("hidden");
      els.reporterButton.textContent = "1. Pick reporter rule";
      els.thinkButton.textContent = "2. Start THINK";
      els.pairButton.textContent = "3. Start PAIR";
      els.shareButton.textContent = single
        ? "4. Pick representative desk to SHARE"
        : "4. Pick pair to SHARE";

      if (resetWorkflow) {
        state.currentReporterRule = null;
        els.reporterRule.textContent = "Click “Pick reporter rule” to begin.";
        els.reporterButton.disabled = false;
        els.thinkButton.disabled = true;
        els.pairButton.disabled = false;
        els.shareButton.disabled = false;
      }
      updateRoomSummary();
    }

    function buildReporterRules() {
      const rules = [];
      if (els.useBuiltInRules.checked) rules.push(...BUILT_IN_RULES);
      const custom = els.customRules.value
        .split(/\r?\n/)
        .map(rule => rule.trim())
        .filter(Boolean);
      rules.push(...custom);
      return [...new Set(rules)];
    }

    function resetReporterCycle() {
      state.reporterPool = buildReporterRules();
      state.usedReporterRules.clear();
    }

    function randomItem(array) { return array[Math.floor(Math.random() * array.length)]; }

    function shuffle(array) {
      const copy = [...array];
      for (let i = copy.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [copy[i], copy[j]] = [copy[j], copy[i]];
      }
      return copy;
    }

    function pickReporterRule() {
      stopTimer(false);
      const currentRules = buildReporterRules();
      if (currentRules.length === 0) {
        setStatus("Turn on the built-in rules or enter at least one custom reporter rule.");
        return;
      }

      const ruleSetChanged = currentRules.length !== state.reporterPool.length ||
        currentRules.some(rule => !state.reporterPool.includes(rule));
      if (ruleSetChanged || state.reporterPool.length === 0) resetReporterCycle();

      let available = state.reporterPool.filter(rule => !state.usedReporterRules.has(rule));
      let cycleRestarted = false;
      if (available.length === 0) {
        state.usedReporterRules.clear();
        available = [...state.reporterPool];
        cycleRestarted = true;
      }

      const rule = randomItem(available);
      state.usedReporterRules.add(rule);
      state.currentReporterRule = rule;
      state.selectedPair = null;
      state.previewPair = null;
      els.reporterRule.textContent = `The reporter is ${rule}.`;
      els.thinkButton.disabled = false;
      els.pairButton.disabled = false;
      els.shareButton.disabled = false;
      renderClassroom();
      setStatus(cycleRestarted
        ? "All objective rules had been used, so a new reporter-rule cycle began. Start THINK when ready."
        : "Reporter rule selected. Choose another rule or start THINK.");
    }

    function ensureReporterRule() {
      if (!state.currentReporterRule && buildReporterRules().length > 0) {
        pickReporterRule();
      }
    }

    function applySetup({ preserveOccupancy = false } = {}) {
      stopTimer(false);
      const rows = clamp(Number.parseInt(els.rowsInput.value, 10) || 1, 1, 20);
      const cols = clamp(Number.parseInt(els.colsInput.value, 10) || 1, 1, 20);
      els.rowsInput.value = rows;
      els.colsInput.value = cols;

      const oldActive = new Set(state.activeDesks);
      state.rows = rows;
      state.cols = cols;
      state.activeDesks = new Set();

      for (let row = 0; row < rows; row += 1) {
        for (let col = 0; col < cols; col += 1) {
          const key = deskKey(row, col);
          if (!preserveOccupancy || oldActive.has(key)) state.activeDesks.add(key);
        }
      }

      state.selectedPair = null;
      state.previewPair = null;
      state.history = [];
      resetSharePool();
      resetRound({ keepRule: false, silent: true });
      renderClassroom();
      renderHistory();
      updateTimerDefaults();
      saveSettings();
      refreshSelectionModeUI({ resetWorkflow: true });
      setStatus(isSingleMode()
        ? "Setup applied. Mark one representative desk for each viable group, then begin with a reporter rule."
        : "Setup applied. Click any desk to mark it empty or occupied, then begin with a reporter rule.");
    }

    function markAllDesks(active) {
      stopTimer(false);
      state.activeDesks.clear();
      if (active) {
        for (let row = 0; row < state.rows; row += 1) {
          for (let col = 0; col < state.cols; col += 1) {
            state.activeDesks.add(deskKey(row, col));
          }
        }
      }
      state.selectedPair = null;
      state.previewPair = null;
      state.history = [];
      resetSharePool();
      renderClassroom();
      renderHistory();
      saveSettings();
      setStatus(active ? "All desks are marked occupied." : "All desks are marked empty. Click occupied desks to add students.");
    }

    function toggleDesk(row, col) {
      if (state.timerType) {
        setStatus("Stop the timer before changing occupied desks.");
        return;
      }
      const key = deskKey(row, col);
      if (state.activeDesks.has(key)) state.activeDesks.delete(key);
      else state.activeDesks.add(key);
      state.selectedPair = null;
      state.previewPair = null;
      state.history = [];
      resetSharePool();
      renderClassroom();
      renderHistory();
      saveSettings();
      setStatus("Occupied desks changed. Share history was cleared so selections match the current room.");
    }

    function makeSelections() {
      const selections = [];
      const active = (row, col) => state.activeDesks.has(deskKey(row, col));

      if (isSingleMode()) {
        for (let row = 0; row < state.rows; row += 1) {
          for (let col = 0; col < state.cols; col += 1) {
            if (active(row, col)) selections.push([[row, col]]);
          }
        }
        return selections;
      }

      const mode = els.pairMode.value;
      if (els.allowSideBySide.checked) {
        if (mode === "fixed-horizontal") {
          for (let row = 0; row < state.rows; row += 1) {
            for (let col = 0; col + 1 < state.cols; col += 2) {
              if (active(row, col) && active(row, col + 1)) {
                selections.push([[row, col], [row, col + 1]]);
              }
            }
          }
        } else {
          for (let row = 0; row < state.rows; row += 1) {
            for (let col = 0; col + 1 < state.cols; col += 1) {
              if (active(row, col) && active(row, col + 1)) {
                selections.push([[row, col], [row, col + 1]]);
              }
            }
          }
        }
      }

      if (els.allowFrontBack.checked) {
        for (let row = 0; row + 1 < state.rows; row += 1) {
          for (let col = 0; col < state.cols; col += 1) {
            if (active(row, col) && active(row + 1, col)) {
              selections.push([[row, col], [row + 1, col]]);
            }
          }
        }
      }
      return selections;
    }

    function cancelSharePreview() {
      state.selectionRunId += 1;
      state.previewPair = null;
      els.shareButton.disabled = false;
    }

    function resetSharePool() {
      cancelSharePreview();
      state.sharePool = shuffle(makeSelections());
      updateRoomSummary();
    }

    function selectionContains(selection, row, col) {
      return Boolean(selection && selection.some(([r, c]) => r === row && c === col));
    }

    function renderClassroom() {
      els.classroomGrid.innerHTML = "";
      els.classroomGrid.style.gridTemplateColumns = `repeat(${state.cols}, minmax(48px, 1fr))`;

      for (let row = state.rows - 1; row >= 0; row -= 1) {
        for (let col = 0; col < state.cols; col += 1) {
          const button = document.createElement("button");
          button.type = "button";
          button.className = "desk";
          button.innerHTML = `R${row + 1}<br>D${col + 1}`;
          button.setAttribute("aria-label", `Row ${row + 1}, Desk ${col + 1}`);
          if (!state.activeDesks.has(deskKey(row, col))) button.classList.add("inactive");
          if (selectionContains(state.previewPair, row, col)) button.classList.add("preview");
          if (selectionContains(state.selectedPair, row, col)) button.classList.add("selected");
          button.addEventListener("click", () => toggleDesk(row, col));
          els.classroomGrid.appendChild(button);
        }
      }
      updateRoomSummary();
    }

    function updateRoomSummary() {
      const occupied = state.activeDesks.size;
      const eligible = makeSelections().length;
      const noun = selectionNoun(eligible);
      els.classroomTitle.textContent = `${state.rows} × ${state.cols} classroom - ${occupied} occupied desk${occupied === 1 ? "" : "s"}`;
      els.eligiblePairs.textContent = `Eligible ${noun}: ${eligible}`;
      els.setupSummary.textContent = `${occupied} occupied desk${occupied === 1 ? "" : "s"}; ${eligible} eligible ${noun}.`;
    }

    function selectionLabel(selection) {
      if (selection.length === 1) {
        const [[row, col]] = selection;
        return `Row ${row + 1}, Desk ${col + 1}`;
      }
      const [[r1, c1], [r2, c2]] = selection;
      if (r1 === r2) return `Row ${r1 + 1}, Desks ${c1 + 1} and ${c2 + 1}`;
      return `Rows ${Math.min(r1, r2) + 1} and ${Math.max(r1, r2) + 1}, Desk ${c1 + 1}`;
    }

    function delay(ms) { return new Promise(resolve => window.setTimeout(resolve, ms)); }

    async function pickSelectionToShare() {
      const allSelections = makeSelections();
      if (allSelections.length === 0) {
        const guidance = isSingleMode()
          ? "Mark at least one representative desk occupied."
          : "Mark more desks occupied and allow at least one pair direction.";
        setStatus(`No eligible ${selectionNoun(2)} are available. ${guidance}`);
        return;
      }
      ensureReporterRule();
      if (state.timerType) endRunningTimerForTransition();
      if (state.sharePool.length === 0) resetSharePool();

      const runId = ++state.selectionRunId;
      els.shareButton.disabled = true;
      for (let frame = 0; frame < 6; frame += 1) {
        state.previewPair = randomItem(allSelections);
        state.selectedPair = null;
        renderClassroom();
        await delay(55);
        if (runId !== state.selectionRunId) return;
      }

      const selection = state.sharePool.pop();
      state.previewPair = null;
      state.selectedPair = selection;
      const reporter = currentReporterDescription();
      state.history.push({
        selection: selectionLabel(selection),
        reporter,
        mode: isSingleMode() ? "single" : "pair",
        time: new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })
      });
      renderClassroom();
      renderHistory();
      els.shareButton.disabled = false;
      els.reporterButton.disabled = false;

      const reporterText = state.currentReporterRule
        ? ` The reporter is ${state.currentReporterRule}.`
        : " No reporter rule selected.";
      if (isSingleMode()) {
        setStatus(`The group represented by ${selectionLabel(selection)} will share.${reporterText} Pick another representative desk if the group passes, or start a new round.`);
      } else {
        setStatus(`${selectionLabel(selection)} will share.${reporterText} Select another pair if this pair passes, or start a new round.`);
      }
    }

    function renderHistory() {
      if (state.history.length === 0) {
        els.historyContent.textContent = "No selections yet.";
        return;
      }
      const list = document.createElement("ol");
      state.history.forEach(item => {
        const li = document.createElement("li");
        const selection = document.createElement("div");
        selection.className = "history-pair";
        selection.textContent = `${item.mode === "single" ? "Group represented by " : ""}${item.selection} (${item.time})`;
        li.appendChild(selection);
        const rule = document.createElement("div");
        rule.className = "history-rule";
        rule.textContent = `Reporter: ${item.reporter}`;
        li.appendChild(rule);
        list.appendChild(li);
      });
      els.historyContent.innerHTML = "";
      els.historyContent.appendChild(list);
    }

    function primeAudio() {
      if (!els.audioEnabled.checked) return;
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        if (!state.audioContext) state.audioContext = new AudioCtx();
        if (state.audioContext.state === "suspended") state.audioContext.resume();
      } catch (error) {
        console.warn("Audio could not be initialized.", error);
      }
    }

    function playChime() {
      if (!els.audioEnabled.checked) return;
      primeAudio();
      const ctx = state.audioContext;
      if (!ctx) return;
      const now = ctx.currentTime;
      const notes = [659.25, 880.0];
      notes.forEach((frequency, index) => {
        const oscillator = ctx.createOscillator();
        const gain = ctx.createGain();
        oscillator.type = "sine";
        oscillator.frequency.value = frequency;
        const start = now + index * 0.24;
        const end = start + (index === 0 ? 0.22 : 0.38);
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.exponentialRampToValueAtTime(0.22, start + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, end);
        oscillator.connect(gain);
        gain.connect(ctx.destination);
        oscillator.start(start);
        oscillator.stop(end + 0.02);
      });
    }

    function speakThinkCue() {
      if (!els.audioEnabled.checked || !els.speakThinkCue.checked) return;
      const text = els.thinkCueText.value.trim();
      if (!text || !("speechSynthesis" in window)) return;
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.95;
      utterance.pitch = 1.0;
      utterance.volume = 1.0;
      window.setTimeout(() => window.speechSynthesis.speak(utterance), 800);
    }

    // Moving to another phase stops the current countdown without
    // triggering its completion chime or spoken cue.
    function endRunningTimerForTransition() {
      const previousType = state.timerType;
      const thinkDisplay = els.thinkTimer.textContent;
      const pairDisplay = els.pairTimer.textContent;
      stopTimer(false);
      els.thinkTimer.textContent = previousType === "think" ? "0:00" : thinkDisplay;
      els.pairTimer.textContent = previousType === "pair" ? "0:00" : pairDisplay;
    }

    function startTimer(type) {
      if (type === "pair") ensureReporterRule();
      if (type === "think" && !state.currentReporterRule) {
        setStatus("Pick a reporter rule first.");
        return;
      }
      endRunningTimerForTransition();
      primeAudio();
      const total = type === "think" ? getThinkSeconds() : getPairSeconds();
      state.timerType = type;
      state.timerRemaining = total;
      state.timerEndAt = Date.now() + total * 1000;
      els.stopTimerButton.disabled = false;
      els.thinkTimerCard.classList.remove("timer-alert");
      els.pairTimerCard.classList.remove("timer-alert");
      els.reporterButton.disabled = true;
      els.thinkButton.disabled = true;
      els.pairButton.disabled = false;
      els.shareButton.disabled = false;
      els.thinkTimerCard.classList.toggle("active", type === "think");
      els.pairTimerCard.classList.toggle("active", type === "pair");
      setStatus(type === "think" ? "Students are thinking individually." : "Students are discussing with their partner.");
      updateCountdown();
      state.timerId = window.setInterval(updateCountdown, 200);
    }

    function updateCountdown() {
      if (!state.timerType) return;
      const remaining = Math.max(0, Math.ceil((state.timerEndAt - Date.now()) / 1000));
      state.timerRemaining = remaining;
      if (state.timerType === "think") els.thinkTimer.textContent = formatSeconds(remaining);
      else els.pairTimer.textContent = formatSeconds(remaining);
      if (remaining <= 0) finishTimer(state.timerType);
    }

    function finishTimer(type) {
      if (state.timerId) window.clearInterval(state.timerId);
      state.timerId = null;
      state.timerType = null;
      state.timerEndAt = null;
      els.stopTimerButton.disabled = true;
      els.thinkTimerCard.classList.remove("active");
      els.pairTimerCard.classList.remove("active");
      const alertCards = [els.thinkTimerCard, els.pairTimerCard];
      alertCards.forEach(card => card.classList.remove("timer-alert"));
      void els.thinkTimerCard.offsetWidth;
      alertCards.forEach(card => card.classList.add("timer-alert"));
      if (state.alertTimeoutId !== null) window.clearTimeout(state.alertTimeoutId);
      state.alertTimeoutId = window.setTimeout(() => {
        alertCards.forEach(card => card.classList.remove("timer-alert"));
        state.alertTimeoutId = null;
      }, 5600);
      playChime();

      if (type === "think") {
        speakThinkCue();
        els.pairButton.disabled = false;
        els.reporterButton.disabled = false;
        setStatus("THINK time is done. Start PAIR now; the button works immediately while the alert continues.");
      } else {
        els.shareButton.disabled = false;
        els.reporterButton.disabled = false;
        setStatus(`PAIR time is done. Pick a ${selectionNoun()} to SHARE now; the button works immediately while the alert continues.`);
      }
    }

    function stopTimer(showMessage = true) {
      const hadPreview = Boolean(state.previewPair);
      cancelSharePreview();
      if (hadPreview) renderClassroom();
      if (state.alertTimeoutId !== null) window.clearTimeout(state.alertTimeoutId);
      state.alertTimeoutId = null;
      if (state.timerId) window.clearInterval(state.timerId);
      state.timerId = null;
      state.timerType = null;
      state.timerEndAt = null;
      els.stopTimerButton.disabled = true;
      els.thinkTimerCard.classList.remove("active", "timer-alert");
      els.pairTimerCard.classList.remove("active", "timer-alert");
      els.reporterButton.disabled = false;
      els.thinkButton.disabled = !state.currentReporterRule;
      els.pairButton.disabled = false;
      els.shareButton.disabled = false;
      updateTimerDefaults();
      if (showMessage) setStatus("Timer stopped. Start PAIR, pick a selection to SHARE, or begin a new round.");
    }

    function resetRound({ keepRule = false, silent = false } = {}) {
      stopTimer(false);
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      state.selectedPair = null;
      state.previewPair = null;
      if (!keepRule) {
        state.currentReporterRule = null;
        els.reporterRule.textContent = "Click “Pick reporter rule” to begin.";
      }
      els.reporterButton.disabled = false;
      els.thinkButton.disabled = !state.currentReporterRule;
      els.pairButton.disabled = false;
      els.shareButton.disabled = false;
      updateTimerDefaults();
      renderClassroom();
      if (!silent) setStatus("New round ready. Begin by choosing a reporter rule.");
    }

    function saveSettings() {
      const settings = {
        rows: state.rows,
        cols: state.cols,
        selectionType: els.selectionType.value,
        pairMode: els.pairMode.value,
        allowSideBySide: els.allowSideBySide.checked,
        allowFrontBack: els.allowFrontBack.checked,
        thinkValue: els.thinkValue.value,
        thinkUnit: els.thinkUnit.value,
        pairValue: els.pairValue.value,
        pairUnit: els.pairUnit.value,
        audioEnabled: els.audioEnabled.checked,
        speakThinkCue: els.speakThinkCue.checked,
        thinkCueText: els.thinkCueText.value,
        useBuiltInRules: els.useBuiltInRules.checked,
        customRules: els.customRules.value,
        activeDesks: [...state.activeDesks]
      };
      try { localStorage.setItem("tpsFacilitatorSettingsV3", JSON.stringify(settings)); }
      catch (error) { console.warn("Settings could not be saved.", error); }
    }

    function loadSettings() {
      try {
        const raw = localStorage.getItem("tpsFacilitatorSettingsV3") || localStorage.getItem("tpsFacilitatorSettingsV2") || localStorage.getItem("tpsFacilitatorSettingsV1");
        if (!raw) return false;
        const settings = JSON.parse(raw);
        els.rowsInput.value = clamp(Number(settings.rows) || 6, 1, 20);
        els.colsInput.value = clamp(Number(settings.cols) || 6, 1, 20);
        els.selectionType.value = settings.selectionType || "pair";
        els.pairMode.value = settings.pairMode === "adjacent-all" ? "adjacent-horizontal" : (settings.pairMode || "fixed-horizontal");
        els.allowSideBySide.checked = settings.allowSideBySide !== false;
        els.allowFrontBack.checked = settings.allowFrontBack === true || settings.pairMode === "adjacent-all";
        els.thinkValue.value = settings.thinkValue || 30;
        els.thinkUnit.value = settings.thinkUnit || "seconds";
        els.pairValue.value = settings.pairValue || 45;
        els.pairUnit.value = settings.pairUnit || "seconds";
        els.audioEnabled.checked = settings.audioEnabled !== false;
        els.speakThinkCue.checked = settings.speakThinkCue !== false;
        els.thinkCueText.value = settings.thinkCueText || "Say your rationale.";
        els.useBuiltInRules.checked = settings.useBuiltInRules !== false;
        els.customRules.value = settings.customRules || "";

        state.rows = Number(els.rowsInput.value);
        state.cols = Number(els.colsInput.value);
        state.activeDesks = new Set();
        if (Array.isArray(settings.activeDesks)) {
          settings.activeDesks.forEach(key => {
            const [row, col] = key.split(",").map(Number);
            if (row >= 0 && row < state.rows && col >= 0 && col < state.cols) state.activeDesks.add(key);
          });
        } else {
          for (let row = 0; row < state.rows; row += 1) {
            for (let col = 0; col < state.cols; col += 1) state.activeDesks.add(deskKey(row, col));
          }
        }
        return true;
      } catch (error) {
        console.warn("Saved settings could not be loaded.", error);
        return false;
      }
    }

    async function toggleFullscreen() {
      try {
        if (!document.fullscreenElement) await document.documentElement.requestFullscreen();
        else await document.exitFullscreen();
      } catch (error) {
        setStatus("Full-screen mode was blocked by the browser. Use the browser's full-screen command instead.");
      }
    }

    function attachEvents() {
      els.applySetupButton.addEventListener("click", () => applySetup());
      els.occupyAllButton.addEventListener("click", () => markAllDesks(true));
      els.clearAllButton.addEventListener("click", () => markAllDesks(false));
      els.reporterButton.addEventListener("click", pickReporterRule);
      els.thinkButton.addEventListener("click", () => startTimer("think"));
      els.pairButton.addEventListener("click", () => startTimer("pair"));
      els.shareButton.addEventListener("click", pickSelectionToShare);
      els.stopTimerButton.addEventListener("click", () => stopTimer(true));
      els.newRoundButton.addEventListener("click", () => resetRound());
      els.newRoundTopButton.addEventListener("click", () => resetRound());
      els.clearHistoryButton.addEventListener("click", () => {
        state.history = [];
        state.selectedPair = null;
        resetSharePool();
        renderClassroom();
        renderHistory();
        setStatus("Share history cleared. The current reporter rule remains active.");
      });
      els.fullscreenButton.addEventListener("click", toggleFullscreen);

      [els.thinkValue, els.thinkUnit, els.pairValue, els.pairUnit].forEach(el => {
        el.addEventListener("change", () => { updateTimerDefaults(); saveSettings(); });
      });
      [els.audioEnabled, els.speakThinkCue, els.thinkCueText, els.useBuiltInRules, els.customRules].forEach(el => {
        el.addEventListener("change", saveSettings);
      });
      const handleSelectionConfigurationChange = () => {
        state.selectedPair = null;
        state.previewPair = null;
        state.history = [];
        resetSharePool();
        renderClassroom();
        renderHistory();
        saveSettings();
        if (!isSingleMode() && !els.allowSideBySide.checked && !els.allowFrontBack.checked) {
          setStatus("Choose at least one pair direction: side-by-side or front-back.");
        } else {
          setStatus(`${isSingleMode() ? "Representative-desk" : "Pair"} selection settings updated. Share history was cleared. Begin with a reporter rule.`);
        }
      };

      els.selectionType.addEventListener("change", () => {
        stopTimer(false);
        refreshSelectionModeUI({ resetWorkflow: true });
        handleSelectionConfigurationChange();
      });
      [els.pairMode, els.allowSideBySide, els.allowFrontBack].forEach(el => {
        el.addEventListener("change", handleSelectionConfigurationChange);
      });
    }

    function initialize() {
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      const loaded = loadSettings();
      if (!loaded) {
        for (let row = 0; row < state.rows; row += 1) {
          for (let col = 0; col < state.cols; col += 1) state.activeDesks.add(deskKey(row, col));
        }
      }
      resetReporterCycle();
      refreshSelectionModeUI({ resetWorkflow: true });
      resetSharePool();
      renderClassroom();
      renderHistory();
      updateTimerDefaults();
      attachEvents();
      setStatus("Choose a reporter rule, start PAIR, or pick a selection to SHARE.");
    }

    initialize();
  </script>
</body>
</html>
'''

EXPECTED_SHA256 = "f8ffc89998e931a262aac55ee5f462add2c468f0629fc52ed1a97173f1b193c3"

APP_FILE.write_bytes(HTML.encode("utf-8"))

actual_sha256 = hashlib.sha256(APP_FILE.read_bytes()).hexdigest()
if actual_sha256 != EXPECTED_SHA256:
    raise RuntimeError(
        "The embedded HTML did not match the updated source file. "
        f"Expected {EXPECTED_SHA256}, received {actual_sha256}."
    )

old_server = globals().get("_tps_server")
if old_server is not None:
    try:
        old_server.shutdown()
        old_server.server_close()
    except Exception:
        pass

class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

handler = lambda *args, **kwargs: http.server.SimpleHTTPRequestHandler(
    *args,
    directory=str(APP_DIRECTORY),
    **kwargs
)

_tps_server = ReusableThreadingTCPServer(("127.0.0.1", 0), handler)
_tps_port = _tps_server.server_address[1]

thread = threading.Thread(target=_tps_server.serve_forever, daemon=True)
thread.start()

print("Verified: the Colab app exactly matches the updated HTML.")
print(f"SHA-256: {actual_sha256}")
print("Displaying the Think-Pair-Share app directly below this cell...")

# Render the complete application inside the Colab output area.
# This avoids popup blockers and does not attempt to open a new browser tab.
output.serve_kernel_port_as_iframe(_tps_port, height=1200)
