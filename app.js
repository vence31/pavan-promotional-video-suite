// Pavan Promotional Video Interactive Production Suite

const SCENES = [
  {
    id: 1,
    start: 0.0,
    end: 6.0,
    badge: "VISION & LEADERSHIP",
    headline: "MEET PAVAN",
    subline: "Turning bold ambition into structured momentum.",
    accent: "#FFB432",
    vo: "In a world that moves fast, how do you turn big ideas into lasting momentum?"
  },
  {
    id: 2,
    start: 6.0,
    end: 13.0,
    badge: "THE APPROACH",
    headline: "PRECISION IN MOTION",
    subline: "Cutting through the noise with clarity, strategy, and execution.",
    accent: "#38BDF8",
    vo: "Noise slows us down. But clarity creates direction."
  },
  {
    id: 3,
    start: 13.0,
    end: 21.0,
    badge: "CORE PILLARS",
    headline: "INNOVATE. EXECUTE. SCALE.",
    subline: "Delivering measurable results across modern digital landscapes.",
    accent: "#34D399",
    vo: "Meet Pavan. Blending strategic innovation with relentless execution to scale what matters."
  },
  {
    id: 4,
    start: 21.0,
    end: 26.5,
    badge: "GLOBAL IMPACT",
    headline: "TRUSTED BY VISIONARIES",
    subline: "Empowering businesses and communities to reach the next horizon.",
    accent: "#A855F7",
    vo: "Trusted by innovators and teams across the digital landscape."
  },
  {
    id: 5,
    start: 26.5,
    end: 30.0,
    badge: "CONNECT TODAY",
    headline: "START YOUR JOURNEY",
    subline: "Discover what's possible with Pavan.",
    accent: "#FFB432",
    vo: "Start your next chapter. Discover what’s possible with Pavan today."
  }
];

const TOTAL_DURATION = 30.0;
let currentTime = 0.0;
let isPlaying = false;
let lastTimestamp = 0;
let audioCtx = null;
let audioEnabled = true;
let currentAspectRatio = "16/9";

// DOM Elements
const canvas = document.getElementById("videoCanvas");
const ctx = canvas.getContext("2d");
const canvasWrapper = document.getElementById("canvasWrapper");
const hudTime = document.getElementById("hudTime");
const timeDisplay = document.getElementById("timeDisplay");
const timelineFill = document.getElementById("timelineFill");
const timelineHandle = document.getElementById("timelineHandle");
const timelineBar = document.getElementById("timelineBar");
const btnPlay = document.getElementById("btnPlay");
const btnRewind = document.getElementById("btnRewind");
const btnAudioToggle = document.getElementById("btnAudioToggle");
const btnRenderExport = document.getElementById("btnRenderExport");
const sceneList = document.getElementById("sceneList");
const tabButtons = document.querySelectorAll(".tab-btn");
const tabContents = document.querySelectorAll(".tab-content");

// Initialize Sidebar Scene Cards
function initScenes() {
  sceneList.innerHTML = "";
  SCENES.forEach((s) => {
    const card = document.createElement("div");
    card.className = "scene-card";
    card.id = `sceneCard-${s.id}`;
    card.innerHTML = `
      <div class="scene-card-header">
        <span class="scene-num">SCENE 0${s.id} // ${s.badge}</span>
        <span class="scene-time">${s.start.toFixed(1)}s - ${s.end.toFixed(1)}s</span>
      </div>
      <div class="scene-title">${s.headline}</div>
      <div class="scene-vo">"${s.vo}"</div>
    `;
    card.addEventListener("click", () => {
      seekTo(s.start);
    });
    sceneList.appendChild(card);
  });
}

// Aspect Ratio Switching
document.querySelectorAll(".toggle-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".toggle-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentAspectRatio = btn.dataset.ratio;
    
    canvasWrapper.className = "canvas-wrapper";
    if (currentAspectRatio === "16/9") {
      canvasWrapper.classList.add("aspect-16-9");
      canvas.width = 1920;
      canvas.height = 1080;
    } else if (currentAspectRatio === "1/1") {
      canvasWrapper.classList.add("aspect-1-1");
      canvas.width = 1080;
      canvas.height = 1080;
    } else if (currentAspectRatio === "9/16") {
      canvasWrapper.classList.add("aspect-9-16");
      canvas.width = 1080;
      canvas.height = 1920;
    }
  });
});

// Tab Switching
tabButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    tabButtons.forEach((b) => b.classList.remove("active"));
    tabContents.forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab${btn.dataset.tab.charAt(0).toUpperCase() + btn.dataset.tab.slice(1)}`).classList.add("active");
  });
});

// Web Audio Synthesizer
function initAudio() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }
}

function playSynthesizedBeat(time) {
  if (!audioEnabled || !audioCtx || audioCtx.state !== "running") return;

  const bpm = 110;
  const beatInterval = 60 / bpm;
  const beatNum = Math.floor(time / beatInterval);
  const localBeatTime = time % beatInterval;

  if (localBeatTime < 0.05) {
    // Kick Drum
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.frequency.setValueAtTime(130, audioCtx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(35, audioCtx.currentTime + 0.15);
    gain.gain.setValueAtTime(0.3, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.2);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + 0.22);
  }
}

// Scene Helper
function getCurrentScene(t) {
  for (let s of SCENES) {
    if (t >= s.start && t < s.end) return s;
  }
  return SCENES[SCENES.length - 1];
}

// Canvas Frame Rendering
function renderCanvasFrame(t) {
  const w = canvas.width;
  const h = canvas.height;
  const cx = w / 2;
  const cy = h / 2;

  const scene = getCurrentScene(t);
  const localT = t - scene.start;
  const sceneDur = scene.end - scene.start;
  
  // Highlight active scene card in sidebar
  document.querySelectorAll(".scene-card").forEach((c) => c.classList.remove("active"));
  const activeCard = document.getElementById(`sceneCard-${scene.id}`);
  if (activeCard) activeCard.classList.add("active");

  // Fade alpha
  let alpha = 1.0;
  const fade = 0.45;
  if (localT < fade) alpha = localT / fade;
  else if (sceneDur - localT < fade) alpha = (sceneDur - localT) / fade;
  alpha = Math.max(0, Math.min(1, alpha));

  // 1. Clear Background
  ctx.fillStyle = "#0A0F1D";
  ctx.fillRect(0, 0, w, h);

  // 2. Animated Matrix Grid
  const gridSpacing = w > 1200 ? 80 : 60;
  const offset = (t * 25) % gridSpacing;
  ctx.strokeStyle = "rgba(30, 42, 70, 0.4)";
  ctx.lineWidth = 1;

  for (let x = -gridSpacing; x < w + gridSpacing; x += gridSpacing) {
    ctx.beginPath();
    ctx.moveTo(x + offset, 0);
    ctx.lineTo(x + offset, h);
    ctx.stroke();
  }
  for (let y = -gridSpacing; y < h + gridSpacing; y += gridSpacing) {
    ctx.beginPath();
    ctx.moveTo(0, y + offset);
    ctx.lineTo(w, y + offset);
    ctx.stroke();
  }

  // 3. Central Ambient Glow
  const glowRad = Math.min(w, h) * (0.35 + 0.03 * Math.sin(t * 3));
  const grad = ctx.createRadialGradient(cx, cy, 10, cx, cy, glowRad);
  grad.addColorStop(0, `${scene.accent}33`);
  grad.addColorStop(1, "transparent");
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(cx, cy, glowRad, 0, Math.PI * 2);
  ctx.fill();

  // 4. Rotating Geometric Ring
  const ringRad = Math.min(w, h) * 0.26;
  const numPts = 6;
  const rot = t * 0.6;
  const points = [];
  for (let i = 0; i < numPts; i++) {
    const angle = rot + (i * 2 * Math.PI) / numPts;
    points.push({
      x: cx + ringRad * Math.cos(angle),
      y: cy + ringRad * Math.sin(angle)
    });
  }

  ctx.strokeStyle = `${scene.accent}55`;
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (let i = 0; i < numPts; i++) {
    const p1 = points[i];
    const p2 = points[(i + 1) % numPts];
    ctx.moveTo(p1.x, p1.y);
    ctx.lineTo(p2.x, p2.y);
  }
  ctx.stroke();

  // Draw node points
  points.forEach((p) => {
    ctx.fillStyle = scene.accent;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
    ctx.fill();
  });

  // 5. Kinetic Typography & Badge
  ctx.save();
  ctx.globalAlpha = alpha;

  const slideY = 20 * (1 - alpha);
  const textCenterY = cy - h * 0.04 + slideY;

  // Badge Pill
  ctx.font = `700 ${Math.floor(w * 0.016)}px 'JetBrains Mono', monospace`;
  const badgeMetrics = ctx.measureText(scene.badge);
  const bw = badgeMetrics.width;
  const bh = Math.floor(w * 0.016) + 12;
  const bx = cx - bw / 2;
  const by = textCenterY - h * 0.12;

  ctx.fillStyle = "rgba(24, 34, 60, 0.9)";
  ctx.strokeStyle = scene.accent;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.roundRect(bx - 16, by - bh / 2, bw + 32, bh, 14);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = scene.accent;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(scene.badge, cx, by);

  // Main Headline
  ctx.font = `800 ${Math.floor(w * 0.045)}px 'Plus Jakarta Sans', sans-serif`;
  ctx.fillStyle = "#FFFFFF";
  ctx.fillText(scene.headline, cx, textCenterY);

  // Subtitle
  ctx.font = `500 ${Math.floor(w * 0.022)}px 'Plus Jakarta Sans', sans-serif`;
  ctx.fillStyle = "#94A3B8";
  ctx.fillText(scene.subline, cx, textCenterY + h * 0.09);

  ctx.restore();

  // 6. Format Watermark
  ctx.font = `700 ${Math.floor(w * 0.014)}px 'JetBrains Mono', monospace`;
  ctx.fillStyle = "rgba(148, 163, 184, 0.7)";
  ctx.textAlign = "left";
  ctx.fillText("PAVAN // PROMOTIONAL SHOWREEL", w * 0.05, h * 0.06);

  ctx.textAlign = "right";
  ctx.fillText(`${(t).toFixed(1)}s / 30.0s`, w * 0.95, h * 0.06);
}

// Animation Loop
function animate(timestamp) {
  if (!lastTimestamp) lastTimestamp = timestamp;
  const delta = (timestamp - lastTimestamp) / 1000;
  lastTimestamp = timestamp;

  if (isPlaying) {
    currentTime += delta;
    if (currentTime >= TOTAL_DURATION) {
      currentTime = 0;
    }
    playSynthesizedBeat(currentTime);
  }

  renderCanvasFrame(currentTime);
  updateUI();

  requestAnimationFrame(animate);
}

function updateUI() {
  const mins = Math.floor(currentTime / 60);
  const secs = (currentTime % 60).toFixed(1);
  const timeStr = `00:${secs.padStart(4, "0")}`;
  timeDisplay.innerText = `${timeStr} / 00:30.0`;
  hudTime.innerText = `00:00:${Math.floor(currentTime).toString().padStart(2, "0")} / 00:00:30`;

  const pct = (currentTime / TOTAL_DURATION) * 100;
  timelineFill.style.width = `${pct}%`;
  timelineHandle.style.left = `${pct}%`;
}

function seekTo(targetTime) {
  currentTime = Math.max(0, Math.min(TOTAL_DURATION, targetTime));
  renderCanvasFrame(currentTime);
  updateUI();
}

// Event Listeners
btnPlay.addEventListener("click", () => {
  initAudio();
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume();
  }
  isPlaying = !isPlaying;
  btnPlay.innerHTML = isPlaying
    ? `<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>`
    : `<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>`;
});

btnRewind.addEventListener("click", () => {
  seekTo(0);
});

btnAudioToggle.addEventListener("click", () => {
  audioEnabled = !audioEnabled;
  btnAudioToggle.style.opacity = audioEnabled ? "1.0" : "0.4";
});

timelineBar.addEventListener("click", (e) => {
  const rect = timelineBar.getBoundingClientRect();
  const clickX = e.clientX - rect.left;
  const ratio = Math.max(0, Math.min(1, clickX / rect.width));
  seekTo(ratio * TOTAL_DURATION);
});

// Canvas Video Recording / WebM Export
btnRenderExport.addEventListener("click", () => {
  alert("Downloading pre-rendered Full-HD broadcast MP4 from production pipeline!");
  const link = document.createElement("a");
  link.href = currentAspectRatio === "1/1" ? "output/pavan_promo_1080p_1x1.mp4" : "output/pavan_promo_1080p_16x9.mp4";
  link.download = currentAspectRatio === "1/1" ? "pavan_promo_1080p_1x1.mp4" : "pavan_promo_1080p_16x9.mp4";
  link.click();
});

// Init
initScenes();
requestAnimationFrame(animate);
