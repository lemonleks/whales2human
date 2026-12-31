"""Score the frozen T-3996 synthetic mechanism comparison."""

import numpy as np

ISSUES = 3 * np.arange(2, 66)
FLOOR = 1e-12


def sensors(amplitudes):
    u = np.arange(200) / 10
    theta = np.radians(amplitudes[..., None]) * np.sin(np.pi * u) ** 2
    sine, cosine = np.sin(theta), np.cos(theta)
    zero, one = np.zeros_like(theta), np.ones_like(theta)
    sign = np.array([1, -1, -1, 1])[np.arange(200) // 10 % 4]
    pitch = np.stack((sine, zero, cosine), axis=-1)
    translation = np.stack((sign * sine, sign * (cosine - 1), one), axis=-1)
    x, y, z = np.moveaxis(pitch, -1, 0)
    earth_pitch = np.stack((cosine * x - sine * z, y, sine * x + cosine * z), axis=-1)
    return pitch, translation, earth_pitch


def drift(earth):
    angle = np.radians(0.5) * np.sin(2 * np.pi * np.arange(196 * 200) / 320)
    sine = np.sin(angle.reshape(196, 1, 200))
    cosine = np.cos(angle.reshape(196, 1, 200))
    x, y, z = np.moveaxis(earth, -1, 0)
    return np.stack((x, cosine * y - sine * z, sine * y + cosine * z), axis=-1)


def intensity(acceleration):
    jerk = 10 * np.diff(acceleration, axis=-2)
    return np.sqrt(np.mean(np.sum(jerk ** 2, axis=-1), axis=-1))


def predict(train, target, test):
    centre, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale == 0] = 1
    train = (train - centre) / scale
    gram = train.T @ train / len(train)
    rhs = train.T @ (target - target.mean()) / len(train)
    slope = np.linalg.solve(gram + 0.01 * np.eye(len(scale)), rhs)
    return target.mean() + (test - centre) / scale @ slope


def forecast(rms):
    logs = np.log(np.maximum(rms, FLOOR))
    j = ISSUES
    features, targets = [], []
    for b, a in ((0, 1), (1, 0)):
        own, other = logs[:, :, b], logs[:, :, a]
        features.append(np.stack((
            own[:, j - 3], own[:, j - 2], own[:, j - 1],
            other[:, j - 3], other[:, j - 2],
            other[:, j - 1] - other[:, j - 2],
            other[:, j - 4] - other[:, j - 5],
        ), axis=-1))
        targets.append(own[:, j] - own[:, j - 1])
    x = np.concatenate(features, axis=1)
    y = np.concatenate(targets, axis=1)
    error = np.empty((4, 3))
    wins = np.zeros((4, 2), dtype=int)
    for held in range(4):
        train = np.arange(4) != held
        losses = []
        for columns in ((0, 1, 2, 3, 4), (0, 1, 2, 3, 4, 5), (0, 1, 2, 3, 4, 6)):
            selected = x[:, :, columns]
            prediction = predict(selected[train].reshape(-1, len(columns)),
                                 y[train].ravel(), selected[held])
            losses.append((prediction - y[held]) ** 2)
        error[held] = np.mean(losses, axis=1)
        wins[held] = np.sum(np.array(losses)[1:] < losses[0], axis=1)
    return error, wins


def gate(error):
    means = [error.mean(axis=0)]
    means.extend(np.delete(error, held, axis=0).mean(axis=0) for held in range(4))
    return all(history > 0 and recent <= 0.95 * history and recent < delayed
               for history, recent, delayed in means)


def report(label, rms):
    error, wins = forecast(rms)
    print(label, "group MSEs (history, recent, delayed) and wins vs history")
    for g, (row, counts) in enumerate(zip(error, wins), start=1):
        print(f"  group {g}: " + " ".join(f"{x:.9f}" for x in row)
              + f"  {counts[0]}/128 {counts[1]}/128")
    means = [error.mean(axis=0)]
    means.extend(np.delete(error, held, axis=0).mean(axis=0) for held in range(4))
    print("  mean / omission gains (%):", " ".join(
        f"{100 * (1 - recent / history):.6f}" if history else "abstain"
        for history, recent, _ in means))
    return gate(error)


def main():
    null = np.random.Generator(np.random.PCG64(3996)).uniform(1, 5, (4, 196, 2))
    planted = null.copy()
    planted[:, ISSUES, :] = null[:, ISSUES - 1, ::-1]
    for label, amplitudes in (("planted", planted), ("null", null)):
        pitch, translation, earth_pitch = sensors(amplitudes)
        p, tr = intensity(pitch), intensity(translation)
        mismatch = np.max(np.abs(np.log(np.maximum(p, FLOOR)) - np.log(np.maximum(tr, FLOOR))))
        print(f"{label}: max raw log difference {mismatch:.3g} across {p.size} bins")
        assert mismatch <= 1e-10
        assert report(label + " stationary pitch", p) == (label == "planted")
        assert report(label + " horizontal translation", tr) == (label == "planted")
        if label == "planted":
            corrected = intensity(earth_pitch)
            print(f"exact attitude: max pitch RMS {corrected.max():.9g} g/s")
            assert corrected.max() < FLOOR
            assert not report("exact attitude stationary pitch", corrected)
            assert report("exact attitude horizontal translation", tr)
            max_pitch = intensity(drift(earth_pitch)).max()
            min_translation = intensity(drift(translation)).min()
            print(f"drift: max pitch {max_pitch:.9f}, min translation {min_translation:.9f} g/s")
            print("drift separation:", "pass" if max_pitch < min_translation else "fail")
    print("PAIRED JERK MECHANISMS PASS")


if __name__ == "__main__":
    main()
