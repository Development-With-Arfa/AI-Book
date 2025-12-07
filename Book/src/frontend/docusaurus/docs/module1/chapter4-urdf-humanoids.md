---
sidebar_position: 4
---

# Chapter 4: URDF (Unified Robot Description Format) for Humanoids

## Introduction to URDF

The Unified Robot Description Format (URDF) is an XML-based format used extensively in ROS for representing robot models. It provides a complete description of a robot's physical and kinematic properties, including links, joints, inertial properties, visual and collision geometry, and sensors. For humanoid robots, URDF becomes particularly important as it must accurately represent the complex kinematic structure of a human-like form with multiple degrees of freedom.

### URDF in the ROS Ecosystem

URDF serves as the standard format for robot description in ROS and ROS 2, enabling:

- **Robot State Publishing**: The robot_state_publisher node uses URDF to compute and publish coordinate transforms
- **Simulation**: Gazebo and other simulators use URDF to create accurate physics models
- **Motion Planning**: Planning frameworks like MoveIt use URDF for kinematic and geometric information
- **Visualization**: RViz uses URDF for robot visualization and debugging

## URDF Structure and Components

### Basic URDF Elements

A URDF file consists of several key elements that define the robot's structure:

```xml
<?xml version="1.0"?>
<robot name="humanoid_robot" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Links define rigid bodies -->
  <link name="base_link">
    <inertial>
      <mass value="1.0"/>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.2 0.2 0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>

    <collision>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.2 0.2 0.2"/>
      </geometry>
    </collision>
  </link>

  <!-- Joints connect links -->
  <joint name="base_to_torso" type="fixed">
    <parent link="base_link"/>
    <child link="torso_link"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
  </joint>

  <link name="torso_link">
    <visual>
      <origin xyz="0 0 0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.1" length="0.4"/>
      </geometry>
    </visual>
    <collision>
      <origin xyz="0 0 0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.1" length="0.4"/>
      </geometry>
    </collision>
  </link>
</robot>
```

### Links

Links represent rigid bodies in the robot. Each link contains:

- **Inertial properties**: Mass, center of mass, and inertia tensor
- **Visual properties**: How the link appears in simulation and visualization
- **Collision properties**: How the link interacts with physics simulation

### Joints

Joints define the connections between links and specify how they can move relative to each other:

- **Fixed**: No movement between links
- **Revolute**: Rotational joint with limited range
- **Continuous**: Rotational joint without limits
- **Prismatic**: Linear sliding joint
- **Floating**: 6-DOF joint (rarely used)
- **Planar**: Movement in a plane

## URDF for Humanoid Robots

### Humanoid Kinematic Structure

Humanoid robots have a complex kinematic structure that mimics human anatomy. A typical humanoid URDF includes:

- **Trunk**: Base link, torso, and head
- **Arms**: Shoulders, upper arms, forearms, and hands
- **Legs**: Hips, thighs, shins, and feet
- **Additional joints**: Neck, waist, fingers, etc.

### Example Humanoid URDF Structure

```xml
<?xml version="1.0"?>
<robot name="simple_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Base Link -->
  <link name="base_link">
    <inertial>
      <mass value="10.0"/>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <inertia ixx="0.5" ixy="0" ixz="0" iyy="0.5" iyz="0" izz="0.5"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.15" length="1.0"/>
      </geometry>
      <material name="gray">
        <color rgba="0.5 0.5 0.5 1"/>
      </material>
    </visual>

    <collision>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.15" length="1.0"/>
      </geometry>
    </collision>
  </link>

  <!-- Torso -->
  <joint name="torso_joint" type="fixed">
    <parent link="base_link"/>
    <child link="torso_link"/>
    <origin xyz="0 0 1.0" rpy="0 0 0"/>
  </joint>

  <link name="torso_link">
    <inertial>
      <mass value="5.0"/>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <inertia ixx="0.2" ixy="0" ixz="0" iyy="0.2" iyz="0" izz="0.2"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.12" length="0.6"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.12" length="0.6"/>
      </geometry>
    </collision>
  </link>

  <!-- Head -->
  <joint name="neck_joint" type="revolute">
    <parent link="torso_link"/>
    <child link="head_link"/>
    <origin xyz="0 0 0.6" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="10.0" velocity="1.0"/>
  </joint>

  <link name="head_link">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <inertia ixx="0.05" ixy="0" ixz="0" iyy="0.05" iyz="0" izz="0.05"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
    </collision>
  </link>

  <!-- Left Arm -->
  <joint name="left_shoulder_pitch" type="revolute">
    <parent link="torso_link"/>
    <child link="left_upper_arm"/>
    <origin xyz="0.15 0 0.4" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="1.57" effort="20.0" velocity="2.0"/>
  </joint>

  <link name="left_upper_arm">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <inertia ixx="0.02" ixy="0" ixz="0" iyy="0.02" iyz="0" izz="0.02"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </collision>
  </link>

  <joint name="left_elbow" type="revolute">
    <parent link="left_upper_arm"/>
    <child link="left_forearm"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="15.0" velocity="2.0"/>
  </joint>

  <link name="left_forearm">
    <inertial>
      <mass value="1.0"/>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
    </collision>
  </link>

  <!-- Right Arm (similar to left, mirrored) -->
  <joint name="right_shoulder_pitch" type="revolute">
    <parent link="torso_link"/>
    <child link="right_upper_arm"/>
    <origin xyz="-0.15 0 0.4" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="1.57" effort="20.0" velocity="2.0"/>
  </joint>

  <link name="right_upper_arm">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <inertia ixx="0.02" ixy="0" ixz="0" iyy="0.02" iyz="0" izz="0.02"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </collision>
  </link>

  <joint name="right_elbow" type="revolute">
    <parent link="right_upper_arm"/>
    <child link="right_forearm"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="15.0" velocity="2.0"/>
  </joint>

  <link name="right_forearm">
    <inertial>
      <mass value="1.0"/>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
    </collision>
  </link>

  <!-- Left Leg -->
  <joint name="left_hip_pitch" type="revolute">
    <parent link="base_link"/>
    <child link="left_thigh"/>
    <origin xyz="0.08 0 0" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="1.57" effort="30.0" velocity="1.5"/>
  </joint>

  <link name="left_thigh">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <inertia ixx="0.05" ixy="0" ixz="0" iyy="0.05" iyz="0" izz="0.05"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.06" length="0.4"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.06" length="0.4"/>
      </geometry>
    </collision>
  </link>

  <joint name="left_knee" type="revolute">
    <parent link="left_thigh"/>
    <child link="left_shin"/>
    <origin xyz="0 0 -0.4" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="0" effort="25.0" velocity="1.5"/>
  </joint>

  <link name="left_shin">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <inertia ixx="0.03" ixy="0" ixz="0" iyy="0.03" iyz="0" izz="0.03"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </collision>
  </link>

  <joint name="left_ankle" type="revolute">
    <parent link="left_shin"/>
    <child link="left_foot"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="15.0" velocity="1.0"/>
  </joint>

  <link name="left_foot">
    <inertial>
      <mass value="0.5"/>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <inertia ixx="0.005" ixy="0" ixz="0" iyy="0.005" iyz="0" izz="0.005"/>
    </inertial>

    <visual>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.15 0.08 0.05"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.15 0.08 0.05"/>
      </geometry>
    </collision>
  </link>

  <!-- Right Leg (similar to left, mirrored) -->
  <joint name="right_hip_pitch" type="revolute">
    <parent link="base_link"/>
    <child link="right_thigh"/>
    <origin xyz="-0.08 0 0" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="1.57" effort="30.0" velocity="1.5"/>
  </joint>

  <link name="right_thigh">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <inertia ixx="0.05" ixy="0" ixz="0" iyy="0.05" iyz="0" izz="0.05"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.06" length="0.4"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.2" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.06" length="0.4"/>
      </geometry>
    </collision>
  </link>

  <joint name="right_knee" type="revolute">
    <parent link="right_thigh"/>
    <child link="right_shin"/>
    <origin xyz="0 0 -0.4" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="0" effort="25.0" velocity="1.5"/>
  </joint>

  <link name="right_shin">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <inertia ixx="0.03" ixy="0" ixz="0" iyy="0.03" iyz="0" izz="0.03"/>
    </inertial>

    <visual>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </collision>
  </link>

  <joint name="right_ankle" type="revolute">
    <parent link="right_shin"/>
    <child link="right_foot"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="15.0" velocity="1.0"/>
  </joint>

  <link name="right_foot">
    <inertial>
      <mass value="0.5"/>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <inertia ixx="0.005" ixy="0" ixz="0" iyy="0.005" iyz="0" izz="0.005"/>
    </inertial>

    <visual>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.15 0.08 0.05"/>
      </geometry>
    </visual>

    <collision>
      <origin xyz="0.05 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.15 0.08 0.05"/>
      </geometry>
    </collision>
  </link>
</robot>
```

## Advanced URDF Features for Humanoids

### Using Xacro for Complex Humanoid Models

Xacro (XML Macros) allows for more maintainable and parameterized URDF files:

```xml
<?xml version="1.0"?>
<robot name="advanced_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Define properties -->
  <xacro:property name="M_PI" value="3.1415926535897931" />

  <!-- Materials -->
  <material name="black">
    <color rgba="0.0 0.0 0.0 1.0"/>
  </material>

  <material name="blue">
    <color rgba="0.0 0.0 0.8 1.0"/>
  </material>

  <material name="green">
    <color rgba="0.0 0.8 0.0 1.0"/>
  </material>

  <material name="grey">
    <color rgba="0.5 0.5 0.5 1.0"/>
  </material>

  <material name="orange">
    <color rgba="1.0 0.423529411765 0.0392156862745 1.0"/>
  </material>

  <material name="brown">
    <color rgba="0.870588235294 0.811764705882 0.764705882353 1.0"/>
  </material>

  <material name="red">
    <color rgba="0.8 0.0 0.0 1.0"/>
  </material>

  <material name="white">
    <color rgba="1.0 1.0 1.0 1.0"/>
  </material>

  <!-- Macro for creating a humanoid link -->
  <xacro:macro name="humanoid_link" params="name mass radius length xyz rpy material">
    <link name="${name}">
      <inertial>
        <mass value="${mass}"/>
        <origin xyz="${xyz}" rpy="${rpy}"/>
        <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
      </inertial>

      <visual>
        <origin xyz="${xyz}" rpy="${rpy}"/>
        <geometry>
          <cylinder radius="${radius}" length="${length}"/>
        </geometry>
        <material name="${material}"/>
      </visual>

      <collision>
        <origin xyz="${xyz}" rpy="${rpy}"/>
        <geometry>
          <cylinder radius="${radius}" length="${length}"/>
        </geometry>
      </collision>
    </link>
  </xacro:macro>

  <!-- Macro for creating a humanoid joint -->
  <xacro:macro name="humanoid_joint" params="name type parent child xyz rpy axis lower upper effort velocity">
    <joint name="${name}" type="${type}">
      <parent link="${parent}"/>
      <child link="${child}"/>
      <origin xyz="${xyz}" rpy="${rpy}"/>
      <axis xyz="${axis}"/>
      <limit lower="${lower}" upper="${upper}" effort="${effort}" velocity="${velocity}"/>
    </joint>
  </xacro:macro>

  <!-- Define base link -->
  <link name="base_link">
    <inertial>
      <mass value="10.0"/>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <inertia ixx="0.5" ixy="0" ixz="0" iyy="0.5" iyz="0" izz="0.5"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.15" length="1.0"/>
      </geometry>
      <material name="grey"/>
    </visual>

    <collision>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.15" length="1.0"/>
      </geometry>
    </collision>
  </link>

  <!-- Torso -->
  <xacro:humanoid_link name="torso_link" mass="5.0" radius="0.12" length="0.6" xyz="0 0 0.3" rpy="0 0 0" material="orange"/>

  <joint name="torso_joint" type="fixed">
    <parent link="base_link"/>
    <child link="torso_link"/>
    <origin xyz="0 0 1.0" rpy="0 0 0"/>
  </joint>

  <!-- Head -->
  <link name="head_link">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <inertia ixx="0.05" ixy="0" ixz="0" iyy="0.05" iyz="0" izz="0.05"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
      <material name="white"/>
    </visual>

    <collision>
      <origin xyz="0 0 0.1" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
    </collision>
  </link>

  <xacro:humanoid_joint name="neck_joint" type="revolute" parent="torso_link" child="head_link"
                        xyz="0 0 0.6" rpy="0 0 0" axis="0 1 0"
                        lower="-0.5" upper="0.5" effort="10.0" velocity="1.0"/>

  <!-- Left Arm -->
  <xacro:humanoid_link name="left_upper_arm" mass="1.5" radius="0.05" length="0.3" xyz="0 0 -0.15" rpy="0 0 0" material="blue"/>
  <xacro:humanoid_link name="left_forearm" mass="1.0" radius="0.04" length="0.2" xyz="0 0 -0.1" rpy="0 0 0" material="blue"/>

  <xacro:humanoid_joint name="left_shoulder_pitch" type="revolute" parent="torso_link" child="left_upper_arm"
                        xyz="0.15 0 0.4" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="1.57" effort="20.0" velocity="2.0"/>

  <xacro:humanoid_joint name="left_elbow" type="revolute" parent="left_upper_arm" child="left_forearm"
                        xyz="0 0 -0.3" rpy="0 0 0" axis="0 1 0"
                        lower="-1.57" upper="1.57" effort="15.0" velocity="2.0"/>

  <!-- Right Arm -->
  <xacro:humanoid_link name="right_upper_arm" mass="1.5" radius="0.05" length="0.3" xyz="0 0 -0.15" rpy="0 0 0" material="blue"/>
  <xacro:humanoid_link name="right_forearm" mass="1.0" radius="0.04" length="0.2" xyz="0 0 -0.1" rpy="0 0 0" material="blue"/>

  <xacro:humanoid_joint name="right_shoulder_pitch" type="revolute" parent="torso_link" child="right_upper_arm"
                        xyz="-0.15 0 0.4" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="1.57" effort="20.0" velocity="2.0"/>

  <xacro:humanoid_joint name="right_elbow" type="revolute" parent="right_upper_arm" child="right_forearm"
                        xyz="0 0 -0.3" rpy="0 0 0" axis="0 1 0"
                        lower="-1.57" upper="1.57" effort="15.0" velocity="2.0"/>

  <!-- Left Leg -->
  <xacro:humanoid_link name="left_thigh" mass="2.0" radius="0.06" length="0.4" xyz="0 0 -0.2" rpy="0 0 0" material="green"/>
  <xacro:humanoid_link name="left_shin" mass="1.5" radius="0.05" length="0.3" xyz="0 0 -0.15" rpy="0 0 0" material="green"/>
  <xacro:humanoid_link name="left_foot" mass="0.5" radius="0.075" length="0.1" xyz="0.05 0 0" rpy="0 0 0" material="black"/>

  <xacro:humanoid_joint name="left_hip_pitch" type="revolute" parent="base_link" child="left_thigh"
                        xyz="0.08 0 0" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="1.57" effort="30.0" velocity="1.5"/>

  <xacro:humanoid_joint name="left_knee" type="revolute" parent="left_thigh" child="left_shin"
                        xyz="0 0 -0.4" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="0" effort="25.0" velocity="1.5"/>

  <xacro:humanoid_joint name="left_ankle" type="revolute" parent="left_shin" child="left_foot"
                        xyz="0 0 -0.3" rpy="0 0 0" axis="0 1 0"
                        lower="-0.5" upper="0.5" effort="15.0" velocity="1.0"/>

  <!-- Right Leg -->
  <xacro:humanoid_link name="right_thigh" mass="2.0" radius="0.06" length="0.4" xyz="0 0 -0.2" rpy="0 0 0" material="green"/>
  <xacro:humanoid_link name="right_shin" mass="1.5" radius="0.05" length="0.3" xyz="0 0 -0.15" rpy="0 0 0" material="green"/>
  <xacro:humanoid_link name="right_foot" mass="0.5" radius="0.075" length="0.1" xyz="0.05 0 0" rpy="0 0 0" material="black"/>

  <xacro:humanoid_joint name="right_hip_pitch" type="revolute" parent="base_link" child="right_thigh"
                        xyz="-0.08 0 0" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="1.57" effort="30.0" velocity="1.5"/>

  <xacro:humanoid_joint name="right_knee" type="revolute" parent="right_thigh" child="right_shin"
                        xyz="0 0 -0.4" rpy="0 0 0" axis="1 0 0"
                        lower="-1.57" upper="0" effort="25.0" velocity="1.5"/>

  <xacro:humanoid_joint name="right_ankle" type="revolute" parent="right_shin" child="right_foot"
                        xyz="0 0 -0.3" rpy="0 0 0" axis="0 1 0"
                        lower="-0.5" upper="0.5" effort="15.0" velocity="1.0"/>

  <!-- Transmission for controllers -->
  <xacro:macro name="transmission_block" params="joint_name">
    <transmission name="transmission_${joint_name}">
      <type>transmission_interface/SimpleTransmission</type>
      <joint name="${joint_name}">
        <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
      </joint>
      <actuator name="motor_${joint_name}">
        <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
        <mechanicalReduction>1</mechanicalReduction>
      </actuator>
    </transmission>
  </xacro:macro>

  <!-- Add transmissions for all joints -->
  <xacro:transmission_block joint_name="neck_joint"/>
  <xacro:transmission_block joint_name="left_shoulder_pitch"/>
  <xacro:transmission_block joint_name="left_elbow"/>
  <xacro:transmission_block joint_name="right_shoulder_pitch"/>
  <xacro:transmission_block joint_name="right_elbow"/>
  <xacro:transmission_block joint_name="left_hip_pitch"/>
  <xacro:transmission_block joint_name="left_knee"/>
  <xacro:transmission_block joint_name="left_ankle"/>
  <xacro:transmission_block joint_name="right_hip_pitch"/>
  <xacro:transmission_block joint_name="right_knee"/>
  <xacro:transmission_block joint_name="right_ankle"/>

  <!-- Gazebo plugins -->
  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
      <robotNamespace>/humanoid</robotNamespace>
    </plugin>
  </gazebo>

  <!-- Gazebo materials -->
  <gazebo reference="base_link">
    <material>Gazebo/Grey</material>
  </gazebo>

  <gazebo reference="torso_link">
    <material>Gazebo/Orange</material>
  </gazebo>

  <gazebo reference="head_link">
    <material>Gazebo/White</material>
  </gazebo>

  <gazebo reference="left_upper_arm">
    <material>Gazebo/Blue</material>
  </gazebo>

  <gazebo reference="right_upper_arm">
    <material>Gazebo/Blue</material>
  </gazebo>

  <gazebo reference="left_thigh">
    <material>Gazebo/Green</material>
  </gazebo>

  <gazebo reference="right_thigh">
    <material>Gazebo/Green</material>
  </gazebo>
</robot>
```

## URDF Validation and Debugging

### Validating URDF Files

Proper validation is crucial for humanoid URDF files:

```bash
# Check URDF syntax
check_urdf /path/to/robot.urdf

# View robot model
urdf_to_graphiz /path/to/robot.urdf
# This generates dot files that can be viewed to see the kinematic tree

# Launch in RViz for visualization
roslaunch urdf_tutorial display.launch model:=/path/to/robot.urdf
```

### Common URDF Issues and Solutions

```python
# Python script to validate URDF programmatically
import xml.etree.ElementTree as ET
import numpy as np

def validate_urdf(urdf_path):
    """Validate URDF file for common issues"""
    try:
        tree = ET.parse(urdf_path)
        root = tree.getroot()

        # Check for proper structure
        if root.tag != 'robot':
            raise ValueError("URDF root must be 'robot' element")

        robot_name = root.get('name')
        if not robot_name:
            raise ValueError("Robot must have a name attribute")

        # Validate links
        links = root.findall('link')
        link_names = set()
        for link in links:
            name = link.get('name')
            if not name:
                raise ValueError("All links must have a name attribute")
            if name in link_names:
                raise ValueError(f"Duplicate link name: {name}")
            link_names.add(name)

        # Validate joints
        joints = root.findall('joint')
        joint_names = set()
        for joint in joints:
            name = joint.get('name')
            if not name:
                raise ValueError("All joints must have a name attribute")
            if name in joint_names:
                raise ValueError(f"Duplicate joint name: {name}")
            joint_names.add(name)

            # Check joint type
            joint_type = joint.get('type')
            valid_types = ['fixed', 'revolute', 'continuous', 'prismatic', 'floating', 'planar']
            if joint_type not in valid_types:
                raise ValueError(f"Invalid joint type: {joint_type}")

            # Check parent and child links exist
            parent = joint.find('parent')
            child = joint.find('child')
            if parent is not None and child is not None:
                parent_link = parent.get('link')
                child_link = child.get('link')

                if parent_link not in link_names:
                    raise ValueError(f"Parent link '{parent_link}' does not exist")
                if child_link not in link_names:
                    raise ValueError(f"Child link '{child_link}' does not exist")

        print(f"URDF validation passed for robot: {robot_name}")
        return True

    except ET.ParseError as e:
        print(f"XML parsing error: {e}")
        return False
    except ValueError as e:
        print(f"URDF validation error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False

# Usage example
if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python validate_urdf.py <urdf_file>")
        sys.exit(1)

    urdf_file = sys.argv[1]
    validate_urdf(urdf_file)
```

## Integration with ROS Controllers

### URDF for Control Systems

The URDF must be properly configured to work with ROS control systems:

```yaml
# Controller configuration file (controllers.yaml)
humanoid_controller:
  # Joint trajectory controller for full body control
  joint_trajectory_controller:
    type: position_controllers/JointTrajectoryController
    joints:
      - neck_joint
      - left_shoulder_pitch
      - left_elbow
      - right_shoulder_pitch
      - right_elbow
      - left_hip_pitch
      - left_knee
      - left_ankle
      - right_hip_pitch
      - right_knee
      - right_ankle
    gains:
      # P gains for each joint
      neck_joint: {p: 100.0, i: 0.01, d: 10.0}
      left_shoulder_pitch: {p: 200.0, i: 0.02, d: 20.0}
      left_elbow: {p: 150.0, i: 0.01, d: 15.0}
      right_shoulder_pitch: {p: 200.0, i: 0.02, d: 20.0}
      right_elbow: {p: 150.0, i: 0.01, d: 15.0}
      left_hip_pitch: {p: 300.0, i: 0.03, d: 30.0}
      left_knee: {p: 250.0, i: 0.02, d: 25.0}
      left_ankle: {p: 150.0, i: 0.01, d: 15.0}
      right_hip_pitch: {p: 300.0, i: 0.03, d: 30.0}
      right_knee: {p: 250.0, i: 0.02, d: 25.0}
      right_ankle: {p: 150.0, i: 0.01, d: 15.0}
```

### Launch File for URDF and Controllers

```xml
<!-- launch/humanoid.launch -->
<launch>
  <!-- Load robot description -->
  <param name="robot_description" command="$(find xacro)/xacro --inorder '$(find humanoid_description)/urdf/humanoid.xacro'" />

  <!-- Publish robot state -->
  <node name="robot_state_publisher" pkg="robot_state_publisher" type="robot_state_publisher" />

  <!-- Joint state publisher -->
  <node name="joint_state_publisher" pkg="joint_state_publisher" type="joint_state_publisher">
    <param name="use_gui" value="true" />
  </node>

  <!-- Load controller configurations -->
  <rosparam file="$(find humanoid_control)/config/controllers.yaml" command="load" />

  <!-- Spawn controllers -->
  <node name="controller_spawner" pkg="controller_manager" type="spawner" respawn="false"
        output="screen" args="joint_state_controller
                              joint_trajectory_controller" />

  <!-- Launch Gazebo with robot -->
  <include file="$(find gazebo_ros)/launch/empty_world.launch">
    <arg name="paused" value="false"/>
    <arg name="use_sim_time" value="true"/>
    <arg name="gui" value="true"/>
    <arg name="headless" value="false"/>
    <arg name="debug" value="false"/>
  </include>

  <!-- Spawn robot in Gazebo -->
  <node name="spawn_urdf" pkg="gazebo_ros" type="spawn_model"
        args="-param robot_description -urdf -model humanoid_robot"
        respawn="false" output="screen" />
</launch>
```

## Humanoid-Specific Considerations

### Balance and Stability

Humanoid robots require special attention to balance and stability in their URDF:

```xml
<!-- Additional considerations for humanoid balance -->
<link name="center_of_mass">
  <!-- Virtual link representing center of mass -->
  <inertial>
    <mass value="0.001"/>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <inertia ixx="0.0001" ixy="0" ixz="0" iyy="0.0001" iyz="0" izz="0.0001"/>
  </inertial>
</link>

<joint name="com_to_torso" type="fixed">
  <parent link="center_of_mass"/>
  <child link="torso_link"/>
  <origin xyz="0 0 0.6" rpy="0 0 0"/>
</joint>
```

### ZMP (Zero Moment Point) Considerations

For bipedal locomotion, the URDF should facilitate ZMP-based control:

```python
# Python example for ZMP calculation based on URDF
import numpy as np
from scipy.spatial.transform import Rotation as R

class ZMPController:
    def __init__(self, robot_description):
        self.robot_description = robot_description
        # Parse URDF to get link masses and positions
        self.link_info = self.parse_urdf_masses()

    def parse_urdf_masses(self):
        """Parse URDF to extract mass information"""
        # This would parse the URDF file and extract mass properties
        # Implementation depends on URDF parsing library used
        pass

    def calculate_zmp(self, robot_state):
        """Calculate Zero Moment Point based on current robot state"""
        # Calculate total mass
        total_mass = sum(link['mass'] for link in self.link_info.values())

        # Calculate center of mass position
        com_x = sum(link['mass'] * link['position'][0] for link in self.link_info.values()) / total_mass
        com_y = sum(link['mass'] * link['position'][1] for link in self.link_info.values()) / total_mass
        com_z = sum(link['mass'] * link['position'][2] for link in self.link_info.values()) / total_mass

        # Calculate ZMP (simplified)
        # ZMP_x = CoM_x - (CoM_z / g) * CoM_acc_x
        # ZMP_y = CoM_y - (CoM_z / g) * CoM_acc_y

        return np.array([com_x, com_y, 0])  # Simplified ZMP at CoM projection

    def check_stability(self, zmp, support_polygon):
        """Check if ZMP is within support polygon"""
        # Check if ZMP is within the convex hull of contact points
        # Implementation depends on support polygon calculation
        pass
```

## Best Practices for Humanoid URDF

### Design Principles

1. **Realistic Inertial Properties**: Accurate mass, center of mass, and inertia tensors are crucial for stable simulation and control.

2. **Proper Joint Limits**: Set realistic joint limits based on human anatomy and mechanical constraints.

3. **Collision-Free Design**: Ensure links don't collide with each other during normal operation.

4. **Modular Structure**: Use Xacro macros for maintainable and reusable URDF code.

5. **Consistent Naming**: Use consistent naming conventions for joints and links.

### Performance Optimization

```xml
<!-- Optimized URDF for performance -->
<robot name="performance_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Use simple geometries for collision to improve physics performance -->
  <link name="simple_body">
    <inertial>
      <mass value="5.0"/>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <inertia ixx="0.2" ixy="0" ixz="0" iyy="0.2" iyz="0" izz="0.2"/>
    </inertial>

    <visual>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <geometry>
        <mesh filename="package://humanoid_description/meshes/complex_body.dae"/>
      </geometry>
    </visual>

    <!-- Simple collision geometry for better performance -->
    <collision>
      <origin xyz="0 0 0.3" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.12" length="0.6"/>
      </geometry>
    </collision>
  </link>
</robot>
```

## Summary

This chapter has covered the essential aspects of URDF for humanoid robots:

1. **URDF Fundamentals**: Basic structure, links, joints, and their properties
2. **Humanoid-Specific Structure**: How to model the complex kinematic structure of humanoid robots
3. **Xacro Macros**: Using parameterized macros for maintainable URDF files
4. **Validation Techniques**: Methods to validate URDF files and debug issues
5. **Control Integration**: How URDF integrates with ROS control systems
6. **Humanoid Considerations**: Special considerations for balance and stability
7. **Best Practices**: Guidelines for creating effective humanoid URDF models

URDF serves as the foundation for all humanoid robot applications in ROS, providing the essential geometric and kinematic information needed for simulation, visualization, motion planning, and control. A well-designed URDF is crucial for the success of humanoid robotics projects, as it directly impacts the robot's ability to interact with its environment and perform complex tasks.

In the next chapter, we'll summarize Module 1 and connect the concepts of ROS 2, distributed systems, Python-ROS integration, and URDF to provide a complete understanding of the robotic nervous system.