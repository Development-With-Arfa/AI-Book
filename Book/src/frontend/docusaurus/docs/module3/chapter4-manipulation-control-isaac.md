---
sidebar_position: 4
---

# Chapter 4: Manipulation and Control with Isaac

## Overview of Manipulation in Robotics

Manipulation is a critical capability for robots that need to interact with objects in their environment. In the context of NVIDIA Isaac, manipulation leverages advanced control algorithms, GPU-accelerated perception, and sophisticated planning to enable robots to grasp, move, and manipulate objects with precision. This chapter explores how Isaac's tools and frameworks facilitate various manipulation tasks essential for robotic applications.

### Key Manipulation Components

1. **Perception**: Identifying and localizing objects for manipulation
2. **Planning**: Computing trajectories for reaching and grasping objects
3. **Control**: Executing precise movements with robotic arms and end effectors
4. **Grasping**: Planning and executing stable grasps on objects
5. **Task Execution**: Coordinating manipulation with navigation and other tasks

## Isaac ROS Manipulation Packages

### Isaac ROS Manipulation Stack

NVIDIA Isaac provides GPU-accelerated implementations for manipulation:

```python
# Example: Isaac ROS Manipulation Node
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, PointStamped, Twist
from sensor_msgs.msg import JointState, Image, CameraInfo
from std_msgs.msg import String, Bool
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from control_msgs.msg import JointTrajectoryControllerState
from moveit_msgs.msg import MoveItErrorCodes
from moveit_msgs.srv import GetPositionIK, GetPositionFK
from cv_bridge import CvBridge
import numpy as np
import math
from scipy.spatial.transform import Rotation as R
import tf2_ros
from tf2_ros import TransformException

class IsaacManipulationNode(Node):
    def __init__(self):
        super().__init__('isaac_manipulation_node')

        # Initialize TF2 for transforms
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # Initialize CV bridge
        self.bridge = CvBridge()

        # Setup publishers and subscribers
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.camera_image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.camera_callback, 10)
        self.camera_info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.camera_info_callback, 10)
        self.object_pose_sub = self.create_subscription(
            PointStamped, '/object_detection', self.object_pose_callback, 10)

        # Manipulation command publishers
        self.arm_command_pub = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.gripper_command_pub = self.create_publisher(
            JointTrajectory, '/gripper_controller/joint_trajectory', 10)
        self.manipulation_status_pub = self.create_publisher(
            String, '/manipulation_status', 10)

        # Service clients for inverse kinematics
        self.ik_client = self.create_client(
            GetPositionIK, '/compute_ik')
        self.fk_client = self.create_client(
            GetPositionFK, '/compute_fk')

        # Robot state
        self.joint_positions = {}
        self.joint_velocities = {}
        self.camera_matrix = None
        self.distortion_coeffs = None
        self.detected_object = None

        # Manipulation parameters
        self.arm_joints = ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6']
        self.gripper_joints = ['gripper_left', 'gripper_right']
        self.ee_link = 'ee_link'  # End effector link name
        self.base_link = 'base_link'

        # Manipulation state
        self.current_task = 'idle'
        self.grasp_offset = 0.1  # Distance above object for grasping approach

        self.get_logger().info('Isaac Manipulation Node initialized')

    def joint_state_callback(self, msg):
        """Update joint state information"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]
            if i < len(msg.velocity):
                self.joint_velocities[name] = msg.velocity[i]

    def camera_callback(self, msg):
        """Process camera images for object detection"""
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            # In a real implementation, this would interface with perception pipeline
        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {e}')

    def camera_info_callback(self, msg):
        """Update camera calibration parameters"""
        self.camera_matrix = np.array(msg.k).reshape(3, 3)
        self.distortion_coeffs = np.array(msg.d)

    def object_pose_callback(self, msg):
        """Update detected object pose"""
        self.detected_object = msg.point
        self.get_logger().info(f'Detected object at: ({msg.point.x}, {msg.point.y}, {msg.point.z})')

    def move_to_object(self, object_point):
        """Move arm to position above detected object"""
        if self.camera_matrix is None or self.detected_object is None:
            self.get_logger().warn('Camera calibration or object pose not available')
            return False

        # Calculate grasp pose (above object with approach direction)
        grasp_pose = PoseStamped()
        grasp_pose.header.frame_id = 'camera_link'  # or appropriate frame
        grasp_pose.header.stamp = self.get_clock().now().to_msg()

        # Position above object with grasp offset
        grasp_pose.pose.position.x = object_point.x
        grasp_pose.pose.position.y = object_point.y
        grasp_pose.pose.position.z = object_point.z + self.grasp_offset

        # Set orientation for grasping (typically downward)
        grasp_pose.pose.orientation.w = 1.0  # Simple orientation, adjust as needed

        # Transform to base frame
        try:
            transform = self.tf_buffer.lookup_transform(
                self.base_link, grasp_pose.header.frame_id,
                grasp_pose.header.stamp, timeout=rclpy.duration.Duration(seconds=1.0))

            # Apply transform
            transformed_pose = self.transform_pose(grasp_pose, transform)
        except TransformException as e:
            self.get_logger().error(f'Could not transform pose: {e}')
            return False

        # Plan and execute trajectory
        success = self.execute_arm_trajectory_to_pose(transformed_pose.pose)
        return success

    def transform_pose(self, pose_stamped, transform):
        """Transform pose from one frame to another"""
        # Convert pose to transformation matrix
        pos = pose_stamped.pose.position
        quat = pose_stamped.pose.orientation

        pose_matrix = self.pose_to_matrix([pos.x, pos.y, pos.z],
                                         [quat.x, quat.y, quat.z, quat.w])

        # Convert transform to transformation matrix
        trans = transform.transform.translation
        rot = transform.transform.rotation
        transform_matrix = self.pose_to_matrix([trans.x, trans.y, trans.z],
                                              [rot.x, rot.y, rot.z, rot.w])

        # Apply transformation
        result_matrix = np.dot(transform_matrix, pose_matrix)

        # Convert back to pose
        result_pose = PoseStamped()
        result_pose.header.frame_id = transform.header.frame_id
        result_pose.header.stamp = self.get_clock().now().to_msg()

        pos_result, quat_result = self.matrix_to_pose(result_matrix)
        result_pose.pose.position.x = pos_result[0]
        result_pose.pose.position.y = pos_result[1]
        result_pose.pose.position.z = pos_result[2]
        result_pose.pose.orientation.x = quat_result[0]
        result_pose.pose.orientation.y = quat_result[1]
        result_pose.pose.orientation.z = quat_result[2]
        result_pose.pose.orientation.w = quat_result[3]

        return result_pose

    def pose_to_matrix(self, position, orientation):
        """Convert position and orientation to transformation matrix"""
        matrix = np.eye(4)

        # Set translation
        matrix[0:3, 3] = position

        # Set rotation
        rotation = R.from_quat(orientation).as_matrix()
        matrix[0:3, 0:3] = rotation

        return matrix

    def matrix_to_pose(self, matrix):
        """Convert transformation matrix to position and orientation"""
        position = matrix[0:3, 3]
        rotation = R.from_matrix(matrix[0:3, 0:3]).as_quat()

        return position.tolist(), rotation.tolist()

    def execute_arm_trajectory_to_pose(self, target_pose):
        """Execute arm trajectory to reach target pose"""
        # Calculate inverse kinematics for target pose
        joint_positions = self.calculate_ik(target_pose)

        if joint_positions is None:
            self.get_logger().error('Could not calculate inverse kinematics')
            return False

        # Create joint trajectory message
        trajectory = JointTrajectory()
        trajectory.joint_names = self.arm_joints
        trajectory.header.stamp = self.get_clock().now().to_msg()
        trajectory.header.frame_id = self.base_link

        # Create trajectory point
        point = JointTrajectoryPoint()
        point.positions = joint_positions
        point.velocities = [0.0] * len(joint_positions)  # Start with zero velocity
        point.accelerations = [0.0] * len(joint_positions)
        point.time_from_start.sec = 3  # 3 seconds to reach target
        point.time_from_start.nanosec = 0

        trajectory.points = [point]

        # Publish trajectory command
        self.arm_command_pub.publish(trajectory)
        self.get_logger().info(f'Published arm trajectory to: {target_pose.position}')

        return True

    def calculate_ik(self, pose):
        """Calculate inverse kinematics for target pose"""
        # In a real implementation, this would call MoveIt or other IK solver
        # For this example, we'll return a simple mock solution

        # This is a placeholder - in practice, you'd use MoveIt's IK service
        # or a dedicated IK solver like KDL or PyKDL

        # Example: return a neutral position as default
        return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    def grasp_object(self):
        """Execute grasp action"""
        # Close gripper
        gripper_trajectory = JointTrajectory()
        gripper_trajectory.joint_names = self.gripper_joints
        gripper_trajectory.header.stamp = self.get_clock().now().to_msg()

        point = JointTrajectoryPoint()
        point.positions = [0.01, 0.01]  # Closed position (adjust based on your gripper)
        point.velocities = [0.0, 0.0]
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 0

        gripper_trajectory.points = [point]
        self.gripper_command_pub.publish(gripper_trajectory)

        self.get_logger().info('Grasping object')

    def release_object(self):
        """Release object by opening gripper"""
        gripper_trajectory = JointTrajectory()
        gripper_trajectory.joint_names = self.gripper_joints
        gripper_trajectory.header.stamp = self.get_clock().now().to_msg()

        point = JointTrajectoryPoint()
        point.positions = [0.05, 0.05]  # Open position
        point.velocities = [0.0, 0.0]
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 0

        gripper_trajectory.points = [point]
        self.gripper_command_pub.publish(gripper_trajectory)

        self.get_logger().info('Releasing object')

    def pick_and_place(self, object_pose, place_pose):
        """Execute complete pick and place operation"""
        self.current_task = 'picking'

        # Move to approach position above object
        approach_pose = PoseStamped()
        approach_pose.header.frame_id = object_pose.header.frame_id
        approach_pose.header.stamp = self.get_clock().now().to_msg()
        approach_pose.pose.position.x = object_pose.point.x
        approach_pose.pose.position.y = object_pose.point.y
        approach_pose.pose.position.z = object_pose.point.z + 0.2  # 20cm above
        approach_pose.pose.orientation.w = 1.0

        if not self.execute_arm_trajectory_to_pose(approach_pose.pose):
            self.get_logger().error('Failed to move to approach position')
            return False

        # Move down to object
        grasp_pose = PoseStamped()
        grasp_pose.header = approach_pose.header
        grasp_pose.pose.position.x = object_pose.point.x
        grasp_pose.pose.position.y = object_pose.point.y
        grasp_pose.pose.position.z = object_pose.point.z + 0.05  # 5cm above object
        grasp_pose.pose.orientation.w = 1.0

        if not self.execute_arm_trajectory_to_pose(grasp_pose.pose):
            self.get_logger().error('Failed to move to grasp position')
            return False

        # Grasp the object
        self.grasp_object()

        # Lift object
        lift_pose = approach_pose
        if not self.execute_arm_trajectory_to_pose(lift_pose.pose):
            self.get_logger().error('Failed to lift object')
            return False

        # Move to place location
        self.current_task = 'placing'
        place_approach = PoseStamped()
        place_approach.header.frame_id = place_pose.header.frame_id
        place_approach.header.stamp = self.get_clock().now().to_msg()
        place_approach.pose.position.x = place_pose.pose.position.x
        place_approach.pose.position.y = place_pose.pose.position.y
        place_approach.pose.position.z = place_pose.pose.position.z + 0.2  # 20cm above
        place_approach.pose.orientation.w = 1.0

        if not self.execute_arm_trajectory_to_pose(place_approach.pose):
            self.get_logger().error('Failed to move to place location')
            return False

        # Move down to place position
        place_final = PoseStamped()
        place_final.header = place_approach.header
        place_final.pose.position.x = place_pose.pose.position.x
        place_final.pose.position.y = place_pose.pose.position.y
        place_final.pose.position.z = place_pose.pose.position.z + 0.05  # 5cm above surface
        place_final.pose.orientation.w = 1.0

        if not self.execute_arm_trajectory_to_pose(place_final.pose):
            self.get_logger().error('Failed to move to place position')
            return False

        # Release object
        self.release_object()

        # Lift arm
        if not self.execute_arm_trajectory_to_pose(place_approach.pose):
            self.get_logger().error('Failed to lift arm after placing')
            return False

        self.current_task = 'idle'
        self.get_logger().info('Pick and place completed successfully')
        return True

def main(args=None):
    rclpy.init(args=args)
    manipulator = IsaacManipulationNode()

    try:
        rclpy.spin(manipulator)
    except KeyboardInterrupt:
        pass
    finally:
        manipulator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## GPU-Accelerated Manipulation Planning

### Isaac Manipulator Control with GPU Acceleration

```python
# Example: GPU-accelerated manipulation planning
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, PointCloud2
from geometry_msgs.msg import PoseStamped, Point, Vector3
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from std_msgs.msg import ColorRGBA, Header
from visualization_msgs.msg import Marker, MarkerArray
from moveit_msgs.msg import RobotState, RobotTrajectory
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from scipy.spatial.distance import cdist
import open3d as o3d
from scipy.spatial.transform import Rotation as R

class GPUManipulationPlannerNode(Node):
    def __init__(self):
        super().__init__('gpu_manipulation_planner_node')

        # Initialize GPU
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.get_logger().info(f'Using device: {self.device}')

        # Setup publishers and subscribers
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.pointcloud_sub = self.create_subscription(
            PointCloud2, '/camera/depth/color/points', self.pointcloud_callback, 10)

        self.trajectory_pub = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.visualization_pub = self.create_publisher(
            MarkerArray, '/manipulation_visualization', 10)

        # Robot parameters
        self.joint_positions = {}
        self.joint_limits = {
            'joint1': (-2.967, 2.967),
            'joint2': (-2.094, 2.094),
            'joint3': (-2.967, 2.967),
            'joint4': (-2.094, 2.094),
            'joint5': (-2.967, 2.967),
            'joint6': (-2.094, 2.094)
        }
        self.arm_joints = ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6']

        # Object detection and planning
        self.object_cloud = None
        self.object_poses = []
        self.grasp_poses = []

        # Neural network for grasp planning
        self.grasp_network = self.initialize_grasp_network()

        # Planning parameters
        self.reach_distance = 0.1  # Distance from object to reach
        self.approach_distance = 0.15  # Distance for approach motion

        self.get_logger().info('GPU Manipulation Planner Node initialized')

    def initialize_grasp_network(self):
        """Initialize neural network for grasp planning"""
        class GraspQualityNetwork(nn.Module):
            def __init__(self, input_size=12, hidden_size=64):
                super().__init__()
                self.fc1 = nn.Linear(input_size, hidden_size)
                self.fc2 = nn.Linear(hidden_size, hidden_size)
                self.fc3 = nn.Linear(hidden_size, 1)
                self.relu = nn.ReLU()

            def forward(self, x):
                x = self.relu(self.fc1(x))
                x = self.relu(self.fc2(x))
                x = torch.sigmoid(self.fc3(x))  # Output between 0 and 1 (quality score)
                return x

        network = GraspQualityNetwork().to(self.device)
        return network

    def joint_state_callback(self, msg):
        """Update joint state information"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]

    def pointcloud_callback(self, msg):
        """Process point cloud for object detection and grasp planning"""
        try:
            # Convert PointCloud2 to numpy array (simplified)
            # In practice, you'd use a proper conversion function
            points = self.pointcloud_to_array(msg)

            if points is not None and len(points) > 0:
                # Detect objects in point cloud
                self.detect_objects_gpu(points)

                # Plan grasps for detected objects
                self.plan_grasps_gpu()

                # Visualize results
                self.visualize_grasps()

        except Exception as e:
            self.get_logger().error(f'Error processing point cloud: {e}')

    def pointcloud_to_array(self, pointcloud_msg):
        """Convert PointCloud2 message to numpy array"""
        # This is a simplified implementation
        # In practice, use sensor_msgs.point_cloud2.read_points()
        import sensor_msgs.point_cloud2 as pc2
        points = []

        for point in pc2.read_points(pointcloud_msg, field_names=("x", "y", "z"), skip_nans=True):
            points.append([point[0], point[1], point[2]])

        return np.array(points) if points else None

    def detect_objects_gpu(self, points):
        """Detect objects in point cloud using GPU acceleration"""
        if len(points) < 10:  # Minimum points for object detection
            return

        # Convert to GPU tensor
        points_tensor = torch.from_numpy(points).float().to(self.device)

        # Perform clustering to find objects (simplified DBSCAN approach)
        object_clusters = self.cluster_points_gpu(points_tensor)

        # Calculate object poses
        self.object_poses = []
        for cluster in object_clusters:
            if len(cluster) > 50:  # Minimum cluster size
                # Calculate centroid
                centroid = torch.mean(cluster, dim=0)

                # Calculate bounding box dimensions
                min_vals = torch.min(cluster, dim=0)[0]
                max_vals = torch.max(cluster, dim=0)[0]
                dimensions = max_vals - min_vals

                object_pose = {
                    'position': centroid.cpu().numpy(),
                    'dimensions': dimensions.cpu().numpy(),
                    'points': cluster.cpu().numpy()
                }
                self.object_poses.append(object_pose)

    def cluster_points_gpu(self, points_tensor):
        """Cluster points using GPU-accelerated DBSCAN approach"""
        clusters = []

        # Simplified clustering based on distance
        remaining_points = points_tensor.clone()

        while len(remaining_points) > 0:
            # Take first point as cluster center
            center = remaining_points[0:1]  # Shape: [1, 3]

            # Calculate distances to all points
            distances = torch.norm(remaining_points - center, dim=1)

            # Find points within cluster radius
            cluster_mask = distances < 0.1  # 10cm radius
            cluster_points = remaining_points[cluster_mask]

            if len(cluster_points) > 10:  # Minimum cluster size
                clusters.append(cluster_points)

            # Remove clustered points
            remaining_points = remaining_points[~cluster_mask]

        return clusters

    def plan_grasps_gpu(self):
        """Plan grasps for detected objects using GPU acceleration"""
        self.grasp_poses = []

        for obj in self.object_poses:
            object_points = torch.from_numpy(obj['points']).float().to(self.device)

            # Generate potential grasp points around the object
            grasp_candidates = self.generate_grasp_candidates_gpu(object_points)

            # Evaluate grasp quality using neural network
            grasp_qualities = self.evaluate_grasps_gpu(grasp_candidates)

            # Select best grasps
            best_grasps = self.select_best_grasps_gpu(grasp_candidates, grasp_qualities)

            self.grasp_poses.extend(best_grasps)

    def generate_grasp_candidates_gpu(self, object_points):
        """Generate potential grasp poses around object"""
        # Calculate object centroid
        centroid = torch.mean(object_points, dim=0)

        # Generate grasp points in a sphere around the object
        num_candidates = 20
        grasp_poses = []

        for _ in range(num_candidates):
            # Random direction from centroid
            direction = torch.randn(3).to(self.device)
            direction = direction / torch.norm(direction)  # Normalize

            # Distance from object
            distance = torch.rand(1).to(self.device) * 0.1 + 0.05  # 5-15cm from object

            # Grasp position
            grasp_pos = centroid + direction * distance

            # Grasp orientation (pointing toward object)
            grasp_quat = self.calculate_grasp_orientation_gpu(direction)

            grasp_poses.append({
                'position': grasp_pos,
                'orientation': grasp_quat
            })

        return grasp_poses

    def calculate_grasp_orientation_gpu(self, approach_direction):
        """Calculate grasp orientation based on approach direction"""
        # Simple approach: orient gripper to point toward object
        # In practice, this would be more sophisticated

        # Convert approach direction to rotation matrix
        z_axis = approach_direction / torch.norm(approach_direction)

        # Create arbitrary x-axis perpendicular to z
        if abs(z_axis[2]) < 0.9:
            x_axis = torch.tensor([0, 0, 1], dtype=torch.float32, device=self.device)
        else:
            x_axis = torch.tensor([1, 0, 0], dtype=torch.float32, device=self.device)

        y_axis = torch.cross(z_axis, x_axis)
        y_axis = y_axis / torch.norm(y_axis)
        x_axis = torch.cross(y_axis, z_axis)

        rotation_matrix = torch.stack([x_axis, y_axis, z_axis], dim=1)

        # Convert to quaternion
        rotation = R.from_matrix(rotation_matrix.cpu().numpy())
        quat = rotation.as_quat()

        return torch.tensor(quat, dtype=torch.float32, device=self.device)

    def evaluate_grasps_gpu(self, grasp_candidates):
        """Evaluate grasp quality using neural network"""
        if not grasp_candidates:
            return torch.tensor([], device=self.device)

        # Prepare input features for neural network
        features = []
        for grasp in grasp_candidates:
            # Feature vector: position (3) + orientation (4) = 7 features
            # Add more features as needed (object properties, etc.)
            feature_vec = torch.cat([grasp['position'], grasp['orientation'][:3]])  # Use 3 orient components
            features.append(feature_vec)

        if not features:
            return torch.tensor([], device=self.device)

        # Stack features into batch
        feature_tensor = torch.stack(features).to(self.device)

        # Evaluate with neural network
        with torch.no_grad():
            quality_scores = self.grasp_network(feature_tensor).squeeze()

        return quality_scores

    def select_best_grasps_gpu(self, grasp_candidates, quality_scores):
        """Select best grasps based on quality scores"""
        if len(quality_scores) == 0:
            return []

        # Get indices of top grasps
        top_indices = torch.topk(quality_scores, min(5, len(quality_scores))).indices

        best_grasps = []
        for idx in top_indices:
            grasp = grasp_candidates[idx.item()]
            grasp['quality'] = quality_scores[idx].item()
            best_grasps.append(grasp)

        return best_grasps

    def visualize_grasps(self):
        """Visualize grasp poses in RViz"""
        marker_array = MarkerArray()

        # Visualize objects
        for i, obj in enumerate(self.object_poses):
            marker = Marker()
            marker.header.frame_id = "base_link"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = "objects"
            marker.id = i
            marker.type = Marker.CUBE
            marker.action = Marker.ADD

            marker.pose.position.x = obj['position'][0]
            marker.pose.position.y = obj['position'][1]
            marker.pose.position.z = obj['position'][2]

            marker.scale.x = obj['dimensions'][0]
            marker.scale.y = obj['dimensions'][1]
            marker.scale.z = obj['dimensions'][2]

            marker.color.r = 0.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            marker.color.a = 0.5

            marker_array.markers.append(marker)

        # Visualize grasp poses
        for i, grasp in enumerate(self.grasp_poses):
            # Position marker
            pos_marker = Marker()
            pos_marker.header.frame_id = "base_link"
            pos_marker.header.stamp = self.get_clock().now().to_msg()
            pos_marker.ns = "grasps"
            pos_marker.id = i * 2
            pos_marker.type = Marker.SPHERE
            pos_marker.action = Marker.ADD

            pos_marker.pose.position.x = grasp['position'][0].item()
            pos_marker.pose.position.y = grasp['position'][1].item()
            pos_marker.pose.position.z = grasp['position'][2].item()

            pos_marker.scale.x = 0.02
            pos_marker.scale.y = 0.02
            pos_marker.scale.z = 0.02

            pos_marker.color.r = 1.0
            pos_marker.color.g = 0.0
            pos_marker.color.b = 0.0
            pos_marker.color.a = 0.8

            marker_array.markers.append(pos_marker)

            # Orientation marker (arrow)
            orient_marker = Marker()
            orient_marker.header.frame_id = "base_link"
            orient_marker.header.stamp = self.get_clock().now().to_msg()
            orient_marker.ns = "grasps"
            orient_marker.id = i * 2 + 1
            orient_marker.type = Marker.ARROW
            orient_marker.action = Marker.ADD

            orient_marker.pose.position.x = grasp['position'][0].item()
            orient_marker.pose.position.y = grasp['position'][1].item()
            orient_marker.pose.position.z = grasp['position'][2].item()

            orient_marker.pose.orientation.x = grasp['orientation'][0].item()
            orient_marker.pose.orientation.y = grasp['orientation'][1].item()
            orient_marker.pose.orientation.z = grasp['orientation'][2].item()
            orient_marker.pose.orientation.w = grasp['orientation'][3].item()

            orient_marker.scale.x = 0.1  # Shaft length
            orient_marker.scale.y = 0.01  # Shaft diameter
            orient_marker.scale.z = 0.02  # Head diameter

            orient_marker.color.r = 1.0
            orient_marker.color.g = 0.0
            orient_marker.color.b = 0.0
            orient_marker.color.a = 0.8

            marker_array.markers.append(orient_marker)

        self.visualization_pub.publish(marker_array)

    def plan_trajectory_to_grasp(self, grasp_pose):
        """Plan trajectory to reach grasp pose"""
        # This would integrate with MoveIt or other motion planning frameworks
        # For now, return a simple trajectory
        trajectory = JointTrajectory()
        trajectory.joint_names = self.arm_joints
        trajectory.header.stamp = self.get_clock().now().to_msg()
        trajectory.header.frame_id = "base_link"

        # In practice, use MoveIt's motion planning to generate smooth trajectory
        # This is a simplified example
        current_positions = [self.joint_positions.get(joint, 0.0) for joint in self.arm_joints]

        point = JointTrajectoryPoint()
        point.positions = current_positions  # This would be calculated IK solution
        point.velocities = [0.0] * len(current_positions)
        point.accelerations = [0.0] * len(current_positions)
        point.time_from_start.sec = 5  # 5 seconds to reach
        point.time_from_start.nanosec = 0

        trajectory.points = [point]
        return trajectory

def main(args=None):
    rclpy.init(args=args)
    planner = GPUManipulationPlannerNode()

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

## Isaac Sim Manipulation Training

### Reinforcement Learning for Manipulation

```python
# Example: Isaac Sim RL manipulation training
import omni
from omni.isaac.kit import SimulationApp
from omni.isaac.core import World
from omni.isaac.core.robots import Robot
from omni.isaac.core.objects import DynamicCuboid, VisualCuboid
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.core.utils.nucleus import get_assets_root_path
from omni.isaac.core.utils.prims import create_prim
from omni.isaac.core.articulations import ArticulationView
from omni.isaac.core.utils.types import ArticulationAction
from omni.isaac.core.prims import RigidPrimView
from omni.isaac.core.materials import PhysicsMaterial
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Normal
import math

# Initialize simulation app
config = {
    "headless": False,
    "rendering_dt": 1.0/60.0,
    "physics_dt": 1.0/60.0
}
simulation_app = SimulationApp(config)

class ManipulationPolicyNetwork(nn.Module):
    def __init__(self, state_size=24, action_size=7):
        super(ManipulationPolicyNetwork, self).__init__()

        self.fc1 = nn.Linear(state_size, 256)
        self.fc2 = nn.Linear(256, 256)
        self.fc3 = nn.Linear(256, 128)

        # Actor (policy) network - outputs mean for continuous action space
        self.actor_mean = nn.Linear(128, action_size)
        self.actor_std = nn.Linear(128, action_size)

        # Critic (value) network
        self.critic = nn.Linear(128, 1)

        # Initialize weights
        nn.init.xavier_uniform_(self.fc1.weight)
        nn.init.xavier_uniform_(self.fc2.weight)
        nn.init.xavier_uniform_(self.fc3.weight)

    def forward(self, state):
        x = torch.relu(self.fc1(state))
        x = torch.relu(self.fc2(x))
        x = torch.relu(self.fc3(x))

        # Actor outputs
        action_mean = self.actor_mean(x)
        action_std = torch.sigmoid(self.actor_std(x)) + 0.01  # Ensure positive std

        # Critic outputs
        state_value = self.critic(x)

        return action_mean, action_std, state_value

class IsaacManipulationEnvironment:
    def __init__(self):
        self.world = World(stage_units_in_meters=1.0)
        self.robot = None
        self.object = None
        self.target = None
        self.policy_network = ManipulationPolicyNetwork().cuda()
        self.optimizer = optim.Adam(self.policy_network.parameters(), lr=0.001)
        self.action_std = 0.1  # Fixed standard deviation for exploration

        self.max_steps = 500
        self.current_step = 0
        self.episode_count = 0

        # Robot parameters
        self.gripper_open = 0.04
        self.gripper_closed = 0.01
        self.ee_height_threshold = 0.05  # Height threshold for successful grasp

    def setup_environment(self):
        """Setup the manipulation environment"""
        # Add ground plane
        self.world.scene.add_default_ground_plane()

        # Get assets root path
        assets_root_path = get_assets_root_path()

        # Add robot (Franka Panda for manipulation)
        robot_path = assets_root_path + "/Isaac/Robots/Franka/franka_instanceable.usd"
        self.robot = self.world.scene.add(
            Robot(
                prim_path="/World/Robot",
                name="franka_robot",
                usd_path=robot_path,
                position=np.array([0.0, 0.0, 0.0]),
                orientation=np.array([1.0, 0.0, 0.0, 0.0])
            )
        )

        # Add object to manipulate
        self.object = self.world.scene.add(
            DynamicCuboid(
                prim_path="/World/Object",
                name="manipulation_object",
                position=np.array([0.5, 0.0, 0.1]),
                size=0.05,
                color=np.array([1.0, 0.0, 0.0]),
                mass=0.1
            )
        )

        # Add target location
        self.target = self.world.scene.add(
            VisualCuboid(
                prim_path="/World/Target",
                name="target_location",
                position=np.array([0.7, 0.3, 0.01]),
                size=0.1,
                color=np.array([0.0, 1.0, 0.0])
            )
        )

    def get_state(self):
        """Get current state for the manipulation agent"""
        # Get robot joint positions and velocities
        joint_positions = self.robot.get_joint_positions()
        joint_velocities = self.robot.get_joint_velocities()

        # Get end-effector pose
        ee_pos, ee_orn = self.robot.get_tool_site_pose()

        # Get object pose
        obj_pos, obj_orn = self.object.get_world_poses()
        obj_pos = obj_pos[0].cpu().numpy()
        obj_orn = obj_orn[0].cpu().numpy()

        # Get target pose
        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Calculate relative positions
        obj_to_ee = obj_pos - ee_pos
        target_to_obj = target_pos - obj_pos

        # Combine all state information
        state = np.concatenate([
            joint_positions[:7],  # First 7 joints of Franka
            joint_velocities[:7],  # Joint velocities
            ee_pos,  # End-effector position
            obj_to_ee,  # Relative object position
            target_to_obj,  # Relative target position
            [self.is_object_grasped()]  # Grasp status
        ])

        return state.astype(np.float32)

    def is_object_grasped(self):
        """Check if object is grasped by end effector"""
        # Get poses
        ee_pos, _ = self.robot.get_tool_site_pose()
        obj_pos, _ = self.object.get_world_poses()
        obj_pos = obj_pos[0].cpu().numpy()

        # Check if object is close to end effector and above a certain height
        distance = np.linalg.norm(ee_pos - obj_pos)
        height = obj_pos[2]  # Z coordinate (height)

        return distance < 0.05 and height > self.ee_height_threshold

    def take_action(self, action):
        """Execute action in the environment"""
        # Action contains joint position commands and gripper command
        # For Franka, first 7 values are joint positions, 8th is gripper command

        # Separate joint actions from gripper action
        joint_action = action[:7]
        gripper_action = action[7] if len(action) > 7 else 0.0

        # Apply joint position commands
        self.robot.set_joint_positions(joint_action, joint_indices=list(range(7)))

        # Apply gripper action (simplified - in reality would control gripper joints)
        gripper_pos = self.gripper_open if gripper_action > 0 else self.gripper_closed
        # In a real implementation, you would set gripper joint positions

    def compute_reward(self, state, action, next_state):
        """Compute reward for manipulation task"""
        # Get object and target positions
        obj_pos, _ = self.object.get_world_poses()
        obj_pos = obj_pos[0].cpu().numpy()

        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Calculate distance to target
        dist_to_target = np.linalg.norm(obj_pos[:2] - target_pos[:2])  # Only xy plane

        # Base reward: negative distance to target
        reward = -dist_to_target * 0.1

        # Bonus for successful grasp
        if self.is_object_grasped():
            reward += 1.0

        # Bonus for placing object near target
        if dist_to_target < 0.1:  # Within 10cm of target
            reward += 5.0

        # Penalty for dropping object
        if obj_pos[2] < 0.05 and self.is_object_grasped():  # Object dropped
            reward -= 2.0

        return reward

    def is_done(self):
        """Check if episode is done"""
        # Get object position
        obj_pos, _ = self.object.get_world_poses()
        obj_pos = obj_pos[0].cpu().numpy()

        # Get target position
        target_pos, _ = self.target.get_world_poses()
        target_pos = target_pos[0].cpu().numpy()

        # Check if object is at target location
        dist_to_target = np.linalg.norm(obj_pos[:2] - target_pos[:2])
        object_at_target = dist_to_target < 0.1 and obj_pos[2] < 0.05  # Object placed at target

        # Check if exceeded max steps
        max_steps_exceeded = self.current_step >= self.max_steps

        # Check if object is lost (fell too far)
        object_lost = obj_pos[2] < -0.1

        return object_at_target or max_steps_exceeded or object_lost

    def reset_environment(self):
        """Reset the environment to initial state"""
        self.current_step = 0

        # Randomize object position (around initial area)
        obj_x = np.random.uniform(0.4, 0.6)
        obj_y = np.random.uniform(-0.1, 0.1)
        self.object.set_world_poses(
            positions=torch.tensor([[obj_x, obj_y, 0.1]]),
            orientations=torch.tensor([[1.0, 0.0, 0.0, 0.0]])
        )

        # Reset robot to home position
        home_positions = np.array([0.0, -1.16, 0.0, -2.33, 0.0, 1.57, 0.79])
        self.robot.set_joint_positions(home_positions, joint_indices=list(range(7)))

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

            # Get action from policy network
            action_mean, action_std, state_value = self.policy_network(state_tensor)

            # Sample action from normal distribution
            action_dist = Normal(action_mean, action_std)
            action = action_dist.sample()
            log_prob = action_dist.log_prob(action)

            # Store for training
            states.append(state)
            actions.append(action.cpu().numpy())
            log_probs.append(log_prob.sum().item())
            state_values.append(state_value.item())

            # Execute action
            self.take_action(action.cpu().numpy())

            # Step simulation
            self.world.step(render=True)
            self.current_step += 1

            # Get next state and compute reward
            next_state = self.get_state()
            reward = self.compute_reward(state, action.cpu().numpy(), next_state)
            rewards.append(reward)
            total_reward += reward

            # Check if done
            done = self.is_done()

        # Convert to tensors for training
        states = torch.FloatTensor(states).cuda()
        actions = torch.FloatTensor(actions).cuda()
        rewards = torch.FloatTensor(rewards).cuda()
        log_probs = torch.FloatTensor(log_probs).cuda()
        state_values = torch.FloatTensor(state_values).cuda()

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

def run_manipulation_training():
    """Run the manipulation training loop"""
    env = IsaacManipulationEnvironment()
    env.setup_environment()

    try:
        for episode in range(1000):  # Train for 1000 episodes
            total_reward = env.train_episode()

            if episode % 50 == 0:
                print(f"Episode {episode}, Total Reward: {total_reward:.2f}")

            if episode % 200 == 0 and episode > 0:
                # Save model checkpoint
                torch.save(env.policy_network.state_dict(), f"manipulation_model_{episode}.pth")

    finally:
        simulation_app.close()

if __name__ == "__main__":
    run_manipulation_training()
```

## Advanced Manipulation Techniques

### Visual Servoing with Isaac

```python
# Example: Visual servoing for precise manipulation
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo, JointState
from geometry_msgs.msg import PoseStamped, Twist, PointStamped
from std_msgs.msg import Header
from cv_bridge import CvBridge
import numpy as np
import cv2
from scipy.spatial.transform import Rotation as R
import math
import tf2_ros

class VisualServoingNode(Node):
    def __init__(self):
        super().__init__('visual_servoing_node')

        # Initialize CV bridge
        self.bridge = CvBridge()

        # Initialize TF2 for transforms
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # Setup publishers and subscribers
        self.image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.camera_info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.camera_info_callback, 10)
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.object_pose_sub = self.create_subscription(
            PointStamped, '/object_detection', self.object_pose_callback, 10)

        self.cmd_vel_pub = self.create_publisher(Twist, '/target_velocity', 10)
        self.servo_status_pub = self.create_publisher(
            PointStamped, '/servo_status', 10)

        # Camera parameters
        self.camera_matrix = None
        self.distortion_coeffs = None

        # Robot state
        self.joint_positions = {}
        self.current_object_pose = None
        self.target_pixel = None  # Target pixel in image coordinates

        # Visual servoing parameters
        self.gain = 0.5  # Control gain
        self.pixel_threshold = 10  # Threshold for position error
        self.max_linear_vel = 0.1  # Maximum linear velocity
        self.max_angular_vel = 0.5  # Maximum angular velocity

        # Image processing parameters
        self.object_template = None  # Template for object detection
        self.tracking = False

        self.get_logger().info('Visual Servoing Node initialized')

    def image_callback(self, msg):
        """Process camera images for visual servoing"""
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # If we have a target object pose, track it in the image
            if self.current_object_pose is not None and self.camera_matrix is not None:
                # Project 3D object pose to 2D image coordinates
                pixel_coords = self.project_3d_to_2d(
                    self.current_object_pose, self.camera_matrix, self.distortion_coeffs)

                if pixel_coords is not None:
                    # Draw target on image
                    cv2.circle(cv_image, (int(pixel_coords[0]), int(pixel_coords[1])),
                              10, (0, 255, 0), 2)

                    # Calculate error from center of image
                    image_center = np.array([cv_image.shape[1] / 2, cv_image.shape[0] / 2])
                    error = image_center - np.array(pixel_coords)

                    # Generate velocity command based on error
                    cmd_vel = self.generate_servo_command(error, self.current_object_pose)
                    self.cmd_vel_pub.publish(cmd_vel)

                    # Publish servo status
                    status = PointStamped()
                    status.header = Header()
                    status.header.stamp = self.get_clock().now().to_msg()
                    status.header.frame_id = 'base_link'
                    status.point.x = float(error[0])
                    status.point.y = float(error[1])
                    status.point.z = cmd_vel.linear.z  # Use z for depth adjustment
                    self.servo_status_pub.publish(status)

            # Display image with annotations
            cv2.imshow('Visual Servoing', cv_image)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f'Error processing image: {e}')

    def project_3d_to_2d(self, point_3d, camera_matrix, dist_coeffs):
        """Project 3D point to 2D image coordinates"""
        # This would typically involve transforming the 3D point to camera frame
        # and then applying camera projection
        # For simplicity, we'll assume the point is already in camera frame

        # Convert point to camera frame (simplified)
        point_3d_array = np.array([point_3d.x, point_3d.y, point_3d.z])

        # Project to 2D using camera matrix
        point_2d, _ = cv2.projectPoints(
            point_3d_array.reshape(1, 1, 3),
            np.zeros(3), np.zeros(3),  # rvec, tvec (identity transform for now)
            camera_matrix,
            dist_coeffs if dist_coeffs is not None else np.zeros(5)
        )

        return point_2d[0, 0]

    def camera_info_callback(self, msg):
        """Update camera calibration parameters"""
        self.camera_matrix = np.array(msg.k).reshape(3, 3)
        self.distortion_coeffs = np.array(msg.d)

    def joint_state_callback(self, msg):
        """Update joint state information"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]

    def object_pose_callback(self, msg):
        """Update detected object pose"""
        self.current_object_pose = msg.point
        self.get_logger().info(f'Tracking object at: ({msg.point.x}, {msg.point.y}, {msg.point.z})')

    def generate_servo_command(self, pixel_error, object_pose):
        """Generate velocity command based on pixel error"""
        cmd_vel = Twist()

        # Calculate image Jacobian (simplified)
        # In reality, this would involve the full image Jacobian matrix
        fx = self.camera_matrix[0, 0] if self.camera_matrix is not None else 500
        fy = self.camera_matrix[1, 1] if self.camera_matrix is not None else 500

        # Convert pixel error to angular error
        angular_x = self.gain * pixel_error[1] / fy  # Vertical error -> pitch
        angular_y = self.gain * pixel_error[0] / fx  # Horizontal error -> yaw

        # Depth adjustment based on object distance
        distance_to_object = math.sqrt(
            object_pose.x**2 + object_pose.y**2 + object_pose.z**2
        )
        depth_adjustment = 0.1 if distance_to_object > 0.3 else 0.0  # Move forward if too far

        # Apply limits
        cmd_vel.linear.x = max(-self.max_linear_vel, min(self.max_linear_vel, depth_adjustment))
        cmd_vel.angular.x = max(-self.max_angular_vel, min(self.max_angular_vel, angular_x))
        cmd_vel.angular.z = max(-self.max_angular_vel, min(self.max_angular_vel, angular_y))

        return cmd_vel

    def set_target_object(self, object_point):
        """Set the target object for visual servoing"""
        self.current_object_pose = object_point
        self.tracking = True

def main(args=None):
    rclpy.init(args=args)
    servo_node = VisualServoingNode()

    try:
        rclpy.spin(servo_node)
    except KeyboardInterrupt:
        pass
    finally:
        servo_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Grasp Planning and Execution

### Isaac Grasp Planning

```python
# Example: Isaac grasp planning and execution
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose, Point, Quaternion, PoseStamped
from sensor_msgs.msg import PointCloud2, Image, CameraInfo
from std_msgs.msg import Header, Bool
from moveit_msgs.msg import Grasp, GripperTranslation
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from visualization_msgs.msg import MarkerArray, Marker
from cv_bridge import CvBridge
import numpy as np
import math
from scipy.spatial.transform import Rotation as R
import sensor_msgs.point_cloud2 as pc2
from std_msgs.msg import ColorRGBA

class GraspPlannerNode(Node):
    def __init__(self):
        super().__init__('grasp_planner_node')

        # Initialize CV bridge
        self.bridge = CvBridge()

        # Setup publishers and subscribers
        self.pointcloud_sub = self.create_subscription(
            PointCloud2, '/camera/depth/color/points', self.pointcloud_callback, 10)
        self.camera_image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.camera_callback, 10)
        self.camera_info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.camera_info_callback, 10)

        self.grasp_poses_pub = self.create_publisher(
            MarkerArray, '/grasp_poses', 10)
        self.grasp_candidates_pub = self.create_publisher(
            MarkerArray, '/grasp_candidates', 10)
        self.execute_grasp_pub = self.create_publisher(
            Bool, '/execute_grasp', 10)

        # Camera and perception parameters
        self.camera_matrix = None
        self.distortion_coeffs = None
        self.object_cloud = None

        # Grasp planning parameters
        self.gripper_width = 0.08  # Maximum gripper width
        self.gripper_depth = 0.05  # Gripper depth
        self.approach_distance = 0.1  # Distance to approach object
        self.lift_distance = 0.05   # Distance to lift after grasp

        # Visualization
        self.grasp_marker_id = 0

        self.get_logger().info('Grasp Planner Node initialized')

    def pointcloud_callback(self, msg):
        """Process point cloud for grasp planning"""
        try:
            # Convert PointCloud2 to numpy array
            points = []
            for point in pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
                points.append([point[0], point[1], point[2]])

            if points:
                self.object_cloud = np.array(points)

                # Plan grasps
                grasp_poses = self.plan_grasps(self.object_cloud)

                # Visualize grasps
                self.visualize_grasps(grasp_poses)

                # Execute best grasp if available
                if grasp_poses:
                    best_grasp = grasp_poses[0]  # Take the first (highest quality)
                    self.execute_grasp(best_grasp)

        except Exception as e:
            self.get_logger().error(f'Error processing point cloud: {e}')

    def camera_callback(self, msg):
        """Process camera image for object detection"""
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            # In practice, this would interface with object detection pipeline
        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {e}')

    def camera_info_callback(self, msg):
        """Update camera calibration parameters"""
        self.camera_matrix = np.array(msg.k).reshape(3, 3)
        self.distortion_coeffs = np.array(msg.d)

    def plan_grasps(self, object_points):
        """Plan grasps for the detected object"""
        if len(object_points) < 10:
            return []

        grasps = []

        # Calculate object properties
        centroid = np.mean(object_points, axis=0)
        bbox_min = np.min(object_points, axis=0)
        bbox_max = np.max(object_points, axis=0)
        dimensions = bbox_max - bbox_min

        # Generate grasp candidates
        for i in range(20):  # Generate 20 candidate grasps
            grasp = self.generate_grasp_candidate(object_points, centroid, dimensions)
            if grasp:
                # Evaluate grasp quality
                quality = self.evaluate_grasp_quality(grasp, object_points)
                grasp['quality'] = quality
                grasps.append(grasp)

        # Sort grasps by quality
        grasps.sort(key=lambda x: x['quality'], reverse=True)

        return grasps

    def generate_grasp_candidate(self, object_points, centroid, dimensions):
        """Generate a grasp candidate for the object"""
        # Find a suitable grasp point on the object surface
        grasp_point = self.find_grasp_point(object_points)
        if grasp_point is None:
            return None

        # Calculate grasp orientation (typically perpendicular to surface)
        normal = self.estimate_surface_normal(object_points, grasp_point)
        if normal is None:
            return None

        # Create grasp pose with gripper oriented along the surface normal
        grasp_pose = self.create_grasp_pose(grasp_point, normal)

        return {
            'pose': grasp_pose,
            'approach_direction': -normal,  # Approach opposite to surface normal
            'width': min(self.gripper_width, dimensions[0], dimensions[1])
        }

    def find_grasp_point(self, object_points):
        """Find a suitable grasp point on the object"""
        # For now, return the centroid
        # In practice, you'd look for flat surfaces or edges suitable for grasping
        if len(object_points) > 0:
            return np.mean(object_points, axis=0)
        return None

    def estimate_surface_normal(self, object_points, point):
        """Estimate surface normal at a given point"""
        # Find nearest neighbors
        distances = np.linalg.norm(object_points - point, axis=1)
        nearest_indices = np.argsort(distances)[:10]  # 10 nearest points
        nearest_points = object_points[nearest_indices]

        # Calculate covariance matrix
        cov_matrix = np.cov(nearest_points.T)

        # Calculate eigenvalues and eigenvectors
        eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)

        # The normal is the eigenvector corresponding to the smallest eigenvalue
        normal = eigenvectors[:, 0]

        # Ensure normal points outward (away from object center)
        object_center = np.mean(object_points, axis=0)
        direction_to_center = object_center - point
        if np.dot(normal, direction_to_center) > 0:
            normal = -normal

        return normal / np.linalg.norm(normal)

    def create_grasp_pose(self, grasp_point, surface_normal):
        """Create a grasp pose with appropriate orientation"""
        # Create rotation matrix
        z_axis = -surface_normal  # Gripper approaches along negative normal
        z_axis = z_axis / np.linalg.norm(z_axis)

        # Create arbitrary x-axis perpendicular to z
        if abs(z_axis[2]) < 0.9:
            x_axis = np.array([0, 0, 1], dtype=np.float32)
        else:
            x_axis = np.array([1, 0, 0], dtype=np.float32)

        y_axis = np.cross(z_axis, x_axis)
        y_axis = y_axis / np.linalg.norm(y_axis)
        x_axis = np.cross(y_axis, z_axis)

        rotation_matrix = np.column_stack([x_axis, y_axis, z_axis])

        # Convert to quaternion
        rotation = R.from_matrix(rotation_matrix)
        quat = rotation.as_quat()

        # Create pose
        pose = Pose()
        pose.position.x = grasp_point[0]
        pose.position.y = grasp_point[1]
        pose.position.z = grasp_point[2]
        pose.orientation.x = quat[0]
        pose.orientation.y = quat[1]
        pose.orientation.z = quat[2]
        pose.orientation.w = quat[3]

        return pose

    def evaluate_grasp_quality(self, grasp, object_points):
        """Evaluate the quality of a grasp candidate"""
        # Simple quality evaluation based on geometric properties
        # In practice, this would involve more sophisticated grasp stability analysis

        grasp_point = np.array([
            grasp['pose'].position.x,
            grasp['pose'].position.y,
            grasp['pose'].position.z
        ])

        # Check if grasp point is on object surface
        distances = np.linalg.norm(object_points - grasp_point, axis=1)
        min_distance = np.min(distances)

        # Quality decreases with distance from object
        quality = max(0, 1 - min_distance * 10)  # Scale appropriately

        # Additional factors could include:
        # - Surface curvature at grasp point
        # - Object dimensions relative to gripper size
        # - Force closure analysis
        # - Accessibility from robot's current configuration

        return quality

    def visualize_grasps(self, grasps):
        """Visualize grasp poses in RViz"""
        marker_array = MarkerArray()

        for i, grasp in enumerate(grasps[:5]):  # Visualize top 5 grasps
            # Grasp position marker
            pos_marker = Marker()
            pos_marker.header.frame_id = "camera_depth_frame"  # Adjust frame as needed
            pos_marker.header.stamp = self.get_clock().now().to_msg()
            pos_marker.ns = "grasp_positions"
            pos_marker.id = i * 2
            pos_marker.type = Marker.SPHERE
            pos_marker.action = Marker.ADD

            pos_marker.pose.position = grasp['pose'].position
            pos_marker.pose.orientation.w = 1.0

            pos_marker.scale.x = 0.02
            pos_marker.scale.y = 0.02
            pos_marker.scale.z = 0.02

            # Color based on quality (red=bad, green=good)
            quality = grasp['quality']
            pos_marker.color.r = 1.0 - quality
            pos_marker.color.g = quality
            pos_marker.color.b = 0.0
            pos_marker.color.a = 0.8

            marker_array.markers.append(pos_marker)

            # Grasp orientation marker (arrow)
            orient_marker = Marker()
            orient_marker.header = pos_marker.header
            orient_marker.ns = "grasp_orientations"
            orient_marker.id = i * 2 + 1
            orient_marker.type = Marker.ARROW
            orient_marker.action = Marker.ADD

            orient_marker.pose = grasp['pose']

            orient_marker.scale.x = 0.05  # Shaft length
            orient_marker.scale.y = 0.01  # Shaft diameter
            orient_marker.scale.z = 0.02  # Head diameter

            orient_marker.color.r = 1.0
            orient_marker.color.g = 0.0
            orient_marker.color.b = 0.0
            orient_marker.color.a = 0.8

            marker_array.markers.append(orient_marker)

        self.grasp_poses_pub.publish(marker_array)

    def execute_grasp(self, grasp):
        """Execute the grasp using robot controllers"""
        self.get_logger().info(f'Executing grasp with quality: {grasp["quality"]:.3f}')

        # Create grasp execution command
        # This would typically involve:
        # 1. Moving to pre-grasp position
        # 2. Approaching the object
        # 3. Closing the gripper
        # 4. Lifting the object
        # 5. Moving to final position

        # For now, publish a simple execution trigger
        execute_msg = Bool()
        execute_msg.data = True
        self.execute_grasp_pub.publish(execute_msg)

def main(args=None):
    rclpy.init(args=args)
    grasp_planner = GraspPlannerNode()

    try:
        rclpy.spin(grasp_planner)
    except KeyboardInterrupt:
        pass
    finally:
        grasp_planner.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Human-Robot Collaboration in Manipulation

### Collaborative Manipulation with Isaac

```python
# Example: Collaborative manipulation with human guidance
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Image, CameraInfo
from geometry_msgs.msg import PoseStamped, Twist, PointStamped
from std_msgs.msg import String, Bool, Float32
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from visualization_msgs.msg import MarkerArray, Marker
from cv_bridge import CvBridge
import numpy as np
import math
from scipy.spatial.transform import Rotation as R
import tf2_ros
from tf2_ros import TransformException

class CollaborativeManipulationNode(Node):
    def __init__(self):
        super().__init__('collaborative_manipulation_node')

        # Initialize CV bridge
        self.bridge = CvBridge()

        # Initialize TF2 for transforms
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # Setup publishers and subscribers
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.camera_image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.camera_callback, 10)
        self.camera_info_sub = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.camera_info_callback, 10)

        # Human input (could be from various sources: voice, gestures, etc.)
        self.human_command_sub = self.create_subscription(
            String, '/human_command', self.human_command_callback, 10)
        self.human_pose_sub = self.create_subscription(
            PoseStamped, '/human_hand_pose', self.human_pose_callback, 10)

        # Robot command publishers
        self.arm_command_pub = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.gripper_command_pub = self.create_publisher(
            JointTrajectory, '/gripper_controller/joint_trajectory', 10)
        self.robot_twist_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Visualization and status
        self.collision_warning_pub = self.create_publisher(Bool, '/collision_warning', 10)
        self.collision_marker_pub = self.create_publisher(MarkerArray, '/collision_markers', 10)
        self.collision_distance_pub = self.create_publisher(Float32, '/min_collision_distance', 10)

        # Robot state
        self.joint_positions = {}
        self.joint_velocities = {}
        self.camera_matrix = None
        self.human_hand_pose = None
        self.human_command = None

        # Collaboration parameters
        self.safety_radius = 0.5  # Minimum distance to maintain from human
        self.guidance_gain = 0.3  # How much to follow human guidance
        self.collision_threshold = 0.3  # Distance at which collision warning is triggered

        # Task state
        self.current_task = 'idle'
        self.task_queue = []
        self.collision_avoidance_active = False

        self.get_logger().info('Collaborative Manipulation Node initialized')

    def joint_state_callback(self, msg):
        """Update joint state information"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]
            if i < len(msg.velocity):
                self.joint_velocities[name] = msg.velocity[i]

    def camera_callback(self, msg):
        """Process camera images for human detection and tracking"""
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            # In practice, this would run human detection and pose estimation
        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {e}')

    def camera_info_callback(self, msg):
        """Update camera calibration parameters"""
        self.camera_matrix = np.array(msg.k).reshape(3, 3)

    def human_command_callback(self, msg):
        """Process human commands"""
        self.human_command = msg.data
        self.process_human_command()

    def human_pose_callback(self, msg):
        """Update human hand pose for collaboration"""
        self.human_hand_pose = msg.pose
        self.check_human_robot_collision()

    def process_human_command(self):
        """Process and execute human commands"""
        if self.human_command is None:
            return

        command = self.human_command.lower()

        if 'pick' in command:
            self.current_task = 'picking'
            # Extract object from command (simplified)
            object_name = command.replace('pick', '').strip()
            self.start_pick_task(object_name)
        elif 'place' in command:
            self.current_task = 'placing'
            # Extract location from command (simplified)
            location = command.replace('place', '').strip()
            self.start_place_task(location)
        elif 'move' in command:
            self.current_task = 'moving'
            # Extract destination from command
            destination = command.replace('move', '').strip()
            self.start_move_task(destination)
        elif 'stop' in command:
            self.current_task = 'idle'
            self.stop_robot()

    def start_pick_task(self, object_name):
        """Start pick task based on human command"""
        self.get_logger().info(f'Starting pick task for object: {object_name}')
        # In practice, this would involve object recognition and grasp planning
        # For now, we'll simulate the task
        self.simulate_pick_task()

    def start_place_task(self, location):
        """Start place task based on human command"""
        self.get_logger().info(f'Starting place task at: {location}')
        # In practice, this would involve finding a suitable place location
        self.simulate_place_task()

    def start_move_task(self, destination):
        """Start move task based on human command"""
        self.get_logger().info(f'Starting move task to: {destination}')
        # In practice, this would involve navigation to the destination
        self.simulate_move_task()

    def simulate_pick_task(self):
        """Simulate pick task execution"""
        # This would involve actual manipulation in a real implementation
        self.get_logger().info('Simulating pick task execution...')
        # Add to task queue for execution
        self.task_queue.append({
            'type': 'pick',
            'status': 'pending',
            'timestamp': self.get_clock().now().to_msg()
        })

    def simulate_place_task(self):
        """Simulate place task execution"""
        self.get_logger().info('Simulating place task execution...')
        self.task_queue.append({
            'type': 'place',
            'status': 'pending',
            'timestamp': self.get_clock().now().to_msg()
        })

    def simulate_move_task(self):
        """Simulate move task execution"""
        self.get_logger().info('Simulating move task execution...')
        self.task_queue.append({
            'type': 'move',
            'status': 'pending',
            'timestamp': self.get_clock().now().to_msg()
        })

    def check_human_robot_collision(self):
        """Check for potential collisions with human"""
        if self.human_hand_pose is None:
            return

        # Get robot end-effector position
        # This is a simplified approach - in reality, you'd check all robot links
        ee_pos = self.get_end_effector_position()

        if ee_pos is not None:
            # Calculate distance to human hand
            human_pos = np.array([
                self.human_hand_pose.position.x,
                self.human_hand_pose.position.y,
                self.human_hand_pose.position.z
            ])

            distance = np.linalg.norm(ee_pos - human_pos)

            # Publish minimum distance
            dist_msg = Float32()
            dist_msg.data = float(distance)
            self.collision_distance_pub.publish(dist_msg)

            # Check if too close
            if distance < self.collision_threshold:
                self.collision_avoidance_active = True
                warning_msg = Bool()
                warning_msg.data = True
                self.collision_warning_pub.publish(warning_msg)

                # Visualize collision risk
                self.visualize_collision_risk(ee_pos, human_pos, distance)

                # Apply collision avoidance
                self.apply_collision_avoidance(ee_pos, human_pos)
            else:
                self.collision_avoidance_active = False
                warning_msg = Bool()
                warning_msg.data = False
                self.collision_warning_pub.publish(warning_msg)

    def get_end_effector_position(self):
        """Get current end-effector position (simplified)"""
        # In a real implementation, this would use forward kinematics
        # or get the actual end-effector pose from the robot
        # For this example, we'll return a simulated position
        try:
            # Try to get end-effector transform
            transform = self.tf_buffer.lookup_transform(
                'base_link', 'ee_link',  # Adjust link names as needed
                rclpy.time.Time(),
                timeout=rclpy.duration.Duration(seconds=0.1)
            )

            return np.array([
                transform.transform.translation.x,
                transform.transform.translation.y,
                transform.transform.translation.z
            ])
        except TransformException:
            # If transform not available, return None or simulated position
            return None

    def apply_collision_avoidance(self, robot_pos, human_pos):
        """Apply collision avoidance behavior"""
        # Calculate avoidance direction (away from human)
        avoidance_direction = robot_pos - human_pos
        avoidance_direction = avoidance_direction / np.linalg.norm(avoidance_direction)

        # Calculate avoidance magnitude based on distance
        distance_factor = max(0, (self.collision_threshold - np.linalg.norm(robot_pos - human_pos)) / self.collision_threshold)

        # Apply small adjustment to robot trajectory
        # In practice, this would modify the planned trajectory
        avoidance_vector = avoidance_direction * distance_factor * 0.1  # 10cm max adjustment

        self.get_logger().warn(f'Collision avoidance active! Moving by: {avoidance_vector}')

    def visualize_collision_risk(self, robot_pos, human_pos, distance):
        """Visualize collision risk in RViz"""
        marker_array = MarkerArray()

        # Line between robot and human
        line_marker = Marker()
        line_marker.header.frame_id = "base_link"
        line_marker.header.stamp = self.get_clock().now().to_msg()
        line_marker.ns = "collision_risk"
        line_marker.id = 0
        line_marker.type = Marker.LINE_STRIP
        line_marker.action = Marker.ADD

        line_marker.points = []
        p1 = PointStamped()
        p1.point.x = robot_pos[0]
        p1.point.y = robot_pos[1]
        p1.point.z = robot_pos[2]
        line_marker.points.append(p1.point)

        p2 = PointStamped()
        p2.point.x = human_pos[0]
        p2.point.y = human_pos[1]
        p2.point.z = human_pos[2]
        line_marker.points.append(p2.point)

        line_marker.scale.x = 0.02  # Line width

        # Color based on risk level
        risk_level = max(0, min(1, (self.collision_threshold - distance) / self.collision_threshold))
        line_marker.color.r = risk_level
        line_marker.color.g = 1.0 - risk_level
        line_marker.color.b = 0.0
        line_marker.color.a = 0.8

        marker_array.markers.append(line_marker)

        self.collision_marker_pub.publish(marker_array)

    def stop_robot(self):
        """Stop all robot motion"""
        # Stop arm
        arm_stop = JointTrajectory()
        arm_stop.joint_names = ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6']  # Adjust as needed
        arm_stop.header.stamp = self.get_clock().now().to_msg()

        point = JointTrajectoryPoint()
        point.positions = [0.0] * len(arm_stop.joint_names)
        point.velocities = [0.0] * len(arm_stop.joint_names)
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 0

        arm_stop.points = [point]
        self.arm_command_pub.publish(arm_stop)

        # Stop mobile base
        twist_stop = Twist()
        self.robot_twist_pub.publish(twist_stop)

    def collaborative_control_loop(self):
        """Main collaborative control loop"""
        # This would run as a timer callback in a real implementation
        # For now, it's a conceptual representation
        pass

def main(args=None):
    rclpy.init(args=args)
    collab_node = CollaborativeManipulationNode()

    try:
        rclpy.spin(collab_node)
    except KeyboardInterrupt:
        pass
    finally:
        collab_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

This chapter has covered the essential manipulation and control capabilities available in NVIDIA Isaac, including:

1. **Manipulation Stack Integration**: Integration with MoveIt and other manipulation frameworks
2. **GPU-Accelerated Planning**: Using GPU acceleration for grasp planning and trajectory optimization
3. **Reinforcement Learning for Manipulation**: Training manipulation policies using Isaac Sim
4. **Visual Servoing**: Precise control using visual feedback
5. **Grasp Planning**: Algorithms for generating and evaluating grasp poses
6. **Human-Robot Collaboration**: Safe and intuitive interaction between humans and robots
7. **Safety and Collision Avoidance**: Ensuring safe operation around humans and obstacles

The integration of these manipulation capabilities with Isaac's GPU acceleration and perception systems enables robots to perform complex manipulation tasks with high precision and safety. These capabilities are essential for applications requiring dexterous manipulation, such as manufacturing, logistics, and assistive robotics.