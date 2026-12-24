"""How many windows of 5 s a second does a runner manage? Sound: one hour of 13 April 2018, a month in which the detector was trained."""
import base64, json, sys, time, urllib.request, numpy as np, torch
from scipy import signal
sys.path.insert(0, "port")
from perch_embedder_torch import PerchModel
torch.set_num_threads(4)
j = json.load(open("mbari/orca_v10.pt")); C = j["classes"]; B = np.frombuffer(base64.b64decode(j["beta"]), np.float32).reshape(1536, len(C)); b0 = np.frombuffer(base64.b64decode(j["beta_bias"]), np.float32)
t = time.time(); a = 332 + 7 * 3600 * 16000 * 3
with urllib.request.urlopen(urllib.request.Request("https://pacific-sound-16khz.s3.amazonaws.com/2018/04/MARS-20180413T000000Z-16kHz.wav", headers={"Range": f"bytes={a}-{a + 3600 * 48000 - 1}"})) as r: raw = np.frombuffer(r.read(), np.uint8).reshape(-1, 3)
print(f"download {raw.size / 1e6 / (time.time() - t):.0f} MB/s"); t = time.time()
x = ((raw[:, 0].astype(np.int32) | raw[:, 1].astype(np.int32) << 8 | raw[:, 2].astype(np.int32) << 16) << 8 >> 8).astype(np.float32) / 2**23
y = signal.resample_poly(x.reshape(-1, 80000), 2, 1, axis=1); y = (y * 0.25 / np.abs(y).max(1, keepdims=True)).astype(np.float32); print(f"to 32 kHz {len(y) / (time.time() - t):.0f} windows/s"); t = time.time()
model = PerchModel("port/perch_weights").eval()
with torch.no_grad(): S = torch.cat([model.frontend(torch.from_numpy(y[i:i + 16])) for i in range(0, len(y), 16)])
print(f"front end {len(y) / (time.time() - t):.0f} windows/s")
def tell(name, f, n=240, bs=8):
    f(S[:bs]); t = time.time(); E = np.concatenate([np.asarray(f(S[i:i + bs])) for i in range(0, n, bs)]); v = n / (time.time() - t); L = (E @ B + b0)[:, C.index("orca_call")]; print(f"{name}: {v:.1f} windows/s, over 2.31: {np.sum(L > 2.31)} of {n}, highest {L.max():.2f}", flush=True); return E
net = model.embedder
def plain(s):
    with torch.no_grad(): return net(s).numpy()
E = tell("torch", plain)
try:
    import openvino as ov
    with torch.no_grad(): m = ov.convert_model(net, example_input=S[:8])
    c = ov.Core().compile_model(m, "CPU", {"PERFORMANCE_HINT": "THROUGHPUT"}); q = c.create_infer_request()
    F = tell("openvino", lambda s: q.infer({0: s.numpy()})[0].copy()); print("  largest difference to torch", np.abs(E - F).max() / np.abs(E).max())
    T = time.time(); jobs = ov.AsyncInferQueue(c); out = {}
    jobs.set_callback(lambda r, i: out.__setitem__(i, r.get_output_tensor(0).data.copy()))
    for i in range(0, 720, 8): jobs.start_async({0: S[i:i + 8].numpy()}, i)
    jobs.wait_all(); print(f"openvino, {len(jobs)} at once: {720 / (time.time() - T):.1f} windows/s")
except Exception as e: print("openvino failed", repr(e)[:300])
