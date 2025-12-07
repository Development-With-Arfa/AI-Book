---
sidebar_position: 4
---

# Understanding URDF (Unified Robot Description Format) for Humanoids

## Introduction to URDF

**URDF (Unified Robot Description Format)** is an XML-based format used to describe robot models in ROS. For humanoid robots, URDF is particularly important as it defines the complex kinematic structure, joint configurations, and physical properties necessary for simulation and control. URDF enables ROS tools to understand the robot's physical structure and kinematic relationships.

## URDF Fundamentals

### Basic Structure

A URDF file contains:

- **Links**: Rigid parts of the robot (e.g., torso, limbs, head)
- **Joints**: Connections between links with specific degrees of freedom
- **Materials**: Visual properties for rendering
- **Gazebo Plugins**: Simulation-specific configurations

### Key Concepts for Humanoids

Humanoid robots have unique characteristics that require special consideration in URDF:

- **Bipedal Structure**: Two legs for locomotion
- **Anthropomorphic Design**: Human-like proportions and joint configurations
- **Complex Kinematics**: Multiple degrees of freedom for natural movement
- **Balance Requirements**: Center of mass considerations

## URDF for Humanoid Robots

### Basic Humanoid Structure

A typical humanoid URDF includes:

```
base_link (torso)
├── head
├── left_arm
│   ├── left_forearm
│   └── left_hand
├── right_arm
│   ├── right_forearm
│   └── right_hand
├── left_leg
│   ├── left_lower_leg
│   └── left_foot
└── right_leg
    ├── right_lower_leg
    └── right_foot
```

### URDF XML Structure for Humanoids

```xml
<?xml version="1.0"?>
<robot name="humanoid_robot">
  <!-- Torso/Body -->
  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.3 0.2 0.5"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.3 0.2 0.5"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="10"/>
      <inertia ixx="1.0" ixy="0.0" ixz="0.0" iyy="1.0" iyz="0.0" izz="1.0"/>
    </inertial>
  </link>

  <!-- Head -->
  <link name="head">
    <visual>
      <geometry>
        <sphere radius="0.1"/>
      </geometry>
      <material name="white">
        <color rgba="1 1 1 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <sphere radius="0.1"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="2"/>
      <inertia ixx="0.02" ixy="0.0" ixz="0.0" iyy="0.02" iyz="0.0" izz="0.02"/>
    </inertial>
  </link>

  <!-- Neck Joint -->
  <joint name="neck_joint" type="revolute">
    <parent link="base_link"/>
    <child link="head"/>
    <origin xyz="0 0 0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="100" velocity="1"/>
  </joint>

  <!-- Left Arm Chain -->
  <link name="left_shoulder">
    <visual>
      <geometry>
        <box size="0.15 0.1 0.1"/>
      </geometry>
    </visual>
    <collision>
      <geometry>
        <box size="0.15 0.1 0.1"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.01"/>
    </inertial>
  </link>

  <joint name="left_shoulder_joint" type="revolute">
    <parent link="base_link"/>
    <child link="left_shoulder"/>
    <origin xyz="0.15 0.1 0.1" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="50" velocity="2"/>
  </joint>

  <!-- Additional links and joints for complete arm -->
  <link name="left_upper_arm">
    <visual>
      <geometry>
        <cylinder length="0.3" radius="0.05"/>
      </geometry>
    </visual>
    <collision>
      <geometry>
        <cylinder length="0.3" radius="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1.5"/>
      <inertia ixx="0.02" ixy="0.0" ixz="0.0" iyy="0.02" iyz="0.0" izz="0.005"/>
    </inertial>
  </link>

  <joint name="left_upper_arm_joint" type="revolute">
    <parent link="left_shoulder"/>
    <child link="left_upper_arm"/>
    <origin xyz="0.1 0 -0.05" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-2.0" upper="2.0" effort="50" velocity="2"/>
  </joint>
</robot>
```

## Joint Types for Humanoids

### Revolute Joints
- Allow rotation around a single axis
- Used for: elbow, knee, shoulder, hip joints
- Range of motion limitations important for human-like movement

### Continuous Joints
- Allow unlimited rotation around a single axis
- Used for: neck rotation, wrist rotation

### Fixed Joints
- No movement between links
- Used for: attaching sensors, fixed components

### Prismatic Joints
- Linear motion along an axis
- Used for: telescoping mechanisms, linear actuators

## Kinematic Chains in Humanoids

### Forward Kinematics
- Computing end-effector position from joint angles
- Critical for: reaching, manipulation, walking

### Inverse Kinematics
- Computing joint angles from desired end-effector position
- Essential for: balance, step planning, object interaction

### Kinematic Trees
- Multiple branches from a single base (e.g., arms, legs)
- Complex for humanoid balance and coordination

## Physical Properties

### Mass and Inertia
- Accurate values crucial for realistic simulation
- Affects balance, stability, and control

### Center of Mass
- Critical for humanoid balance
- Must be computed for entire robot and individual components

### Friction and Damping
- Affects contact dynamics
- Important for stable walking and manipulation

## Visual and Collision Models

### Visual Elements
- Appearance in simulation and visualization
- May be simplified for performance

### Collision Elements
- Used for physics simulation and collision detection
- Often simplified for computational efficiency

### Inertial Elements
- Mass properties for dynamics simulation
- Must be physically accurate

## Advanced URDF Features for Humanoids

### Transmission Elements
```xml
<transmission name="left_shoulder_trans">
  <type>transmission_interface/SimpleTransmission</type>
  <joint name="left_shoulder_joint">
    <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
  </joint>
  <actuator name="left_shoulder_motor">
    <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
    <mechanicalReduction>1</mechanicalReduction>
  </actuator>
</transmission>
```

### Gazebo Plugins
```xml
<gazebo reference="base_link">
  <material>Gazebo/Blue</material>
  <mu1>0.2</mu1>
  <mu2>0.2</mu2>
</gazebo>
```

### Mimic Joints
For symmetrical movements:
```xml
<joint name="right_elbow_joint" type="revolute">
  <parent link="right_forearm"/>
  <child link="right_hand"/>
  <origin xyz="0.15 0 0" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="0" upper="2.5" effort="20" velocity="2"/>
  <mimic joint="left_elbow_joint" multiplier="1" offset="0"/>
</joint>
```

## URDF Tools and Validation

### xacro (XML Macros)
- Simplifies complex URDF creation
- Allows parameterization and reuse
- Reduces redundancy

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="humanoid">
  <xacro:property name="M_PI" value="3.1415926535897931" />

  <xacro:macro name="simple_arm" params="prefix parent *origin">
    <link name="${prefix}_upper_arm">
      <visual>
        <geometry>
          <cylinder length="0.3" radius="0.05"/>
        </geometry>
      </visual>
      <collision>
        <geometry>
          <cylinder length="0.3" radius="0.05"/>
        </geometry>
      </collision>
    </link>
  </xacro:macro>
</robot>
```

### URDF Validation
- Use `check_urdf` command to validate syntax
- Visualize in RViz to verify structure
- Test in Gazebo for simulation compatibility

## Best Practices for Humanoid URDF

### 1. Realistic Proportions
- Use human-like proportions for accurate simulation
- Consider ergonomics and anthropomorphic design

### 2. Accurate Inertial Properties
- Calculate mass properties carefully
- Use CAD software for complex shapes

### 3. Appropriate Joint Limits
- Set realistic range of motion
- Consider physical constraints of actuators

### 4. Proper Base Link
- Place base_link at the robot's center of mass or pelvis
- Ensure proper orientation for kinematic calculations

### 5. Consistent Naming
- Use descriptive, consistent joint and link names
- Follow ROS conventions (e.g., "left_arm_joint" not "l_arm_jnt")

## Common Pitfalls and Solutions

### Pitfall 1: Floating Base
**Problem**: Robot doesn't stay on ground in simulation
**Solution**: Ensure proper fixed joint or use floating joint for base

### Pitfall 2: Unstable Simulation
**Problem**: Robot falls apart or behaves erratically
**Solution**: Verify mass properties and joint constraints

### Pitfall 3: Inverse Kinematics Issues
**Problem**: IK solvers fail to find solutions
**Solution**: Check joint limits and kinematic chain completeness

## Integration with ROS Tools

### Robot State Publisher
- Publishes TF transforms for the robot structure
- Essential for navigation and manipulation

### Joint State Publisher
- Publishes current joint positions
- Used for visualization and control

### MoveIt! Integration
- Planning and execution for manipulation tasks
- Requires proper URDF with semantic information

## Summary

URDF is fundamental to humanoid robotics, providing the necessary description for simulation, visualization, and control. Creating an accurate and efficient URDF for a humanoid robot requires careful attention to physical properties, kinematic structure, and joint configurations. The proper use of URDF enables sophisticated humanoid behaviors including walking, manipulation, and interaction with the environment. In the next lesson, we'll summarize Module 1 and discuss practical applications of ROS 2 in humanoid robotics.