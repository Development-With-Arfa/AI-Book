---
sidebar_position: 3
---

# Chapter 3: Navigation and Path Planning with Isaac

## Overview of Navigation in Robotics

Navigation is the ability of a robot to move intelligently from one location to another while avoiding obstacles and reaching its goal safely. In the context of NVIDIA Isaac, navigation leverages advanced AI algorithms, GPU acceleration, and integration with perception systems to enable robots to operate autonomously in complex environments.

### Navigation Stack Components

A complete navigation system typically includes:

1. **Localization**: Determining the robot's position in the environment
2. **Mapping**: Creating and maintaining representations of the environment
3. **Path Planning**: Computing optimal paths from start to goal
4. **Path Execution**: Following the planned path while avoiding dynamic obstacles
5. **Recovery Behaviors**: Handling navigation failures and replanning

## Isaac ROS Navigation Packages

### Isaac ROS Navigation2 Integration

NVIDIA Isaac provides GPU-accelerated implementations that integrate with Navigation2:

```python
# Example: Isaac ROS Navigation Node
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Odometry, OccupancyGrid
from sensor_msgs.msg import LaserScan, PointCloud2
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
import numpy as np
import tf2_ros
from tf2_ros import TransformException
from scipy.spatial import distance
import math

class IsaacNavigationNode(Node):
    def __init__(self):
        super().__init__('isaac_navigation_node')

        # Initialize TF2 for transforms
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # Setup publishers and subscribers
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.map_sub = self.create_subscription(
            OccupancyGrid, '/map', self.map_callback, 10)

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Navigation action client
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.laser_data = None
        self.map_data = None

        # Navigation parameters
        self.linear_speed = 0.5
        self.angular_speed = 0.5
        self.safety_distance = 0.5
        self.arrival_threshold = 0.2

        # Obstacle avoidance
        self.obstacle_detected = False
        self.avoidance_active = False

        self.get_logger().info('Isaac Navigation Node initialized')

    def odom_callback(self, msg):
        """Update robot pose from odometry"""
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def scan_callback(self, msg):
        """Process laser scan for obstacle detection"""
        self.laser_data = msg

        # Check for obstacles in front of robot
        front_scan = msg.ranges[len(msg.ranges)//2 - 30 : len(msg.ranges)//2 + 30]
        min_distance = min([r for r in front_scan if not math.isinf(r) and not math.isnan(r)], default=float('inf'))

        self.obstacle_detected = min_distance < self.safety_distance

    def map_callback(self, msg):
        """Update map data"""
        self.map_data = msg

    def navigate_to_goal(self, goal_x, goal_y, goal_yaw=0.0):
        """Navigate to a specific goal pose"""
        if not self.nav_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Navigation action server not available')
            return

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()

        goal_msg.pose.pose.position.x = goal_x
        goal_msg.pose.pose.position.y = goal_y
        goal_msg.pose.pose.position.z = 0.0

        # Convert yaw to quaternion
        from scipy.spatial.transform import Rotation as R
        quat = R.from_euler('z', goal_yaw).as_quat()
        goal_msg.pose.pose.orientation.x = quat[0]
        goal_msg.pose.pose.orientation.y = quat[1]
        goal_msg.pose.pose.orientation.z = quat[2]
        goal_msg.pose.pose.orientation.w = quat[3]

        # Send navigation goal
        future = self.nav_client.send_goal_async(goal_msg)
        future.add_done_callback(self.navigation_result_callback)

    def navigation_result_callback(self, future):
        """Handle navigation result"""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Navigation goal rejected')
            return

        self.get_logger().info('Navigation goal accepted')

    def compute_velocity_command(self, target_pose):
        """Compute velocity command to reach target pose"""
        if self.current_pose is None:
            return Twist()

        cmd_vel = Twist()

        # Calculate distance to target
        dx = target_pose.position.x - self.current_pose.position.x
        dy = target_pose.position.y - self.current_pose.position.y
        distance_to_target = math.sqrt(dx**2 + dy**2)

        # Calculate target angle
        target_angle = math.atan2(dy, dx)

        # Get current robot angle
        current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)

        # Calculate angle difference
        angle_diff = target_angle - current_yaw
        angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))  # Normalize to [-pi, pi]

        # Obstacle avoidance
        if self.obstacle_detected and distance_to_target < 2.0:
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = self.angular_speed if angle_diff > 0 else -self.angular_speed
            self.avoidance_active = True
        else:
            # Move toward target
            if distance_to_target > self.arrival_threshold:
                cmd_vel.linear.x = min(self.linear_speed, distance_to_target * 0.5)
                cmd_vel.angular.z = max(-self.angular_speed, min(self.angular_speed, angle_diff * 2.0))
                self.avoidance_active = False
            else:
                # Reached goal
                cmd_vel.linear.x = 0.0
                cmd_vel.angular.z = 0.0

        return cmd_vel

    def get_yaw_from_quaternion(self, quaternion):
        """Extract yaw angle from quaternion"""
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        return math.atan2(siny_cosp, cosy_cosp)

    def simple_navigation_loop(self):
        """Simple navigation to a predefined goal"""
        goal = PoseStamped()
        goal.pose.position.x = 5.0
        goal.pose.position.y = 5.0
        goal.pose.position.z = 0.0

        # Simple control loop
        while rclpy.ok():
            if self.current_pose is not None:
                cmd_vel = self.compute_velocity_command(goal.pose)
                self.cmd_vel_pub.publish(cmd_vel)

            # Sleep to control loop rate
            self.get_clock().sleep_for(rclpy.time.Duration(seconds=0.1))

def main(args=None):
    rclpy.init(args=args)
    navigator = IsaacNavigationNode()

    try:
        # Example: Navigate to a specific goal
        navigator.navigate_to_goal(5.0, 5.0, 0.0)
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        pass
    finally:
        navigator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## GPU-Accelerated Path Planning

### A* Path Planning with GPU Acceleration

```python
# Example: GPU-accelerated A* path planning
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, Path
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from visualization_msgs.msg import MarkerArray
import numpy as np
import heapq
import torch
import torch.nn.functional as F

class GPUPathPlannerNode(Node):
    def __init__(self):
        super().__init__('gpu_path_planner_node')

        # Setup publishers and subscribers
        self.map_sub = self.create_subscription(
            OccupancyGrid, '/map', self.map_callback, 10)
        self.start_sub = self.create_subscription(
            PoseWithCovarianceStamped, '/initialpose', self.start_callback, 10)
        self.goal_sub = self.create_subscription(
            PoseStamped, '/move_base_simple/goal', self.goal_callback, 10)

        self.path_pub = self.create_publisher(Path, '/plan', 10)
        self.path_marker_pub = self.create_publisher(MarkerArray, '/path_markers', 10)

        # Initialize GPU
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.get_logger().info(f'Using device: {self.device}')

        # Map data
        self.map_data = None
        self.map_width = 0
        self.map_height = 0
        self.map_resolution = 0.0
        self.map_origin = None

        # Start and goal poses
        self.start_pose = None
        self.goal_pose = None

        self.get_logger().info('GPU Path Planner Node initialized')

    def map_callback(self, msg):
        """Process occupancy grid map"""
        self.map_data = np.array(msg.data).reshape(msg.info.height, msg.info.width)
        self.map_width = msg.info.width
        self.map_height = msg.info.height
        self.map_resolution = msg.info.resolution
        self.map_origin = (msg.info.origin.position.x, msg.info.origin.position.y)

    def start_callback(self, msg):
        """Update start pose"""
        self.start_pose = msg.pose.pose

    def goal_callback(self, msg):
        """Update goal pose and plan path"""
        self.goal_pose = msg.pose
        if self.map_data is not None and self.start_pose is not None:
            self.plan_path()

    def plan_path(self):
        """Plan path using GPU-accelerated A* algorithm"""
        if self.map_data is None:
            self.get_logger().warn('Map not available for path planning')
            return

        # Convert poses to map coordinates
        start_map = self.world_to_map(
            self.start_pose.position.x,
            self.start_pose.position.y
        )
        goal_map = self.world_to_map(
            self.goal_pose.pose.position.x,
            self.goal_pose.pose.position.y
        )

        # Run A* path planning
        path = self.a_star_gpu(start_map, goal_map)

        if path:
            # Convert path back to world coordinates
            world_path = self.map_path_to_world(path)
            self.publish_path(world_path)
        else:
            self.get_logger().warn('No path found to goal')

    def world_to_map(self, x, y):
        """Convert world coordinates to map indices"""
        if self.map_origin is None:
            return (0, 0)

        map_x = int((x - self.map_origin[0]) / self.map_resolution)
        map_y = int((y - self.map_origin[1]) / self.map_resolution)

        # Clamp to map bounds
        map_x = max(0, min(self.map_width - 1, map_x))
        map_y = max(0, min(self.map_height - 1, map_y))

        return (map_x, map_y)

    def map_to_world(self, map_x, map_y):
        """Convert map indices to world coordinates"""
        if self.map_origin is None:
            return (0.0, 0.0)

        world_x = map_x * self.map_resolution + self.map_origin[0] + self.map_resolution / 2
        world_y = map_y * self.map_resolution + self.map_origin[1] + self.map_resolution / 2

        return (world_x, world_y)

    def a_star_gpu(self, start, goal):
        """GPU-accelerated A* path planning algorithm"""
        # Convert map data to tensor
        map_tensor = torch.from_numpy(self.map_data.astype(np.float32)).to(self.device)

        # Define possible movements (8-directional)
        movements = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        # Cost multipliers for diagonal movement
        move_costs = [
            1.414, 1.0, 1.414,  # Diagonal, straight, diagonal
            1.0,          1.0,   # Straight, straight
            1.414, 1.0, 1.414   # Diagonal, straight, diagonal
        ]

        # Initialize open and closed sets
        open_set = [(0, start[0], start[1])]  # (f_score, x, y)
        heapq.heapify(open_set)

        # Initialize scores
        g_score = np.full((self.map_height, self.map_width), float('inf'))
        g_score[start[1], start[0]] = 0

        # Initialize came_from for path reconstruction
        came_from = {}

        # Convert to PyTorch tensors for GPU operations where beneficial
        start_tensor = torch.tensor(start, device=self.device)
        goal_tensor = torch.tensor(goal, device=self.device)

        while open_set:
            current_f, current_x, current_y = heapq.heappop(open_set)

            # Check if we reached the goal
            if (current_x, current_y) == goal:
                return self.reconstruct_path(came_from, start, goal)

            # Explore neighbors
            for i, (dx, dy) in enumerate(movements):
                neighbor_x, neighbor_y = current_x + dx, current_y + dy

                # Check bounds
                if (0 <= neighbor_x < self.map_width and
                    0 <= neighbor_y < self.map_height):

                    # Check if cell is free (0 = free, 100 = occupied)
                    if map_tensor[neighbor_y, neighbor_x] < 50:  # Threshold for free space
                        tentative_g = g_score[current_y, current_x] + move_costs[i]

                        if tentative_g < g_score[neighbor_y, neighbor_x]:
                            # This path to neighbor is better than any previous one
                            came_from[(neighbor_x, neighbor_y)] = (current_x, current_y)
                            g_score[neighbor_y, neighbor_x] = tentative_g

                            # Calculate heuristic (Euclidean distance to goal)
                            h = np.sqrt((neighbor_x - goal[0])**2 + (neighbor_y - goal[1])**2)
                            f = tentative_g + h

                            heapq.heappush(open_set, (f, neighbor_x, neighbor_y))

        return None  # No path found

    def reconstruct_path(self, came_from, start, goal):
        """Reconstruct path from came_from dictionary"""
        path = [goal]
        current = goal

        while current != start:
            if current not in came_from:
                return None  # No path found
            current = came_from[current]
            path.append(current)

        path.reverse()
        return path

    def map_path_to_world(self, map_path):
        """Convert map path to world coordinates"""
        if not map_path:
            return []

        world_path = Path()
        world_path.header.frame_id = 'map'

        for map_x, map_y in map_path:
            world_x, world_y = self.map_to_world(map_x, map_y)

            pose_stamped = PoseStamped()
            pose_stamped.header.frame_id = 'map'
            pose_stamped.pose.position.x = world_x
            pose_stamped.pose.position.y = world_y
            pose_stamped.pose.position.z = 0.0
            pose_stamped.pose.orientation.w = 1.0

            world_path.poses.append(pose_stamped)

        return world_path

    def publish_path(self, path):
        """Publish planned path"""
        path.header.stamp = self.get_clock().now().to_msg()
        self.path_pub.publish(path)

def main(args=None):
    rclpy.init(args=args)
    planner = GPUPathPlannerNode()

    try:
        rclpy.spin(planner)
    except KeyboardInterrupt:
        pass
    finally:
        planner.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Isaac Sim Navigation Training

### Reinforcement Learning for Navigation

```python
# Example: Isaac Sim RL navigation training
import omni
from omni.isaac.kit import SimulationApp
from omni.isaac.core import World
from omni.isaac.core.robots import Robot
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.core.utils.nucleus import get_assets_root_path
from omni.isaac.core.utils.prims import create_prim
from omni.isaac.range_sensor import _range_sensor
from pxr import Gf, UsdGeom
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical

# Initialize simulation app
config = {
    "headless": False,
    "rendering_dt": 1.0/60.0,
    "physics_dt": 1.0/60.0
}
simulation_app = SimulationApp(config)

class NavigationPolicyNetwork(nn.Module):
    def __init__(self, state_size=24, action_size=5):
        super(NavigationPolicyNetwork, self).__init__()

        self.fc1 = nn.Linear(state_size, 128)
        self.fc2 = nn.Linear(128, 128)
        self.fc3 = nn.Linear(128, 64)

        # Actor (policy) network
        self.actor = nn.Linear(64, action_size)

        # Critic (value) network
        self.critic = nn.Linear(64, 1)

    def forward(self, state):
        x = torch.relu(self.fc1(state))
        x = torch.relu(self.fc2(x))
        x = torch.relu(self.fc3(x))

        action_probs = torch.softmax(self.actor(x), dim=-1)
        state_value = self.critic(x)

        return action_probs, state_value

class IsaacNavigationEnvironment:
    def __init__(self):
        self.world = World(stage_units_in_meters=1.0)
        self.robot = None
        self.target = None
        self.obstacles = []
        self.policy_network = NavigationPolicyNetwork().cuda()
        self.optimizer = optim.Adam(self.policy_network.parameters(), lr=0.001)

        self.max_steps = 500
        self.current_step = 0
        self.episode_count = 0

    def setup_environment(self):
        """Setup the navigation environment"""
        # Add ground plane
        self.world.scene.add_default_ground_plane()

        # Get assets root path
        assets_root_path = get_assets_root_path()

        # Add robot
        robot_path = assets_root_path + "/Isaac/Robots/Carter/carter_instanceable.usd"
        self.robot = self.world.scene.add(
            Robot(
                prim_path="/World/Robot",
                name="carter_robot",
                usd_path=robot_path,
                position=np.array([0.0, 0.0, 0.1]),
                orientation=np.array([1.0, 0.0, 0.0, 0.0])
            )
        )

        # Add target
        from omni.isaac.core.objects import VisualCuboid as XBox
        from omni.isaac.core.objects import DynamicCuboid as FixedCuboid

        self.target = self.world.scene.add(
            XBox(
                prim_path="/World/Target",
                name="navigation_target",
                position=np.array([5.0, 5.0, 0.1]),
                size=0.2,
                color=np.array([0.0, 1.0, 0.0])
            )
        )

        # Add obstacles
        self.add_random_obstacles(5)

    def add_random_obstacles(self, num_obstacles=5):
        """Add random obstacles to the environment"""
        for i in range(num_obstacles):
            x = np.random.uniform(-3, 3)
            y = np.random.uniform(-3, 3)

            # Avoid placing obstacles too close to start or target
            if np.sqrt(x**2 + y**2) < 1.0 or np.sqrt((x-5)**2 + (y-5)**2) < 1.0:
                continue

            obstacle = self.world.scene.add(
                FixedCuboid(
                    prim_path=f"/World/Obstacle_{i}",
                    name=f"obstacle_{i}",
                    position=np.array([x, y, 0.25]),
                    size=0.5,
                    color=np.array([1.0, 0.0, 0.0])
                )
            )
            self.obstacles.append(obstacle)

    def get_state(self):
        """Get current state for the navigation agent"""
        # Get robot pose
        robot_pos, robot_orn = self.robot.get_world_poses()
        robot_pos = robot_pos[0].cpu().numpy()
        robot_orn = robot_orn[0].cpu().numpy()

        # Get target position
        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Calculate relative position
        rel_pos = target_pos[:2] - robot_pos[:2]

        # Get robot's linear and angular velocities
        lin_vel, ang_vel = self.robot.get_measured_joint_states()

        # Get laser scan simulation (simulated LIDAR)
        # In a real implementation, you would use Isaac's range sensor
        laser_scan = self.simulate_laser_scan(robot_pos, robot_orn)

        # Combine all state information
        state = np.concatenate([
            rel_pos,  # 2: relative target position
            [lin_vel[0], ang_vel[2]],  # 2: linear and angular velocities
            laser_scan  # 20: simulated laser scan
        ])

        return state.astype(np.float32)

    def simulate_laser_scan(self, robot_pos, robot_orn):
        """Simulate 20-beam laser scan"""
        # This is a simplified simulation
        # In reality, you would use Isaac's range sensor API
        angles = np.linspace(-np.pi/2, np.pi/2, 20)
        scan_data = []

        for angle in angles:
            # Calculate direction in world frame
            world_angle = angle + self.get_yaw_from_quaternion(robot_orn)
            direction = np.array([np.cos(world_angle), np.sin(world_angle)])

            # Check for obstacles in this direction (simplified)
            distance = 3.0  # Max range

            # In a real implementation, raycast to detect obstacles
            scan_data.append(min(distance, 3.0))

        return np.array(scan_data)

    def get_yaw_from_quaternion(self, quat):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (quat[3] * quat[2] + quat[0] * quat[1])
        cosy_cosp = 1 - 2 * (quat[1] * quat[1] + quat[2] * quat[2])
        return np.arctan2(siny_cosp, cosy_cosp)

    def take_action(self, action):
        """Execute action in the environment"""
        # Action space: [0: stop, 1: forward, 2: turn left, 3: turn right, 4: backward]
        linear_vel = 0.0
        angular_vel = 0.0

        if action == 1:  # Forward
            linear_vel = 1.0
        elif action == 2:  # Turn left
            angular_vel = 1.0
        elif action == 3:  # Turn right
            angular_vel = -1.0
        elif action == 4:  # Backward
            linear_vel = -0.5

        # Convert to wheel velocities for differential drive
        left_vel = linear_vel - angular_vel * 0.25  # 0.25 is approximate wheelbase/2
        right_vel = linear_vel + angular_vel * 0.25

        # Apply velocities to robot (this is simplified)
        # In reality, you would set joint velocities
        pass

    def compute_reward(self, state, action, next_state):
        """Compute reward for the action"""
        robot_pos, _ = self.robot.get_world_poses()
        robot_pos = robot_pos[0].cpu().numpy()

        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Distance to target
        dist_to_target = np.linalg.norm(robot_pos[:2] - target_pos[:2])

        # Reward based on distance reduction
        reward = -dist_to_target * 0.1  # Negative reward for distance

        # Bonus for getting closer to target
        if dist_to_target < 0.5:
            reward += 10.0  # Reached target

        # Penalty for collision (simplified check)
        if dist_to_target > 10.0:  # Went too far from target
            reward -= 5.0

        return reward

    def is_done(self):
        """Check if episode is done"""
        robot_pos, _ = self.robot.get_world_poses()
        robot_pos = robot_pos[0].cpu().numpy()

        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Check if reached target
        dist_to_target = np.linalg.norm(robot_pos[:2] - target_pos[:2])
        reached_target = dist_to_target < 0.5

        # Check if exceeded max steps
        max_steps_exceeded = self.current_step >= self.max_steps

        return reached_target or max_steps_exceeded

    def reset_environment(self):
        """Reset the environment to initial state"""
        self.current_step = 0

        # Randomize robot start position (avoiding target area)
        while True:
            start_x = np.random.uniform(-4, 4)
            start_y = np.random.uniform(-4, 4)
            target_pos, _ = self.target.get_world_poses()
            target_pos = target_pos[0].cpu().numpy()
            dist_to_target = np.sqrt((start_x - target_pos[0])**2 + (start_y - target_pos[1])**2)

            if dist_to_target > 2.0:  # At least 2m from target
                self.robot.set_world_poses(
                    positions=np.array([[start_x, start_y, 0.1]]),
                    orientations=np.array([[1.0, 0.0, 0.0, 0.0]])
                )
                break

        self.episode_count += 1

    def train_episode(self):
        """Run one training episode"""
        self.reset_environment()
        self.world.reset()

        states = []
        actions = []
        rewards = []
        log_probs = []
        state_values = []

        done = False
        total_reward = 0

        while not done and self.current_step < self.max_steps:
            # Get current state
            state = self.get_state()
            state_tensor = torch.FloatTensor(state).unsqueeze(0).cuda()

            # Get action probabilities and state value from policy
            action_probs, state_value = self.policy_network(state_tensor)

            # Sample action from the distribution
            dist = Categorical(action_probs)
            action = dist.sample()
            log_prob = dist.log_prob(action)

            # Store for training
            states.append(state)
            actions.append(action.item())
            log_probs.append(log_prob)
            state_values.append(state_value)

            # Execute action
            self.take_action(action.item())

            # Step simulation
            self.world.step(render=True)
            self.current_step += 1

            # Get next state and compute reward
            next_state = self.get_state()
            reward = self.compute_reward(state, action.item(), next_state)
            rewards.append(reward)
            total_reward += reward

            # Check if done
            done = self.is_done()

        # Convert to tensors for training
        states = torch.FloatTensor(states).cuda()
        actions = torch.LongTensor(actions).cuda()
        rewards = torch.FloatTensor(rewards).cuda()
        log_probs = torch.stack(log_probs).squeeze().cuda()
        state_values = torch.stack(state_values).squeeze().cuda()

        # Compute discounted rewards
        discounted_rewards = []
        running_add = 0
        for reward in reversed(rewards):
            running_add = reward + 0.99 * running_add  # gamma = 0.99
            discounted_rewards.insert(0, running_add)

        discounted_rewards = torch.FloatTensor(discounted_rewards).cuda()
        discounted_rewards = (discounted_rewards - discounted_rewards.mean()) / (discounted_rewards.std() + 1e-5)

        # Compute loss
        advantage = discounted_rewards - state_values
        actor_loss = -(log_probs * advantage.detach()).mean()
        critic_loss = advantage.pow(2).mean()
        total_loss = actor_loss + 0.5 * critic_loss

        # Update policy
        self.optimizer.zero_grad()
        total_loss.backward()
        self.optimizer.step()

        return total_reward

def run_navigation_training():
    """Run the navigation training loop"""
    env = IsaacNavigationEnvironment()
    env.setup_environment()

    try:
        for episode in range(1000):  # Train for 1000 episodes
            total_reward = env.train_episode()

            if episode % 50 == 0:
                print(f"Episode {episode}, Total Reward: {total_reward:.2f}")

            if episode % 200 == 0 and episode > 0:
                # Save model checkpoint
                torch.save(env.policy_network.state_dict(), f"navigation_model_{episode}.pth")

    finally:
        simulation_app.close()

if __name__ == "__main__":
    run_navigation_training()
```

## Advanced Navigation Algorithms

### Dynamic Window Approach (DWA) with Isaac

```python
# Example: Dynamic Window Approach for local navigation
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
import numpy as np
import math
from collections import deque

class DWANavigatorNode(Node):
    def __init__(self):
        super().__init__('dwa_navigator_node')

        # Setup publishers and subscribers
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.goal_sub = self.create_subscription(
            PoseStamped, '/move_base_simple/goal', self.goal_callback, 10)

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.laser_data = None
        self.current_goal = None

        # DWA parameters
        self.dt = 0.1  # Time step
        self.predict_time = 1.5  # Prediction horizon
        self.to_goal_cost_gain = 0.15
        self.speed_cost_gain = 1.0
        self.obstacle_cost_gain = 1.0

        # Robot constraints
        self.max_speed = 0.5  # Max linear speed
        self.min_speed = -0.2  # Min linear speed (backward allowed)
        self.max_yaw_rate = 40.0 * math.pi / 180.0  # Max angular speed (rad/s)
        self.max_accel = 0.5  # Max linear acceleration
        self.max_delta_yaw_rate = 40.0 * math.pi / 180.0  # Max angular acceleration

        # Obstacle information
        self.obstacle_list = []
        self.obstacle_radius = 0.2

        self.get_logger().info('DWA Navigator Node initialized')

    def odom_callback(self, msg):
        """Update robot state from odometry"""
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def scan_callback(self, msg):
        """Process laser scan data to detect obstacles"""
        self.laser_data = msg

        # Convert laser scan to obstacle points
        self.obstacle_list = []
        for i, range_val in enumerate(msg.ranges):
            if not math.isinf(range_val) and not math.isnan(range_val):
                if range_val < msg.range_max:
                    angle = msg.angle_min + i * msg.angle_increment
                    x = range_val * math.cos(angle)
                    y = range_val * math.sin(angle)
                    self.obstacle_list.append([x, y])

    def goal_callback(self, msg):
        """Update goal pose"""
        self.current_goal = msg.pose

    def dwa_control(self, goal):
        """Dynamic Window Approach for trajectory generation"""
        if self.current_pose is None or self.current_twist is None:
            return Twist()

        # Get current state
        state = [
            self.current_pose.position.x,
            self.current_pose.position.y,
            self.get_yaw_from_quaternion(self.current_pose.orientation),
            self.current_twist.linear.x,
            self.current_twist.angular.z
        ]

        # Get dynamic window
        u_d = self.calc_dynamic_window()

        # Evaluate trajectories
        traj = self.calc_trajectory(state, u_d)

        # Calculate evaluation function values
        goal_score = self.to_goal_cost(traj, goal)
        speed_score = self.speed_cost(traj)
        obstacle_score = self.obstacle_cost(traj)

        # Combine scores
        final_score = (self.to_goal_cost_gain * goal_score +
                      self.speed_cost_gain * speed_score +
                      self.obstacle_cost_gain * obstacle_score)

        # Find best trajectory
        best_traj_idx = np.argmin(final_score)
        best_u = u_d[:, best_traj_idx]

        cmd_vel = Twist()
        cmd_vel.linear.x = best_u[0]
        cmd_vel.angular.z = best_u[1]

        return cmd_vel

    def calc_dynamic_window(self):
        """Calculate dynamic window"""
        if self.current_twist is None:
            return np.array([[0.0], [0.0]])

        # Dynamic window from motion model
        vs = np.array([
            [self.min_speed, self.max_speed],
            [-self.max_yaw_rate, self.max_yaw_rate]
        ])

        # Dynamic window from kinematic constraints
        vd = np.array([
            [self.current_twist.linear.x - self.max_accel * self.dt,
             self.current_twist.linear.x + self.max_accel * self.dt],
            [self.current_twist.angular.z - self.max_delta_yaw_rate * self.dt,
             self.current_twist.angular.z + self.max_delta_yaw_rate * self.dt]
        ])

        # The final dynamic window is the intersection of vs and vd
        dw = np.array([
            [max(vs[0, 0], vd[0, 0]), min(vs[0, 1], vd[0, 1])],
            [max(vs[1, 0], vd[1, 0]), min(vs[1, 1], vd[1, 1])]
        ])

        # Generate velocity samples
        v_samples = np.linspace(dw[0, 0], dw[0, 1], 10)
        w_samples = np.linspace(dw[1, 0], dw[1, 1], 10)

        # Create all combinations
        v_grid, w_grid = np.meshgrid(v_samples, w_samples)
        u_d = np.vstack([v_grid.flatten(), w_grid.flatten()])

        return u_d

    def calc_trajectory(self, state, u_d):
        """Calculate trajectories for each velocity command"""
        n_traj = u_d.shape[1]
        traj = np.zeros((n_traj, 5, int(self.predict_time / self.dt) + 1))

        for i in range(n_traj):
            traj[i, :, 0] = state  # Initial state

            for t in range(1, traj.shape[2]):
                traj[i, 0, t] = (traj[i, 0, t-1] +
                                traj[i, 3, t-1] * math.cos(traj[i, 2, t-1]) * self.dt)
                traj[i, 1, t] = (traj[i, 1, t-1] +
                                traj[i, 3, t-1] * math.sin(traj[i, 2, t-1]) * self.dt)
                traj[i, 2, t] = traj[i, 2, t-1] + traj[i, 4, t-1] * self.dt
                traj[i, 3, t] = traj[i, 3, t-1] + u_d[0, i] * self.dt
                traj[i, 4, t] = traj[i, 4, t-1] + u_d[1, i] * self.dt

        return traj

    def to_goal_cost(self, traj, goal):
        """Calculate cost to goal"""
        if goal is None:
            return np.zeros(traj.shape[0])

        goal_x = goal.position.x
        goal_y = goal.position.y

        # Calculate distance to goal for the last point of each trajectory
        dx = goal_x - traj[:, 0, -1]
        dy = goal_y - traj[:, 1, -1]
        error = np.sqrt(dx**2 + dy**2)

        return error

    def speed_cost(self, traj):
        """Calculate speed cost (prefer higher speeds)"""
        # Take the speed of the last point of each trajectory
        speeds = np.abs(traj[:, 3, -1])
        max_speed = self.max_speed
        return max_speed - speeds

    def obstacle_cost(self, traj):
        """Calculate obstacle cost"""
        if len(self.obstacle_list) == 0:
            return np.zeros(traj.shape[0])

        cost = np.zeros(traj.shape[0])
        robot_radius = 0.2

        for i in range(traj.shape[0]):
            min_dist = float('inf')
            for t in range(traj.shape[2]):
                x = traj[i, 0, t]
                y = traj[i, 1, t]

                for obs in self.obstacle_list:
                    dx = x - obs[0]
                    dy = y - obs[1]
                    dist = math.sqrt(dx**2 + dy**2)

                    if dist <= robot_radius + self.obstacle_radius:
                        return float('inf')  # Collision

                    min_dist = min(min_dist, dist)

            if min_dist < float('inf'):
                cost[i] = 1.0 / min_dist  # Lower distance = higher cost

        return cost

    def get_yaw_from_quaternion(self, quaternion):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        return math.atan2(siny_cosp, cosy_cosp)

    def navigation_loop(self):
        """Main navigation loop"""
        while rclpy.ok():
            if self.current_goal is not None:
                cmd_vel = self.dwa_control(self.current_goal)
                self.cmd_vel_pub.publish(cmd_vel)

            # Sleep for a short time
            self.get_clock().sleep_for(rclpy.time.Duration(seconds=0.1))

def main(args=None):
    rclpy.init(args=args)
    navigator = DWANavigatorNode()

    try:
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        pass
    finally:
        navigator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Multi-Robot Navigation

### Isaac Multi-Robot Coordination

```python
# Example: Multi-robot navigation with collision avoidance
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped, PoseWithCovarianceStamped
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from std_msgs.msg import String
import numpy as np
import math
from collections import defaultdict

class MultiRobotNavigatorNode(Node):
    def __init__(self):
        super().__init__('multi_robot_navigator_node')

        # Robot ID (should be set differently for each robot)
        self.robot_id = self.declare_parameter('robot_id', 1).value

        # Setup publishers and subscribers for this robot
        self.odom_sub = self.create_subscription(
            Odometry, f'/robot_{self.robot_id}/odom', self.odom_callback, 10)
        self.scan_sub = self.create_subscription(
            LaserScan, f'/robot_{self.robot_id}/scan', self.scan_callback, 10)
        self.goal_sub = self.create_subscription(
            PoseStamped, f'/robot_{self.robot_id}/goal', self.goal_callback, 10)

        # Publisher for this robot's commands
        self.cmd_vel_pub = self.create_publisher(
            Twist, f'/robot_{self.robot_id}/cmd_vel', 10)

        # Multi-robot communication
        self.robot_states_sub = self.create_subscription(
            String, '/robot_states', self.robot_states_callback, 10)
        self.robot_states_pub = self.create_publisher(
            String, '/robot_states', 10)

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.laser_data = None
        self.current_goal = None

        # Other robots' states
        self.other_robots = defaultdict(lambda: {'pose': None, 'velocity': None})

        # Navigation parameters
        self.safe_distance = 1.0
        self.communication_range = 5.0

        # Timer for state broadcasting
        self.state_timer = self.create_timer(0.1, self.broadcast_state)

        self.get_logger().info(f'Multi-Robot Navigator Node initialized for robot {self.robot_id}')

    def odom_callback(self, msg):
        """Update robot state from odometry"""
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.laser_data = msg

    def goal_callback(self, msg):
        """Update goal pose"""
        self.current_goal = msg.pose

    def robot_states_callback(self, msg):
        """Receive states from other robots"""
        try:
            # Parse robot states from JSON string
            import json
            states = json.loads(msg.data)

            for robot_id, state_data in states.items():
                if int(robot_id) != self.robot_id:
                    self.other_robots[robot_id] = {
                        'pose': self.dict_to_pose(state_data['pose']),
                        'velocity': state_data['velocity']
                    }
        except Exception as e:
            self.get_logger().error(f'Error parsing robot states: {e}')

    def broadcast_state(self):
        """Broadcast current robot state to other robots"""
        if self.current_pose is None:
            return

        import json

        state_data = {
            'pose': self.pose_to_dict(self.current_pose),
            'velocity': {
                'linear': {'x': self.current_twist.linear.x if self.current_twist else 0.0},
                'angular': {'z': self.current_twist.angular.z if self.current_twist else 0.0}
            }
        }

        all_states = {str(self.robot_id): state_data}
        msg = String()
        msg.data = json.dumps(all_states)
        self.robot_states_pub.publish(msg)

    def pose_to_dict(self, pose):
        """Convert pose to dictionary for JSON serialization"""
        return {
            'position': {
                'x': pose.position.x,
                'y': pose.position.y,
                'z': pose.position.z
            },
            'orientation': {
                'x': pose.orientation.x,
                'y': pose.orientation.y,
                'z': pose.orientation.z,
                'w': pose.orientation.w
            }
        }

    def dict_to_pose(self, pose_dict):
        """Convert dictionary back to pose"""
        from geometry_msgs.msg import Pose
        pose = Pose()
        pose.position.x = pose_dict['position']['x']
        pose.position.y = pose_dict['position']['y']
        pose.position.z = pose_dict['position']['z']
        pose.orientation.x = pose_dict['orientation']['x']
        pose.orientation.y = pose_dict['orientation']['y']
        pose.orientation.z = pose_dict['orientation']['z']
        pose.orientation.w = pose_dict['orientation']['w']
        return pose

    def compute_collision_free_velocity(self):
        """Compute velocity command avoiding collisions with other robots"""
        if self.current_pose is None or self.current_goal is None:
            return Twist()

        cmd_vel = Twist()

        # Calculate desired velocity toward goal
        dx = self.current_goal.position.x - self.current_pose.position.x
        dy = self.current_goal.position.y - self.current_pose.position.y
        distance_to_goal = math.sqrt(dx**2 + dy**2)

        if distance_to_goal > 0.2:  # Not at goal
            # Normalize direction vector
            desired_vx = dx / distance_to_goal * 0.5  # Scale to desired speed
            desired_vy = dy / distance_to_goal * 0.5

            # Check for collisions with other robots
            safe = True
            for robot_id, robot_state in self.other_robots.items():
                if robot_state['pose'] is not None:
                    other_x = robot_state['pose'].position.x
                    other_y = robot_state['pose'].position.y
                    current_x = self.current_pose.position.x
                    current_y = self.current_pose.position.y

                    dist_to_other = math.sqrt((current_x - other_x)**2 + (current_y - other_y)**2)

                    if dist_to_other < self.safe_distance:
                        safe = False
                        # Compute avoidance direction
                        avoid_dx = current_x - other_x
                        avoid_dy = current_y - other_y
                        avoid_norm = math.sqrt(avoid_dx**2 + avoid_dy**2)

                        if avoid_norm > 0:
                            avoid_dx /= avoid_norm
                            avoid_dy /= avoid_norm

                            # Apply avoidance force
                            desired_vx = avoid_dx * 0.3
                            desired_vy = avoid_dy * 0.3
                        break

            cmd_vel.linear.x = math.sqrt(desired_vx**2 + desired_vy**2)
            cmd_vel.angular.z = math.atan2(desired_vy, desired_vx)
        else:
            # At goal, stop
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.0

        return cmd_vel

    def navigation_loop(self):
        """Main navigation loop"""
        while rclpy.ok():
            cmd_vel = self.compute_collision_free_velocity()
            if cmd_vel is not None:
                self.cmd_vel_pub.publish(cmd_vel)

            # Sleep for a short time
            self.get_clock().sleep_for(rclpy.time.Duration(seconds=0.1))

def main(args=None):
    rclpy.init(args=args)
    navigator = MultiRobotNavigatorNode()

    try:
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        pass
    finally:
        navigator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Navigation Performance Optimization

### GPU-Accelerated Costmap Generation

```python
# Example: GPU-accelerated costmap generation
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, MapMetaData
from sensor_msgs.msg import PointCloud2, LaserScan
from geometry_msgs.msg import PointStamped
import numpy as np
import torch
import torch.nn.functional as F
from scipy.ndimage import distance_transform_edt
import struct

class GPUCostmapNode(Node):
    def __init__(self):
        super().__init__('gpu_costmap_node')

        # Setup publishers and subscribers
        self.map_sub = self.create_subscription(
            OccupancyGrid, '/map', self.map_callback, 10)
        self.laser_sub = self.create_subscription(
            LaserScan, '/scan', self.laser_callback, 10)
        self.pc_sub = self.create_subscription(
            PointCloud2, '/camera/depth/color/points', self.pointcloud_callback, 10)

        self.costmap_pub = self.create_publisher(OccupancyGrid, '/global_costmap/costmap', 10)
        self.local_costmap_pub = self.create_publisher(OccupancyGrid, '/local_costmap/costmap', 10)

        # Initialize GPU
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.get_logger().info(f'Using device: {self.device}')

        # Costmap parameters
        self.map_width = 0
        self.map_height = 0
        self.map_resolution = 0.05
        self.map_origin = [0, 0, 0]
        self.robot_radius = 0.3  # Robot radius in meters

        # Initialize costmap
        self.global_costmap = None
        self.local_costmap = None

        # Obstacle inflation kernel
        self.inflation_kernel = self.create_inflation_kernel(5)

        self.get_logger().info('GPU Costmap Node initialized')

    def create_inflation_kernel(self, radius):
        """Create inflation kernel for obstacle expansion"""
        size = 2 * radius + 1
        kernel = np.zeros((size, size))

        center = radius
        for i in range(size):
            for j in range(size):
                dist = np.sqrt((i - center)**2 + (j - center)**2)
                if dist <= radius:
                    kernel[i, j] = 1.0 - (dist / radius)

        return torch.from_numpy(kernel).float().to(self.device)

    def map_callback(self, msg):
        """Process static map"""
        self.map_width = msg.info.width
        self.map_height = msg.info.height
        self.map_resolution = msg.info.resolution
        self.map_origin = [
            msg.info.origin.position.x,
            msg.info.origin.position.y,
            msg.info.origin.position.z
        ]

        # Convert map data to tensor
        map_array = np.array(msg.data).reshape(self.map_height, self.map_width)
        self.global_costmap = torch.from_numpy(map_array).float().to(self.device)

    def laser_callback(self, msg):
        """Process laser scan for local costmap"""
        if self.global_costmap is None:
            return

        # Create local costmap based on laser data
        ranges = np.array(msg.ranges)
        angles = np.linspace(msg.angle_min, msg.angle_max, len(ranges))

        # Convert to occupancy grid format
        local_map = torch.zeros((100, 100), device=self.device)  # 100x100 grid for local area

        # Convert laser points to grid coordinates
        robot_x, robot_y = 50, 50  # Robot at center of local map

        for i, range_val in enumerate(ranges):
            if not math.isinf(range_val) and not math.isnan(range_val):
                if range_val < msg.range_max:
                    angle = angles[i]
                    x = robot_x + int(range_val * math.cos(angle) / self.map_resolution)
                    y = robot_y + int(range_val * math.sin(angle) / self.map_resolution)

                    # Check bounds
                    if 0 <= x < 100 and 0 <= y < 100:
                        local_map[y, x] = 100  # Mark as occupied

        # Apply inflation to local map
        inflated_local = self.inflate_obstacles_gpu(local_map)

        # Publish local costmap
        self.publish_costmap(inflated_local, self.local_costmap_pub)

    def inflate_obstacles_gpu(self, costmap):
        """GPU-accelerated obstacle inflation"""
        # Apply 2D convolution with inflation kernel
        # Add batch and channel dimensions for conv2d
        costmap_expanded = costmap.unsqueeze(0).unsqueeze(0)  # [1, 1, H, W]
        kernel_expanded = self.inflation_kernel.unsqueeze(0).unsqueeze(0)  # [1, 1, kH, kW]

        # Perform convolution
        inflated = F.conv2d(
            costmap_expanded,
            kernel_expanded,
            padding=self.inflation_kernel.shape[0]//2
        )

        # Squeeze back to [H, W] and clamp values
        inflated = torch.squeeze(inflated, dim=0)
        inflated = torch.squeeze(inflated, dim=0)
        inflated = torch.clamp(inflated, 0, 100)

        return inflated

    def pointcloud_callback(self, msg):
        """Process point cloud for costmap updates"""
        # Convert point cloud to occupancy grid
        # This is a simplified implementation
        pass

    def publish_costmap(self, costmap_tensor, publisher):
        """Publish costmap as OccupancyGrid message"""
        msg = OccupancyGrid()

        # Set header
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'

        # Set metadata
        msg.info.resolution = self.map_resolution
        msg.info.width = costmap_tensor.shape[1]
        msg.info.height = costmap_tensor.shape[0]
        msg.info.origin.position.x = self.map_origin[0] - (costmap_tensor.shape[1] * self.map_resolution) / 2
        msg.info.origin.position.y = self.map_origin[1] - (costmap_tensor.shape[0] * self.map_resolution) / 2
        msg.info.origin.position.z = self.map_origin[2]
        msg.info.origin.orientation.w = 1.0

        # Convert tensor to list for data field
        costmap_cpu = costmap_tensor.cpu().numpy().flatten()
        msg.data = [int(x) for x in costmap_cpu]

        publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    costmap_node = GPUCostmapNode()

    try:
        rclpy.spin(costmap_node)
    except KeyboardInterrupt:
        pass
    finally:
        costmap_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Navigation Safety and Recovery

### Safe Navigation with Recovery Behaviors

```python
# Example: Safe navigation with recovery behaviors
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry, Path
from std_msgs.msg import Bool
import numpy as np
import math
from enum import Enum

class NavigationState(Enum):
    IDLE = 0
    PLANNING = 1
    EXECUTING = 2
    OBSTACLE_AVOIDANCE = 3
    RECOVERY = 4
    GOAL_REACHED = 5

class SafeNavigationNode(Node):
    def __init__(self):
        super().__init__('safe_navigation_node')

        # Setup publishers and subscribers
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.goal_sub = self.create_subscription(PoseStamped, '/move_base_simple/goal', self.goal_callback, 10)
        self.path_sub = self.create_subscription(Path, '/plan', self.path_callback, 10)

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.recovery_pub = self.create_publisher(Bool, '/recovery_active', 10)

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.laser_data = None
        self.current_goal = None
        self.current_path = []

        # Navigation state
        self.navigation_state = NavigationState.IDLE
        self.recovery_count = 0
        self.max_recovery_attempts = 3

        # Safety parameters
        self.safety_distance = 0.5
        self.stuck_threshold = 0.1
        self.stuck_time_limit = 5.0

        # Path following parameters
        self.lookahead_distance = 0.5
        self.path_tolerance = 0.2

        # Timer for navigation loop
        self.nav_timer = self.create_timer(0.1, self.navigation_loop)

        self.get_logger().info('Safe Navigation Node initialized')

    def odom_callback(self, msg):
        """Update robot state from odometry"""
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def scan_callback(self, msg):
        """Process laser scan data"""
        self.laser_data = msg

    def goal_callback(self, msg):
        """Update goal and start navigation"""
        self.current_goal = msg.pose
        self.navigation_state = NavigationState.PLANNING
        self.recovery_count = 0

    def path_callback(self, msg):
        """Update current path"""
        self.current_path = msg.poses
        if self.current_path:
            self.navigation_state = NavigationState.EXECUTING

    def navigation_loop(self):
        """Main navigation control loop"""
        if self.navigation_state == NavigationState.IDLE:
            return

        # Check for obstacles
        obstacle_detected = self.check_obstacles()

        # Check if robot is stuck
        stuck_detected = self.check_stuck()

        if obstacle_detected and self.navigation_state != NavigationState.RECOVERY:
            self.navigation_state = NavigationState.OBSTACLE_AVOIDANCE
        elif stuck_detected and self.recovery_count < self.max_recovery_attempts:
            self.navigation_state = NavigationState.RECOVERY
            self.recovery_count += 1
        elif self.navigation_state == NavigationState.OBSTACLE_AVOIDANCE:
            # If obstacle cleared, return to path following
            if not obstacle_detected:
                self.navigation_state = NavigationState.EXECUTING
        elif self.navigation_state == NavigationState.RECOVERY:
            # If recovery successful, return to path following
            if not stuck_detected:
                self.navigation_state = NavigationState.EXECUTING

        # Execute appropriate behavior based on state
        cmd_vel = Twist()

        if self.navigation_state == NavigationState.EXECUTING:
            cmd_vel = self.follow_path()
        elif self.navigation_state == NavigationState.OBSTACLE_AVOIDANCE:
            cmd_vel = self.avoid_obstacles()
        elif self.navigation_state == NavigationState.RECOVERY:
            cmd_vel = self.execute_recovery_behavior()
        elif self.navigation_state == NavigationState.GOAL_REACHED:
            cmd_vel = Twist()  # Stop

        # Publish command
        self.cmd_vel_pub.publish(cmd_vel)

        # Publish recovery status
        recovery_msg = Bool()
        recovery_msg.data = self.navigation_state == NavigationState.RECOVERY
        self.recovery_pub.publish(recovery_msg)

    def check_obstacles(self):
        """Check if obstacles are detected in front of robot"""
        if self.laser_data is None:
            return False

        # Check front-facing laser readings
        front_range = len(self.laser_data.ranges) // 2
        front_sector = self.laser_data.ranges[front_range - 10 : front_range + 10]

        min_distance = min([r for r in front_sector if not math.isinf(r) and not math.isnan(r)], default=float('inf'))

        return min_distance < self.safety_distance

    def check_stuck(self):
        """Check if robot is stuck (not making progress)"""
        # This is a simplified check - in practice, you'd track robot position over time
        # and check if it's not making progress toward the goal
        return False

    def follow_path(self):
        """Follow the current path using pure pursuit"""
        if not self.current_path or self.current_pose is None:
            return Twist()

        # Find the closest point on the path
        closest_idx = self.find_closest_waypoint()

        if closest_idx is None:
            return Twist()

        # Find the lookahead point
        lookahead_idx = self.find_lookahead_point(closest_idx)

        if lookahead_idx is None:
            return Twist()

        # Calculate command to follow the path
        cmd_vel = self.pure_pursuit_control(lookahead_idx)

        # Check if goal is reached
        if self.is_goal_reached():
            self.navigation_state = NavigationState.GOAL_REACHED
            return Twist()

        return cmd_vel

    def find_closest_waypoint(self):
        """Find the closest waypoint on the path"""
        if self.current_pose is None or not self.current_path:
            return None

        min_dist = float('inf')
        closest_idx = 0

        for i, pose in enumerate(self.current_path):
            dx = pose.pose.position.x - self.current_pose.position.x
            dy = pose.pose.position.y - self.current_pose.position.y
            dist = math.sqrt(dx**2 + dy**2)

            if dist < min_dist:
                min_dist = dist
                closest_idx = i

        return closest_idx if min_dist < 10.0 else None  # Reasonable threshold

    def find_lookahead_point(self, start_idx):
        """Find the lookahead point on the path"""
        if self.current_pose is None:
            return None

        for i in range(start_idx, len(self.current_path)):
            dx = self.current_path[i].pose.position.x - self.current_pose.position.x
            dy = self.current_path[i].pose.position.y - self.current_pose.position.y
            dist = math.sqrt(dx**2 + dy**2)

            if dist >= self.lookahead_distance:
                return i

        # If no point is far enough, return the last point
        return len(self.current_path) - 1

    def pure_pursuit_control(self, lookahead_idx):
        """Pure pursuit path following control"""
        if self.current_pose is None or lookahead_idx >= len(self.current_path):
            return Twist()

        # Calculate the target point
        target_x = self.current_path[lookahead_idx].pose.position.x
        target_y = self.current_path[lookahead_idx].pose.position.y

        # Transform target point to robot frame
        robot_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)

        dx = target_x - self.current_pose.position.x
        dy = target_y - self.current_pose.position.y

        # Rotate into robot frame
        local_x = dx * math.cos(-robot_yaw) - dy * math.sin(-robot_yaw)
        local_y = dx * math.sin(-robot_yaw) + dy * math.cos(-robot_yaw)

        # Pure pursuit formula
        curvature = 2 * local_y / (local_x**2 + local_y**2)

        cmd_vel = Twist()
        cmd_vel.linear.x = 0.3  # Constant forward speed
        cmd_vel.angular.z = curvature * cmd_vel.linear.x  # Proportional to linear velocity

        # Limit angular velocity
        cmd_vel.angular.z = max(-1.0, min(1.0, cmd_vel.angular.z))

        return cmd_vel

    def avoid_obstacles(self):
        """Execute obstacle avoidance behavior"""
        if self.laser_data is None:
            return Twist()

        cmd_vel = Twist()

        # Simple wall following or random walk behavior
        # In practice, you'd use more sophisticated local planners
        ranges = np.array(self.laser_data.ranges)
        valid_ranges = ranges[np.isfinite(ranges) & (ranges > 0)]

        if len(valid_ranges) > 0:
            min_range = np.min(valid_ranges)

            if min_range < self.safety_distance:
                # Turn away from obstacles
                front_left = np.mean(self.laser_data.ranges[:len(self.laser_data.ranges)//4])
                front_right = np.mean(self.laser_data.ranges[3*len(self.laser_data.ranges)//4:])

                if front_left > front_right:
                    cmd_vel.angular.z = 0.5  # Turn left
                else:
                    cmd_vel.angular.z = -0.5  # Turn right
            else:
                cmd_vel.linear.x = 0.3  # Move forward if clear

        return cmd_vel

    def execute_recovery_behavior(self):
        """Execute recovery behavior when robot is stuck"""
        cmd_vel = Twist()

        # Recovery behaviors: rotate in place, move backward, etc.
        if self.recovery_count % 3 == 1:
            # Rotate in place
            cmd_vel.angular.z = 0.5
        elif self.recovery_count % 3 == 2:
            # Move backward
            cmd_vel.linear.x = -0.2
        else:
            # Move forward
            cmd_vel.linear.x = 0.2

        return cmd_vel

    def is_goal_reached(self):
        """Check if goal has been reached"""
        if self.current_pose is None or self.current_goal is None:
            return False

        dx = self.current_goal.position.x - self.current_pose.position.x
        dy = self.current_goal.position.y - self.current_pose.position.y
        distance_to_goal = math.sqrt(dx**2 + dy**2)

        return distance_to_goal < self.path_tolerance

    def get_yaw_from_quaternion(self, quaternion):
        """Extract yaw from quaternion"""
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        return math.atan2(siny_cosp, cosy_cosp)

def main(args=None):
    rclpy.init(args=args)
    navigator = SafeNavigationNode()

    try:
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        pass
    finally:
        navigator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

This chapter has covered the essential navigation and path planning capabilities available in NVIDIA Isaac, including:

1. **Navigation Stack Integration**: Integration with Navigation2 and custom navigation algorithms
2. **GPU-Accelerated Path Planning**: A* and other algorithms optimized for GPU execution
3. **Reinforcement Learning for Navigation**: Training navigation policies using Isaac Sim
4. **Advanced Navigation Algorithms**: DWA and other local planning approaches
5. **Multi-Robot Coordination**: Communication and collision avoidance for multiple robots
6. **Performance Optimization**: GPU-accelerated costmap generation and processing
7. **Safety and Recovery**: Safe navigation with obstacle avoidance and recovery behaviors

The integration of these navigation capabilities with Isaac's GPU acceleration enables robots to navigate complex environments efficiently and safely. These capabilities are essential for autonomous robotic systems that must operate in dynamic, real-world environments.