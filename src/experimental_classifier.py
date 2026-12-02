"""Default postcapture SVM type + RF context on V0 candidates.

Numeric weights avoid executable pickle files and training dependencies. Presence,
severity and GPS still belong to V0; the classifier never confirms an event.
"""
from functools import lru_cache
from hashlib import sha256
import json
import logging
import os
from pathlib import Path

import numpy as np

from .classifier_features import extract, focus_features, localize
from .preprocessing import _filter, _gravity_direction

LOGGER = logging.getLogger(__name__)
MODEL_PATH = Path(__file__).parent / 'model_artifacts' / 'event_context_20261202.json'
MODEL_SHA256 = '2fb99ddd497378bbe85adb28a5057033744542f3fb7d24efc7367d1501da9ba6'
ANCHOR_POLICY = 'V0_PEAK_MINUS_TRAINING_PRIOR'
EVENT_LABELS = ('BACHE', 'LOMO_DE_TORO')
CONTEXT_LABELS = ('CAMINO_MALO_REFERENCIADO', 'TRANQUILA_PROVISIONAL')


@lru_cache(maxsize=1)
def load_model():
    content = MODEL_PATH.read_bytes()
    if sha256(content).hexdigest() != MODEL_SHA256:
        raise ValueError('Classifier artifact integrity mismatch')
    model = json.loads(content)
    if (model['format'] != 'mv-numeric-classifier-1'
            or tuple(model['event']['labels']) != EVENT_LABELS
            or tuple(model['context']['labels']) != CONTEXT_LABELS):
        raise ValueError('Unsupported classifier artifact')
    event = model['event']
    for name in ('mean', 'scale', 'support_vectors', 'dual'):
        event[name] = np.asarray(event[name], dtype=float)
        if not np.isfinite(event[name]).all():
            raise ValueError('Nonfinite classifier weights')
    if (event['mean'].shape != (120,) or event['scale'].shape != (120,)
            or np.any(event['scale'] <= 0) or event['support_vectors'].shape[1] != 120
            or len(event['support_vectors']) != len(event['dual'])):
        raise ValueError('Invalid classifier dimensions')
    return model


def decision_score(model, vectors):
    """Equivalent binary libsvm RBF decision function, not a probability."""
    weights = model['event']
    x = (np.atleast_2d(vectors).astype(float) - weights['mean']) / weights['scale']
    support = weights['support_vectors']
    distance = np.maximum(0, np.sum(x*x, axis=1)[:, None]
                          + np.sum(support*support, axis=1)[None, :] - 2*x@support.T)
    return np.exp(-weights['gamma'] * distance) @ weights['dual'] + weights['intercept']


def context_probabilities(model, vectors):
    """Equivalent RF traversal, including sklearn's float32 tree input."""
    x = np.atleast_2d(vectors).astype(np.float32)
    result = np.zeros((len(x), 2), dtype=float)
    for tree in model['context']['trees']:
        for index, values in enumerate(x):
            node = 0
            while tree['children_left'][node] != -1:
                node = (tree['children_left'][node] if values[tree['feature'][node]] <= tree['threshold'][node]
                        else tree['children_right'][node])
            leaf = np.asarray(tree['value'][node], dtype=float)
            result[index] += leaf / leaf.sum()
    return result / len(model['context']['trees'])


class WindowUnavailable(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _spans(frame, gap=.1):
    times = frame['seconds_elapsed'].to_numpy(float)
    if len(times) < 2 or not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise WindowUnavailable('INVALID_SENSOR_CLOCK')
    breaks = np.r_[0, np.flatnonzero(np.diff(times) > gap) + 1, len(times)]
    return [(float(times[a]), float(times[b-1])) for a, b in zip(breaks[:-1], breaks[1:]) if b-a >= 2]


def _intersection(first, second):
    i = j = 0
    result = []
    while i < len(first) and j < len(second):
        lo = max(first[i][0], second[j][0]); hi = min(first[i][1], second[j][1])
        if hi > lo:
            result.append((lo, hi))
        if first[i][1] < second[j][1]:
            i += 1
        else:
            j += 1
    return result


def window_features(channels, vertical4, gps, center, locator):
    """Single reference window; caller has already isolated continuous blocks."""
    for name in ('vertical', 'linear', 'gyro'):
        times, values, hz = channels[name]
        chosen = (times >= center-4) & (times < center+4)
        if (hz <= 24 or times[0] > center-4 or times[-1] < center+4
                or chosen.sum() < .8*8*hz):
            raise WindowUnavailable('INCOMPLETE_SENSOR_WINDOW')
        selected = times[chosen]
        if (not np.isfinite(values[chosen]).all() or np.any(np.diff(selected) <= 0)
                or np.max(np.diff(selected)) > .1):
            raise WindowUnavailable('SENSOR_GAP')
    fixes = gps[gps.seconds_elapsed.between(center-4, center+4)]
    if (len(fixes) < 5 or not np.isfinite(fixes.speed_kmh).all()
            or np.any(np.diff(fixes.seconds_elapsed) <= 0)
            or np.max(np.diff(fixes.seconds_elapsed)) > 1.5):
        raise WindowUnavailable('INCOMPLETE_GPS_WINDOW')
    try:
        context, _ = extract(channels, vertical4, gps, center)
        t, vertical, hz = channels['vertical']; gt, gyro, ghz = channels['gyro']
        mask = (t >= center-4) & (t < center+4); gm = (gt >= center-4) & (gt < center+4)
        wave = {'t': t[mask]-center, 'vertical12': vertical[mask], 'vertical4': vertical4[mask],
                'linear': channels['linear'][1][mask], 'gt': gt[gm]-center, 'gyro': gyro[gm]}
        bounds = localize(wave, locator, True)
        focus = focus_features(wave, bounds, {'vertical': hz, 'linear': hz, 'gyro': ghz})
    except (AssertionError, ValueError, KeyError, IndexError) as exc:
        raise WindowUnavailable('INCOMPLETE_FEATURE_WINDOW') from exc
    return context, focus, bounds


class CandidateClassifier:
    def __init__(self, trip, gps, *, model=None):
        self.model = load_model() if model is None else model
        self.gps = gps
        self.signals = trip.sensors
        self.blocks = []
        # Only native LINEAR_ACCELERATION semantics are established in production.
        if trip.metadata.get('schema_version') != 'capture-preview-2':
            raise WindowUnavailable('UNSUPPORTED_CAPTURE_PROFILE')
        for name in ('accelerometer', 'gyroscope', 'gravity'):
            if name not in self.signals or not {'seconds_elapsed', 'x', 'y', 'z'}.issubset(self.signals[name]):
                raise WindowUnavailable('MISSING_REQUIRED_SENSORS')
            if not np.isfinite(self.signals[name][['x', 'y', 'z']].to_numpy(float)).all():
                raise WindowUnavailable('INVALID_SENSOR_VALUES')
        spans = _spans(self.signals['accelerometer'])
        for name in ('gyroscope', 'gravity'):
            spans = _intersection(spans, _spans(self.signals[name]))
        # Prepare lazily once per continuous block actually requested by a candidate.
        self.blocks = [(lo, hi, None) for lo, hi in spans if hi-lo >= 8]

    def _prepared(self, center):
        for index, (lo, hi, prepared) in enumerate(self.blocks):
            if center-4 < lo or center+4 > hi:
                continue
            if prepared is None:
                frames = {name: frame[frame.seconds_elapsed.between(lo, hi)]
                          for name, frame in self.signals.items() if name in {'accelerometer', 'gyroscope', 'gravity'}}
                acc, gyro = frames['accelerometer'], frames['gyroscope']
                t = acc.seconds_elapsed.to_numpy(float); gt = gyro.seconds_elapsed.to_numpy(float)
                hz = 1/np.median(np.diff(t)); ghz = 1/np.median(np.diff(gt))
                xyz = acc[['x', 'y', 'z']].to_numpy(float)
                vertical = np.einsum('ij,ij->i', xyz, _gravity_direction(frames['gravity'], t))
                v12 = _filter(vertical, 12, hz, 'lowpass'); v4 = _filter(vertical, 4, hz, 'lowpass')
                channels = {'vertical': (t, v12, hz),
                            'linear': (t, _filter(np.linalg.norm(xyz, axis=1), 12, hz, 'lowpass'), hz),
                            'gyro': (gt, _filter(np.linalg.norm(gyro[['x', 'y', 'z']].to_numpy(float), axis=1), 12, ghz, 'lowpass'), ghz)}
                prepared = channels, v4
                self.blocks[index] = lo, hi, prepared
            return prepared
        raise WindowUnavailable('INCOMPLETE_SENSOR_WINDOW')

    def classify(self, candidate_seconds):
        # Translate V0 peak to the model's reference clock using training only.
        center = float(candidate_seconds) - self.model['locator']['mu_s']
        channels, v4 = self._prepared(center)
        context, focus, bounds = window_features(channels, v4, self.gps, center, self.model['locator'])
        vector = [context[c] for c in self.model['context_columns']] + [focus[c] for c in self.model['focus_columns']]
        if not np.isfinite(vector).all():
            raise WindowUnavailable('INCOMPLETE_FEATURE_WINDOW')
        score = float(decision_score(self.model, vector)[0])
        probabilities = context_probabilities(self.model, [context[c] for c in self.model['context']['features']])[0]
        return {'status': 'CLASSIFIED', 'proposed_event_type': EVENT_LABELS[int(score > self.model['threshold'])],
                'signal_context': CONTEXT_LABELS[int(np.argmax(probabilities))],
                'model_version': self.model['version'], 'scientific_status': 'EXPERIMENTAL',
                'anchor_policy': ANCHOR_POLICY, 'reference_center_seconds': center,
                'focus_start_seconds': center + bounds['start_s'], 'focus_end_seconds': center + bounds['end_s'],
                'score_is_probability': False, 'event_presence_confirmed': False,
                'alignment_status': 'EXPLORATORY'}


def classify_candidates(trip, gps, events):
    """Model runs by default; unavailable inputs never discard a V0 candidate."""
    if os.environ.get('VIAL_EXPERIMENTAL_CLASSIFIER', '1') == '0':
        return {'status': 'DISABLED', 'classified_count': 0}, {}
    try:
        classifier = CandidateClassifier(trip, gps)
    except WindowUnavailable as exc:
        return {'status': 'NOT_EVALUATED', 'reason': exc.code, 'classified_count': 0}, {}
    except Exception:
        LOGGER.exception('Classifier could not initialize')
        return {'status': 'UNAVAILABLE', 'reason': 'MODEL_UNAVAILABLE', 'classified_count': 0}, {}
    outputs = {}
    for row in events.itertuples():
        try:
            outputs[row.event_id] = classifier.classify(row.seconds_elapsed)
        except WindowUnavailable as exc:
            outputs[row.event_id] = {'status': 'NOT_EVALUATED', 'reason': exc.code}
        except Exception:
            LOGGER.exception('Classification failed for candidate %s', row.event_id)
            outputs[row.event_id] = {'status': 'UNAVAILABLE', 'reason': 'CLASSIFICATION_FAILED'}
    count = sum(o['status'] == 'CLASSIFIED' for o in outputs.values())
    return {'status': 'EVALUATED', 'model_version': classifier.model['version'],
            'anchor_policy': ANCHOR_POLICY, 'scientific_status': 'EXPERIMENTAL',
            'classified_count': count, 'unclassified_count': len(outputs)-count,
            'event_presence_confirmed': False, 'alignment_status': 'EXPLORATORY'}, outputs
