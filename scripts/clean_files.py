import pandas as pd
from pathlib import Path
import shutil
import scipy.io
import numpy as np

CALIBRATION_X = 1 / (20.41 / 1000)  # mv/N
CALIBRATION_Y = 125 / 1000  # mm/S / V


def convert_mat_to_csv(mat_path):
    mat = scipy.io.loadmat(mat_path)

    sr = mat["freq"][0, 0]
    n_fft = mat["npts"][0, 0]

    X_raw = mat["yspec"][:, 1]
    Y_raw = mat["yspec"][:, 0]

    X_cal = X_raw * CALIBRATION_X
    Y_cal = Y_raw * CALIBRATION_Y

    f = np.linspace(0, sr // 2, n_fft // 2 + 1).astype(np.float64)

    H_linear = Y_cal / X_cal

    return pd.DataFrame(
        {
            "f": f,
            "H_real": H_linear.real,
            "H_imag": H_linear.imag,
            "Force_real": X_cal.real,
            "Force_imag": X_cal.imag,
            "Velocity_real": Y_cal.real,
            "Velocity_imag": Y_cal.imag,
        }
    )


VIOLINS = ["Klimke", "Levaggi", "Stoppani"]

RAW_FOLDER = Path("data/raw")
PROCESSED_FOLDER = Path("data/processed")

if PROCESSED_FOLDER.exists():
    print(f"Removing old {PROCESSED_FOLDER} folder")
    shutil.rmtree(PROCESSED_FOLDER)

dataset = []
for phase in [1, 2]:
    for violin in VIOLINS:
        path = RAW_FOLDER / f"Phase {phase}"
        file_paths = path.glob(f"*{violin}*.mat")
        for i, file_path in enumerate(file_paths, 1):
            df = convert_mat_to_csv(file_path)
            dst = PROCESSED_FOLDER / f"Phase {phase}" / violin
            dst.mkdir(exist_ok=True, parents=True)
            df.to_csv(dst / f"measurement_{i}.csv", index=False)
            # shutil.copy(file_path, dst)
            dataset.append(
                {
                    "violin": violin,
                    "phase": phase,
                    "measurement": i,
                    "filepath": str(dst.relative_to(PROCESSED_FOLDER)),
                }
            )

pd.DataFrame(dataset).to_csv(PROCESSED_FOLDER / "dataset.csv", index=False)
