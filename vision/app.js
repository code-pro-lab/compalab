/* E1/E2 · Cámara, telemetría y detección local de personas/caras.
 * Sin dependencias externas en runtime: modelos y WASM se cargan desde ./vendor/.
 * Contrato: schemas/observacion.v1.schema.json
 */
import {
  FilesetResolver,
  FaceDetector,
  ObjectDetector,
} from './vendor/mediapipe/vision_bundle.mjs';

(() => {
  'use strict';

  const SCHEMA_VERSION = '1.0.0';
  const CONSENT_VERSION = 'consent-v1';
  const TARGET_FPS = 30;
  const INTERVAL_WINDOW = 120;
  const MAX_FRAMES = 1800;
  const DETECT_EVERY_N_FRAMES = 3;
  const PERSON_MODELS = {
    'efficientdet-lite0': {
      path: './vendor/models/efficientdet_lite0.tflite',
      label: 'EfficientDet-Lite0',
      source: 'efficientdet-lite0',
    },
    'ssd-mobilenet-v2': {
      path: './vendor/models/ssd_mobilenet_v2_float32.tflite',
      label: 'SSD MobileNetV2 float32',
      source: 'ssd-mobilenet-v2',
    },
  };
  const IOU_TRACK_THRESHOLD = 0.3;
  const MAX_TRACK_AGE_FRAMES = 15;

  const el = (id) => document.getElementById(id);
  const ui = {
    video: el('video'),
    consentCamera: el('consentCamera'),
    consentBiometrics: el('consentBiometrics'),
    consentDocuments: el('consentDocuments'),
    btnConsent: el('btnConsent'),
    btnStart: el('btnStart'),
    btnStop: el('btnStop'),
    btnCopy: el('btnCopy'),
    btnExport: el('btnExport'),
    personModel: el('personModel'),
    consentState: el('consentState'),
    errors: el('errors'),
    stageBadge: el('stageBadge'),
    capabilities: el('capabilities'),
    lastJson: el('lastJson'),
    mFps: el('mFps'),
    mP50: el('mP50'),
    mP95: el('mP95'),
    mDropped: el('mDropped'),
    mHeap: el('mHeap'),
    mBackend: el('mBackend'),
    mE2e: el('mE2e'),
    mCount: el('mCount'),
    mPersons: el('mPersons'),
    mFaces: el('mFaces'),
  };

  let session = null;
  let consentDirty = true;
  let stream = null;
  let rvfcId = null;
  let rafId = null;
  let useRvfc = false;
  let capabilities = { webgpu: false, wasmSimd: false };
  let sessionErrors = [];
  let frames = [];
  let intervals = [];
  let dropped = 0;
  let lastMediaTime = null;
  let peakHeap = 0;
  let sequence = 0;
  let lastFrame = null;
  let detectFrameCounter = 0;
  let detectBusy = false;

  let objectDetector = null;
  let faceDetector = null;
  let modelsReady = false;
  let modelBackend = 'unknown';
  let loadingModels = false;
  let selectedPersonModel = 'efficientdet-lite0';
  let activePersonModel = PERSON_MODELS[selectedPersonModel];

  let personTracks = [];
  let faceTracks = [];
  let nextTrackId = 1;
  let lastPersons = [];
  let lastFaces = [];

  const inferStats = {
    persons: [],
    faces: [],
  };

  const isoNow = () => new Date().toISOString();
  const round = (n, digits = 1) => {
    const f = 10 ** digits;
    return Math.round(n * f) / f;
  };

  function percentile(values, p) {
    if (!values.length) return 0;
    const sorted = [...values].sort((a, b) => a - b);
    const idx = (sorted.length - 1) * p;
    const lo = Math.floor(idx);
    const hi = Math.ceil(idx);
    return lo === hi ? sorted[lo] : sorted[lo] + (sorted[hi] - sorted[lo]) * (idx - lo);
  }

  function pushStat(bucket, value) {
    bucket.push(value);
    if (bucket.length > INTERVAL_WINDOW) bucket.shift();
  }

  function statSummary(bucket) {
    return {
      p50: round(percentile(bucket, 0.5), 2),
      p95: round(percentile(bucket, 0.95), 2),
    };
  }

  function heapMb() {
    const used = performance.memory && performance.memory.usedJSHeapSize;
    return used ? round(used / (1024 * 1024), 2) : 0;
  }

  function setBadge(text, kind) {
    if (!ui.stageBadge) return;
    ui.stageBadge.textContent = text;
    ui.stageBadge.className = `badge ${kind || ''}`;
  }

  function renderErrors() {
    if (ui.errors) ui.errors.textContent = sessionErrors.map((e) => `${e.code}: ${e.message}`).join(' · ');
  }

  function pushError(code, message, stage) {
    sessionErrors.push({ code, message, stage: stage || 'camera' });
    renderErrors();
  }

  function readConsent() {
    return {
      version: CONSENT_VERSION,
      ts: isoNow(),
      camera: ui.consentCamera.checked,
      biometrics: ui.consentBiometrics.checked,
      document_ocr: ui.consentDocuments.checked,
    };
  }

  function refreshControls() {
    ui.btnConsent.disabled = !ui.consentCamera.checked;
    const cameraAllowed = !!(session && session.consent.camera && !consentDirty);
    ui.btnStart.disabled = !cameraAllowed || !!stream || loadingModels;
    ui.btnStop.disabled = !stream;
    ui.btnCopy.disabled = !lastFrame;
    ui.btnExport.disabled = frames.length === 0;
    if (ui.personModel) ui.personModel.disabled = !!stream || loadingModels;
  }

  async function detectCapabilities() {
    let webgpu = false;
    try {
      webgpu = !!(navigator.gpu && await navigator.gpu.requestAdapter());
    } catch (_) {
      webgpu = false;
    }
    const simdProbe = new Uint8Array([
      0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0,
      10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11,
    ]);
    const wasmSimd = typeof WebAssembly.validate === 'function' && WebAssembly.validate(simdProbe);
    capabilities = { webgpu, wasmSimd };
    const backendHint = webgpu ? 'WebGPU disponible' : wasmSimd ? 'WASM SIMD disponible' : 'CPU/WASM base';
    ui.capabilities.textContent = `Capacidades: WebGPU ${webgpu ? 'sí' : 'no'} · WASM SIMD ${wasmSimd ? 'sí' : 'no'}. E2 cargará modelos locales (${activePersonModel.label} + BlazeFace) en ${backendHint.toLowerCase()} cuando inicies la cámara.`;
  }

  function onConsent() {
    sessionErrors = [];
    renderErrors();
    session = {
      session_id: `sess_${Date.now()}`,
      started_at: isoNow(),
      consent: readConsent(),
    };
    consentDirty = false;
    frames = [];
    intervals = [];
    dropped = 0;
    lastMediaTime = null;
    peakHeap = 0;
    sequence = 0;
    lastFrame = null;
    inferStats.persons.length = 0;
    inferStats.faces.length = 0;
    personTracks = [];
    faceTracks = [];
    nextTrackId = 1;
    lastPersons = [];
    lastFaces = [];
    detectFrameCounter = 0;
    ui.lastJson.textContent = 'Aún no hay frames.';
    ui.consentState.textContent = `Consentimiento ${CONSENT_VERSION} guardado · cámara ${session.consent.camera ? 'sí' : 'no'} · biometría ${session.consent.biometrics ? 'sí' : 'no'} · OCR ${session.consent.document_ocr ? 'sí' : 'no'}.`;
    setBadge('consentido', 'ok');
    refreshControls();
  }

  async function ensureModels() {
    if (modelsReady || loadingModels) return;
    loadingModels = true;
    setBadge('cargando modelos', '');
    refreshControls();
    const personModel = PERSON_MODELS[selectedPersonModel] || PERSON_MODELS['efficientdet-lite0'];
    activePersonModel = personModel;
    try {
      const vision = await FilesetResolver.forVisionTasks('./vendor/mediapipe/wasm');
      const delegate = capabilities.webgpu ? 'GPU' : 'CPU';
      try {
        objectDetector = await ObjectDetector.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath: personModel.path,
            delegate,
          },
          runningMode: 'VIDEO',
          scoreThreshold: 0.35,
          categoryAllowlist: ['person'],
          maxResults: 5,
        });
        faceDetector = await FaceDetector.createFromOptions(vision, {
          baseOptions: {
            modelAssetPath: './vendor/models/blaze_face_short_range.tflite',
            delegate,
          },
          runningMode: 'VIDEO',
          minDetectionConfidence: 0.5,
        });
        modelBackend = delegate === 'GPU' ? 'webgpu' : 'wasm-simd';
      } catch (err) {
        if (delegate === 'GPU') {
          objectDetector = await ObjectDetector.createFromOptions(vision, {
            baseOptions: {
              modelAssetPath: personModel.path,
              delegate: 'CPU',
            },
            runningMode: 'VIDEO',
            scoreThreshold: 0.35,
            categoryAllowlist: ['person'],
            maxResults: 5,
          });
          faceDetector = await FaceDetector.createFromOptions(vision, {
            baseOptions: {
              modelAssetPath: './vendor/models/blaze_face_short_range.tflite',
              delegate: 'CPU',
            },
            runningMode: 'VIDEO',
            minDetectionConfidence: 0.5,
          });
          modelBackend = 'wasm-simd';
          pushError('gpu_fallback', `WebGPU falló, se usó CPU/WASM: ${err.message}`, 'camera');
        } else {
          throw err;
        }
      }
      modelsReady = true;
      ui.capabilities.textContent = `Capacidades: WebGPU ${capabilities.webgpu ? 'sí' : 'no'} · WASM SIMD ${capabilities.wasmSimd ? 'sí' : 'no'}. Modelos locales cargados: ${personModel.label} (personas) + BlazeFace (caras), backend ${modelBackend}.`;
    } catch (err) {
      pushError('model_load_failed', err.message || 'No se pudieron cargar los modelos locales.', 'camera');
      setBadge('error modelos', 'err');
      throw err;
    } finally {
      loadingModels = false;
      refreshControls();
    }
  }

  async function startCamera() {
    if (!session || !session.consent.camera || consentDirty) return;
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      pushError('camera_unavailable', 'getUserMedia no disponible (se necesita http://localhost o HTTPS).');
      return;
    }
    try {
      await ensureModels();
      stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
          frameRate: { ideal: TARGET_FPS },
        },
        audio: false,
      });
      ui.video.srcObject = stream;
      await ui.video.play();
      useRvfc = typeof ui.video.requestVideoFrameCallback === 'function';
      intervals = [];
      dropped = 0;
      lastMediaTime = null;
      detectFrameCounter = 0;
      setBadge('capturando', 'ok');
      refreshControls();
      scheduleNextFrame();
    } catch (err) {
      const code = err && err.name === 'NotAllowedError' ? 'camera_denied'
        : err && err.name === 'NotFoundError' ? 'no_device'
          : err && err.code === 'model_load_failed' ? 'model_load_failed'
            : 'camera_error';
      if (code !== 'model_load_failed') pushError(code, (err && err.message) || 'Error desconocido al abrir la cámara.');
      setBadge('error de cámara', 'err');
      refreshControls();
    }
  }

  function stopCamera() {
    if (rvfcId !== null && typeof ui.video.cancelVideoFrameCallback === 'function') {
      ui.video.cancelVideoFrameCallback(rvfcId);
    }
    if (rafId !== null) cancelAnimationFrame(rafId);
    rvfcId = null;
    rafId = null;
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
      stream = null;
    }
    ui.video.srcObject = null;
    lastMediaTime = null;
    detectBusy = false;
    setBadge('detenido', '');
    refreshControls();
  }

  function normBbox(bbox, width, height) {
    const xmin = Math.max(0, bbox.originX);
    const ymin = Math.max(0, bbox.originY);
    const xmax = Math.min(width, bbox.originX + bbox.width);
    const ymax = Math.min(height, bbox.originY + bbox.height);
    return {
      xmin: round(xmin, 1),
      ymin: round(ymin, 1),
      xmax: round(xmax, 1),
      ymax: round(ymax, 1),
    };
  }

  function iou(a, b) {
    const ixmin = Math.max(a.xmin, b.xmin);
    const iymin = Math.max(a.ymin, b.ymin);
    const ixmax = Math.min(a.xmax, b.xmax);
    const iymax = Math.min(a.ymax, b.ymax);
    const iw = Math.max(0, ixmax - ixmin);
    const ih = Math.max(0, iymax - iymin);
    const inter = iw * ih;
    if (inter <= 0) return 0;
    const areaA = Math.max(0, a.xmax - a.xmin) * Math.max(0, a.ymax - a.ymin);
    const areaB = Math.max(0, b.xmax - b.xmin) * Math.max(0, b.ymax - b.ymin);
    const union = areaA + areaB - inter;
    return union > 0 ? inter / union : 0;
  }

  function assignTracks(detections, tracks) {
    const usedTracks = new Set();
    const usedDetections = new Set();
    const pairs = [];
    detections.forEach((det, di) => {
      tracks.forEach((track, ti) => {
        pairs.push({ di, ti, score: iou(det.bbox, track.bbox) });
      });
    });
    pairs.sort((a, b) => b.score - a.score);
    for (const p of pairs) {
      if (p.score < IOU_TRACK_THRESHOLD) break;
      if (usedDetections.has(p.di) || usedTracks.has(p.ti)) continue;
      const det = detections[p.di];
      const track = tracks[p.ti];
      track.bbox = det.bbox;
      track.confidence = det.confidence;
      track.source_model = det.source_model;
      track.age = 0;
      det.tracking_id = track.id;
      usedDetections.add(p.di);
      usedTracks.add(p.ti);
    }
    detections.forEach((det, di) => {
      if (usedDetections.has(di)) return;
      const id = nextTrackId++;
      tracks.push({ id, bbox: det.bbox, confidence: det.confidence, source_model: det.source_model, age: 0 });
      det.tracking_id = id;
    });
    for (let i = tracks.length - 1; i >= 0; i--) {
      if (usedTracks.has(i)) continue;
      const track = tracks[i];
      if (detections.some((d) => d.tracking_id === track.id)) continue;
      track.age += 1;
      if (track.age > MAX_TRACK_AGE_FRAMES) tracks.splice(i, 1);
    }
    return detections;
  }

  function detectPersons(mediaTimeMs) {
    if (!objectDetector) return [];
    const started = performance.now();
    const result = objectDetector.detectForVideo(ui.video, Math.round(mediaTimeMs));
    pushStat(inferStats.persons, performance.now() - started);
    const width = ui.video.videoWidth || 1;
    const height = ui.video.videoHeight || 1;
    return (result.detections || []).map((det) => {
      const cat = (det.categories && det.categories[0]) || {};
      return {
        bbox: normBbox(det.boundingBox, width, height),
        confidence: round(cat.score ?? 0, 4),
        source_model: activePersonModel.source,
      };
    });
  }

  function detectFaces(mediaTimeMs) {
    if (!faceDetector) return [];
    const started = performance.now();
    const result = faceDetector.detectForVideo(ui.video, Math.round(mediaTimeMs));
    pushStat(inferStats.faces, performance.now() - started);
    const width = ui.video.videoWidth || 1;
    const height = ui.video.videoHeight || 1;
    return (result.detections || []).map((det) => {
      const cat = (det.categories && det.categories[0]) || {};
      return {
        bbox: normBbox(det.boundingBox, width, height),
        confidence: round(cat.score ?? 0, 4),
        source_model: 'blazeface-short-range',
      };
    });
  }

  function buildInferenceMs() {
    const out = {};
    if (inferStats.persons.length) out.persons = statSummary(inferStats.persons);
    if (inferStats.faces.length) out.faces = statSummary(inferStats.faces);
    return out;
  }

  function buildObservation(mediaTimeMs, e2eMs, heap) {
    const meanInterval = intervals.length
      ? intervals.reduce((sum, v) => sum + v, 0) / intervals.length
      : 0;
    const resources = {
      backend: modelBackend,
      heap_used_mb: heap,
      heap_peak_mb: round(peakHeap, 2),
    };
    if (typeof navigator.hardwareConcurrency === 'number') {
      resources.hardware_concurrency = navigator.hardwareConcurrency;
    }
    if (typeof navigator.deviceMemory === 'number') {
      resources.device_memory_gb = navigator.deviceMemory;
    }

    return {
      schema_version: SCHEMA_VERSION,
      status: sessionErrors.length ? 'partial' : 'ok',
      session: {
        session_id: session.session_id,
        started_at: session.started_at,
        consent: session.consent,
      },
      frame: {
        timestamp_ms: round(mediaTimeMs, 1),
        sequence: sequence++,
        source: 'camera',
        width: ui.video.videoWidth || 0,
        height: ui.video.videoHeight || 0,
      },
      telemetry: {
        fps: meanInterval ? round(1000 / meanInterval, 2) : 0,
        frame_interval_ms: {
          p50: round(percentile(intervals, 0.5), 2),
          p95: round(percentile(intervals, 0.95), 2),
        },
        dropped_frames: dropped,
        e2e_ms: round(e2eMs, 2),
        inference_ms: buildInferenceMs(),
        resources,
        capabilities: { ...capabilities },
      },
      privacy: {
        frames_leave_browser: false,
        fields_sent_to_server: [],
        server_payload_bytes: 0,
      },
      errors: sessionErrors.map((e) => ({ ...e })),
      observations: {
        persons: lastPersons,
        faces: lastFaces,
        hands: [],
        documents: [],
      },
    };
  }

  function renderTelemetry(obj) {
    ui.mFps.textContent = `${obj.telemetry.fps} fps`;
    ui.mP50.textContent = `${obj.telemetry.frame_interval_ms.p50} ms`;
    ui.mP95.textContent = `${obj.telemetry.frame_interval_ms.p95} ms`;
    ui.mDropped.textContent = String(obj.telemetry.dropped_frames);
    ui.mHeap.textContent = `${obj.telemetry.resources.heap_peak_mb} MB`;
    ui.mBackend.textContent = obj.telemetry.resources.backend;
    ui.mE2e.textContent = `${obj.telemetry.e2e_ms} ms`;
    ui.mCount.textContent = String(frames.length);
    if (ui.mPersons) ui.mPersons.textContent = String(obj.observations.persons.length);
    if (ui.mFaces) ui.mFaces.textContent = String(obj.observations.faces.length);
    ui.lastJson.textContent = JSON.stringify(obj, null, 2);
  }

  function onFrame(now, metadata) {
    if (!stream || !session) return;
    const mediaTimeMs = metadata && typeof metadata.mediaTime === 'number'
      ? metadata.mediaTime * 1000
      : now;

    if (lastMediaTime !== null) {
      const delta = mediaTimeMs - lastMediaTime;
      if (delta > 0) {
        intervals.push(delta);
        if (intervals.length > INTERVAL_WINDOW) intervals.shift();
        const expected = 1000 / TARGET_FPS;
        if (delta > expected * 1.5) {
          dropped += Math.max(1, Math.round(delta / expected) - 1);
        }
      }
    }
    lastMediaTime = mediaTimeMs;

    const started = performance.now();
    detectFrameCounter += 1;
    if (detectFrameCounter % DETECT_EVERY_N_FRAMES === 0 && !detectBusy) {
      detectBusy = true;
      try {
        lastPersons = assignTracks(detectPersons(mediaTimeMs), personTracks);
        lastFaces = assignTracks(detectFaces(mediaTimeMs), faceTracks);
      } catch (err) {
        pushError('detection_error', err.message || 'Error en detección E2.', 'persons');
      } finally {
        detectBusy = false;
      }
    }
    const e2eMs = performance.now() - started;
    const heap = heapMb();
    peakHeap = Math.max(peakHeap, heap);

    if (ui.video.videoWidth > 0 && ui.video.videoHeight > 0) {
      const obj = buildObservation(mediaTimeMs, e2eMs, heap);
      lastFrame = obj;
      if (frames.length < MAX_FRAMES) frames.push(obj);
      renderTelemetry(obj);
      refreshControls();
    }

    scheduleNextFrame();
  }

  function scheduleNextFrame() {
    if (!stream) return;
    if (useRvfc) rvfcId = ui.video.requestVideoFrameCallback(onFrame);
    else rafId = requestAnimationFrame(onFrame);
  }

  async function copyLastJson() {
    if (!lastFrame) return;
    const text = JSON.stringify(lastFrame, null, 2);
    try {
      await navigator.clipboard.writeText(text);
      ui.btnCopy.textContent = 'Copiado';
      setTimeout(() => { ui.btnCopy.textContent = 'Copiar último JSON'; }, 1200);
    } catch (_) {
      const range = document.createRange();
      range.selectNodeContents(ui.lastJson);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
    }
  }

  function exportSession() {
    if (!frames.length) return;
    const text = frames.map((f) => JSON.stringify(f)).join('\n') + '\n';
    const blob = new Blob([text], { type: 'application/x-ndjson' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vision-e2-${new Date().toISOString().replace(/[:.]/g, '-')}.ndjson`;
    a.click();
    URL.revokeObjectURL(url);
  }

  for (const checkbox of [ui.consentCamera, ui.consentBiometrics, ui.consentDocuments]) {
    if (!checkbox) continue;
    checkbox.addEventListener('change', () => {
      consentDirty = true;
      ui.consentState.textContent = 'Cambios sin guardar: volvé a confirmar el consentimiento.';
      if (stream) stopCamera();
      refreshControls();
    });
  }

  if (ui.personModel) {
    ui.personModel.addEventListener('change', async () => {
      if (stream) { ui.personModel.value = selectedPersonModel; return; }
      selectedPersonModel = ui.personModel.value;
      activePersonModel = PERSON_MODELS[selectedPersonModel] || PERSON_MODELS['efficientdet-lite0'];
      modelsReady = false;
      for (const detector of [objectDetector, faceDetector]) {
        if (detector && typeof detector.close === 'function') {
          try { await detector.close(); } catch (_) { /* ignorar cierre ya liberado */ }
        }
      }
      objectDetector = null;
      faceDetector = null;
      ui.capabilities.textContent = `Modelo de personas seleccionado: ${activePersonModel.label}. Se cargará al iniciar la cámara.`;
      refreshControls();
    });
  }

  ui.btnConsent.addEventListener('click', onConsent);
  ui.btnStart.addEventListener('click', startCamera);
  ui.btnStop.addEventListener('click', stopCamera);
  ui.btnCopy.addEventListener('click', copyLastJson);
  ui.btnExport.addEventListener('click', exportSession);

  document.body.dataset.ready = 'true';
  detectCapabilities();
  refreshControls();
})();
