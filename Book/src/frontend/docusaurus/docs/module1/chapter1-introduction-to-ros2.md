---
sidebar_position: 1
---

# Chapter 1: Introduction to ROS 2

## Overview

Robot Operating System 2 (ROS 2) is a flexible framework for writing robot software. It's a collection of tools, libraries, and conventions that aim to simplify the task of creating complex and robust robot behavior across a wide variety of robot platforms. Unlike traditional software frameworks, ROS 2 is configured as a network of processes (potentially distributed across different machines) that perform processing on a stream of data known as topics.

## What is ROS 2?

ROS 2 is the second generation of the Robot Operating System. While it maintains the same core principles as its predecessor, it addresses many of the limitations of ROS 1, particularly in the areas of:

- **Real-time support**: Enhanced capabilities for real-time systems
- **Deterministic behavior**: Predictable timing and execution
- **Security**: Built-in security frameworks for safe robot deployment
- **Scalability**: Support for complex multi-robot systems
- **Industry adoption**: Growing ecosystem and commercial support

### Key Characteristics

1. **Distributed Architecture**: ROS 2 uses a distributed architecture that allows nodes to run on different machines while communicating seamlessly.

2. **Language Agnostic**: Supports multiple programming languages including C++, Python, Java, and others.

3. **Middleware Independence**: Built on DDS (Data Distribution Service) which provides communication infrastructure.

4. **Real-time Capabilities**: Designed with real-time performance in mind for time-critical applications.

## Core Concepts

### Nodes

A **Node** is an executable that uses ROS 2 to communicate with other nodes. Nodes are the fundamental building blocks of a ROS 2 program. Each node is designed to perform a specific task, such as:

- Sensor data processing
- Control algorithm execution
- Path planning
- Visualization
- Hardware interface management

Nodes are organized into a distributed system where multiple nodes can run on different machines but still communicate seamlessly.

```python
import rclpy
from rclpy.node import Node

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello World: {self.i}'
        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.i += 1
```

### Topics and Publishers/Subscribers

**Topics** enable asynchronous communication between nodes using a publish/subscribe model. Key characteristics include:

- **Publishers** send messages to topics
- **Subscribers** receive messages from topics
- Communication is many-to-many: multiple publishers can publish to the same topic, and multiple subscribers can subscribe to the same topic
- Messages are sent without expecting a direct response
- Uses Data Distribution Service (DDS) as the underlying communication layer

Example use cases:
- Sensor data broadcasting (camera images, LIDAR scans)
- Robot state information (joint positions, odometry)
- Command streams (velocity commands)

### Services

**Services** enable synchronous request/response communication between nodes. Key characteristics include:

- One-to-one communication: one client requests, one server responds
- Synchronous: the client waits for a response before continuing
- Request/Response pattern with defined message types
- Useful for operations that require confirmation or specific results

Example use cases:
- Robot calibration
- Map saving/retrieval
- Complex computational tasks
- Action execution confirmation

## ROS 2 Architecture

### Client Libraries

ROS 2 provides client libraries for different programming languages:

- **rclcpp**: C++ client library
- **rclpy**: Python client library
- **rcljava**: Java client library
- **rclnodejs**: Node.js client library

### DDS Implementations

ROS 2 uses DDS (Data Distribution Service) as its middleware. Several DDS implementations are supported:

- **Fast DDS** (formerly Fast RTPS): Default implementation
- **Cyclone DDS**: Lightweight implementation
- **RTI Connext DDS**: Commercial implementation
- **OpenSplice DDS**: Open-source implementation

### Quality of Service (QoS)

ROS 2 provides Quality of Service settings that allow fine-tuning of communication behavior:

- **Reliability**: Best effort vs. reliable delivery
- **Durability**: Volatile vs. transient local
- **History**: Keep all vs. keep last N messages
- **Deadline**: Maximum time between consecutive messages

These settings are crucial for real-time and safety-critical applications.

## Installation and Setup

### System Requirements

- **Operating Systems**: Ubuntu 20.04/22.04, Windows 10/11, macOS
- **Python**: Version 3.8 or higher
- **CMake**: Version 3.12 or higher
- **GCC**: Version 7.4.0 or higher (Linux)

### Installation Methods

#### Binary Installation (Recommended)

For Ubuntu/Debian:
```bash
# Add the ROS 2 apt repository
sudo apt update && sudo apt install curl gnupg
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install ros-humble-desktop
```

For Windows, follow the official installation guide with Chocolatey or manual installation.

#### From Source (Advanced)

Building from source allows for custom configurations and development:
```bash
git clone -b humble https://github.com/ros2/ros2.git
cd ros2
src/ros2/rosdep/install_rosdep.py
rosdep install --from-paths src --ignore-src -y
colcon build --symlink-install
```

## ROS 2 Ecosystem

### Core Packages

- **rcl**: ROS Client Library implementations
- **rclcpp**: C++ client library
- **rclpy**: Python client library
- **rmw**: ROS Middleware Interface
- **rosbag2**: Recording and playback of ROS data
- **rviz2**: 3D visualization tool for ROS

### Navigation and Control

- **Navigation2**: Advanced navigation stack
- **MoveIt2**: Motion planning framework
- **Controllers**: Hardware interface and controller managers
- **Robot State Publisher**: Publishes coordinate transforms

### Perception and Simulation

- **Vision**: Computer vision and image processing
- **Lidar**: LiDAR processing and point cloud operations
- **Gazebo**: Robot simulation environment
- **Isaac Sim**: NVIDIA's simulation platform

## Best Practices

### Node Design
1. **Single Responsibility**: Keep nodes focused on single responsibilities
2. **Error Handling**: Implement robust error handling and recovery
3. **Resource Management**: Properly handle node lifecycle and cleanup
4. **Parameter Configuration**: Use ROS parameters for configuration

### Communication Patterns
1. **Topic Naming**: Use descriptive, hierarchical names (e.g., `/arm/joint_states`)
2. **Message Types**: Use standard message types when possible
3. **Rate Limiting**: Avoid overwhelming the system with high-frequency publications
4. **Buffer Management**: Use appropriate queue sizes for subscribers

### Performance Optimization
1. **Threading**: Use appropriate threading models for real-time performance
2. **Memory Management**: Minimize memory allocations in tight loops
3. **Data Transfer**: Use shared memory for large data transfers when possible
4. **Profiling**: Regularly profile nodes to identify bottlenecks

## ROS 2 vs ROS 1

| Feature | ROS 1 | ROS 2 |
|---------|-------|-------|
| Middleware | Custom | DDS-based |
| Real-time Support | Limited | Enhanced |
| Security | None | Built-in |
| Multi-machine | Possible | Native |
| Language Support | C++, Python | Many languages |
| License | BSD | Apache 2.0 |

## Looking Ahead

ROS 2 provides the foundation for modern robotics development. Its distributed architecture, real-time capabilities, and extensive ecosystem make it suitable for both research and commercial applications. In the next chapter, we'll explore how to build distributed robotic systems using ROS 2's communication patterns and middleware capabilities.

## Exercises

1. Create a simple publisher node that publishes a counter value every second
2. Implement a subscriber that listens to the counter and logs received values
3. Create a service server that adds two numbers and a client that calls it
4. Experiment with different QoS settings and observe their effects on communication