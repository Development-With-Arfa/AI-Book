---
sidebar_position: 3
---

# Cognitive Planning: Natural Language to Robotic Action Sequences

## Introduction to Cognitive Planning

Cognitive planning represents the intelligent bridge between natural language understanding and robotic action execution. It involves translating high-level, abstract human commands into concrete, executable sequences of robotic actions. This process requires sophisticated reasoning about the environment, robot capabilities, task requirements, and the relationships between linguistic concepts and physical actions.

## The Cognitive Planning Pipeline

### Overview
The cognitive planning process transforms natural language commands into robotic action sequences through several interconnected stages:

```
Natural Language Command → Semantic Understanding → Task Decomposition → Action Planning → Execution Sequencing → Robot Control
```

### Key Components
- **Language Understanding**: Extracting intent, objects, and spatial relationships
- **World Modeling**: Understanding the current environment state
- **Task Decomposition**: Breaking complex tasks into primitive actions
- **Action Planning**: Sequencing actions to achieve goals
- **Execution Monitoring**: Ensuring plan execution and handling failures

## Semantic Understanding

### Natural Language Processing for Robotics

The first step in cognitive planning is understanding the semantic content of natural language commands. This involves:

```python
import spacy
import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Any

@dataclass
class SemanticCommand:
    """Represents the semantic content of a natural language command"""
    action: str
    objects: List[str]
    locations: List[str]
    spatial_relations: List[str]
    temporal_constraints: List[str]
    contextual_info: Dict[str, Any]

class SemanticParser:
    def __init__(self):
        # Load spaCy model for NLP processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Please install spaCy English model: python -m spacy download en_core_web_sm")
            self.nlp = None

        # Define semantic patterns for robotics commands
        self.action_patterns = {
            'navigation': ['go', 'move', 'walk', 'navigate', 'travel'],
            'manipulation': ['pick', 'grasp', 'take', 'place', 'put', 'drop'],
            'cleaning': ['clean', 'clear', 'tidy', 'organize'],
            'transport': ['carry', 'move', 'transport', 'bring', 'fetch'],
            'inspection': ['look', 'examine', 'check', 'inspect', 'find']
        }

        self.spatial_patterns = [
            'near', 'by', 'next to', 'beside', 'in front of', 'behind',
            'left of', 'right of', 'on', 'at', 'to', 'toward'
        ]

        self.object_patterns = [
            'the', 'a', 'an', 'my', 'your', 'this', 'that', 'these', 'those'
        ]

    def parse_command(self, command_text: str) -> SemanticCommand:
        """Parse natural language command into semantic components"""
        if not self.nlp:
            raise ValueError("NLP model not loaded")

        doc = self.nlp(command_text.lower())

        # Extract actions
        actions = self._extract_actions(doc)

        # Extract objects
        objects = self._extract_objects(doc)

        # Extract locations
        locations = self._extract_locations(doc)

        # Extract spatial relations
        spatial_relations = self._extract_spatial_relations(doc)

        # Extract temporal constraints
        temporal_constraints = self._extract_temporal_constraints(doc)

        return SemanticCommand(
            action=actions[0] if actions else None,
            objects=objects,
            locations=locations,
            spatial_relations=spatial_relations,
            temporal_constraints=temporal_constraints,
            contextual_info={}
        )

    def _extract_actions(self, doc) -> List[str]:
        """Extract action verbs from the command"""
        actions = []
        for token in doc:
            if token.pos_ == "VERB":
                for action_type, verbs in self.action_patterns.items():
                    if token.lemma_ in verbs:
                        actions.append(token.lemma_)
        return actions

    def _extract_objects(self, doc) -> List[str]:
        """Extract object nouns from the command"""
        objects = []
        for token in doc:
            if token.pos_ in ["NOUN", "PROPN"] and token.text not in self.object_patterns:
                # Check if this is a direct object
                if token.dep_ in ["dobj", "pobj", "attr"]:
                    objects.append(token.text)
        return objects

    def _extract_locations(self, doc) -> List[str]:
        """Extract location-related entities"""
        locations = []
        for token in doc:
            if token.pos_ in ["NOUN", "PROPN"] and token.text in [
                'kitchen', 'bedroom', 'office', 'living room', 'table', 'chair',
                'couch', 'window', 'door', 'room', 'area'
            ]:
                locations.append(token.text)
        return locations

    def _extract_spatial_relations(self, doc) -> List[str]:
        """Extract spatial relationship words"""
        relations = []
        for token in doc:
            if token.text in self.spatial_patterns:
                relations.append(token.text)
        return relations

    def _extract_temporal_constraints(self, doc) -> List[str]:
        """Extract temporal information"""
        temporal = []
        for token in doc:
            if token.pos_ in ["NUM", "ADJ"] and any(
                word in token.text for word in ['quickly', 'fast', 'slow', 'carefully']
            ):
                temporal.append(token.text)
        return temporal
```

### Spatial Reasoning

Spatial reasoning is crucial for understanding commands that involve locations and relationships:

```python
from dataclasses import dataclass
from typing import Tuple, List
import numpy as np

@dataclass
class SpatialRelation:
    """Represents spatial relationships between objects"""
    reference_object: str
    target_object: str
    relation: str  # 'near', 'on', 'in', 'left_of', 'right_of', etc.
    distance: Optional[float] = None
    direction: Optional[Tuple[float, float, float]] = None  # 3D direction vector

class SpatialReasoner:
    def __init__(self):
        self.spatial_relations = {
            'near': lambda a, b: np.linalg.norm(a - b) < 1.0,
            'far': lambda a, b: np.linalg.norm(a - b) > 3.0,
            'left_of': lambda a, b, robot_pos: (a[0] - robot_pos[0]) < (b[0] - robot_pos[0]),
            'right_of': lambda a, b, robot_pos: (a[0] - robot_pos[0]) > (b[0] - robot_pos[0]),
            'in_front_of': lambda a, b, robot_pos: (a[1] - robot_pos[1]) > (b[1] - robot_pos[1]),
            'behind': lambda a, b, robot_pos: (a[1] - robot_pos[1]) < (b[1] - robot_pos[1])
        }

    def resolve_spatial_references(self, command: SemanticCommand,
                                 environment_state: Dict) -> Dict:
        """Resolve spatial references in the command"""
        resolved_positions = {}

        for location in command.locations:
            if location in environment_state['locations']:
                resolved_positions[location] = environment_state['locations'][location]

        for obj in command.objects:
            if obj in environment_state['objects']:
                resolved_positions[obj] = environment_state['objects'][obj]

        return resolved_positions

    def interpret_spatial_command(self, command: SemanticCommand,
                                robot_pose: np.ndarray,
                                environment_state: Dict) -> Dict:
        """Interpret spatial aspects of the command"""
        spatial_info = {}

        # Resolve spatial relations
        if command.spatial_relations:
            positions = self.resolve_spatial_references(command, environment_state)

            for relation in command.spatial_relations:
                if relation in ['near', 'by', 'next to']:
                    # Find the closest object/location
                    target = self.find_closest_target(
                        robot_pose, positions, command.objects + command.locations
                    )
                    spatial_info['target_position'] = positions.get(target)
                    spatial_info['spatial_relation'] = relation

        return spatial_info

    def find_closest_target(self, robot_pose: np.ndarray,
                          positions: Dict, candidates: List[str]) -> str:
        """Find the closest target from candidates"""
        min_distance = float('inf')
        closest_target = None

        for candidate in candidates:
            if candidate in positions:
                pos = np.array(positions[candidate])
                distance = np.linalg.norm(robot_pose[:2] - pos[:2])
                if distance < min_distance:
                    min_distance = distance
                    closest_target = candidate

        return closest_target
```

## Task Decomposition

### Hierarchical Task Planning

Complex commands need to be broken down into simpler, executable subtasks:

```python
from enum import Enum
from typing import Union, Callable
import asyncio

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class RobotTask:
    """Represents a robot task with dependencies and execution logic"""
    name: str
    description: str
    action_type: str  # navigation, manipulation, etc.
    parameters: Dict[str, Any]
    dependencies: List[str]  # Other tasks that must complete first
    priority: int = 0
    timeout: float = 30.0
    retry_count: int = 3

class TaskDecomposer:
    def __init__(self):
        self.task_templates = {
            'clean_room': [
                RobotTask("find_objects", "Identify objects to clean", "perception",
                        {"object_types": ["clutter"]}),
                RobotTask("navigate_to_object", "Move to first object", "navigation",
                        {"target": "first_object"}),
                RobotTask("pick_object", "Grasp the object", "manipulation",
                        {"object": "first_object"}),
                RobotTask("navigate_to_disposal", "Move to disposal area", "navigation",
                        {"target": "disposal_area"}),
                RobotTask("place_object", "Place object in disposal", "manipulation",
                        {"location": "disposal_area"})
            ],
            'fetch_item': [
                RobotTask("identify_item", "Locate the requested item", "perception",
                        {"item_name": "target_item"}),
                RobotTask("navigate_to_item", "Move to item location", "navigation",
                        {"target": "item_location"}),
                RobotTask("grasp_item", "Pick up the item", "manipulation",
                        {"item": "target_item"}),
                RobotTask("navigate_to_destination", "Move to destination", "navigation",
                        {"target": "destination"}),
                RobotTask("deliver_item", "Give item to user", "manipulation",
                        {"item": "target_item", "recipient": "user"})
            ]
        }

    def decompose_command(self, command: SemanticCommand,
                         environment_state: Dict) -> List[RobotTask]:
        """Decompose high-level command into executable tasks"""
        # Determine the appropriate task template based on command
        if command.action == 'clean' and command.objects:
            return self._decompose_clean_task(command, environment_state)
        elif command.action in ['pick', 'grasp', 'take'] and command.objects:
            return self._decompose_fetch_task(command, environment_state)
        elif command.action in ['move', 'go', 'navigate'] and command.locations:
            return self._decompose_navigation_task(command, environment_state)
        else:
            # Generic task decomposition
            return self._decompose_generic_task(command, environment_state)

    def _decompose_clean_task(self, command: SemanticCommand,
                            environment_state: Dict) -> List[RobotTask]:
        """Decompose cleaning task"""
        tasks = []

        # Find objects to clean
        objects_to_clean = self._find_cleanable_objects(command, environment_state)

        for obj in objects_to_clean:
            # Navigate to object
            tasks.append(RobotTask(
                name=f"navigate_to_{obj}",
                description=f"Navigate to {obj}",
                action_type="navigation",
                parameters={"target": obj},
                dependencies=[]
            ))

            # Pick up object
            tasks.append(RobotTask(
                name=f"pick_{obj}",
                description=f"Pick up {obj}",
                action_type="manipulation",
                parameters={"object": obj},
                dependencies=[f"navigate_to_{obj}"]
            ))

            # Navigate to disposal area
            tasks.append(RobotTask(
                name=f"navigate_to_disposal_{obj}",
                description="Navigate to disposal area",
                action_type="navigation",
                parameters={"target": "disposal_area"},
                dependencies=[f"pick_{obj}"]
            ))

            # Place object
            tasks.append(RobotTask(
                name=f"place_{obj}",
                description=f"Place {obj} in disposal",
                action_type="manipulation",
                parameters={"location": "disposal_area"},
                dependencies=[f"navigate_to_disposal_{obj}"]
            ))

        return tasks

    def _decompose_fetch_task(self, command: SemanticCommand,
                            environment_state: Dict) -> List[RobotTask]:
        """Decompose fetch task"""
        tasks = []

        # Identify target object
        target_object = command.objects[0] if command.objects else "unknown_object"

        # Navigate to object
        tasks.append(RobotTask(
            name=f"navigate_to_{target_object}",
            description=f"Navigate to {target_object}",
            action_type="navigation",
            parameters={"target": target_object},
            dependencies=[]
        ))

        # Grasp object
        tasks.append(RobotTask(
            name=f"grasp_{target_object}",
            description=f"Grasp {target_object}",
            action_type="manipulation",
            parameters={"object": target_object},
            dependencies=[f"navigate_to_{target_object}"]
        ))

        # Navigate to destination (if specified)
        if command.locations:
            destination = command.locations[0]
            tasks.append(RobotTask(
                name=f"navigate_to_{destination}",
                description=f"Navigate to {destination}",
                action_type="navigation",
                parameters={"target": destination},
                dependencies=[f"grasp_{target_object}"]
            ))

            # Deliver object
            tasks.append(RobotTask(
                name=f"deliver_{target_object}",
                description=f"Deliver {target_object}",
                action_type="manipulation",
                parameters={"object": target_object, "destination": destination},
                dependencies=[f"navigate_to_{destination}"]
            ))
        else:
            # Default: bring to user
            tasks.append(RobotTask(
                name="navigate_to_user",
                description="Navigate to user",
                action_type="navigation",
                parameters={"target": "user"},
                dependencies=[f"grasp_{target_object}"]
            ))

            tasks.append(RobotTask(
                name=f"deliver_{target_object}",
                description=f"Deliver {target_object} to user",
                action_type="manipulation",
                parameters={"object": target_object, "recipient": "user"},
                dependencies=["navigate_to_user"]
            ))

        return tasks

    def _find_cleanable_objects(self, command: SemanticCommand,
                              environment_state: Dict) -> List[str]:
        """Find objects that match the cleaning command"""
        if command.objects:
            # Clean specific objects
            return command.objects
        else:
            # Clean all clutter objects in the area
            return [obj for obj in environment_state.get('objects', [])
                   if 'clutter' in obj or 'messy' in obj]
```

## Action Planning

### Symbolic Planning with PDDL

Planning Domain Definition Language (PDDL) provides a formal framework for action planning:

```python
class PDDLPlanner:
    def __init__(self):
        self.domain = self._create_robot_domain()
        self.problem = None

    def _create_robot_domain(self) -> str:
        """Create PDDL domain for robot actions"""
        domain = """
(define (domain robot_domain)
  (:requirements :strips :typing :equality :negative-preconditions)

  (:types
    location object robot
  )

  (:predicates
    (at ?r - robot ?loc - location)
    (connected ?loc1 - location ?loc2 - location)
    (grasped ?obj - object)
    (at_place ?obj - object ?loc - location)
    (free ?r - robot)
    (occupied ?loc - location)
  )

  (:action navigate
    :parameters (?r - robot ?from - location ?to - location)
    :precondition (and
      (at ?r ?from)
      (connected ?from ?to)
      (not (occupied ?to))
    )
    :effect (and
      (not (at ?r ?from))
      (at ?r ?to)
    )
  )

  (:action pick
    :parameters (?r - robot ?obj - object ?loc - location)
    :precondition (and
      (at ?r ?loc)
      (at_place ?obj ?loc)
      (free ?r)
    )
    :effect (and
      (not (at_place ?obj ?loc))
      (grasped ?obj)
      (not (free ?r))
    )
  )

  (:action place
    :parameters (?r - robot ?obj - object ?loc - location)
    :precondition (and
      (at ?r ?loc)
      (grasped ?obj)
      (free ?r)
    )
    :effect (and
      (at_place ?obj ?loc)
      (not (grasped ?obj))
      (free ?r)
    )
  )
)
        """
        return domain

    def create_problem(self, initial_state: Dict, goal_state: Dict) -> str:
        """Create PDDL problem instance"""
        objects = set()
        for state in initial_state.values():
            if isinstance(state, list):
                objects.update(state)
            else:
                objects.add(state)

        problem = f"""
(define (problem robot_task)
  (:domain robot_domain)
  (:objects {" ".join(objects)} - object
            {" ".join(initial_state.get('locations', []))} - location
            {initial_state.get('robot_name', 'robot1')} - robot
  )
  (:init
    {" ".join(initial_state.get('predicates', []))}
  )
  (:goal
    {" ".join(goal_state.get('predicates', []))}
  )
)
        """
        return problem

    def plan_action_sequence(self, initial_state: Dict, goal_state: Dict) -> List[str]:
        """Generate action sequence using PDDL planner"""
        # In practice, this would call an external PDDL planner like FF or Fast-Downward
        # For this example, we'll simulate the planning process
        problem = self.create_problem(initial_state, goal_state)

        # Simulate planning (in real implementation, call external planner)
        simulated_plan = self._simulate_plan(initial_state, goal_state)
        return simulated_plan

    def _simulate_plan(self, initial_state: Dict, goal_state: Dict) -> List[str]:
        """Simulate planning process"""
        # This is a simplified simulation - in practice, use a real PDDL planner
        plan = []

        # Example: if goal is to have object at specific location
        if 'at_place' in str(goal_state):
            plan.extend(['navigate', 'pick', 'navigate', 'place'])

        return plan
```

### Continuous Planning and Replanning

Real-world environments require continuous adaptation:

```python
class ContinuousPlanner:
    def __init__(self):
        self.current_plan = []
        self.plan_index = 0
        self.replan_threshold = 0.1  # Replan if confidence drops below this
        self.environment_monitor = EnvironmentMonitor()

    async def execute_plan_with_monitoring(self, tasks: List[RobotTask],
                                         robot_interface: 'RobotInterface'):
        """Execute plan with continuous monitoring and replanning"""
        self.current_plan = tasks
        self.plan_index = 0

        while self.plan_index < len(self.current_plan):
            current_task = self.current_plan[self.plan_index]

            # Check if environment has changed significantly
            if await self._should_replan():
                self.current_plan = await self._replan(
                    self.current_plan[self.plan_index:],
                    robot_interface.get_environment_state()
                )
                self.plan_index = 0  # Restart from beginning of new plan

            # Execute current task
            task_result = await self._execute_task_with_retry(
                current_task, robot_interface
            )

            if task_result.status == TaskStatus.SUCCESS:
                self.plan_index += 1
            elif task_result.status == TaskStatus.FAILED:
                # Handle failure - could involve replanning
                if await self._can_recover(task_result):
                    await self._attempt_recovery(task_result, robot_interface)
                else:
                    # Replan around the failure
                    remaining_tasks = self.current_plan[self.plan_index + 1:]
                    self.current_plan = await self._replan(
                        remaining_tasks,
                        robot_interface.get_environment_state()
                    )
                    self.plan_index = 0

    async def _should_replan(self) -> bool:
        """Determine if replanning is needed"""
        # Check for environmental changes
        environment_changed = await self.environment_monitor.has_changed()

        # Check for plan deviation
        plan_deviation = self._calculate_plan_deviation()

        return environment_changed or plan_deviation > self.replan_threshold

    async def _replan(self, remaining_tasks: List[RobotTask],
                     environment_state: Dict) -> List[RobotTask]:
        """Replan remaining tasks based on new environment state"""
        # In practice, this would involve:
        # 1. Analyzing what went wrong or changed
        # 2. Generating new task sequences
        # 3. Validating the new plan
        # 4. Returning the updated plan

        # For now, return the remaining tasks with potential modifications
        return self._update_tasks_for_new_environment(remaining_tasks, environment_state)

    def _update_tasks_for_new_environment(self, tasks: List[RobotTask],
                                        environment_state: Dict) -> List[RobotTask]:
        """Update tasks based on new environment information"""
        updated_tasks = []

        for task in tasks:
            updated_task = self._update_task_parameters(task, environment_state)
            updated_tasks.append(updated_task)

        return updated_tasks

    def _update_task_parameters(self, task: RobotTask,
                              environment_state: Dict) -> RobotTask:
        """Update task parameters based on environment changes"""
        updated_task = task

        # Update navigation targets if locations have changed
        if task.action_type == "navigation" and "target" in task.parameters:
            new_target = self._find_updated_location(
                task.parameters["target"], environment_state
            )
            if new_target != task.parameters["target"]:
                updated_task = RobotTask(
                    name=task.name,
                    description=task.description,
                    action_type=task.action_type,
                    parameters={**task.parameters, "target": new_target},
                    dependencies=task.dependencies,
                    priority=task.priority,
                    timeout=task.timeout,
                    retry_count=task.retry_count
                )

        return updated_task
```

## Integration with Large Language Models

### LLM-Powered Planning

Large language models can enhance cognitive planning by providing commonsense reasoning:

```python
import openai
from typing import Dict, List, Any

class LLMCognitivePlanner:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        self.system_prompt = """
You are a cognitive planning assistant for a humanoid robot. Your job is to:
1. Understand natural language commands
2. Break down complex tasks into simple, executable steps
3. Consider the robot's capabilities and limitations
4. Account for environmental constraints
5. Generate safe and feasible action sequences

The robot can: navigate, pick objects, place objects, open doors, close doors.
The robot cannot: climb stairs, fly, lift heavy objects (>2kg), operate complex machinery.

When planning, consider:
- Safety of the robot and humans
- Feasibility given the robot's capabilities
- Efficiency of the plan
- Environmental constraints
"""

    def plan_from_command(self, command: str, environment_state: Dict) -> List[Dict]:
        """Generate action plan using LLM"""
        user_prompt = f"""
Command: "{command}"

Environment State:
- Current location: {environment_state.get('current_location', 'unknown')}
- Visible objects: {environment_state.get('visible_objects', [])}
- Navigable locations: {environment_state.get('navigable_locations', [])}
- Robot status: {environment_state.get('robot_status', {})}

Generate a detailed action plan as a list of steps. Each step should include:
- Action type (navigation, manipulation, etc.)
- Target object or location
- Any necessary parameters
- Safety considerations

Return the plan as a JSON list of action dictionaries.
"""

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            plan_text = response.choices[0].message['content']

            # Extract JSON from response
            import json
            import re

            json_match = re.search(r'\[.*\]', plan_text, re.DOTALL)
            if json_match:
                plan_json = json_match.group(0)
                plan = json.loads(plan_json)
                return self._validate_and_format_plan(plan)
            else:
                raise ValueError("Could not extract JSON plan from LLM response")

        except Exception as e:
            print(f"LLM planning failed: {e}")
            # Fallback to rule-based planning
            return self._fallback_planning(command, environment_state)

    def _validate_and_format_plan(self, plan: List[Dict]) -> List[Dict]:
        """Validate and format the LLM-generated plan"""
        validated_plan = []

        for step in plan:
            # Ensure required fields exist
            validated_step = {
                'action': step.get('action', '').lower(),
                'target': step.get('target', ''),
                'parameters': step.get('parameters', {}),
                'description': step.get('description', ''),
                'safety_considerations': step.get('safety_considerations', [])
            }
            validated_plan.append(validated_step)

        return validated_plan

    def _fallback_planning(self, command: str, environment_state: Dict) -> List[Dict]:
        """Fallback rule-based planning"""
        # Simple rule-based planner as fallback
        semantic_parser = SemanticParser()
        command_semantic = semantic_parser.parse_command(command)

        task_decomposer = TaskDecomposer()
        tasks = task_decomposer.decompose_command(command_semantic, environment_state)

        # Convert to the expected format
        plan = []
        for task in tasks:
            plan.append({
                'action': task.action_type,
                'target': task.parameters.get('target', task.parameters.get('object', '')),
                'parameters': task.parameters,
                'description': task.description,
                'safety_considerations': []
            })

        return plan

    def refine_plan_with_context(self, plan: List[Dict],
                               environment_state: Dict) -> List[Dict]:
        """Refine plan based on environmental context"""
        refined_plan = []

        for step in plan:
            refined_step = step.copy()

            # Add environmental context
            if step['action'] == 'navigation':
                refined_step['parameters']['preferred_path'] = self._find_preferred_path(
                    environment_state, step['target']
                )

            # Add safety considerations
            refined_step['safety_considerations'] = self._analyze_safety(
                step, environment_state
            )

            refined_plan.append(refined_step)

        return refined_plan
```

## Execution Monitoring and Adaptation

### Plan Execution with Feedback

```python
import asyncio
from typing import Optional

class PlanExecutor:
    def __init__(self):
        self.current_task: Optional[RobotTask] = None
        self.execution_history = []
        self.failure_threshold = 3

    async def execute_plan(self, plan: List[Dict],
                          robot_interface: 'RobotInterface') -> Dict:
        """Execute the cognitive plan with monitoring"""
        execution_result = {
            'success': True,
            'completed_tasks': [],
            'failed_tasks': [],
            'execution_time': 0,
            'feedback': []
        }

        start_time = asyncio.get_event_loop().time()

        for i, step in enumerate(plan):
            self.current_task = self._dict_to_task(step)

            try:
                task_result = await self._execute_single_task(
                    self.current_task, robot_interface
                )

                if task_result.success:
                    execution_result['completed_tasks'].append({
                        'step': i,
                        'task': step,
                        'result': task_result
                    })
                    execution_result['feedback'].append(task_result.feedback)
                else:
                    execution_result['failed_tasks'].append({
                        'step': i,
                        'task': step,
                        'error': task_result.error
                    })

                    # Handle failure - could involve replanning
                    if len(execution_result['failed_tasks']) >= self.failure_threshold:
                        execution_result['success'] = False
                        break
                    else:
                        # Try to continue with next task
                        continue

            except Exception as e:
                execution_result['failed_tasks'].append({
                    'step': i,
                    'task': step,
                    'error': str(e)
                })
                continue

        execution_result['execution_time'] = (
            asyncio.get_event_loop().time() - start_time
        )

        return execution_result

    async def _execute_single_task(self, task: RobotTask,
                                 robot_interface: 'RobotInterface'):
        """Execute a single task with monitoring"""
        import time

        start_time = time.time()

        try:
            # Monitor execution
            execution_monitor = TaskExecutionMonitor(task)

            # Execute the task
            result = await robot_interface.execute_task(task)

            # Check if task completed successfully
            success = await execution_monitor.verify_completion(result)

            return TaskExecutionResult(
                success=success,
                task=task,
                result=result,
                execution_time=time.time() - start_time,
                feedback=await execution_monitor.get_feedback(),
                error=None
            )

        except Exception as e:
            return TaskExecutionResult(
                success=False,
                task=task,
                result=None,
                execution_time=time.time() - start_time,
                feedback=f"Task failed with error: {str(e)}",
                error=str(e)
            )

    def _dict_to_task(self, step_dict: Dict) -> RobotTask:
        """Convert dictionary to RobotTask object"""
        return RobotTask(
            name=step_dict.get('name', f"task_{len(self.execution_history)}"),
            description=step_dict.get('description', ''),
            action_type=step_dict.get('action', ''),
            parameters=step_dict.get('parameters', {}),
            dependencies=step_dict.get('dependencies', []),
            priority=step_dict.get('priority', 0),
            timeout=step_dict.get('timeout', 30.0),
            retry_count=step_dict.get('retry_count', 3)
        )

@dataclass
class TaskExecutionResult:
    """Result of task execution"""
    success: bool
    task: RobotTask
    result: Any
    execution_time: float
    feedback: str
    error: Optional[str]

class TaskExecutionMonitor:
    def __init__(self, task: RobotTask):
        self.task = task
        self.start_time = None

    async def verify_completion(self, result) -> bool:
        """Verify that the task was completed successfully"""
        # Implementation depends on task type
        if self.task.action_type == "navigation":
            return await self._verify_navigation(result)
        elif self.task.action_type == "manipulation":
            return await self._verify_manipulation(result)
        else:
            # Default verification
            return result is not None

    async def _verify_navigation(self, result) -> bool:
        """Verify navigation task completion"""
        # Check if robot reached target location
        # This would involve checking robot's current position vs. target
        return True  # Placeholder

    async def _verify_manipulation(self, result) -> bool:
        """Verify manipulation task completion"""
        # Check if object was successfully grasped/placed
        # This would involve checking robot's gripper state, etc.
        return True  # Placeholder

    async def get_feedback(self) -> str:
        """Get execution feedback"""
        return f"Task {self.task.name} executed successfully"
```

## Integration with Previous Modules

### Complete Cognitive Planning System

```python
class CompleteCognitivePlanner:
    def __init__(self):
        # Integrate components from all modules
        self.semantic_parser = SemanticParser()
        self.spatial_reasoner = SpatialReasoner()
        self.task_decomposer = TaskDecomposer()
        self.pddl_planner = PDDLPlanner()
        self.continuous_planner = ContinuousPlanner()
        self.llm_planner = LLMCognitivePlanner(api_key="")  # Will be set later
        self.plan_executor = PlanExecutor()

    async def process_command(self, command_text: str,
                            environment_state: Dict,
                            robot_interface: 'RobotInterface') -> Dict:
        """Complete cognitive planning pipeline"""
        try:
            # Step 1: Semantic parsing
            semantic_command = self.semantic_parser.parse_command(command_text)

            # Step 2: Spatial reasoning
            spatial_info = self.spatial_reasoner.interpret_spatial_command(
                semantic_command,
                robot_interface.get_pose(),
                environment_state
            )

            # Step 3: Task decomposition
            primitive_tasks = self.task_decomposer.decompose_command(
                semantic_command,
                environment_state
            )

            # Step 4: Action planning (using LLM enhancement)
            llm_plan = self.llm_planner.plan_from_command(
                command_text,
                environment_state
            )

            # Refine with environmental context
            refined_plan = self.llm_planner.refine_plan_with_context(
                llm_plan,
                environment_state
            )

            # Step 5: Execute with monitoring
            execution_result = await self.plan_executor.execute_plan(
                refined_plan,
                robot_interface
            )

            return {
                'success': execution_result['success'],
                'semantic_command': semantic_command,
                'spatial_info': spatial_info,
                'task_decomposition': primitive_tasks,
                'execution_plan': refined_plan,
                'execution_result': execution_result,
                'command_text': command_text
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'command_text': command_text
            }

    def integrate_with_modules(self, module_systems: Dict):
        """Integrate with systems from previous modules"""
        # Module 1: ROS 2 integration
        self.ros_interface = module_systems.get('ros_interface')

        # Module 2: Simulation integration
        self.simulation_interface = module_systems.get('simulation_interface')

        # Module 3: Perception and navigation
        self.perception_system = module_systems.get('perception_system')
        self.navigation_system = module_systems.get('navigation_system')

        # Update LLM planner with proper API key
        if 'openai_api_key' in module_systems:
            self.llm_planner = LLMCognitivePlanner(
                api_key=module_systems['openai_api_key']
            )
```

## Best Practices and Considerations

### Safety and Robustness

When implementing cognitive planning systems, several best practices ensure safety and robustness:

1. **Validation**: Always validate plans before execution
2. **Monitoring**: Continuously monitor plan execution
3. **Fallbacks**: Provide safe fallback behaviors
4. **Error Handling**: Implement comprehensive error handling
5. **Human Oversight**: Include manual override capabilities

### Performance Optimization

- **Caching**: Cache frequently used plans and computations
- **Parallel Processing**: Execute independent tasks in parallel
- **Early Termination**: Stop planning when sufficient solution found
- **Resource Management**: Monitor and manage computational resources

## Summary

Cognitive planning represents the sophisticated reasoning layer that transforms natural language commands into executable robotic actions. The process involves semantic understanding, spatial reasoning, task decomposition, and action planning, all integrated with real-time execution monitoring and adaptation. By combining symbolic planning approaches with large language model enhancement, robots can understand and execute complex, natural language commands while adapting to dynamic environments. The integration of these planning capabilities with the perception, navigation, and control systems developed in previous modules creates a comprehensive cognitive architecture for intelligent robotic systems. In the next lesson, we'll explore the complete capstone project: The Autonomous Humanoid, which integrates all these cognitive planning capabilities into a functioning system.