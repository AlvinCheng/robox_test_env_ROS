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

POSE_GRAPH.optimize_every_n_nodes = 20
POSE_GRAPH.global_sampling_ratio = 1.0
POSE_GRAPH.constraint_builder.sampling_ratio = 0.033
POSE_GRAPH.optimization_problem.acceleration_weight = 1e1
POSE_GRAPH.optimization_problem.rotation_weight = 1e1
POSE_GRAPH.constraint_builder.min_score = 0.55
POSE_GRAPH.constraint_builder.global_localization_min_score = 0.60
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.translation_weight = 10
TRAJECTORY_BUILDER_2D.ceres_scan_matcher.rotation_weight = 0.15
TRAJECTORY_BUILDER_2D.submaps.num_range_data = 60
TRAJECTORY_BUILDER_2D.min_range = 0.2
TRAJECTORY_BUILDER_2D.max_range = 30.
TRAJECTORY_BUILDER_2D.voxel_filter_size = 0.05

TRAJECTORY_BUILDER.pure_localization_trimmer = {
  max_submaps_to_keep = 5,
}
TRAJECTORY_BUILDER_2D.use_online_correlative_scan_matching = false

TRAJECTORY_BUILDER_2D.motion_filter = {
  max_time_seconds = 3600.,
  max_distance_meters = 0.05,
  max_angle_radians = math.rad(2.),
}

POSE_GRAPH.constraint_builder.fast_correlative_scan_matcher = {
    linear_search_window = 3.,
    angular_search_window = math.rad(15.),
    branch_and_bound_depth = 7,
  }

POSE_GRAPH.overlapping_submaps_trimmer_2d = {
   fresh_submaps_count = 1,
   min_covered_area = 8.75,
   min_added_submaps_count = 0
}
  
return options
