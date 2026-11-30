"""Regression tests for the India choropleth map and GeoJSON geometry."""

import unittest

from scripts import loaders, state_comparison_page as scp


def _signed_area(ring):
    area = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[i + 1][0], ring[i + 1][1]
        area += x1 * y2 - x2 * y1
    return area / 2.0


class TestIndiaChoroplethMap(unittest.TestCase):
    def test_geojson_winding_order_and_bounds(self):
        geojson = loaders.load_geojson()
        features = geojson.get("features", [])
        self.assertEqual(len(features), 36)

        for feat in features:
            geom = feat["geometry"]
            polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
            for poly in polys:
                for idx, ring in enumerate(poly):
                    self.assertEqual(ring[0], ring[-1], f"Unclosed ring in {feat['properties'].get('st_nm')}")
                    area = _signed_area(ring)
                    if idx == 0:
                        self.assertLess(
                            area,
                            0.0,
                            f"Exterior ring for {feat['properties'].get('st_nm')} must be CW for Plotly d3-geo",
                        )
                    else:
                        self.assertGreater(
                            area,
                            0.0,
                            f"Interior hole for {feat['properties'].get('st_nm')} must be CCW for Plotly d3-geo",
                        )
                    for lon, lat in ring:
                        self.assertTrue(67.0 <= lon <= 98.5, f"Longitude out of India bounds: {lon}")
                        self.assertTrue(6.0 <= lat <= 38.0, f"Latitude out of India bounds: {lat}")

    def test_state_geo_mapping_matches_geojson_features(self):
        geojson = loaders.load_geojson()
        mapping = loaders.load_state_geo_mapping()
        geo_names = {f["properties"]["st_nm"] for f in geojson["features"]}
        matched = mapping[mapping["matched"]]
        self.assertEqual(set(matched["geojson_name"]), geo_names)

    def test_choropleth_retention_higher_secondary_2025_26_and_dropout_secondary(self):
        geojson = loaders.load_geojson()
        mapping = loaders.load_state_geo_mapping()
        all_geo_names = {f["properties"]["st_nm"] for f in geojson["features"]}

        cases = [
            (
                loaders.filter_data(
                    loaders.load_retention(),
                    years="2025-26",
                    levels="Higher Secondary",
                    genders="Total",
                    social_categories="All Categories",
                    managements="All Managements",
                ),
                "Retention · Higher Secondary · 2025-26",
                True,
            ),
            (
                loaders.filter_data(
                    loaders.load_dropout(),
                    years="2025-26",
                    levels="Secondary",
                    genders="Total",
                    social_categories="All Categories",
                    managements="All Managements",
                ),
                "Dropout · Secondary · 2025-26",
                False,
            ),
        ]

        for df, title, reverse_color in cases:
            with self.subTest(title=title):
                fig = scp._build_choropleth_map(
                    df, geojson, mapping, title, unit_label="%", reverse_color=reverse_color
                )
                self.assertIsNotNone(fig)
                covered = set()
                for trace in fig.data:
                    covered.update(trace.locations)
                self.assertEqual(covered, all_geo_names)

                geo_layout = fig.layout.geo
                self.assertEqual(geo_layout.projection.type, "mercator")
                self.assertEqual(tuple(geo_layout.lonaxis.range), (67.0, 98.5))
                self.assertEqual(tuple(geo_layout.lataxis.range), (6.0, 38.0))

    def test_choropleth_single_state_filter_keeps_full_india_map(self):
        geojson = loaders.load_geojson()
        mapping = loaders.load_state_geo_mapping()
        all_geo_names = {f["properties"]["st_nm"] for f in geojson["features"]}

        df = loaders.filter_data(
            loaders.load_dropout(),
            states="Kerala",
            years="2025-26",
            levels="Secondary",
            genders="Total",
            social_categories="All Categories",
            managements="All Managements",
        )
        fig = scp._build_choropleth_map(
            df, geojson, mapping, "Dropout · Secondary · 2025-26", unit_label="%", reverse_color=False
        )
        self.assertEqual(len(fig.data), 2)
        grey_trace = fig.data[0]
        valid_trace = fig.data[1]
        self.assertEqual(list(valid_trace.locations), ["Kerala"])
        self.assertEqual(len(grey_trace.locations), 35)
        self.assertEqual(set(grey_trace.locations) | set(valid_trace.locations), all_geo_names)


if __name__ == "__main__":
    unittest.main()

