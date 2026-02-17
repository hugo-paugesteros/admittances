import pandas as pd
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


@pd.api.extensions.register_series_accessor("admittance")
class AdmittanceAccessor:
    def __init__(self, pandas_obj):
        self._validate(pandas_obj)
        self._obj = pandas_obj

    @staticmethod
    def _validate(obj):
        if "filepath" not in obj.index:
            raise AttributeError("The Series must have a 'filepath' attribute.")

    def to_object(self, root_path="data/processed"):
        return Admittance(self._obj, root=root_path)


class Admittance:
    def __init__(self, row, root="data/processed"):
        self.metadata = row
        # Construct the path based on your new script's output
        self.path = Path(root) / row.filepath / f"measurement_{row.measurement}.csv"
        self._data = None

    @property
    def data(self):
        if self._data is None:
            self._data = pd.read_csv(self.path)
        return self._data

    @property
    def frequency(self):
        return self.data["f"].to_numpy()

    @property
    def sr(self):
        return int(self.frequency.max() * 2)

    @property
    def n_points(self):
        return len(self.frequency)

    @property
    def h_complex(self):
        """Returns the complex Transfer Function (Admittance)."""
        return self.data["H_real"] + 1j * self.data["H_imag"]

    @property
    def force(self):
        """Returns the complex Force spectrum (N)."""
        return self.data["Force_real"] + 1j * self.data["Force_imag"]

    @property
    def velocity(self):
        """Returns the complex Velocity spectrum (m/s)."""
        return self.data["Velocity_real"] + 1j * self.data["Velocity_imag"]

    def plot_magnitude(self):
        plt.semilogy(self.frequency, np.abs(self.h_complex))
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Mobility (m/s/N)")
        plt.title(f"Admittance: {self.metadata.violin} Phase {self.metadata.phase}")
        plt.show()


if __name__ == "__main__":
    metadata = pd.read_csv("data/processed/dataset.csv")
    measurement = metadata.iloc[0].admittance.to_object()
    print(measurement.n_points)
