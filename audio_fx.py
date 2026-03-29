#!/usr/bin/env python3
"""audio_fx - Audio effects: reverb, delay, distortion, chorus."""
import sys, math

def generate_sine(freq, duration=0.05, sr=44100, amp=0.5):
    return [amp * math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def delay(samples, delay_ms=250, feedback=0.5, mix_level=0.5, sr=44100):
    delay_samples = int(delay_ms * sr / 1000)
    output = list(samples)
    for i in range(delay_samples, len(output)):
        output[i] += output[i - delay_samples] * feedback * mix_level
    return output

def distortion(samples, gain=5.0, threshold=0.8):
    result = []
    for s in samples:
        s *= gain
        if s > threshold:
            s = threshold
        elif s < -threshold:
            s = -threshold
        result.append(s)
    return result

def chorus(samples, depth_ms=5, rate=1.5, mix_level=0.5, sr=44100):
    output = []
    for i, s in enumerate(samples):
        mod = depth_ms * math.sin(2 * math.pi * rate * i / sr)
        delay_idx = i - int(mod * sr / 1000)
        delayed = samples[delay_idx] if 0 <= delay_idx < len(samples) else 0
        output.append(s + delayed * mix_level)
    return output

def lowpass(samples, cutoff=1000, sr=44100):
    rc = 1.0 / (2 * math.pi * cutoff)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    output = [samples[0]]
    for i in range(1, len(samples)):
        output.append(output[-1] + alpha * (samples[i] - output[-1]))
    return output

def normalize(samples):
    mx = max(abs(s) for s in samples) if samples else 1
    if mx == 0:
        return samples
    return [s / mx for s in samples]

def test():
    sig = generate_sine(440, 0.05)
    d = delay(sig, delay_ms=10, feedback=0.3)
    assert len(d) == len(sig)
    dist = distortion(sig, gain=10, threshold=0.3)
    assert all(-0.3 <= s <= 0.3 for s in dist)
    ch = chorus(sig, depth_ms=3, rate=1.0)
    assert len(ch) == len(sig)
    lp = lowpass(sig, cutoff=200)
    assert len(lp) == len(sig)
    high_energy = sum(s*s for s in sig)
    low_energy = sum(s*s for s in lp)
    assert low_energy < high_energy
    norm = normalize([0.5, -1.0, 0.25])
    assert abs(max(abs(s) for s in norm) - 1.0) < 0.001
    assert normalize([0, 0, 0]) == [0, 0, 0]
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("audio_fx: Audio effects. Use --test")
