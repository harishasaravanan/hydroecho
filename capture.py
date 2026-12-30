import sys, time
import numpy as np
import serial
from scipy.io import wavfile

def capture(port, out):
    with serial.Serial(port, 921600, timeout=5) as s:
        time.sleep(2)                      # ESP32 resets on open
        s.reset_input_buffer()
        s.write(b"c")
        for _ in range(20):
            head = s.readline().decode(errors="ignore").split()
            if head[:1] == ["DATA"]:
                break
        else:
            sys.exit("No reply from ESP32")
        skew, late, n = float(head[1])*1e-6, int(head[2]), int(head[3])
        raw = s.read(4*n)
    if len(raw) != 4*n:
        sys.exit("Incomplete data, retry")
    a, b = np.frombuffer(raw, "<u2").reshape(2, n).astype(float)
    a, b = a - a.mean(), b - b.mean()
    f = np.fft.rfftfreq(n, 1e-4)           # undo the S2 sampling delay
    b = np.fft.irfft(np.fft.rfft(b)*np.exp(-2j*np.pi*f*skew), n)
    y = np.clip(np.stack((a, b), 1)*16, -32768, 32767)
    wavfile.write(out, 10_000, y.astype(np.int16))
    print(f"saved {out} | offset {skew*1e6:.1f} us | late samples {late}")

if __name__ == "__main__":
    capture(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "live.wav")
