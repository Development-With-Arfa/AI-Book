---
sidebar_position: 2
---

# ROS 2 Nodes, Topics, and Services

## Introduction to ROS 2 Architecture

ROS 2 (Robot Operating System 2) is a flexible framework for writing robot software. It's a collection of tools, libraries, and conventions that aim to simplify the task of creating complex and robust robot behavior across a wide variety of robot platforms. At its core, ROS 2 provides a communication infrastructure that allows different components of a robot system to communicate with each other.

## Core Communication Concepts

### Nodes

A **Node** is an executable that uses ROS 2 to communicate with other nodes. Nodes are the fundamental building blocks of a ROS 2 program. Each node is designed to perform a specific task, such as:

- Sensor data processing
- Control algorithm execution
- Path planning
- Visualization
- Hardware interface management

Nodes are organized into a distributed system where multiple nodes can run on different machines but still communicate seamlessly.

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

## Practical Implementation

### Creating a Node in Python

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

### Publisher-Subscriber Pattern

The publisher-subscriber pattern is fundamental to ROS 2:

1. **Publisher Node**: Creates messages and sends them to a topic
2. **Topic**: Acts as a channel for message distribution
3. **Subscriber Node**: Receives messages from the topic

This pattern enables loose coupling between nodes, allowing for flexible system design.

### Service Client-Server Pattern

```python
# Service Server
class MinimalService(Node):
    def __init__(self):
        super().__init__('minimal_service')
        self.srv = self.create_service(AddTwoInts, 'add_two_ints', self.add_two_ints_callback)

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Incoming request\na: {request.a}, b: {request.b}')
        return response
```

## Quality of Service (QoS) Settings

ROS 2 provides Quality of Service settings that allow fine-tuning of communication behavior:

- **Reliability**: Best effort vs. reliable delivery
- **Durability**: Volatile vs. transient local
- **History**: Keep all vs. keep last N messages
- **Deadline**: Maximum time between consecutive messages

These settings are crucial for real-time and safety-critical applications.

## Best Practices

1. **Node Design**: Keep nodes focused on single responsibilities
2. **Topic Naming**: Use descriptive, hierarchical names (e.g., `/arm/joint_states`)
3. **Message Types**: Use standard message types when possible
4. **Resource Management**: Properly handle node lifecycle and cleanup
5. **Error Handling**: Implement robust error handling and recovery

## Advanced Topics

### Actions

Actions are a third communication paradigm in ROS 2 that support long-running tasks with feedback:

- Goal: Request to perform an action
- Feedback: Continuous updates during execution
- Result: Final outcome of the action

### Parameters

Nodes can have configurable parameters that can be changed at runtime:

- Dynamic reconfiguration
- Hierarchical parameter organization
- Type safety and validation

## Summary

Understanding ROS 2's communication architecture is fundamental to building robust robotic systems. The combination of nodes, topics, and services provides a flexible and scalable framework for complex robot applications. In the next lesson, we'll explore how to bridge AI agents written in Python with ROS controllers using rclpy.