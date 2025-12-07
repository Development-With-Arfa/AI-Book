---
sidebar_position: 3
---

# Chapter 3: Bridging Python Agents to ROS Controllers

## Introduction to Python-ROS Integration

The integration of Python-based AI agents with ROS controllers is a critical aspect of modern robotics development. This chapter explores how to effectively bridge Python agents with ROS 2 controllers using the `rclpy` library, enabling sophisticated AI algorithms to control physical robots. This connection allows for advanced capabilities such as machine learning-based control, natural language processing for robot commands, and complex decision-making algorithms to be deployed on robotic platforms.

## Understanding rclpy

### What is rclpy?

`rclpy` is the Python client library for ROS 2, providing Python bindings for the ROS 2 client library (rcl). It enables Python developers to create ROS 2 nodes, publish and subscribe to topics, provide services, and execute actions. This library is essential for integrating Python-based AI agents with the ROS 2 ecosystem.

### Key Features of rclpy

- **Node Creation**: Create ROS 2 nodes in Python
- **Message Handling**: Publish and subscribe to ROS 2 messages
- **Service Calls**: Provide and call ROS 2 services
- **Action Execution**: Create and execute ROS 2 actions
- **Parameter Management**: Handle ROS 2 parameters
- **Timers and Callbacks**: Manage timed operations and asynchronous callbacks

### Installation and Setup

```bash
# Install rclpy via pip (if not already available through ROS 2 installation)
pip install rclpy

# Or install via apt on Ubuntu
sudo apt install python3-rclpy
```

## Creating Python Agents as ROS Nodes

### Basic Node Structure

```python
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
import time

class PythonAgentNode(Node):
    def __init__(self):
        super().__init__('python_agent_node')

        # Create QoS profile for reliable communication
        qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE
        )

        # Initialize any agent-specific components here
        self.agent_initialized = False
        self.get_logger().info('Python Agent Node initialized')

    def initialize_agent(self):
        """Initialize the Python agent components"""
        # Add agent initialization code here
        self.agent_initialized = True
        self.get_logger().info('Python Agent initialized successfully')
```

### Publishing Data from Python Agents

Python agents often need to publish processed data or decisions back to the ROS ecosystem. This can include sensor data processing results, AI decision outputs, or control commands.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import numpy as np

class PerceptionAgentNode(Node):
    def __init__(self):
        super().__init__('perception_agent_node')

        # Publisher for processed perception data
        self.detection_publisher = self.create_publisher(String, '/agent/detections', 10)
        self.velocity_publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        # Subscriber for raw sensor data
        self.laser_subscriber = self.create_subscription(
            LaserScan, '/scan', self.laser_callback, 10)

        # Timer for agent processing
        self.processing_timer = self.create_timer(0.1, self.process_perception)

        self.latest_scan = None
        self.get_logger().info('Perception Agent Node initialized')

    def laser_callback(self, msg):
        """Callback for laser scan data"""
        self.latest_scan = msg
        self.get_logger().debug('Received laser scan data')

    def process_perception(self):
        """Process sensor data and make decisions"""
        if self.latest_scan is None:
            return

        # Example: Detect obstacles in front of robot
        front_range = self.latest_scan.ranges[len(self.latest_scan.ranges)//2]

        if front_range < 1.0:  # Obstacle within 1 meter
            detection_msg = String()
            detection_msg.data = f'OBSTACLE_DETECTED: {front_range:.2f}m'
            self.detection_publisher.publish(detection_msg)

            # Send stop command
            cmd_vel = Twist()
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.0
            self.velocity_publisher.publish(cmd_vel)
        else:
            # Send forward command
            cmd_vel = Twist()
            cmd_vel.linear.x = 0.5
            cmd_vel.angular.z = 0.0
            self.velocity_publisher.publish(cmd_vel)
```

## AI Agent Integration Patterns

### Machine Learning Model Integration

Integrating trained ML models into ROS nodes allows for real-time decision making and control. Here's how to incorporate ML models into Python agents:

```python
import rclpy
from rclpy.node import Node
import tensorflow as tf
import numpy as np
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2

class MLDetectionNode(Node):
    def __init__(self):
        super().__init__('ml_detection_node')

        # Initialize CV bridge for image processing
        self.bridge = CvBridge()

        # Load pre-trained model (example)
        self.model = self.load_model()

        # Publishers and subscribers
        self.image_subscriber = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.detection_publisher = self.create_publisher(String, '/ml_detections', 10)

        self.get_logger().info('ML Detection Node initialized')

    def load_model(self):
        """Load the pre-trained model"""
        # Example: Load a TensorFlow model
        try:
            model = tf.keras.models.load_model('/path/to/model.h5')
            self.get_logger().info('ML model loaded successfully')
            return model
        except Exception as e:
            self.get_logger().error(f'Failed to load model: {e}')
            return None

    def image_callback(self, msg):
        """Process incoming image and run ML inference"""
        try:
            # Convert ROS image to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Preprocess image for model
            processed_image = self.preprocess_image(cv_image)

            # Run inference if model is loaded
            if self.model is not None:
                prediction = self.model.predict(np.expand_dims(processed_image, axis=0))
                detection_result = self.process_prediction(prediction)

                # Publish detection result
                result_msg = String()
                result_msg.data = detection_result
                self.detection_publisher.publish(result_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing image: {e}')

    def preprocess_image(self, image):
        """Preprocess image for ML model"""
        # Resize image to model input size
        resized = cv2.resize(image, (224, 224))
        # Normalize pixel values
        normalized = resized.astype(np.float32) / 255.0
        return normalized

    def process_prediction(self, prediction):
        """Process model prediction and return result string"""
        # Example: Simple classification result
        class_names = ['obstacle', 'clear', 'person', 'object']
        predicted_class = np.argmax(prediction[0])
        confidence = prediction[0][predicted_class]

        return f'{class_names[predicted_class]}: {confidence:.2f}'
```

### Reinforcement Learning Agent Integration

Reinforcement learning agents can be integrated to learn optimal control policies for robotic tasks:

```python
import rclpy
from rclpy.node import Node
import numpy as np
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import torch
import torch.nn as nn

class RLLearningNode(Node):
    def __init__(self):
        super().__init__('rl_learning_node')

        # RL agent components
        self.state_size = 8  # Example state size
        self.action_size = 2  # Linear and angular velocity
        self.rl_agent = self.initialize_rl_agent()

        # Publishers and subscribers
        self.odom_subscriber = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.action_publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        # Timer for RL decision making
        self.rl_timer = self.create_timer(0.05, self.rl_decision)  # 20 Hz

        self.current_state = None
        self.get_logger().info('Reinforcement Learning Node initialized')

    def initialize_rl_agent(self):
        """Initialize the RL agent"""
        # Example: Simple neural network for action selection
        class SimpleActor(nn.Module):
            def __init__(self, state_size, action_size):
                super(SimpleActor, self).__init__()
                self.fc1 = nn.Linear(state_size, 64)
                self.fc2 = nn.Linear(64, 64)
                self.fc3 = nn.Linear(64, action_size)

            def forward(self, x):
                x = torch.relu(self.fc1(x))
                x = torch.relu(self.fc2(x))
                x = torch.tanh(self.fc3(x))  # Actions in [-1, 1]
                return x

        return SimpleActor(self.state_size, self.action_size)

    def odom_callback(self, msg):
        """Update state from odometry data"""
        # Extract relevant state information
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        vx = msg.twist.twist.linear.x
        vy = msg.twist.twist.linear.y

        # Create state vector (simplified example)
        self.current_state = np.array([x, y, vx, vy, 0, 0, 0, 0])  # Add other state variables as needed

    def rl_decision(self):
        """Make RL-based decision"""
        if self.current_state is None:
            return

        # Convert state to tensor
        state_tensor = torch.FloatTensor(self.current_state).unsqueeze(0)

        # Get action from RL agent
        with torch.no_grad():
            action_tensor = self.rl_agent(state_tensor)
            action = action_tensor.numpy().squeeze()

        # Convert action to Twist message
        cmd_vel = Twist()
        cmd_vel.linear.x = float(action[0]) * 0.5  # Scale to reasonable range
        cmd_vel.angular.z = float(action[1]) * 1.0  # Scale to reasonable range

        # Publish action
        self.action_publisher.publish(cmd_vel)
```

## Controller Integration

### Connecting to Robot Controllers

Python agents often need to interface with robot controllers to execute commands. Here's how to properly connect and send commands:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from sensor_msgs.msg import JointState
from control_msgs.msg import JointTrajectoryControllerState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
import time

class ControllerInterfaceNode(Node):
    def __init__(self):
        super().__init__('controller_interface_node')

        # Publishers for different controller types
        self.joint_trajectory_publisher = self.create_publisher(
            JointTrajectory, '/joint_trajectory_controller/joint_trajectory', 10)
        self.velocity_publisher = self.create_publisher(
            Float32MultiArray, '/cmd_vel', 10)

        # Subscribers for controller feedback
        self.joint_state_subscriber = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.controller_state_subscriber = self.create_subscription(
            JointTrajectoryControllerState, '/joint_trajectory_controller/state',
            self.controller_state_callback, 10)

        # Timer for sending commands
        self.command_timer = self.create_timer(0.1, self.send_commands)

        self.joint_positions = {}
        self.controller_state = None

        self.get_logger().info('Controller Interface Node initialized')

    def joint_state_callback(self, msg):
        """Update joint positions from feedback"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]

    def controller_state_callback(self, msg):
        """Update controller state"""
        self.controller_state = msg

    def send_joint_trajectory_command(self, joint_names, positions, velocities=None, duration=1.0):
        """Send joint trajectory command to robot"""
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start.sec = int(duration)
        point.time_from_start.nanosec = int((duration - int(duration)) * 1e9)

        if velocities:
            point.velocities = velocities
        else:
            point.velocities = [0.0] * len(positions)

        trajectory_msg.points = [point]
        self.joint_trajectory_publisher.publish(trajectory_msg)

        self.get_logger().info(f'Sent joint trajectory command: {dict(zip(joint_names, positions))}')

    def send_velocity_command(self, linear_x, angular_z):
        """Send velocity command to robot"""
        cmd_msg = Float32MultiArray()
        cmd_msg.data = [linear_x, angular_z]
        self.velocity_publisher.publish(cmd_msg)

        self.get_logger().info(f'Sent velocity command: linear={linear_x}, angular={angular_z}')

    def send_commands(self):
        """Example command sending logic"""
        # This would be replaced with actual agent decision logic
        pass
```

## Advanced Integration Techniques

### Asynchronous Processing

For complex AI agents, asynchronous processing can improve performance:

```python
import rclpy
from rclpy.node import Node
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import MultiThreadedExecutor
import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
import time

class AsyncAgentNode(Node):
    def __init__(self):
        super().__init__('async_agent_node')

        # Create separate callback groups for different processing priorities
        self.high_priority_group = MutuallyExclusiveCallbackGroup()
        self.low_priority_group = MutuallyExclusiveCallbackGroup()

        # Publishers and subscribers
        self.high_priority_publisher = self.create_publisher(
            String, '/high_priority_commands', 10,
            callback_group=self.high_priority_group)
        self.low_priority_publisher = self.create_publisher(
            String, '/low_priority_data', 10,
            callback_group=self.low_priority_group)

        # Timers with different priorities
        self.high_priority_timer = self.create_timer(
            0.01, self.high_priority_task,  # 100 Hz
            callback_group=self.high_priority_group)
        self.low_priority_timer = self.create_timer(
            1.0, self.low_priority_task,  # 1 Hz
            callback_group=self.low_priority_group)

        # Thread pool for CPU-intensive tasks
        self.executor_pool = ThreadPoolExecutor(max_workers=4)

        self.get_logger().info('Async Agent Node initialized')

    def high_priority_task(self):
        """Time-critical task that must execute reliably"""
        # Critical control logic here
        # Should execute in under 10ms consistently
        start_time = time.time()

        # Example: Emergency stop check
        # ... critical safety checks ...

        execution_time = (time.time() - start_time) * 1000
        if execution_time > 10:
            self.get_logger().warn(f'High priority task took {execution_time:.2f}ms')

    def low_priority_task(self):
        """Non-time-critical task that can run asynchronously"""
        # Submit CPU-intensive task to thread pool
        future = self.executor_pool.submit(self.cpu_intensive_task)
        future.add_done_callback(self.task_completed_callback)

    def cpu_intensive_task(self):
        """Example CPU-intensive task"""
        # Simulate heavy computation
        time.sleep(0.5)  # Simulate processing time
        return "Task completed"

    def task_completed_callback(self, future):
        """Callback when async task completes"""
        try:
            result = future.result()
            self.get_logger().info(f'Async task completed: {result}')
        except Exception as e:
            self.get_logger().error(f'Async task failed: {e}')
```

### State Management and Memory

Maintaining state across different agent operations is crucial for coherent behavior:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
import json
import time
from collections import deque

class StatefulAgentNode(Node):
    def __init__(self):
        super().__init__('stateful_agent_node')

        # Publishers for different types of output
        self.command_publisher = self.create_publisher(String, '/agent_commands', 10)
        self.state_publisher = self.create_publisher(String, '/agent_state', 10)

        # Timer for state updates
        self.state_timer = self.create_timer(0.5, self.publish_state)

        # Agent state management
        self.agent_state = {
            'current_task': 'idle',
            'task_history': [],
            'memory': {},
            'execution_context': {},
            'timestamp': time.time()
        }

        # History buffer for tracking recent states
        self.state_history = deque(maxlen=100)

        self.get_logger().info('Stateful Agent Node initialized')

    def update_task(self, task_name, task_data=None):
        """Update current task and add to history"""
        previous_task = self.agent_state['current_task']

        # Add previous task to history
        if previous_task != 'idle':
            self.agent_state['task_history'].append({
                'task': previous_task,
                'completed_at': time.time(),
                'data': task_data
            })

        # Update current task
        self.agent_state['current_task'] = task_name
        self.agent_state['timestamp'] = time.time()

        # Add to history buffer
        self.state_history.append(dict(self.agent_state))

        self.get_logger().info(f'Task updated: {previous_task} -> {task_name}')

    def update_memory(self, key, value):
        """Update agent memory with new information"""
        self.agent_state['memory'][key] = {
            'value': value,
            'timestamp': time.time(),
            'updated_by': self.get_name()
        }

    def get_memory(self, key, default=None):
        """Retrieve value from agent memory"""
        entry = self.agent_state['memory'].get(key, None)
        if entry:
            # Check if memory is still valid (not too old)
            if time.time() - entry['timestamp'] < 300:  # 5 minutes
                return entry['value']
        return default

    def publish_state(self):
        """Publish current agent state"""
        state_msg = String()
        state_msg.data = json.dumps(self.agent_state, indent=2)
        self.state_publisher.publish(state_msg)

    def get_recent_states(self, count=10):
        """Get recent states from history"""
        return list(self.state_history)[-count:]
```

## Error Handling and Robustness

### Graceful Error Handling

Robust error handling is essential for reliable agent operation:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import traceback
import sys
from enum import Enum

class AgentState(Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"
    RECOVERING = "recovering"

class RobustAgentNode(Node):
    def __init__(self):
        super().__init__('robust_agent_node')

        self.error_publisher = self.create_publisher(String, '/agent_errors', 10)
        self.status_publisher = self.create_publisher(String, '/agent_status', 10)

        self.current_state = AgentState.IDLE
        self.error_count = 0
        self.max_errors = 5
        self.recovery_attempts = 0
        self.max_recovery_attempts = 3

        # Timer for main processing loop
        self.main_timer = self.create_timer(0.1, self.main_loop)

        self.get_logger().info('Robust Agent Node initialized')

    def safe_execute(self, func, *args, **kwargs):
        """Safely execute a function with error handling"""
        try:
            self.current_state = AgentState.PROCESSING
            result = func(*args, **kwargs)
            self.current_state = AgentState.IDLE
            self.error_count = 0  # Reset error count on success
            return result
        except Exception as e:
            self.handle_error(e, func.__name__)
            return None

    def handle_error(self, error, function_name):
        """Handle errors gracefully"""
        self.current_state = AgentState.ERROR
        self.error_count += 1

        error_info = {
            'function': function_name,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'error_count': self.error_count,
            'timestamp': self.get_clock().now().to_msg()
        }

        self.get_logger().error(f'Error in {function_name}: {error}')

        # Publish error information
        error_msg = String()
        error_msg.data = str(error_info)
        self.error_publisher.publish(error_msg)

        # Check if we should attempt recovery
        if self.error_count < self.max_errors:
            self.attempt_recovery()
        else:
            self.get_logger().fatal('Max error count reached. Shutting down gracefully.')
            rclpy.shutdown()

    def attempt_recovery(self):
        """Attempt to recover from error state"""
        self.current_state = AgentState.RECOVERING
        self.recovery_attempts += 1

        try:
            # Implement recovery logic here
            self.get_logger().info(f'Attempting recovery (attempt {self.recovery_attempts})')

            # Example recovery steps:
            # 1. Reset any problematic state
            # 2. Reinitialize components if needed
            # 3. Wait before resuming normal operation

            time.sleep(1.0)  # Brief pause before recovery

            self.current_state = AgentState.IDLE
            self.get_logger().info('Recovery successful')

        except Exception as recovery_error:
            self.get_logger().error(f'Recovery failed: {recovery_error}')
            if self.recovery_attempts >= self.max_recovery_attempts:
                self.get_logger().fatal('Max recovery attempts reached. Shutting down.')
                rclpy.shutdown()

    def main_loop(self):
        """Main processing loop with error handling"""
        # Example: Call a function that might fail
        self.safe_execute(self.process_sensor_data)

    def process_sensor_data(self):
        """Example function that might raise an exception"""
        # Simulate some processing that could fail
        import random
        if random.random() < 0.1:  # 10% chance of failure for demonstration
            raise ValueError("Simulated sensor processing error")

        # Normal processing
        self.get_logger().debug('Sensor data processed successfully')
```

## Performance Optimization

### Efficient Message Handling

Optimizing message handling for performance-critical applications:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image
from std_msgs.msg import Header
import time
from collections import defaultdict

class OptimizedAgentNode(Node):
    def __init__(self):
        super().__init__('optimized_agent_node')

        # Use appropriate QoS profiles for performance
        from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

        # For sensor data - use best effort for high-frequency data
        sensor_qos = QoSProfile(
            depth=1,  # Keep only latest message to reduce memory usage
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST
        )

        # For control commands - use reliable delivery
        control_qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST
        )

        # Subscribers with optimized QoS
        self.scan_subscriber = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, sensor_qos)
        self.image_subscriber = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, sensor_qos)

        # Timer for processing
        self.process_timer = self.create_timer(0.033, self.process_data)  # ~30 Hz

        # Data buffers for processing
        self.scan_buffer = []
        self.image_buffer = []

        # Performance monitoring
        self.processing_times = defaultdict(list)

        self.get_logger().info('Optimized Agent Node initialized')

    def scan_callback(self, msg):
        """Optimized scan callback - minimal processing"""
        # Store reference to message, don't copy data unnecessarily
        self.scan_buffer.append((msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9, msg))

        # Keep only recent scans (last 0.5 seconds)
        current_time = time.time()
        self.scan_buffer = [scan for scan in self.scan_buffer
                           if current_time - scan[0] < 0.5]

    def image_callback(self, msg):
        """Optimized image callback - minimal processing"""
        # Store reference to message
        self.image_buffer.append((msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9, msg))

        # Keep only recent images (last 1 second)
        current_time = time.time()
        self.image_buffer = [img for img in self.image_buffer
                            if current_time - img[0] < 1.0]

    def process_data(self):
        """Process buffered data efficiently"""
        start_time = time.time()

        # Process latest scan if available
        if self.scan_buffer:
            latest_scan_time, latest_scan = self.scan_buffer[-1]
            self.process_scan_efficiently(latest_scan)

        # Process latest image if available
        if self.image_buffer:
            latest_image_time, latest_image = self.image_buffer[-1]
            self.process_image_efficiently(latest_image)

        # Record processing time
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        self.processing_times['process_data'].append(processing_time)

        # Log performance if it's taking too long
        if processing_time > 33:  # More than 1/30th of a second
            self.get_logger().warn(f'Processing took {processing_time:.2f}ms')

    def process_scan_efficiently(self, scan_msg):
        """Efficient scan processing - avoid unnecessary copies"""
        # Example: Simple obstacle detection
        if len(scan_msg.ranges) > 0:
            center_idx = len(scan_msg.ranges) // 2
            front_distance = scan_msg.ranges[center_idx]

            if front_distance < 0.5:  # Obstacle within 0.5m
                self.get_logger().info(f'Obstacle detected at {front_distance:.2f}m')

    def process_image_efficiently(self, image_msg):
        """Efficient image processing - avoid unnecessary copies"""
        # Example: Log image info without processing
        self.get_logger().debug(f'Image received: {image_msg.width}x{image_msg.height}')
```

## Integration Best Practices

### Design Patterns for Agent-Controller Integration

```python
import rclpy
from rclpy.node import Node
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json

class ControllerBase(ABC):
    """Abstract base class for robot controllers"""

    @abstractmethod
    def send_command(self, command: Dict[str, Any]) -> bool:
        """Send command to controller"""
        pass

    @abstractmethod
    def get_feedback(self) -> Dict[str, Any]:
        """Get current state from controller"""
        pass

class ROSControllerAdapter(ControllerBase):
    """Adapter to connect Python agents to ROS controllers"""

    def __init__(self, node: Node):
        self.node = node
        self.publishers = {}
        self.subscribers = {}
        self.current_state = {}

    def send_command(self, command: Dict[str, Any]) -> bool:
        """Send command to ROS controller"""
        try:
            command_type = command.get('type')

            if command_type == 'velocity':
                self._send_velocity_command(command)
            elif command_type == 'trajectory':
                self._send_trajectory_command(command)
            elif command_type == 'service':
                self._call_service_command(command)
            else:
                self.node.get_logger().error(f'Unknown command type: {command_type}')
                return False

            return True
        except Exception as e:
            self.node.get_logger().error(f'Error sending command: {e}')
            return False

    def _send_velocity_command(self, command: Dict[str, Any]):
        """Send velocity command"""
        from geometry_msgs.msg import Twist
        cmd_vel = Twist()
        cmd_vel.linear.x = command.get('linear_x', 0.0)
        cmd_vel.linear.y = command.get('linear_y', 0.0)
        cmd_vel.linear.z = command.get('linear_z', 0.0)
        cmd_vel.angular.x = command.get('angular_x', 0.0)
        cmd_vel.angular.y = command.get('angular_y', 0.0)
        cmd_vel.angular.z = command.get('angular_z', 0.0)

        if 'cmd_vel_publisher' not in self.publishers:
            self.publishers['cmd_vel'] = self.node.create_publisher(Twist, '/cmd_vel', 10)

        self.publishers['cmd_vel'].publish(cmd_vel)

    def _send_trajectory_command(self, command: Dict[str, Any]):
        """Send trajectory command"""
        from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
        traj_msg = JointTrajectory()
        traj_msg.joint_names = command.get('joint_names', [])

        point = JointTrajectoryPoint()
        point.positions = command.get('positions', [])
        point.velocities = command.get('velocities', [0.0] * len(point.positions))
        point.accelerations = command.get('accelerations', [0.0] * len(point.positions))

        duration = command.get('duration', 1.0)
        point.time_from_start.sec = int(duration)
        point.time_from_start.nanosec = int((duration - int(duration)) * 1e9)

        traj_msg.points = [point]

        topic = command.get('topic', '/joint_trajectory_controller/joint_trajectory')
        if topic not in self.publishers:
            self.publishers[topic] = self.node.create_publisher(JointTrajectory, topic, 10)

        self.publishers[topic].publish(traj_msg)

    def get_feedback(self) -> Dict[str, Any]:
        """Get current state from controller"""
        return self.current_state

class AgentControllerInterface(Node):
    """Main interface for connecting agents to controllers"""

    def __init__(self):
        super().__init__('agent_controller_interface')

        # Initialize controller adapter
        self.controller = ROSControllerAdapter(self)

        # Agent state
        self.agent_memory = {}
        self.current_task = None

        # Timer for agent execution
        self.agent_timer = self.create_timer(0.1, self.agent_step)

        self.get_logger().info('Agent-Controller Interface initialized')

    def agent_step(self):
        """Main agent execution step"""
        try:
            # Get current state from controller
            state = self.controller.get_feedback()

            # Make decision based on state
            command = self.make_decision(state)

            # Send command to controller
            if command:
                success = self.controller.send_command(command)
                if not success:
                    self.get_logger().error('Failed to send command to controller')

        except Exception as e:
            self.get_logger().error(f'Error in agent step: {e}')

    def make_decision(self, state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Make decision based on current state"""
        # This is where the AI agent logic would go
        # For example, this could call a neural network,
        # execute a behavior tree, or use rule-based logic

        # Example: Simple obstacle avoidance
        if state.get('obstacle_detected', False):
            return {
                'type': 'velocity',
                'linear_x': 0.0,
                'angular_z': 0.5  # Turn right to avoid obstacle
            }

        # Example: Move forward if no obstacle
        return {
            'type': 'velocity',
            'linear_x': 0.5,
            'angular_z': 0.0
        }

def main(args=None):
    rclpy.init(args=args)
    agent_node = AgentControllerInterface()

    try:
        rclpy.spin(agent_node)
    except KeyboardInterrupt:
        pass
    finally:
        agent_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

This chapter has covered the essential techniques for bridging Python agents with ROS controllers using `rclpy`. We've explored:

1. **Basic rclpy integration**: Creating nodes, publishers, subscribers, and handling messages
2. **AI agent patterns**: Integrating machine learning models, reinforcement learning agents, and stateful systems
3. **Controller interfaces**: Connecting to robot controllers and sending commands
4. **Advanced techniques**: Asynchronous processing, state management, and performance optimization
5. **Robust error handling**: Graceful error management and recovery strategies
6. **Best practices**: Design patterns and architectural considerations for agent-controller integration

The integration of Python agents with ROS controllers enables sophisticated robotic applications that leverage the power of modern AI while maintaining the reliability and real-time capabilities of ROS. By following the patterns and practices outlined in this chapter, developers can create robust, scalable systems that bridge the gap between high-level AI decision-making and low-level robot control.

In the next chapter, we'll explore URDF (Unified Robot Description Format) for humanoid robots, which provides the foundation for describing robot kinematics and dynamics that these agents will interact with.