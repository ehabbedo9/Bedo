import { FaceLandmarker, FilesetResolver } from '@mediapipe/tasks-vision';
// Real blinks from the front camera. Frames are read on the device and dropped at once: nothing is stored or sent.
// The threshold follows the player's own open eye, so glasses, narrow eyes and dim rooms do not count as closed.
export async function start(shut, { video = document.createElement('video') } = {}) {
  if (!navigator.mediaDevices?.getUserMedia) throw new Error('no camera');
  const media = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: 'user', width: { ideal: 320 }, height: { ideal: 240 }, frameRate: { ideal: 30 } } });
  let face = null, on = true, timer = 0; const stop = () => { on = false; clearTimeout(timer); media.getTracks().forEach((t) => t.stop()); face?.close(); video.remove(); shut(false); };
  try {
    video.id = 'cam'; video.muted = video.playsInline = true; video.srcObject = media; document.body.append(video); await video.play();
    const files = await FilesetResolver.forVisionTasks(new URL('./assets/face', document.baseURI).href), opt = (delegate) => ({ baseOptions: { modelAssetPath: new URL('./assets/face/face_landmarker.task', document.baseURI).href, delegate }, runningMode: 'VIDEO', numFaces: 1, outputFaceBlendshapes: true });
    face = await FaceLandmarker.createFromOptions(files, opt('GPU')).catch(() => FaceLandmarker.createFromOptions(files, opt('CPU')));
  } catch (e) { stop(); throw e; }
  let open = 0.12, closed = false, last = -1, lost = 0; const api = { stop, value: 0, blinks: 0, seen: false };
  const look = () => {
    if (!on) return; timer = setTimeout(look, 33); if (document.hidden || video.readyState < 2 || video.currentTime === last) return; last = video.currentTime;
    const c = face.detectForVideo(video, performance.now()).faceBlendshapes[0]?.categories; api.seen = !!c; if (!c) { if (closed && ++lost > 12) { closed = false; shut(false); } return; } lost = 0;
    const s = (n) => c.find((k) => k.categoryName === n)?.score ?? 0, v = Math.min(s('eyeBlinkLeft'), s('eyeBlinkRight')); api.value = v; // both eyes: a wink is not a blink
    if (!closed) open += (Math.min(v, 0.4) - open) * 0.02; const top = Math.min(0.75, open + 0.32), low = open + 0.2;
    if (!closed && v > top) { closed = true; api.blinks++; shut(true); } else if (closed && v < low) { closed = false; shut(false); }
  };
  look(); return api;
}
