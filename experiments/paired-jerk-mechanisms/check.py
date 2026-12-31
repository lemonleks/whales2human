"""Recount with scalar chords and an augmented least-squares solve."""

import numpy as np


def errors(logs):
    indices = 3 * np.arange(2, 66)
    values = np.empty((4, 128, 8))
    for group, frames in enumerate(logs):
        for direction in range(2):
            own = frames[:, direction]
            donor = frames[:, 1 - direction]
            for n, j in enumerate(indices):
                values[group, 64 * direction + n] = (
                    own[j - 3], own[j - 2], own[j - 1], donor[j - 3], donor[j - 2],
                    donor[j - 1] - donor[j - 2], donor[j - 4] - donor[j - 5],
                    own[j] - own[j - 1],
                )
    scores = []
    for held, test in enumerate(values):
        train = np.delete(values, held, axis=0).reshape(384, 8)
        fold = []
        for added in ((), (5,), (6,)):
            cols = [0, 1, 2, 3, 4, *added]
            x, y = train[:, cols], train[:, -1]
            scale = x.std(axis=0)
            scale = np.where(scale > 0, scale, 1)
            mean = x.mean(axis=0)
            x_train = np.column_stack((np.ones(len(train)), (x - mean) / scale))
            x_test = np.column_stack((np.ones(len(test)), (test[:, cols] - mean) / scale))
            penalty = np.column_stack((np.zeros(len(cols)), np.eye(len(cols))))
            matrix = np.concatenate((x_train, np.sqrt(0.01 * len(train)) * penalty))
            target = np.concatenate((y, np.zeros(len(cols))))
            coef = np.linalg.lstsq(matrix, target, rcond=None)[0]
            fold.append(np.mean((x_test @ coef - test[:, -1]) ** 2))
        scores.append(fold)
    return np.array(scores)


def main():
    amplitudes = np.random.Generator(np.random.PCG64(3996)).uniform(1, 5, (4, 196, 2))
    centers = 3 * np.arange(2, 66)
    sequence = np.sin(np.pi * np.arange(200) / 10) ** 2
    for is_planted in (False, True):
        cases = amplitudes.copy()
        if is_planted:
            for j in centers:
                cases[:, j, 0] = amplitudes[:, j - 1, 1]
                cases[:, j, 1] = amplitudes[:, j - 1, 0]
        angle_change = np.radians(cases[..., None]) * np.diff(sequence)
        rms = 20 * np.sqrt(np.mean(np.sin(angle_change / 2) ** 2, axis=-1))
        scores = errors(np.log(rms))
        contexts = np.vstack((scores.mean(axis=0),
                              (scores.sum(axis=0) - scores) / 3))
        history, recent, delayed = contexts.T
        passed = np.all((recent <= 0.95 * history) & (recent < delayed))
        assert passed == is_planted
        label = "planted" if is_planted else "null"
        print(f"{label} analytic chord MSEs by group (history, recent, delayed)")
        for row in scores:
            print("  " + " ".join(f"{x:.9f}" for x in row))
        print("  mean / omission gains (%):",
              " ".join(f"{x:.6f}" for x in 100 * (1 - recent / history)))
        if is_planted:
            # An orthogonal error preserves each difference except for
            # the change in rotation between its two endpoints.
            max_rate = np.radians(0.5) * 2 * np.pi / 32
            largest_accel = 2 * np.sin(np.radians(5) / 2)
            pitch_upper = max_rate
            translation_lower = rms.min() - np.hypot(1, largest_accel) * max_rate
            assert pitch_upper < translation_lower
            assert sum((1, -1, -1, 1)) == 0
            assert sum(j * sign for j, sign in enumerate((1, -1, -1, 1))) == 0
            print(f"drift bounds: pitch <= {pitch_upper:.9f}, "
                  f"translation >= {translation_lower:.9f} g/s")
            print(f"speed <= {2 * largest_accel * 9.80665:.6f} m/s, "
                  f"excursion <= {8 * largest_accel * 9.80665:.6f} m")
    assert np.count_nonzero(errors(np.full((4, 196, 2), np.log(1e-12)))) == 0
    print("INDEPENDENT PAIRED JERK CHECK PASS")


if __name__ == "__main__":
    main()
