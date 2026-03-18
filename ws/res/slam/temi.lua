-- Copyright 2016 The Cartographer Authors
--
-- Licensed under the Apache License, Version 2.0 (the "License");
-- you may not use this file except in compliance with the License.
-- You may obtain a copy of the License at
--
--      http://www.apache.org/licenses/LICENSE-2.0
--
-- Unless required by applicable law or agreed to in writing, software
-- distributed under the License is distributed on an "AS IS" BASIS,
-- WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
-- See the License for the specific language governing permissions and
-- limitations under the License.

include "temi_common.lua"

POSE_GRAPH.optimize_every_n_nodes = 25
POSE_GRAPH.global_sampling_ratio = 0.003
POSE_GRAPH.constraint_builder.sampling_ratio = 0.033
POSE_GRAPH.optimization_problem.acceleration_weight = 1e3
POSE_GRAPH.optimization_problem.rotation_weight = 3e5
POSE_GRAPH.constraint_builder.min_score = 0.65
POSE_GRAPH.constraint_builder.global_localization_min_score = 0.70
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.translation_weight = 10.0
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.rotation_weight = 2.5
TRAJECTORY_BUILDER_2D.submaps.num_range_data = 90
TRAJECTORY_BUILDER_2D.use_online_correlative_scan_matching = false
TRAJECTORY_BUILDER_2D.motion_filter = {
   max_time_seconds = 0.5,
   max_distance_meters = 0.2,
   max_angle_radians = math.rad(1.)
}
POSE_GRAPH.constraint_builder.fast_correlative_scan_matcher = {
   linear_search_window = 4.,
   angular_search_window = math.rad(30.),
   branch_and_bound_depth = 7
}
POSE_GRAPH.overlapping_submaps_trimmer_2d = {
   fresh_submaps_count = 2,
   min_covered_area = 3.75,
   min_added_submaps_count = 2
}

return options
