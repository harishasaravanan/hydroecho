import numpy as np
from scipy.io import wavfile

FS, D, C = 10_000, 0.7, 400.0   # Hz, m, m/s (C: measure on rig)

def delay(s, t):
    f = np.fft.rfftfreq(len(s), 1/FS)
    return np.fft.irfft(np.fft.rfft(s) * np.exp(-2j*np.pi*f*t), len(s))

def gcc_phat(a, b, band=(100, 2000)):
    n = 2*len(a)
    R = np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n))
    f = np.fft.rfftfreq(n, 1/FS)
    R = np.where((f >= band[0]) & (f <= band[1]), R/(np.abs(R)+1e-12), 0)
    cc = np.fft.irfft(R, n)
    m = int(D/C*FS) + 2
    cc = np.concatenate((cc[-m:], cc[:m+1]))
    k = int(np.argmax(cc))
    d = 0.0
    if 0 < k < len(cc)-1:
        l, p, r = cc[k-1:k+2]
        d = 0.5*(l-r)/(l-2*p+r)
    return (k-m+d)/FS            # tau = t1 - t2

rng = np.random.default_rng(0)
for x in (0.15, 0.35, 0.55):     # leak, metres from sensor 1
    s = rng.standard_normal(FS*2)
    x1 = delay(s, x/C) + 0.3*rng.standard_normal(len(s))
    x2 = delay(s, (D-x)/C) + 0.3*rng.standard_normal(len(s))
    tau = gcc_phat(x1, x2)
    print(f"true {x:.2f} m  est {(D+C*tau)/2:.3f} m  tau {tau*1000:+.2f} ms")
    y = np.stack((x1, x2), 1)
    wavfile.write(f"sim_{int(x*100)}cm.wav", FS, (y/np.abs(y).max()*30000).astype(np.int16))
