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
"""Tests for tracker_utils."""

from absl.testing import absltest
import numpy as np
from weathernext.cyclones import tracker_utils
import xarray as xr


class TrackerUtilsTest(absltest.TestCase):

  def _make_grid(self, lat_dim='lat', lon_dim='lon'):
    lats = np.array([-10.0, 0.0, 10.0])
    lons = np.arange(0.0, 360.0, 10.0)
    data = np.arange(len(lats) * len(lons)).reshape(len(lats), len(lons))
    return xr.DataArray(
        data, coords={lat_dim: lats, lon_dim: lons}, dims=(lat_dim, lon_dim)
    )

  def test_slice_box_east_wraparound_preserves_order(self):
    da = self._make_grid()
    sliced = tracker_utils.slice_data_array_latlon_box_with_lon_wraparound(
        da,
        box_center_lat=0.0,
        box_center_lon=355.0,
        box_side_in_degrees_lat=20.0,
        box_side_in_degrees_lon=20.0,
    )
    np.testing.assert_array_equal(sliced.lon.values, [350.0, 0.0])
    np.testing.assert_array_equal(
        sliced.sel(lat=0.0).values,
        [da.sel(lat=0.0, lon=350.0).item(), da.sel(lat=0.0, lon=0.0).item()],
    )

  def test_slice_box_west_wraparound_preserves_order(self):
    da = self._make_grid()
    sliced = tracker_utils.slice_data_array_latlon_box_with_lon_wraparound(
        da,
        box_center_lat=0.0,
        box_center_lon=0.0,
        box_side_in_degrees_lat=20.0,
        box_side_in_degrees_lon=20.0,
    )
    np.testing.assert_array_equal(sliced.lon.values, [350.0, 0.0, 10.0])

  def test_slice_box_wraparound_custom_dim_names(self):
    da = self._make_grid(lat_dim='latitude', lon_dim='longitude')
    sliced = tracker_utils.slice_data_array_latlon_box_with_lon_wraparound(
        da,
        box_center_lat=0.0,
        box_center_lon=355.0,
        box_side_in_degrees_lat=20.0,
        box_side_in_degrees_lon=20.0,
        lat_dim_name='latitude',
        lon_dim_name='longitude',
    )
    self.assertEqual(sliced.dims, ('latitude', 'longitude'))
    np.testing.assert_array_equal(sliced.longitude.values, [350.0, 0.0])


if __name__ == '__main__':
  absltest.main()
