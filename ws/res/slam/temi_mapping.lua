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

options = {
  map_frame = "map",
  resolution = 0.05,
  robot_footprint = 0.2,
  map_publish_period_sec = 5.0,
  nodes_publish_period_sec = 1.0,
  use_trajectory_to_free_cells = true,
  publish_nodes = false,
  client_timeout_sec = 5.0,
  locations_publish_period_sec = 0.5, 
  lookup_transform_timeout_sec = 0.1,
  thresh_max_distance_allowed_to_closest_traj_nodes = 5.8,
  thresh_max_distance_for_relevant_nodes = 5.8,
  traversability_solver_method = "interpolation_relative",
  time_delta_footprint_cleaner = 0.2, -- When activated, currently default is off
  traversability_start_id_viz = 0,
  traversability_end_id_viz = 10000,
  traversability_skip_viz = 10, -- Skip between viz nodes
  debug_node_start_index =  -1,
  debug_node_end_index = -1,
  trajectory_list_subscriber_queue = 6,
  count_legal_until_clean_relevant = 1,
  count_legal_to_perform_clean_new_node = 2
}

return options
