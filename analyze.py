import sys
import numpy as np
from scipy.io import wavfile

D, C, MIN_PSR = 0.7, 400.0, 8.0   # tune C and MIN_PSR on the rig

def analyze(path, band=(100, 2000)):
    fs, y = wavfile.read(path)
    a, b = y[:, 0].astype(float), y[:, 1].astype(float)
    a, b = a - a.mean(), b - b.mean()
    n = 2*len(a)
    R = np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n))
    f = np.fft.rfftfreq(n, 1/fs)
    R = np.where((f >= band[0]) & (f <= band[1]), R/(np.abs(R)+1e-12), 0)
    cc = np.fft.irfft(R, n)
    m = int(D/C*fs) + 2
    k = int(np.argmax(np.concatenate((cc[-m:], cc[:m+1])))) - m
    l, p, r = cc[k-1], cc[k], cc[k+1]
    den = l - 2*p + r
    tau = (k + (0.5*(l-r)/den if den else 0)) / fs
    side = np.roll(cc, -k)[6:-5]
    psr = (p - side.mean()) / (side.std() + 1e-12)
    return (D + C*tau)/2, tau, psr

if __name__ == "__main__":
    for path in sys.argv[1:]:
        x, tau, psr = analyze(path)
        ok = "OK" if psr >= MIN_PSR and 0 <= x <= D else "RETRY"
        print(f"{path}: x={x:.3f} m  tau={tau*1000:+.2f} ms  PSR={psr:.1f}  {ok}")
