---
sidebar_position: 3
---

# Chapter 3: Cognitive Planning for Task Decomposition

## Overview

Cognitive planning for task decomposition is a critical component of Vision-Language-Action (VLA) systems, enabling robots to break down complex, high-level commands into executable sequences of primitive actions. This chapter explores the principles and implementation of cognitive planning systems that bridge the gap between natural language instructions and robotic action execution. We'll cover hierarchical task networks, symbolic planning, and integration with large language models to create intelligent systems capable of understanding and executing complex multi-step tasks.

## Introduction to Cognitive Planning

Cognitive planning in robotics refers to the process of reasoning about actions, goals, and the world to generate effective sequences of operations that achieve desired outcomes. In the context of VLA systems, cognitive planning transforms high-level natural language commands into detailed, executable action sequences that robots can perform.

### The Task Decomposition Challenge

Consider a command like: "Please bring me the red cup from the kitchen and place it on the table in the living room." This single command requires:

1. **Understanding**: Recognizing the objects (red cup), locations (kitchen, living room), and actions (bring, place)
2. **Decomposition**: Breaking down into sub-tasks (navigate to kitchen, find red cup, pick up cup, navigate to living room, place cup on table)
3. **Grounding**: Connecting abstract concepts to concrete world states
4. **Execution**: Coordinating perception, navigation, and manipulation systems

### Key Components of Cognitive Planning

1. **World Model**: Representation of the environment, objects, and their relationships
2. **Action Library**: Primitive actions available to the robot
3. **Goal Reasoning**: Understanding what constitutes success
4. **Plan Generation**: Creating sequences of actions to achieve goals
5. **Plan Execution**: Monitoring and adapting plans during execution
6. **Failure Handling**: Dealing with unexpected situations

## Hierarchical Task Networks (HTN)

Hierarchical Task Networks provide a structured approach to task decomposition by representing complex tasks as hierarchies of simpler subtasks.

### HTN Structure

```
High-Level Task: "Bring red cup from kitchen to living room"
    ├── Subtask 1: Navigate to kitchen
    │   ├── Action: Plan path to kitchen
    │   ├── Action: Execute navigation
    │   └── Action: Confirm arrival
    ├── Subtask 2: Find red cup
    │   ├── Action: Scan for objects
    │   ├── Action: Identify red objects
    │   └── Action: Confirm cup shape
    ├── Subtask 3: Pick up red cup
    │   ├── Action: Approach cup
    │   ├── Action: Grasp cup
    │   └── Action: Verify grasp
    ├── Subtask 4: Navigate to living room
    │   ├── Action: Plan path to living room
    │   ├── Action: Execute navigation
    │   └── Action: Confirm arrival
    └── Subtask 5: Place cup on table
        ├── Action: Locate table
        ├── Action: Position for placement
        └── Action: Release cup
```

### HTN Implementation

```python
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class Task:
    """Represents a task in the hierarchical task network"""
    name: str
    description: str
    task_type: str  # 'primitive' or 'compound'
    prerequisites: List[str]  # Tasks that must be completed first
    subtasks: List['Task']  # Subtasks if this is a compound task
    action: Optional[Dict[str, Any]] = None  # Action details if primitive
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None

class HTNPlanner:
    def __init__(self):
        self.world_model = WorldModel()
        self.action_library = ActionLibrary()
        self.task_networks = {}

    def decompose_task(self, high_level_task: str, context: Dict[str, Any]) -> Task:
        """
        Decompose a high-level task into a hierarchical task network
        """
        if high_level_task == "bring_object":
            return self._decompose_bring_object(context)
        elif high_level_task == "clean_area":
            return self._decompose_clean_area(context)
        elif high_level_task == "assemble_item":
            return self._decompose_assemble_item(context)
        else:
            # Use LLM to help decompose novel tasks
            return self._decompose_with_llm(high_level_task, context)

    def _decompose_bring_object(self, context: Dict[str, Any]) -> Task:
        """Decompose 'bring object' task"""
        object_name = context.get('object')
        source_location = context.get('source_location')
        destination_location = context.get('destination_location')

        bring_task = Task(
            name="bring_object",
            description=f"Bring {object_name} from {source_location} to {destination_location}",
            task_type="compound",
            prerequisites=[],
            subtasks=[
                Task(
                    name="navigate_to_source",
                    description=f"Navigate to {source_location}",
                    task_type="compound",
                    prerequisites=[],
                    subtasks=[
                        Task(
                            name="plan_path_to_source",
                            description=f"Plan path to {source_location}",
                            task_type="primitive",
                            prerequisites=[],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "plan_path",
                                "destination": source_location
                            }
                        ),
                        Task(
                            name="execute_navigation",
                            description="Execute navigation to source",
                            task_type="primitive",
                            prerequisites=["plan_path_to_source"],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "move_to",
                                "destination": source_location
                            }
                        ),
                        Task(
                            name="confirm_arrival",
                            description="Confirm arrival at source",
                            task_type="primitive",
                            prerequisites=["execute_navigation"],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "localize",
                                "expected_location": source_location
                            }
                        )
                    ]
                ),
                Task(
                    name="find_and_pick_object",
                    description=f"Find and pick {object_name}",
                    task_type="compound",
                    prerequisites=["navigate_to_source"],
                    subtasks=[
                        Task(
                            name="scan_for_object",
                            description=f"Scan for {object_name}",
                            task_type="primitive",
                            prerequisites=[],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "detect_objects",
                                "target_object": object_name
                            }
                        ),
                        Task(
                            name="approach_object",
                            description=f"Approach {object_name}",
                            task_type="primitive",
                            prerequisites=["scan_for_object"],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "move_to",
                                "relative_position": "near_object"
                            }
                        ),
                        Task(
                            name="grasp_object",
                            description=f"Grasp {object_name}",
                            task_type="primitive",
                            prerequisites=["approach_object"],
                            subtasks=[],
                            action={
                                "type": "manipulation",
                                "action": "grasp",
                                "target_object": object_name
                            }
                        ),
                        Task(
                            name="verify_grasp",
                            description="Verify object is grasped",
                            task_type="primitive",
                            prerequisites=["grasp_object"],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "verify_grasp"
                            }
                        )
                    ]
                ),
                Task(
                    name="navigate_to_destination",
                    description=f"Navigate to {destination_location}",
                    task_type="compound",
                    prerequisites=["find_and_pick_object"],
                    subtasks=[
                        Task(
                            name="plan_path_to_destination",
                            description=f"Plan path to {destination_location}",
                            task_type="primitive",
                            prerequisites=[],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "plan_path",
                                "destination": destination_location
                            }
                        ),
                        Task(
                            name="execute_navigation_to_destination",
                            description="Execute navigation to destination",
                            task_type="primitive",
                            prerequisites=["plan_path_to_destination"],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "move_to",
                                "destination": destination_location
                            }
                        ),
                        Task(
                            name="confirm_arrival_destination",
                            description="Confirm arrival at destination",
                            task_type="primitive",
                            prerequisites=["execute_navigation_to_destination"],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "localize",
                                "expected_location": destination_location
                            }
                        )
                    ]
                ),
                Task(
                    name="place_object",
                    description=f"Place {object_name} at destination",
                    task_type="compound",
                    prerequisites=["navigate_to_destination"],
                    subtasks=[
                        Task(
                            name="find_placement_surface",
                            description="Find suitable placement surface",
                            task_type="primitive",
                            prerequisites=[],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "detect_surfaces",
                                "surface_type": "table"
                            }
                        ),
                        Task(
                            name="position_for_placement",
                            description="Position robot for placement",
                            task_type="primitive",
                            prerequisites=["find_placement_surface"],
                            subtasks=[],
                            action={
                                "type": "navigation",
                                "action": "move_to",
                                "relative_position": "above_surface"
                            }
                        ),
                        Task(
                            name="release_object",
                            description="Release the object",
                            task_type="primitive",
                            prerequisites=["position_for_placement"],
                            subtasks=[],
                            action={
                                "type": "manipulation",
                                "action": "release"
                            }
                        ),
                        Task(
                            name="verify_placement",
                            description="Verify object is placed",
                            task_type="primitive",
                            prerequisites=["release_object"],
                            subtasks=[],
                            action={
                                "type": "perception",
                                "action": "verify_placement",
                                "target_object": object_name
                            }
                        )
                    ]
                )
            ]
        )

        return bring_task

    def execute_task_network(self, task: Task) -> bool:
        """Execute a hierarchical task network"""
        if task.task_type == "primitive":
            return self._execute_primitive_task(task)
        else:
            # Execute all subtasks in dependency order
            for subtask in task.subtasks:
                # Check prerequisites
                if not self._check_prerequisites(subtask, task):
                    print(f"Prerequisites not met for {subtask.name}")
                    return False

                # Execute subtask
                success = self.execute_task_network(subtask)
                if not success:
                    task.status = TaskStatus.FAILED
                    return False

            task.status = TaskStatus.COMPLETED
            return True

    def _check_prerequisites(self, task: Task, parent_task: Task) -> bool:
        """Check if task prerequisites are met"""
        for prereq_name in task.prerequisites:
            prereq_task = self._find_task_by_name(parent_task, prereq_name)
            if not prereq_task or prereq_task.status != TaskStatus.COMPLETED:
                return False
        return True

    def _find_task_by_name(self, parent_task: Task, name: str) -> Optional[Task]:
        """Find a task by name in the hierarchy"""
        if parent_task.name == name:
            return parent_task

        for subtask in parent_task.subtasks:
            result = self._find_task_by_name(subtask, name)
            if result:
                return result

        return None

    def _execute_primitive_task(self, task: Task) -> bool:
        """Execute a primitive task"""
        try:
            action_type = task.action["type"]
            action_name = task.action["action"]

            if action_type == "navigation":
                success = self.action_library.execute_navigation_action(action_name, task.action)
            elif action_type == "manipulation":
                success = self.action_library.execute_manipulation_action(action_name, task.action)
            elif action_type == "perception":
                success = self.action_library.execute_perception_action(action_name, task.action)
            else:
                print(f"Unknown action type: {action_type}")
                return False

            if success:
                task.status = TaskStatus.COMPLETED
                return True
            else:
                task.status = TaskStatus.FAILED
                return False

        except Exception as e:
            print(f"Error executing task {task.name}: {e}")
            task.status = TaskStatus.FAILED
            return False
```

## Integration with Large Language Models

Large Language Models (LLMs) can significantly enhance cognitive planning by providing natural language understanding and reasoning capabilities.

### LLM-Enhanced Task Decomposition

```python
import openai
from typing import Dict, Any, List
import json

class LLMTaskDecomposer:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        self.system_prompt = """
        You are an expert at decomposing complex tasks into simple, executable steps for a robot.
        Given a high-level command, break it down into a sequence of primitive actions.
        Each action should be simple enough for a robot to execute.
        Return the decomposition in JSON format with the following structure:
        {
            "task_name": "high-level task name",
            "description": "brief description",
            "subtasks": [
                {
                    "name": "subtask name",
                    "description": "what to do",
                    "action_type": "navigation|manipulation|perception",
                    "parameters": {"param1": "value1", ...},
                    "prerequisites": ["other_subtask_name", ...]
                }
            ]
        }
        """

    def decompose_with_llm(self, command: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to decompose a task"""
        user_prompt = f"""
        Command: {command}
        Context: {context}

        Please decompose this command into executable steps for a robot.
        """

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1
            )

            # Parse the response
            content = response.choices[0].message.content
            # Remove any markdown formatting
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            decomposition = json.loads(content)
            return decomposition

        except Exception as e:
            print(f"LLM decomposition failed: {e}")
            # Fallback to manual decomposition
            return self._fallback_decomposition(command, context)

    def _fallback_decomposition(self, command: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback decomposition when LLM fails"""
        # Simple rule-based fallback
        if "bring" in command.lower() or "get" in command.lower():
            return self._decompose_bring_task(command, context)
        elif "clean" in command.lower():
            return self._decompose_clean_task(command, context)
        else:
            return {
                "task_name": "unknown_task",
                "description": f"Unknown task: {command}",
                "subtasks": []
            }

    def _decompose_bring_task(self, command: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Decompose bring/get tasks"""
        return {
            "task_name": "bring_object",
            "description": f"Bring object as requested in: {command}",
            "subtasks": [
                {
                    "name": "navigate_to_object_location",
                    "description": "Navigate to where the object should be",
                    "action_type": "navigation",
                    "parameters": {"destination": context.get("source_location", "unknown")},
                    "prerequisites": []
                },
                {
                    "name": "detect_object",
                    "description": "Detect the specific object to bring",
                    "action_type": "perception",
                    "parameters": {"target_object": context.get("object", "unknown")},
                    "prerequisites": ["navigate_to_object_location"]
                },
                {
                    "name": "grasp_object",
                    "description": "Grasp the detected object",
                    "action_type": "manipulation",
                    "parameters": {"target_object": context.get("object", "unknown")},
                    "prerequisites": ["detect_object"]
                },
                {
                    "name": "navigate_to_destination",
                    "description": "Navigate to the destination location",
                    "action_type": "navigation",
                    "parameters": {"destination": context.get("destination_location", "unknown")},
                    "prerequisites": ["grasp_object"]
                },
                {
                    "name": "place_object",
                    "description": "Place the object at the destination",
                    "action_type": "manipulation",
                    "parameters": {"location": context.get("destination_location", "unknown")},
                    "prerequisites": ["navigate_to_destination"]
                }
            ]
        }

    def _decompose_clean_task(self, command: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Decompose cleaning tasks"""
        return {
            "task_name": "clean_area",
            "description": f"Clean area as requested in: {command}",
            "subtasks": [
                {
                    "name": "navigate_to_cleaning_area",
                    "description": "Navigate to the area to be cleaned",
                    "action_type": "navigation",
                    "parameters": {"destination": context.get("area", "unknown")},
                    "prerequisites": []
                },
                {
                    "name": "scan_cleaning_area",
                    "description": "Scan the area to identify cleaning requirements",
                    "action_type": "perception",
                    "parameters": {"scan_type": "cleaning"},
                    "prerequisites": ["navigate_to_cleaning_area"]
                },
                {
                    "name": "execute_cleaning_sequence",
                    "description": "Execute the appropriate cleaning actions",
                    "action_type": "manipulation",
                    "parameters": {"cleaning_method": context.get("method", "standard")},
                    "prerequisites": ["scan_cleaning_area"]
                },
                {
                    "name": "verify_cleanliness",
                    "description": "Verify the area has been cleaned properly",
                    "action_type": "perception",
                    "parameters": {"verification_type": "cleanliness"},
                    "prerequisites": ["execute_cleaning_sequence"]
                }
            ]
        }
```

## World Modeling and State Representation

### World Model for Task Planning

```python
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import numpy as np

@dataclass
class ObjectState:
    """Represents the state of an object in the world"""
    name: str
    type: str
    position: Tuple[float, float, float]
    orientation: Tuple[float, float, float, float]  # quaternion
    properties: Dict[str, Any]  # color, size, weight, etc.
    is_grasped: bool = False
    is_movable: bool = True

@dataclass
class LocationState:
    """Represents the state of a location"""
    name: str
    position: Tuple[float, float, float]
    type: str  # room, table, shelf, etc.
    properties: Dict[str, Any]  # size, capacity, etc.
    contents: List[str]  # names of objects at this location

@dataclass
class RobotState:
    """Represents the state of the robot"""
    position: Tuple[float, float, float]
    orientation: Tuple[float, float, float, float]  # quaternion
    battery_level: float
    current_task: Optional[str]
    held_object: Optional[str]
    arm_state: str  # "free", "holding", "busy"
    navigation_state: str  # "idle", "navigating", "blocked"

class WorldModel:
    def __init__(self):
        self.objects: Dict[str, ObjectState] = {}
        self.locations: Dict[str, LocationState] = {}
        self.robot_state: RobotState = RobotState(
            position=(0, 0, 0),
            orientation=(0, 0, 0, 1),
            battery_level=100.0,
            current_task=None,
            held_object=None,
            arm_state="free",
            navigation_state="idle"
        )
        self.timestamp = 0.0

    def update_object_state(self, obj_name: str, new_state: ObjectState):
        """Update the state of an object"""
        self.objects[obj_name] = new_state

    def update_location_state(self, location_name: str, new_state: LocationState):
        """Update the state of a location"""
        self.locations[location_name] = new_state

    def update_robot_state(self, new_state: RobotState):
        """Update the robot's state"""
        self.robot_state = new_state

    def get_object_state(self, obj_name: str) -> Optional[ObjectState]:
        """Get the current state of an object"""
        return self.objects.get(obj_name)

    def get_location_state(self, location_name: str) -> Optional[LocationState]:
        """Get the current state of a location"""
        return self.locations.get(location_name)

    def get_reachable_objects(self, max_distance: float = 1.0) -> List[str]:
        """Get objects that are reachable by the robot"""
        reachable = []
        robot_pos = np.array(self.robot_state.position)

        for obj_name, obj_state in self.objects.items():
            obj_pos = np.array(obj_state.position)
            distance = np.linalg.norm(robot_pos - obj_pos)
            if distance <= max_distance and not obj_state.is_grasped:
                reachable.append(obj_name)

        return reachable

    def get_objects_at_location(self, location_name: str) -> List[str]:
        """Get objects at a specific location"""
        location = self.locations.get(location_name)
        if location:
            return location.contents
        return []

    def update_after_action(self, action: Dict[str, Any], success: bool):
        """Update world model after an action is executed"""
        if not success:
            return

        action_type = action.get("type")
        action_name = action.get("action")

        if action_type == "manipulation":
            if action_name == "grasp":
                obj_name = action.get("target_object")
                if obj_name in self.objects:
                    self.objects[obj_name].is_grasped = True
                    self.robot_state.held_object = obj_name
                    self.robot_state.arm_state = "holding"
            elif action_name == "release":
                obj_name = self.robot_state.held_object
                if obj_name and obj_name in self.objects:
                    self.objects[obj_name].is_grasped = False
                    self.robot_state.held_object = None
                    self.robot_state.arm_state = "free"

        elif action_type == "navigation":
            if action_name == "move_to":
                destination = action.get("destination")
                # Update robot position based on destination
                # This would typically come from localization system
                pass

        elif action_type == "perception":
            if action_name == "detect_objects":
                # Perception would update object states
                # This is typically done by perception system
                pass

        self.timestamp = time.time()
```

## Plan Execution and Monitoring

### Plan Execution Manager

```python
import time
from typing import Callable, Any
import threading

class PlanExecutionManager:
    def __init__(self, world_model: WorldModel, action_library: 'ActionLibrary'):
        self.world_model = world_model
        self.action_library = action_library
        self.current_plan = None
        self.execution_thread = None
        self.is_executing = False
        self.execution_callbacks = {
            'on_task_start': [],
            'on_task_success': [],
            'on_task_failure': [],
            'on_plan_complete': []
        }

    def execute_plan(self, plan: Task, callback: Callable[[str, Any], None] = None):
        """Execute a plan asynchronously"""
        self.current_plan = plan
        self.is_executing = True

        def execution_worker():
            try:
                success = self._execute_task_recursive(plan)
                if callback:
                    callback("plan_complete", success)
            except Exception as e:
                print(f"Plan execution failed: {e}")
                if callback:
                    callback("plan_error", str(e))
            finally:
                self.is_executing = False

        self.execution_thread = threading.Thread(target=execution_worker, daemon=True)
        self.execution_thread.start()

    def _execute_task_recursive(self, task: Task) -> bool:
        """Recursively execute a task and its subtasks"""
        # Trigger task start callback
        self._trigger_callback('on_task_start', task)

        if task.task_type == "primitive":
            # Execute primitive task
            success = self._execute_primitive_task(task)
            if success:
                self._trigger_callback('on_task_success', task)
            else:
                self._trigger_callback('on_task_failure', task)
            return success
        else:
            # Execute compound task (all subtasks)
            for subtask in task.subtasks:
                # Check prerequisites
                if not self._check_prerequisites(subtask, task):
                    self._trigger_callback('on_task_failure', subtask)
                    return False

                # Execute subtask
                success = self._execute_task_recursive(subtask)
                if not success:
                    self._trigger_callback('on_task_failure', subtask)
                    return False

            # All subtasks completed successfully
            task.status = TaskStatus.COMPLETED
            self._trigger_callback('on_task_success', task)
            return True

    def _execute_primitive_task(self, task: Task) -> bool:
        """Execute a primitive task with monitoring"""
        try:
            action_type = task.action["type"]
            action_name = task.action["action"]

            # Update task status
            task.status = TaskStatus.IN_PROGRESS

            # Execute the action
            if action_type == "navigation":
                success = self.action_library.execute_navigation_action(action_name, task.action)
            elif action_type == "manipulation":
                success = self.action_library.execute_manipulation_action(action_name, task.action)
            elif action_type == "perception":
                success = self.action_library.execute_perception_action(action_name, task.action)
            else:
                print(f"Unknown action type: {action_type}")
                return False

            # Update world model based on action result
            self.world_model.update_after_action(task.action, success)

            if success:
                task.status = TaskStatus.COMPLETED
            else:
                task.status = TaskStatus.FAILED

            return success

        except Exception as e:
            print(f"Error executing task {task.name}: {e}")
            task.status = TaskStatus.FAILED
            return False

    def _check_prerequisites(self, task: Task, parent_task: Task) -> bool:
        """Check if task prerequisites are met"""
        for prereq_name in task.prerequisites:
            prereq_task = self._find_task_by_name(parent_task, prereq_name)
            if not prereq_task or prereq_task.status != TaskStatus.COMPLETED:
                return False
        return True

    def _find_task_by_name(self, parent_task: Task, name: str) -> Optional[Task]:
        """Find a task by name in the hierarchy"""
        if parent_task.name == name:
            return parent_task

        for subtask in parent_task.subtasks:
            result = self._find_task_by_name(subtask, name)
            if result:
                return result

        return None

    def _trigger_callback(self, event_type: str, data: Any):
        """Trigger registered callbacks for an event"""
        for callback in self.execution_callbacks[event_type]:
            try:
                callback(data)
            except Exception as e:
                print(f"Error in {event_type} callback: {e}")

    def add_callback(self, event_type: str, callback: Callable[[Any], None]):
        """Add a callback for a specific event type"""
        if event_type in self.execution_callbacks:
            self.execution_callbacks[event_type].append(callback)

    def cancel_execution(self):
        """Cancel current plan execution"""
        self.is_executing = False
        if self.execution_thread:
            self.execution_thread.join(timeout=2.0)

    def get_execution_status(self) -> Dict[str, Any]:
        """Get current execution status"""
        return {
            "is_executing": self.is_executing,
            "current_plan": self.current_plan.name if self.current_plan else None,
            "robot_state": self.world_model.robot_state
        }
```

## Failure Handling and Recovery

### Failure Detection and Recovery

```python
from enum import Enum
from typing import Optional

class FailureType(Enum):
    EXECUTION_ERROR = "execution_error"
    PERCEPTION_FAILURE = "perception_failure"
    NAVIGATION_BLOCKED = "navigation_blocked"
    MANIPULATION_FAILED = "manipulation_failed"
    RESOURCE_UNAVAILABLE = "resource_unavailable"

class FailureHandler:
    def __init__(self, planner: HTNPlanner, world_model: WorldModel):
        self.planner = planner
        self.world_model = world_model
        self.recovery_strategies = {
            FailureType.NAVIGATION_BLOCKED: self._recover_navigation_blocked,
            FailureType.MANIPULATION_FAILED: self._recover_manipulation_failed,
            FailureType.PERCEPTION_FAILURE: self._recover_perception_failure,
            FailureType.RESOURCE_UNAVAILABLE: self._recover_resource_unavailable
        }

    def handle_failure(self, failed_task: Task, failure_type: FailureType,
                      context: Dict[str, Any] = None) -> Optional[Task]:
        """
        Handle a failed task and attempt recovery
        Returns a recovery task or None if recovery is not possible
        """
        if failure_type in self.recovery_strategies:
            return self.recovery_strategies[failure_type](failed_task, context)
        else:
            print(f"No recovery strategy for failure type: {failure_type}")
            return None

    def _recover_navigation_blocked(self, failed_task: Task, context: Dict[str, Any]) -> Optional[Task]:
        """Recover from navigation blocking"""
        # Try alternative path
        destination = failed_task.action.get("destination")
        if destination:
            return Task(
                name="navigate_via_alternative_path",
                description=f"Navigate to {destination} via alternative route",
                task_type="primitive",
                prerequisites=[],
                subtasks=[],
                action={
                    "type": "navigation",
                    "action": "plan_path",
                    "destination": destination,
                    "use_alternative_route": True
                }
            )
        return None

    def _recover_manipulation_failed(self, failed_task: Task, context: Dict[str, Any]) -> Optional[Task]:
        """Recover from manipulation failure"""
        target_object = failed_task.action.get("target_object")
        if target_object:
            # Try different grasp approach
            return Task(
                name="try_alternative_grasp",
                description=f"Try alternative grasp for {target_object}",
                task_type="primitive",
                prerequisites=[],
                subtasks=[],
                action={
                    "type": "manipulation",
                    "action": "grasp",
                    "target_object": target_object,
                    "approach": "alternative"
                }
            )
        return None

    def _recover_perception_failure(self, failed_task: Task, context: Dict[str, Any]) -> Optional[Task]:
        """Recover from perception failure"""
        target_object = failed_task.action.get("target_object")
        if target_object:
            # Try different viewing angle
            return Task(
                name="reposition_for_perception",
                description=f"Reposition robot to better see {target_object}",
                task_type="compound",
                prerequisites=[],
                subtasks=[
                    Task(
                        name="move_to_better_viewpoint",
                        description="Move to position with better view",
                        task_type="primitive",
                        prerequisites=[],
                        subtasks=[],
                        action={
                            "type": "navigation",
                            "action": "move_to",
                            "destination": "better_viewpoint"
                        }
                    ),
                    Task(
                        name="retry_perception",
                        description="Retry perception task",
                        task_type="primitive",
                        prerequisites=["move_to_better_viewpoint"],
                        subtasks=[],
                        action=failed_task.action
                    )
                ]
            )
        return None

    def _recover_resource_unavailable(self, failed_task: Task, context: Dict[str, Any]) -> Optional[Task]:
        """Recover from resource unavailability"""
        # Look for alternative resources
        resource_type = failed_task.action.get("resource_type")
        if resource_type:
            return Task(
                name="find_alternative_resource",
                description=f"Find alternative {resource_type}",
                task_type="primitive",
                prerequisites=[],
                subtasks=[],
                action={
                    "type": "perception",
                    "action": "find_alternative",
                    "resource_type": resource_type
                }
            )
        return None

    def classify_failure(self, error_message: str) -> FailureType:
        """Classify failure based on error message"""
        error_lower = error_message.lower()

        if "navigation" in error_lower or "path" in error_lower or "blocked" in error_lower:
            return FailureType.NAVIGATION_BLOCKED
        elif "grasp" in error_lower or "manipulation" in error_lower or "failed to grasp" in error_lower:
            return FailureType.MANIPULATION_FAILED
        elif "detect" in error_lower or "perception" in error_lower or "not found" in error_lower:
            return FailureType.PERCEPTION_FAILURE
        elif "resource" in error_lower or "unavailable" in error_lower:
            return FailureType.RESOURCE_UNAVAILABLE
        else:
            return FailureType.EXECUTION_ERROR
```

## Integration with ROS 2

### ROS 2 Cognitive Planning Node

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import json
import threading

class CognitivePlanningNode(Node):
    def __init__(self):
        super().__init__('cognitive_planning_node')

        # Initialize components
        self.planner = HTNPlanner()
        self.llm_decomposer = LLMTaskDecomposer(api_key="your-api-key-here")
        self.world_model = self.planner.world_model
        self.execution_manager = PlanExecutionManager(self.world_model, self.planner.action_library)
        self.failure_handler = FailureHandler(self.planner, self.world_model)
        self.cv_bridge = CvBridge()

        # Publishers and subscribers
        self.command_sub = self.create_subscription(
            String, '/voice_command', self.command_callback, 10
        )
        self.plan_status_pub = self.create_publisher(String, '/plan_status', 10)
        self.execution_status_pub = self.create_publisher(Bool, '/execution_status', 10)
        self.image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10
        )

        # Current image for context
        self.current_image = None

        # Timer for world model updates
        self.world_update_timer = self.create_timer(1.0, self.update_world_model)

    def command_callback(self, msg):
        """Callback for receiving high-level commands"""
        try:
            command_data = json.loads(msg.data)
            command = command_data.get('command', '')
            context = command_data.get('context', {})

            self.get_logger().info(f"Received command: {command}")
            self.get_logger().info(f"Context: {context}")

            # Decompose the command into a task network
            task_network = self.decompose_command(command, context)

            if task_network:
                # Execute the plan
                self.execution_manager.execute_plan(
                    task_network,
                    callback=self.plan_execution_callback
                )
            else:
                self.get_logger().error("Failed to decompose command")

        except Exception as e:
            self.get_logger().error(f"Error processing command: {e}")

    def decompose_command(self, command: str, context: Dict[str, Any]) -> Optional[Task]:
        """Decompose a natural language command into executable tasks"""
        try:
            # Use LLM to help with decomposition
            decomposition = self.llm_decomposer.decompose_with_llm(command, context)

            # Convert LLM output to HTN task structure
            task = self._convert_to_task(decomposition)
            return task

        except Exception as e:
            self.get_logger().error(f"Error decomposing command: {e}")
            return None

    def _convert_to_task(self, decomposition: Dict[str, Any]) -> Task:
        """Convert LLM decomposition to HTN Task structure"""
        subtasks = []
        for subtask_data in decomposition.get('subtasks', []):
            subtask = Task(
                name=subtask_data['name'],
                description=subtask_data['description'],
                task_type='primitive',  # For now, assume all are primitive
                prerequisites=subtask_data.get('prerequisites', []),
                subtasks=[],
                action={
                    'type': subtask_data.get('action_type', 'unknown'),
                    'action': subtask_data['name'],
                    **subtask_data.get('parameters', {})
                }
            )
            subtasks.append(subtask)

        task = Task(
            name=decomposition['task_name'],
            description=decomposition['description'],
            task_type='compound',
            prerequisites=[],
            subtasks=subtasks
        )

        return task

    def plan_execution_callback(self, event_type: str, data: Any):
        """Callback for plan execution events"""
        if event_type == "plan_complete":
            success = data
            self.get_logger().info(f"Plan execution completed with success: {success}")

            # Publish execution status
            status_msg = Bool()
            status_msg.data = success
            self.execution_status_pub.publish(status_msg)

            # Publish plan status
            status_data = {
                'status': 'completed',
                'success': success,
                'timestamp': self.get_clock().now().to_msg()
            }
            status_msg = String()
            status_msg.data = json.dumps(status_data)
            self.plan_status_pub.publish(status_msg)

        elif event_type == "plan_error":
            error_msg = data
            self.get_logger().error(f"Plan execution error: {error_msg}")

    def image_callback(self, msg):
        """Callback for camera image (for visual context)"""
        try:
            self.current_image = self.cv_bridge.imgmsg_to_cv2(msg, "bgr8")
        except Exception as e:
            self.get_logger().error(f"Error converting image: {e}")

    def update_world_model(self):
        """Update world model based on sensor data"""
        # This would typically integrate with perception systems
        # to update object locations, robot position, etc.
        pass

def main(args=None):
    rclpy.init(args=args)
    planning_node = CognitivePlanningNode()

    try:
        rclpy.spin(planning_node)
    except KeyboardInterrupt:
        pass
    finally:
        planning_node.execution_manager.cancel_execution()
        planning_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Planning Techniques

### Reactive Planning and Plan Adaptation

```python
class ReactivePlanner:
    def __init__(self, base_planner: HTNPlanner):
        self.base_planner = base_planner
        self.world_model = base_planner.world_model
        self.reactive_rules = []

    def add_reactive_rule(self, condition: Callable, action: Callable):
        """Add a reactive rule: if condition is met, execute action"""
        self.reactive_rules.append((condition, action))

    def execute_with_reactivity(self, plan: Task, max_replanning_attempts: int = 3):
        """Execute plan with reactive capabilities"""
        current_plan = plan
        replanning_count = 0

        while replanning_count < max_replanning_attempts:
            # Execute plan with monitoring for reactive conditions
            success = self._execute_with_monitoring(current_plan)

            if success:
                return True

            # Check if any reactive rules should trigger
            reactive_action = self._check_reactive_rules()
            if reactive_action:
                # Execute reactive action
                reactive_action()
                continue

            # If plan failed and no reactive solution, try replanning
            current_plan = self._replan(current_plan)
            if not current_plan:
                break

            replanning_count += 1

        return False

    def _execute_with_monitoring(self, plan: Task) -> bool:
        """Execute plan while monitoring for conditions"""
        # This would involve executing the plan while checking conditions
        # and potentially interrupting for reactive actions
        return self.base_planner.execute_task_network(plan)

    def _check_reactive_rules(self) -> Optional[Callable]:
        """Check if any reactive rules should be triggered"""
        for condition, action in self.reactive_rules:
            if condition(self.world_model):
                return action
        return None

    def _replan(self, failed_plan: Task) -> Optional[Task]:
        """Generate a new plan based on the failed plan and current state"""
        # This would analyze why the plan failed and generate a new one
        # For now, return None to indicate replanning is not possible
        return None

# Example reactive rules
def setup_reactive_rules(reactive_planner: ReactivePlanner):
    """Set up common reactive rules for robotic tasks"""

    # Rule: If battery is low, go charge
    def battery_low_condition(world_model):
        return world_model.robot_state.battery_level < 20.0

    def go_charge_action():
        print("Battery low, going to charge...")
        # Implementation would navigate to charging station

    reactive_planner.add_reactive_rule(battery_low_condition, go_charge_action)

    # Rule: If obstacle detected during navigation, replan
    def obstacle_detected_condition(world_model):
        # This would check for obstacle detection in real system
        return False  # Placeholder

    def replan_navigation_action():
        print("Obstacle detected, replanning navigation...")
        # Implementation would replan path

    reactive_planner.add_reactive_rule(obstacle_detected_condition, replan_navigation_action)
```

## Performance Optimization

### Plan Caching and Reuse

```python
import hashlib
from typing import Tuple

class PlanCache:
    def __init__(self, max_size: int = 100):
        self.cache = {}
        self.max_size = max_size
        self.access_order = []  # For LRU eviction

    def get_plan(self, command: str, context: Dict[str, Any]) -> Optional[Task]:
        """Get cached plan for command and context"""
        cache_key = self._generate_cache_key(command, context)

        if cache_key in self.cache:
            # Move to end (most recently used)
            self.access_order.remove(cache_key)
            self.access_order.append(cache_key)
            return self.cache[cache_key]

        return None

    def store_plan(self, command: str, context: Dict[str, Any], plan: Task):
        """Store plan in cache"""
        cache_key = self._generate_cache_key(command, context)

        # Evict oldest if cache is full
        if len(self.cache) >= self.max_size:
            oldest_key = self.access_order.pop(0)
            del self.cache[oldest_key]

        self.cache[cache_key] = plan
        self.access_order.append(cache_key)

    def _generate_cache_key(self, command: str, context: Dict[str, Any]) -> str:
        """Generate cache key from command and context"""
        cache_data = {
            'command': command,
            'context': context
        }
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_string.encode()).hexdigest()
```

## Practical Implementation Example

### Complete Cognitive Planning System

```python
class CompleteCognitivePlanner:
    def __init__(self, llm_api_key: str = None):
        self.world_model = WorldModel()
        self.planner = HTNPlanner()
        self.llm_decomposer = LLMTaskDecomposer(api_key=llm_api_key) if llm_api_key else None
        self.execution_manager = PlanExecutionManager(self.world_model, self.planner.action_library)
        self.failure_handler = FailureHandler(self.planner, self.world_model)
        self.reactive_planner = ReactivePlanner(self.planner)
        self.plan_cache = PlanCache()

        # Setup reactive rules
        setup_reactive_rules(self.reactive_planner)

    def process_command(self, command: str, context: Dict[str, Any] = None) -> bool:
        """Process a high-level command and execute it"""
        if context is None:
            context = {}

        print(f"Processing command: {command}")
        print(f"Context: {context}")

        # Try to get cached plan first
        cached_plan = self.plan_cache.get_plan(command, context)
        if cached_plan:
            print("Using cached plan")
            plan = cached_plan
        else:
            # Decompose command into plan
            plan = self.decompose_command(command, context)
            if not plan:
                print("Failed to decompose command")
                return False

            # Cache the plan for future use
            self.plan_cache.store_plan(command, context, plan)

        # Execute the plan with reactivity
        success = self.reactive_planner.execute_with_reactivity(plan)
        print(f"Command execution {'succeeded' if success else 'failed'}")

        return success

    def decompose_command(self, command: str, context: Dict[str, Any]) -> Optional[Task]:
        """Decompose command into executable task network"""
        try:
            if self.llm_decomposer:
                # Use LLM for decomposition
                decomposition = self.llm_decomposer.decompose_with_llm(command, context)
                task = self._convert_to_task(decomposition)
            else:
                # Use rule-based decomposition
                task = self.planner.decompose_task(self._classify_task(command), context)

            return task

        except Exception as e:
            print(f"Error decomposing command: {e}")
            return None

    def _classify_task(self, command: str) -> str:
        """Classify task type from command"""
        command_lower = command.lower()

        if "bring" in command_lower or "get" in command_lower:
            return "bring_object"
        elif "clean" in command_lower:
            return "clean_area"
        elif "go" in command_lower or "navigate" in command_lower:
            return "navigate"
        else:
            return "general"

    def _convert_to_task(self, decomposition: Dict[str, Any]) -> Task:
        """Convert decomposition to Task structure"""
        subtasks = []
        for subtask_data in decomposition.get('subtasks', []):
            subtask = Task(
                name=subtask_data['name'],
                description=subtask_data['description'],
                task_type='primitive',
                prerequisites=subtask_data.get('prerequisites', []),
                subtasks=[],
                action={
                    'type': subtask_data.get('action_type', 'unknown'),
                    'action': subtask_data['name'],
                    **subtask_data.get('parameters', {})
                }
            )
            subtasks.append(subtask)

        task = Task(
            name=decomposition['task_name'],
            description=decomposition['description'],
            task_type='compound',
            prerequisites=[],
            subtasks=subtasks
        )

        return task

# Example usage
def example_usage():
    """Example of using the cognitive planning system"""
    planner = CompleteCognitivePlanner(llm_api_key="your-openai-api-key")

    # Example commands
    commands = [
        {
            "command": "Please bring me the red cup from the kitchen and place it on the table in the living room",
            "context": {
                "object": "red cup",
                "source_location": "kitchen",
                "destination_location": "living room table"
            }
        },
        {
            "command": "Clean the dining table",
            "context": {
                "area": "dining table",
                "method": "wipe"
            }
        }
    ]

    for cmd_data in commands:
        success = planner.process_command(cmd_data["command"], cmd_data["context"])
        print(f"Command '{cmd_data['command']}' {'succeeded' if success else 'failed'}")
        print("-" * 50)

if __name__ == "__main__":
    example_usage()
```

## Best Practices and Considerations

### 1. Robustness and Error Handling

- Implement comprehensive failure detection and recovery mechanisms
- Use multiple planning strategies as fallbacks
- Maintain consistent world state representation
- Handle partial observability in the environment

### 2. Efficiency and Scalability

- Cache frequently used plans
- Use hierarchical decomposition to manage complexity
- Implement plan monitoring to detect deviations early
- Optimize for real-time execution constraints

### 3. Human-Robot Interaction

- Provide clear feedback about plan status
- Allow for command interruption and modification
- Support natural language explanations of plans
- Implement graceful degradation when plans fail

### 4. Safety and Ethics

- Verify plans for safety before execution
- Implement fail-safe mechanisms
- Consider privacy implications of world modeling
- Ensure ethical behavior in plan execution

## Future Directions

### 1. Learning-Enhanced Planning

Future cognitive planning systems will incorporate machine learning to improve over time, learning from successful and failed plan executions to enhance future performance.

### 2. Multi-Agent Coordination

Planning systems will extend to coordinate multiple robots working together on complex tasks, requiring distributed planning and coordination mechanisms.

### 3. Lifelong Planning

Systems will continuously update and adapt their planning capabilities based on ongoing experience and changing environments.

## Conclusion

Cognitive planning for task decomposition is essential for creating intelligent robotic systems that can understand and execute complex, natural language commands. By combining hierarchical task networks, large language models, and reactive planning capabilities, we can create robots that effectively bridge the gap between high-level human instructions and low-level robotic actions.

The integration of these planning techniques with real-time execution monitoring, failure handling, and recovery mechanisms ensures robust performance in dynamic, real-world environments. As these technologies continue to advance, cognitive planning will become increasingly sophisticated, enabling robots to handle more complex and varied tasks in natural human environments.

In the next chapter, we'll explore the integration of all these components in a complete autonomous humanoid capstone project, demonstrating how vision, language, and action systems work together to create truly intelligent robotic assistants.