# Copyright 2026 Google LLC.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS-IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from absl.testing import absltest
import jax
import numpy as np
from weathernext.utils import rollout
import xarray


class RolloutTest(absltest.TestCase):

  def test_chunked_prediction_with_forcings_none(self):
    inputs = xarray.Dataset(
        data_vars={
            "var": (("time", "lat"), np.array([[1.0, 2.0], [2.0, 3.0]],
                                              dtype=np.float32)),
        },
        coords={
            "time": np.array([0, 1]),
            "lat": np.array([0.0, 1.0]),
            "datetime": ("time", np.array([100, 101])),
        },
    )
    targets_template = xarray.Dataset(
        data_vars={
            "var": (("time", "lat"), np.full((4, 2), np.nan, dtype=np.float32)),
        },
        coords={
            "time": np.array([2, 3, 4, 5]),
            "lat": np.array([0.0, 1.0]),
            "datetime": ("time", np.array([102, 103, 104, 105])),
        },
    )

    seen_forcings = []

    def predictor_fn(rng, inputs, targets_template, forcings):
      del rng
      seen_forcings.append(forcings)
      last = inputs["var"].isel(time=-1).values
      n_steps = targets_template.sizes["time"]
      offsets = np.arange(1, n_steps + 1, dtype=np.float32)[:, None]
      return xarray.Dataset(
          data_vars={"var": (("time", "lat"), last[None, :] + offsets)},
          coords={
              "time": targets_template.coords["time"],
              "lat": targets_template.coords["lat"],
          },
      )

    result = rollout.chunked_prediction(
        predictor_fn=predictor_fn,
        rng=jax.random.PRNGKey(0),
        inputs=inputs,
        targets_template=targets_template,
        forcings=None,
        num_steps_per_chunk=2,
    )

    self.assertLen(seen_forcings, 2)
    for f in seen_forcings:
      self.assertEmpty(f.data_vars)
      self.assertIn("time", f.coords)
      self.assertNotIn("lat", f.coords)
      self.assertNotIn("datetime", f.coords)

    expected = np.array(
        [[3.0, 4.0], [4.0, 5.0], [5.0, 6.0], [6.0, 7.0]], dtype=np.float32
    )
    np.testing.assert_allclose(result["var"].values, expected)
    np.testing.assert_array_equal(result.coords["time"].values, [2, 3, 4, 5])
    np.testing.assert_array_equal(
        result.coords["datetime"].values, [102, 103, 104, 105]
    )


if __name__ == "__main__":
  absltest.main()
