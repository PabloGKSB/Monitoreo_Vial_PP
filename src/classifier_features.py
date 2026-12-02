"""Frozen reference-window features of mv-event-context-20261202-r1.

Generated from the verified portable candidate; numeric feature definitions are
preserved. Native timestamps, m/s2, rad/s and measured GPS km/h are required.
No fitting, private file imports, credentials or serialized Python objects.
"""
import numpy as np
from scipy.signal import find_peaks, welch
GRID = np.linspace(-4, 4, 401)

def static_shape(times, values, hz, prominence):
    absolute = np.abs(values)
    rms = float(np.sqrt(np.mean(values ** 2)))
    peaks, props = find_peaks(absolute, distance=max(1, round(0.15 * hz)), prominence=prominence, width=(None, None))
    widths = np.interp(props['right_ips'], np.arange(len(times)), times) - np.interp(props['left_ips'], np.arange(len(times)), times)
    return {'rms': rms, 'absmax': float(absolute.max()), 'p95abs': float(np.percentile(absolute, 95)), 'crest': float(absolute.max() / max(rms, 1e-09)), 'stdabs': float(absolute.std()), 'peak_to_peak': float(np.ptp(values)), 'jerk_rms': float(np.sqrt(np.mean((np.diff(values) / np.diff(times)) ** 2))), 'peak_count': len(peaks), 'median_peak_width': float(np.median(widths)) if len(widths) else 0.0, 'max_peak_width': float(widths.max()) if len(widths) else 0.0, 'max_peak_prominence': float(props['prominences'].max()) if len(peaks) else 0.0, 'peak_span': float(times[peaks[-1]] - times[peaks[0]]) if len(peaks) > 1 else 0.0}

def speed_features(fixes, center):
    x = fixes.seconds_elapsed.to_numpy(float) - center
    v = fixes.speed_kmh.to_numpy(float)
    assert len(v) >= 5 and np.isfinite(v).all()
    middle = int(np.argmin(v))
    return {'mean': float(v.mean()), 'min': float(v.min()), 'max': float(v.max()), 'std': float(v.std()), 'before_mean': float(v[(x >= -4) & (x < -2)].mean()), 'around_mean': float(v[(x >= -1) & (x <= 1)].mean()), 'after_mean': float(v[(x > 2) & (x <= 4)].mean()), 'slope': float(np.polyfit(x, v, 1)[0]), 'observed_drop': float(v[:middle + 1].max() - v[middle]), 'observed_recovery': float(v[middle:].max() - v[middle]), 'largest_step_drop': float(max(0, -np.diff(v).min())), 'total_step_drop': float(np.maximum(0, -np.diff(v)).sum())}

def band_integral(f, p, lo, hi):
    inner = (f > lo) & (f < hi)
    x = np.r_[lo, f[inner], hi]
    y = np.r_[np.interp(lo, f, p), p[inner], np.interp(hi, f, p)]
    return float(np.trapezoid(y, x))

def morphology(x, v12, v4):
    """Same label-blind selection for every mark, no manual A/B or touch offsets."""
    candidates = np.lib.stride_tricks.sliding_window_view(v4, 101)
    energies = np.mean(candidates * candidates, axis=1)
    start = int(np.argmax(energies))
    stop = start + 101
    y = v4[start:stop]
    fast = v12[start:stop]
    tx = x[start:stop]
    rms = float(np.sqrt(np.mean(y * y)))
    rms12 = float(np.sqrt(np.mean(fast * fast)))
    eps = 1e-09
    width = float(np.ptp(y))
    peaks, props = find_peaks(y, prominence=0.2 * width, distance=6)
    valleys, _ = find_peaks(-y, prominence=0.2 * width, distance=6)
    positive = [int(i) for i in peaks if y[i] > 0]
    negative = [int(i) for i in valleys if y[i] < 0]
    pairs = []
    for a, b in zip(positive, positive[1:]):
        if b - a < 2:
            continue
        middle = a + int(np.argmin(y[a:b + 1]))
        if y[middle] < 0:
            strength = float(min(y[a], y[b], -y[middle]) / max(rms, eps))
            pairs.append((strength, int(a), int(middle), int(b)))
    selected = max(pairs, key=lambda p: (p[0], -p[1])) if pairs else None
    pair = {'pair_present': float(selected is not None), 'pair_strength': 0.0, 'pair_span_s': 0.0, 'pair_positive_balance': 0.0, 'pair_valley_ratio': 0.0, 'pair_phase_fraction': 0.0}
    chosen = None
    if selected:
        strength, a, m, b = selected
        pair.update({'pair_strength': strength, 'pair_span_s': float(tx[b] - tx[a]), 'pair_positive_balance': float(min(y[a], y[b]) / max(y[a], y[b])), 'pair_valley_ratio': float(-y[m] / max((y[a] + y[b]) / 2, eps)), 'pair_phase_fraction': float((m - a) / (b - a))})
        chosen = {'a_s': float(tx[a]), 'valley_s': float(tx[m]), 'b_s': float(tx[b])}
    f, p = welch(v12, fs=50, window='hann', nperseg=256, nfft=512, detrend='constant')
    spectral = band_integral(f, p, 0.5, 4) / max(band_integral(f, p, 0.5, 12), eps)
    w_rms = float(np.sqrt(np.mean(v4 * v4)))
    t_energy = np.cumsum(y * y)
    q = np.interp(np.array([0.1, 0.9]) * t_energy[-1], t_energy, tx) if t_energy[-1] > eps else np.array([0.0, 0.0])
    features = {'spectral_low_share': float(spectral), 'global_rms4_over_rms12': float(w_rms / max(np.sqrt(np.mean(v12 * v12)), eps)), 'core_rms4': rms, 'core_rms12': rms12, 'core_slow_ratio': float(rms / max(rms12, eps)), 'core_absmax4': float(np.abs(y).max()), 'core_crest_factor': float(np.abs(y).max() / max(rms, eps)), 'core_peak_to_peak': width, 'core_pos_neg_balance': float(min(max(y.max(), 0), max(-y.min(), 0)) / max(max(abs(y.max()), abs(y.min())), eps)), 'core_positive_fraction': float(np.mean(y > 0)), 'core_zero_crossings': float(np.count_nonzero(np.diff(np.signbit(y)))), 'core_positive_peaks': float(len(positive)), 'core_negative_peaks': float(len(negative)), 'core_total_variation_over_rms': float(np.sum(abs(np.diff(y))) / max(rms, eps)), 'core_l1_over_rms': float(np.mean(abs(y)) / max(rms, eps)), 'core_energy_10_90_span_s': float(q[1] - q[0]), 'core_energy_share_of_8s': float(np.sum(y * y) / max(np.sum(v4 * v4), eps)), **pair}
    assert len(features) == 23 and np.isfinite(list(features.values())).all()
    return (features, {'core_start_s': float(tx[0]), 'core_end_s': float(tx[-1]), 'selected_pair': chosen})

def extract(channels, v4, gps, center=0.0):
    result = {}
    for name, (times, values, freq) in channels.items():
        rt = times - center
        mask = (rt >= -4) & (rt < 4)
        assert times[0] <= center - 4 and times[-1] >= center + 4
        assert mask.sum() >= 0.8 * 8 * freq
        shape = static_shape(rt[mask], values[mask], freq, {'vertical': 0.5, 'linear': 0.5, 'gyro': 0.05}[name])
        result.update({f'temporal_{name}_{k}': v for k, v in shape.items()})
        bins = []
        for lo in np.arange(-3, 3, 0.25):
            chosen = (rt >= lo) & (rt < lo + 0.25)
            assert chosen.sum() >= 0.8 * 0.25 * freq
            bins.append(float(np.sqrt(np.mean(values[chosen] ** 2))))
        b = np.asarray(bins)
        result.update({f'temporal_{name}_bin_cv': float(b.std() / max(b.mean(), 1e-09)), f'temporal_{name}_bin_peak_mean': float(b.max() / max(b.mean(), 1e-09)), f'temporal_{name}_bin_concentration': float(np.max(b * b) / max(np.sum(b * b), 1e-09))})
    fixes = gps.loc[gps.seconds_elapsed.between(center - 4, center + 4)]
    assert len(fixes) >= 5
    result.update({'speed_' + k: v for k, v in speed_features(fixes, center).items()})
    t, v12, _ = channels['vertical']
    pattern, core = morphology(GRID, np.interp(GRID + center, t, v12), np.interp(GRID + center, t, v4))
    result.update(pattern)
    assert len(result) == 80 and np.isfinite(list(result.values())).all()
    return (result, core)

def localize(wave, parameters, use_time_prior):
    """Receives signal arrays only, never label, note or human test boundaries."""
    t, gt = (np.asarray(wave['t']), np.asarray(wave['gt']))
    v = np.interp(GRID, t, wave['vertical12'])
    slow = np.interp(GRID, t, wave['vertical4'])
    gyro = np.interp(GRID, gt, wave['gyro'])

    def envelope(x):
        y = np.sqrt(np.maximum(0, np.convolve(x * x, np.ones(11) / 11, mode='same')))
        return y / max(float(np.median(y)), 1e-06)
    strength = 0.6 * envelope(v) + 0.25 * envelope(slow) + 0.15 * envelope(gyro)
    prior = np.ones_like(GRID)
    if use_time_prior:
        prior = 0.25 + 0.75 * np.exp(-0.5 * ((GRID - parameters['mu_s']) / parameters['sigma_s']) ** 2)
    score = strength * prior
    admissible = (GRID >= -3.75) & (GRID <= 3.75)
    peak = int(np.argmax(np.where(admissible, score, -np.inf)))
    baseline = float(np.median(strength))
    threshold = baseline + 0.35 * max(float(strength[peak] - baseline), 0.0)
    left = right = peak
    while left > 0 and strength[left - 1] >= threshold and (GRID[peak] - GRID[left - 1] <= 1.25):
        left -= 1
    while right < len(GRID) - 1 and strength[right + 1] >= threshold and (GRID[right + 1] - GRID[peak] <= 1.25):
        right += 1
    a, b = (float(GRID[left]), float(GRID[right]))
    if b - a < 0.4:
        a, b = (max(-4.0, float(GRID[peak] - 0.2)), min(4.0, float(GRID[peak] + 0.2)))
    assert -4 <= a < b <= 4 and b - a <= 2.5000001
    return {'start_s': a, 'end_s': b, 'peak_s': float(GRID[peak]), 'center_s': (a + b) / 2, 'peak_score': float(score[peak]), 'uses_training_time_prior': bool(use_time_prior)}

def focus_features(wave, bounds, native_frequencies):
    a, b = (bounds['start_s'], bounds['end_s'])
    result = {}
    for name, time_key, values_key in [('vertical', 't', 'vertical12'), ('linear', 't', 'linear'), ('gyro', 'gt', 'gyro')]:
        times, values = (np.asarray(wave[time_key]), np.asarray(wave[values_key]))
        mask = (times >= a) & (times < b)
        assert mask.sum() > 20
        x, y, hz = (times[mask], values[mask], native_frequencies[name])
        shape = static_shape(x, y, hz, {'vertical': 0.5, 'linear': 0.5, 'gyro': 0.05}[name])
        result.update({f'focus_{name}_{k}': float(v) for k, v in shape.items()})
        result[f'focus_{name}_energy_share_context'] = float(np.sum(y * y) / max(np.sum(values * values), 1e-09))
        if name == 'vertical':
            freq, power = welch(y, fs=hz, window='hann', nperseg=min(256, len(y)), nfft=max(512, len(y)), detrend='constant')

            def band(lo, hi):
                selected = (freq >= lo) & (freq <= hi)
                return float(np.trapezoid(power[selected], freq[selected])) if selected.sum() >= 2 else 0.0
            result['focus_vertical_low_frequency_share'] = band(0.5, 4) / max(band(0.5, 12), 1e-09)
    assert len(result) == 40 and np.isfinite(list(result.values())).all()
    return result
