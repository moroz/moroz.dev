const COMPANION_W = 58;
const COMPANION_H = 48;
const HALF_W = COMPANION_W / 2;
const HALF_H = COMPANION_H / 2;
const VIEWPORT_MARGIN = 6;

const FOLLOW_OFFSET_Y = 34;
const SPRING_OMEGA = 12.5;
const MAX_SPEED = 1350;
const FLIP_VX_THRESHOLD = 22;
const MAX_PITCH_RAD = 0.56; // ~32 deg, keeps the unicorn upright
const PITCH_SMOOTH_RATE = 13;

const RUN_START_SPEED = 16;
const RUN_STOP_SPEED = 7;
const IDLE_FADE_DELAY = 1.0;
const FADE_IN_RATE = 7.5;
const FADE_OUT_RATE = 2.2;

const GRAVITY = 420;
const MAX_ACTIVE_PARTICLES = 320;
const MAX_EMIT_PER_FRAME = 6;
const BIN_SIZE = 2;
const MAX_SLOPE = 0.65;
const MAX_BOUNCES = 3;
const MAX_SLIDE_TIME = 0.75;

const PALETTE = [
  "#ff4fd8",
  "#ff6b9d",
  "#ff9f43",
  "#ffd43b",
  "#63e6be",
  "#38d9f5",
  "#748ffc",
  "#b197fc",
  "#f783ac",
  "#fff3bf",
] as const;

type ParticleShape = 0 | 1 | 2;

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  drag: number;
  restitution: number;
  rotation: number;
  angularVel: number;
  twinklePhase: number;
  twinkleSpeed: number;
  color: string;
  shape: ParticleShape;
  bounces: number;
  slideTime: number;
}

interface PersistedPile {
  canvas: HTMLCanvasElement;
  width: number;
  height: number;
  dpr: number;
  heights: Float32Array;
  hasSettled: boolean;
}

// Session-only in-memory persistence across unmount/remount (no SSR globals at module scope).
let persistedPile: PersistedPile | null = null;

function clamp(value: number, min: number, max: number): number {
  return value < min ? min : value > max ? max : value;
}

function getMaxPileHeight(viewportHeight: number): number {
  return Math.min(viewportHeight * 0.26, 220);
}

function configureOverlayCanvas(canvas: HTMLCanvasElement): void {
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.position = "absolute";
  canvas.style.inset = "0";
  canvas.style.width = "100%";
  canvas.style.height = "100%";
  canvas.style.pointerEvents = "none";
}

function sampleHeight(heights: Float32Array, x: number): number {
  const maxIdx = heights.length - 1;
  if (maxIdx < 0) return 0;
  const fx = clamp(x / BIN_SIZE, 0, maxIdx);
  const i0 = Math.floor(fx);
  const i1 = Math.min(i0 + 1, maxIdx);
  const t = fx - i0;
  const h0 = heights[i0] ?? 0;
  const h1 = heights[i1] ?? 0;
  return h0 + (h1 - h0) * t;
}

function depositHeight(
  heights: Float32Array,
  x: number,
  size: number,
  maxHeight: number,
): void {
  const maxIdx = heights.length - 1;
  if (maxIdx < 0) return;
  const center = clamp(Math.round(x / BIN_SIZE), 0, maxIdx);
  const amount = size * 0.42;

  const add = (idx: number, delta: number): void => {
    if (idx < 0 || idx > maxIdx) return;
    heights[idx] = Math.min(maxHeight, (heights[idx] ?? 0) + delta);
  };

  add(center, amount);
  add(center - 1, amount * 0.55);
  add(center + 1, amount * 0.55);
  add(center - 2, amount * 0.2);
  add(center + 2, amount * 0.2);

  // Relax local height deltas to maintain a natural angle of repose.
  const maxStep = BIN_SIZE * MAX_SLOPE;
  const lo = Math.max(0, center - 4);
  const hi = Math.min(maxIdx, center + 4);
  for (let pass = 0; pass < 2; pass++) {
    for (let i = lo; i < hi; i++) {
      const a = heights[i] ?? 0;
      const b = heights[i + 1] ?? 0;
      const diff = a - b;
      if (diff > maxStep) {
        const shift = (diff - maxStep) * 0.45;
        heights[i] = a - shift;
        heights[i + 1] = Math.min(maxHeight, b + shift);
      } else if (-diff > maxStep) {
        const shift = (-diff - maxStep) * 0.45;
        heights[i] = Math.min(maxHeight, a + shift);
        heights[i + 1] = b - shift;
      }
    }
  }
}

function createPile(width: number, height: number, dpr: number): PersistedPile {
  const canvas = document.createElement("canvas");
  configureOverlayCanvas(canvas);
  canvas.width = Math.max(1, Math.round(width * dpr));
  canvas.height = Math.max(1, Math.round(height * dpr));
  return {
    canvas,
    width,
    height,
    dpr,
    heights: new Float32Array(Math.max(1, Math.ceil(width / BIN_SIZE))),
    hasSettled: false,
  };
}

function resizePile(
  pile: PersistedPile,
  newW: number,
  newH: number,
  newDpr: number,
): void {
  const oldW = pile.width;
  const oldH = pile.height;
  const canvas = pile.canvas;

  let snapshot: HTMLCanvasElement | null = null;
  if (pile.hasSettled && canvas.width > 0 && canvas.height > 0) {
    snapshot = document.createElement("canvas");
    snapshot.width = canvas.width;
    snapshot.height = canvas.height;
    const snapCtx = snapshot.getContext("2d");
    if (snapCtx) {
      snapCtx.drawImage(canvas, 0, 0);
    }
  }

  canvas.width = Math.max(1, Math.round(newW * newDpr));
  canvas.height = Math.max(1, Math.round(newH * newDpr));

  const ctx = canvas.getContext("2d");
  if (ctx) {
    ctx.setTransform(newDpr, 0, 0, newDpr, 0, 0);
    if (snapshot) {
      ctx.drawImage(
        snapshot,
        0,
        0,
        snapshot.width,
        snapshot.height,
        0,
        newH - oldH,
        oldW,
        oldH,
      );
    }
  }

  const newBins = Math.max(1, Math.ceil(newW / BIN_SIZE));
  const nextHeights = new Float32Array(newBins);
  const copyLen = Math.min(pile.heights.length, newBins);
  for (let i = 0; i < copyLen; i++) {
    nextHeights[i] = Math.min(pile.heights[i] ?? 0, newH);
  }

  pile.width = newW;
  pile.height = newH;
  pile.dpr = newDpr;
  pile.heights = nextHeights;
}

function drawParticle(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  size: number,
  rotation: number,
  color: string,
  shape: ParticleShape,
  alpha: number,
  glint: number,
): void {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rotation);
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;

  if (shape === 0) {
    // 4-point sparkle star
    const outer = size * 1.45;
    const inner = size * 0.38;
    ctx.beginPath();
    ctx.moveTo(0, -outer);
    ctx.lineTo(inner, -inner);
    ctx.lineTo(outer, 0);
    ctx.lineTo(inner, inner);
    ctx.lineTo(0, outer);
    ctx.lineTo(-inner, inner);
    ctx.lineTo(-outer, 0);
    ctx.lineTo(-inner, -inner);
    ctx.closePath();
    ctx.fill();
  } else if (shape === 1) {
    // Faceted diamond flake
    const rx = size * 1.15;
    const ry = size * 0.72;
    ctx.beginPath();
    ctx.moveTo(0, -ry);
    ctx.lineTo(rx, 0);
    ctx.lineTo(0, ry);
    ctx.lineTo(-rx, 0);
    ctx.closePath();
    ctx.fill();
  } else {
    // Round metallic speck
    ctx.beginPath();
    ctx.arc(0, 0, size * 0.78, 0, Math.PI * 2);
    ctx.fill();
  }

  if (glint > 0.05) {
    ctx.globalAlpha = alpha * glint;
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(0, 0, size * 0.36, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();
}

export function mountTrail(
  layer: HTMLDivElement,
  companion: HTMLDivElement,
  setRunning: (value: boolean) => void,
): () => void {
  if (typeof window === "undefined" || typeof document === "undefined") {
    return () => {};
  }

  const measureViewport = (): { w: number; h: number; dpr: number } => ({
    w: Math.max(1, Math.round(layer.clientWidth || window.innerWidth)),
    h: Math.max(1, Math.round(layer.clientHeight || window.innerHeight)),
    dpr: Math.min(window.devicePixelRatio || 1, 2),
  });

  let { w: vw, h: vh, dpr } = measureViewport();

  if (!persistedPile) {
    persistedPile = createPile(vw, vh, dpr);
  } else if (
    persistedPile.width !== vw ||
    persistedPile.height !== vh ||
    persistedPile.dpr !== dpr
  ) {
    resizePile(persistedPile, vw, vh, dpr);
  }

  const pile = persistedPile;
  const settledCanvas = pile.canvas;
  configureOverlayCanvas(settledCanvas);

  const activeCanvas = document.createElement("canvas");
  configureOverlayCanvas(activeCanvas);
  activeCanvas.width = Math.max(1, Math.round(vw * dpr));
  activeCanvas.height = Math.max(1, Math.round(vh * dpr));

  const anchor =
    companion.parentElement === layer ? companion : layer.firstChild;
  layer.insertBefore(settledCanvas, anchor);
  layer.insertBefore(activeCanvas, anchor);

  const settledCtx = settledCanvas.getContext("2d");
  const activeCtx = activeCanvas.getContext("2d");
  if (settledCtx) {
    settledCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  companion.style.transformOrigin = "50% 50%";
  companion.style.willChange = "transform, opacity";

  // Companion physics state
  let hasPosition = false;
  let x = 0;
  let y = 0;
  let vx = 0;
  let vy = 0;
  let targetX = 0;
  let targetY = 0;
  let facing: 1 | -1 = 1;
  let pitch = 0;
  let opacity = 0;
  let running = false;
  let idleElapsed = IDLE_FADE_DELAY;
  let emitCarry = 0;

  // Active airborne/sliding glitter particles
  const active: Particle[] = [];

  let rafId = 0;
  let lastTime = 0;
  let destroyed = false;

  const updateRunning = (next: boolean): void => {
    if (running !== next) {
      running = next;
      setRunning(next);
    }
  };

  const renderCompanion = (): void => {
    const tx = (x - HALF_W).toFixed(2);
    const ty = (y - HALF_H).toFixed(2);
    const deg = ((pitch * 180) / Math.PI).toFixed(2);
    companion.style.transform = `translate3d(${tx}px, ${ty}px, 0) scaleX(${facing}) rotate(${deg}deg)`;
    companion.style.opacity = opacity.toFixed(3);
  };

  const emitGlitter = (speed: number, dt: number): void => {
    if (!running || opacity < 0.15) return;
    const rate = 24 + Math.min(speed, 900) * 0.065;
    emitCarry = Math.min(emitCarry + rate * dt, MAX_EMIT_PER_FRAME);

    const cosP = Math.cos(pitch);
    const sinP = Math.sin(pitch);
    // Tail/hoof spawn point in right-facing local coordinates
    const localX = -22;
    const localY = 5;
    const tailX = x + facing * (localX * cosP - localY * sinP);
    const tailY = y + (localX * sinP + localY * cosP);

    while (emitCarry >= 1 && active.length < MAX_ACTIVE_PARTICLES) {
      emitCarry -= 1;
      const color =
        PALETTE[Math.floor(Math.random() * PALETTE.length)] ?? "#ffd43b";
      const roll = Math.random();
      const shape: ParticleShape = roll < 0.36 ? 0 : roll < 0.72 ? 1 : 2;
      const kick = 24 + Math.random() * 68;

      active.push({
        x: tailX + (Math.random() - 0.5) * 10,
        y: tailY + (Math.random() - 0.5) * 12,
        vx: vx * 0.24 - facing * kick + (Math.random() - 0.5) * 44,
        vy: vy * 0.18 - (18 + Math.random() * 64),
        size: 1.6 + Math.random() * 1.9,
        drag: 1.1 + Math.random() * 1.3,
        restitution: 0.22 + Math.random() * 0.22,
        rotation: Math.random() * Math.PI * 2,
        angularVel: (Math.random() - 0.5) * 9,
        twinklePhase: Math.random() * Math.PI * 2,
        twinkleSpeed: 7 + Math.random() * 9,
        color,
        shape,
        bounces: 0,
        slideTime: 0,
      });
    }
  };

  const bakeParticle = (p: Particle): void => {
    if (settledCtx) {
      drawParticle(
        settledCtx,
        p.x,
        p.y,
        p.size,
        p.rotation,
        p.color,
        p.shape,
        0.92,
        p.shape === 2 ? 0.25 : 0.45,
      );
    }
    depositHeight(pile.heights, p.x, p.size, getMaxPileHeight(vh));
    pile.hasSettled = true;
  };

  const stepParticles = (dt: number): void => {
    const airDragYScale = 0.65;

    for (let i = active.length - 1; i >= 0; i--) {
      const p = active[i];
      if (!p) continue;

      p.twinklePhase += p.twinkleSpeed * dt;
      p.rotation += p.angularVel * dt;

      const dragX = Math.exp(-p.drag * dt);
      const dragY = Math.exp(-p.drag * airDragYScale * dt);
      p.vx *= dragX;
      p.vy = (p.vy + GRAVITY * dt) * dragY;

      p.x += p.vx * dt;
      p.y += p.vy * dt;

      // Soft side-wall reflection so glitter stays inside the viewport
      const pad = p.size + 1;
      if (p.x < pad) {
        p.x = pad;
        p.vx = Math.abs(p.vx) * 0.45;
      } else if (p.x > vw - pad) {
        p.x = vw - pad;
        p.vx = -Math.abs(p.vx) * 0.45;
      }

      const groundY = vh - sampleHeight(pile.heights, p.x) - p.size * 0.65;
      if (p.y >= groundY) {
        p.y = groundY;

        const hLeft = sampleHeight(pile.heights, p.x - 4);
        const hRight = sampleHeight(pile.heights, p.x + 4);
        const dhdx = (hRight - hLeft) / 8; // positive means rising to the right

        if (p.vy > 38 && p.bounces < MAX_BOUNCES) {
          p.vy = -p.vy * p.restitution;
          p.vx = p.vx * 0.65 - dhdx * 95 + (Math.random() - 0.5) * 28;
          p.angularVel = p.vx * 0.08;
          p.bounces += 1;
        } else {
          p.vy = 0;
          p.slideTime += dt;
          // Slide downhill along the pile surface under friction
          p.vx = (p.vx - dhdx * 320 * dt) * Math.exp(-7.5 * dt);
          p.angularVel = p.vx * 0.06;

          const steep = Math.abs(dhdx) > MAX_SLOPE;
          const moving = Math.abs(p.vx) > 14;
          if ((!steep && !moving) || p.slideTime >= MAX_SLIDE_TIME) {
            bakeParticle(p);
            const last = active.pop();
            if (last && i < active.length) {
              active[i] = last;
            }
          }
        }
      }
    }
  };

  const renderActiveParticles = (): void => {
    if (!activeCtx) return;
    activeCtx.setTransform(1, 0, 0, 1, 0, 0);
    activeCtx.clearRect(0, 0, activeCanvas.width, activeCanvas.height);
    if (active.length === 0) return;

    activeCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    for (let i = 0; i < active.length; i++) {
      const p = active[i];
      if (!p) continue;
      const twinkle = 0.5 + 0.5 * Math.sin(p.twinklePhase);
      const alpha = 0.52 + 0.48 * twinkle;
      const scale = 0.82 + 0.34 * twinkle;
      const glint = twinkle > 0.84 ? (twinkle - 0.84) / 0.16 : 0;
      drawParticle(
        activeCtx,
        p.x,
        p.y,
        p.size * scale,
        p.rotation,
        p.color,
        p.shape,
        alpha,
        glint,
      );
    }
  };

  const step = (now: number): void => {
    rafId = 0;
    if (destroyed) return;

    const dt =
      lastTime === 0 ? 1 / 60 : clamp((now - lastTime) / 1000, 0.001, 0.05);
    lastTime = now;

    if (hasPosition) {
      // Critically damped spring toward follow target
      const dx = targetX - x;
      const dy = targetY - y;
      const ax = SPRING_OMEGA * SPRING_OMEGA * dx - 2 * SPRING_OMEGA * vx;
      const ay = SPRING_OMEGA * SPRING_OMEGA * dy - 2 * SPRING_OMEGA * vy;
      vx += ax * dt;
      vy += ay * dt;

      let speed = Math.hypot(vx, vy);
      if (speed > MAX_SPEED) {
        const ratio = MAX_SPEED / speed;
        vx *= ratio;
        vy *= ratio;
        speed = MAX_SPEED;
      }

      x = clamp(
        x + vx * dt,
        HALF_W + VIEWPORT_MARGIN,
        vw - HALF_W - VIEWPORT_MARGIN,
      );
      y = clamp(
        y + vy * dt,
        HALF_H + VIEWPORT_MARGIN,
        vh - HALF_H - VIEWPORT_MARGIN,
      );

      const dist = Math.hypot(targetX - x, targetY - y);

      // Horizontal mirroring with hysteresis to avoid vertical-motion flicker
      if (vx > FLIP_VX_THRESHOLD) {
        facing = 1;
      } else if (vx < -FLIP_VX_THRESHOLD) {
        facing = -1;
      }

      // Natural upward/downward pitch clamped so the unicorn never flips upside down
      const pitchWeight = clamp((speed - 16) / 70, 0, 1);
      const rawPitch = Math.atan2(vy, Math.max(Math.abs(vx), 90));
      const targetPitch =
        clamp(rawPitch, -MAX_PITCH_RAD, MAX_PITCH_RAD) * pitchWeight;
      pitch += (targetPitch - pitch) * (1 - Math.exp(-PITCH_SMOOTH_RATE * dt));

      // Galloping state with hysteresis
      if (!running && (speed > RUN_START_SPEED || dist > 8)) {
        updateRunning(true);
      } else if (running && speed < RUN_STOP_SPEED && dist < 3) {
        updateRunning(false);
        vx = 0;
        vy = 0;
      }

      if (running) {
        idleElapsed = 0;
        opacity = Math.min(1, opacity + FADE_IN_RATE * dt);
      } else {
        idleElapsed += dt;
        if (idleElapsed >= IDLE_FADE_DELAY) {
          opacity = Math.max(0, opacity - FADE_OUT_RATE * dt);
        } else {
          opacity = Math.min(1, opacity + FADE_IN_RATE * dt);
        }
      }

      emitGlitter(speed, dt);
      renderCompanion();
    }

    if (active.length > 0) {
      stepParticles(dt);
    }
    renderActiveParticles();

    const shouldContinue =
      active.length > 0 ||
      running ||
      opacity > 0 ||
      (hasPosition && idleElapsed < IDLE_FADE_DELAY);

    if (shouldContinue) {
      rafId = window.requestAnimationFrame(step);
    } else {
      lastTime = 0;
    }
  };

  const ensureLoop = (): void => {
    if (destroyed || rafId !== 0) return;
    lastTime = 0;
    rafId = window.requestAnimationFrame(step);
  };

  const onPointerMove = (event: PointerEvent): void => {
    if (event.pointerType === "touch") return;

    targetX = clamp(
      event.clientX,
      HALF_W + VIEWPORT_MARGIN,
      vw - HALF_W - VIEWPORT_MARGIN,
    );
    targetY = clamp(
      event.clientY + FOLLOW_OFFSET_Y,
      HALF_H + VIEWPORT_MARGIN,
      vh - HALF_H - VIEWPORT_MARGIN,
    );

    if (!hasPosition) {
      x = targetX;
      y = targetY;
      vx = 0;
      vy = 0;
      hasPosition = true;
    } else if (opacity <= 0.001) {
      const dx = targetX - x;
      const dy = targetY - y;
      const dist = Math.hypot(dx, dy);
      if (dist > 180) {
        const scale = 64 / dist;
        x = targetX - dx * scale;
        y = targetY - dy * scale;
        vx = 0;
        vy = 0;
      }
    }

    idleElapsed = 0;
    ensureLoop();
  };

  const onResize = (): void => {
    const next = measureViewport();
    if (next.w === vw && next.h === vh && next.dpr === dpr) return;

    const oldH = vh;
    vw = next.w;
    vh = next.h;
    dpr = next.dpr;

    resizePile(pile, vw, vh, dpr);
    activeCanvas.width = Math.max(1, Math.round(vw * dpr));
    activeCanvas.height = Math.max(1, Math.round(vh * dpr));

    if (settledCtx) {
      settledCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    const deltaH = vh - oldH;
    for (let i = 0; i < active.length; i++) {
      const p = active[i];
      if (!p) continue;
      p.x = clamp(p.x, p.size + 1, vw - p.size - 1);
      p.y = Math.min(p.y + deltaH, vh - p.size);
    }

    if (hasPosition) {
      targetX = clamp(
        targetX,
        HALF_W + VIEWPORT_MARGIN,
        vw - HALF_W - VIEWPORT_MARGIN,
      );
      targetY = clamp(
        targetY,
        HALF_H + VIEWPORT_MARGIN,
        vh - HALF_H - VIEWPORT_MARGIN,
      );
      x = clamp(x, HALF_W + VIEWPORT_MARGIN, vw - HALF_W - VIEWPORT_MARGIN);
      y = clamp(y, HALF_H + VIEWPORT_MARGIN, vh - HALF_H - VIEWPORT_MARGIN);
      renderCompanion();
    }

    renderActiveParticles();
  };

  window.addEventListener("pointermove", onPointerMove, { passive: true });
  window.addEventListener("resize", onResize, { passive: true });

  return () => {
    if (destroyed) return;
    destroyed = true;

    if (rafId !== 0) {
      window.cancelAnimationFrame(rafId);
      rafId = 0;
    }

    window.removeEventListener("pointermove", onPointerMove);
    window.removeEventListener("resize", onResize);

    active.length = 0;
    activeCanvas.remove();
    settledCanvas.remove();

    updateRunning(false);
    companion.style.opacity = "0";
  };
}
