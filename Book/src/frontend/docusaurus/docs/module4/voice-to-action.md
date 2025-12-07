---
sidebar_position: 2
---

# Voice-to-Action: Speech Recognition and Command Interpretation

## Introduction to Voice-to-Action Systems

Voice-to-Action systems represent a crucial interface between human natural language and robotic action execution. These systems enable robots to receive voice commands, process them through speech recognition and natural language understanding, and execute appropriate physical actions. This lesson focuses on implementing such systems using OpenAI Whisper for speech recognition and integrating them with robotic control systems.

## Speech Recognition Fundamentals

### Automatic Speech Recognition (ASR)
Automatic Speech Recognition is the technology that converts spoken language into text. Modern ASR systems use deep learning models trained on vast amounts of audio data to achieve high accuracy across different accents, languages, and acoustic conditions.

### Key Challenges in Robotics Context
- **Real-time Processing**: Low-latency response for interactive applications
- **Noise Robustness**: Operation in noisy robotic environments
- **Vocabulary Constraints**: Limited command vocabulary for specific tasks
- **Acoustic Conditions**: Reverberation and distance from speakers

## OpenAI Whisper Implementation

### Whisper Architecture
OpenAI Whisper is a robust automatic speech recognition system trained on 680,000 hours of multilingual and multitask supervised data. It excels at:
- **Multilingual Support**: Understanding multiple languages
- **Robustness**: Handling various acoustic conditions
- **Accuracy**: High transcription quality
- **Real-time Capabilities**: Efficient inference

### Installation and Setup
```bash
# Install Whisper
pip install openai-whisper

# Install additional dependencies for audio processing
pip install pyaudio soundfile librosa
```

### Basic Whisper Implementation
```python
import whisper
import torch
import pyaudio
import wave
import numpy as np
import threading
import queue
import time

class WhisperSpeechRecognizer:
    def __init__(self, model_size="base", device="cuda" if torch.cuda.is_available() else "cpu"):
        """
        Initialize Whisper speech recognizer
        model_size options: "tiny", "base", "small", "medium", "large"
        """
        self.model = whisper.load_model(model_size).to(device)
        self.device = device
        self.audio_queue = queue.Queue()

        # Audio configuration
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000
        self.chunk = 1024
        self.record_seconds = 5

        # Initialize PyAudio
        self.audio = pyaudio.PyAudio()

    def record_audio(self, filename="temp_audio.wav"):
        """Record audio from microphone"""
        stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )

        print("Recording...")
        frames = []

        for i in range(0, int(self.rate / self.chunk * self.record_seconds)):
            data = stream.read(self.chunk)
            frames.append(data)

        print("Finished recording")

        stream.stop_stream()
        stream.close()

        # Save audio to file
        wf = wave.open(filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(self.audio.get_sample_size(self.format))
        wf.setframerate(self.rate)
        wf.writeframes(b''.join(frames))
        wf.close()

        return filename

    def transcribe_audio(self, audio_file):
        """Transcribe audio file using Whisper"""
        result = self.model.transcribe(audio_file)
        return result["text"]

    def transcribe_audio_bytes(self, audio_data):
        """Transcribe audio data directly"""
        # Convert audio data to numpy array if needed
        if isinstance(audio_data, bytes):
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        else:
            audio_array = audio_data

        # Transcribe
        result = self.model.transcribe(audio_array)
        return result["text"]

    def continuous_recognition(self, callback_function, timeout=10):
        """Continuous speech recognition with callback"""
        def audio_thread():
            start_time = time.time()

            while time.time() - start_time < timeout:
                # Record audio
                temp_file = "temp_recording.wav"
                self.record_audio(temp_file)

                # Transcribe
                transcription = self.transcribe_audio(temp_file)

                # Call callback with transcription
                if transcription.strip():
                    callback_function(transcription)

                # Clean up
                import os
                if os.path.exists(temp_file):
                    os.remove(temp_file)

        # Start recognition in separate thread
        thread = threading.Thread(target=audio_thread)
        thread.daemon = True
        thread.start()

        return thread
```

## Real-time Voice Command Processing

### Streaming Audio Processing
```python
import pyaudio
import numpy as np
import threading
import queue
import time

class StreamingVoiceProcessor:
    def __init__(self, whisper_model, vad_threshold=0.01, silence_duration=2.0):
        self.whisper_model = whisper_model
        self.vad_threshold = vad_threshold  # Voice activity detection threshold
        self.silence_duration = silence_duration  # Duration to consider as end of speech
        self.audio_queue = queue.Queue()

        # Audio configuration
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000
        self.chunk = 1024

        self.audio = pyaudio.PyAudio()
        self.is_listening = False
        self.listening_thread = None

    def start_listening(self, callback):
        """Start continuous listening with voice activity detection"""
        self.is_listening = True
        self.listening_thread = threading.Thread(
            target=self._listening_loop,
            args=(callback,)
        )
        self.listening_thread.daemon = True
        self.listening_thread.start()

    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        if self.listening_thread:
            self.listening_thread.join()

    def _listening_loop(self, callback):
        """Main listening loop with voice activity detection"""
        stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )

        audio_buffer = []
        silence_frames = 0
        min_silence_frames = int(self.silence_duration * self.rate / self.chunk)

        while self.is_listening:
            # Read audio data
            data = stream.read(self.chunk)
            audio_array = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0

            # Calculate energy for voice activity detection
            energy = np.mean(np.abs(audio_array))

            if energy > self.vad_threshold:
                # Voice detected, add to buffer
                audio_buffer.extend(audio_array)
                silence_frames = 0
            else:
                # Silence detected
                if len(audio_buffer) > 0:
                    silence_frames += 1

                    if silence_frames >= min_silence_frames:
                        # Process accumulated audio
                        if len(audio_buffer) > self.rate:  # At least 1 second of audio
                            self._process_audio_buffer(audio_buffer, callback)
                        audio_buffer = []
                        silence_frames = 0

        stream.stop_stream()
        stream.close()

    def _process_audio_buffer(self, audio_buffer, callback):
        """Process accumulated audio buffer through Whisper"""
        # Convert to appropriate format for Whisper
        audio_data = np.array(audio_buffer, dtype=np.float32)

        # Transcribe the audio
        try:
            result = self.whisper_model.transcribe(audio_data)
            transcription = result["text"].strip()

            if transcription:  # Only call callback if there's text
                callback(transcription)
        except Exception as e:
            print(f"Error in transcription: {e}")
```

## Voice Command Interpretation

### Command Parser
```python
import re
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Command:
    """Represents a parsed voice command"""
    action: str
    target: Optional[str] = None
    location: Optional[str] = None
    parameters: dict = None

class VoiceCommandInterpreter:
    def __init__(self):
        self.action_keywords = {
            'move': ['go to', 'move to', 'navigate to', 'walk to', 'go', 'move', 'navigate', 'walk'],
            'pick': ['pick up', 'grasp', 'take', 'grab', 'lift', 'get'],
            'place': ['place', 'put', 'set', 'drop', 'release'],
            'clean': ['clean', 'clear', 'tidy', 'organize'],
            'follow': ['follow', 'accompany', 'go with'],
            'stop': ['stop', 'halt', 'pause', 'wait'],
            'come': ['come', 'come here', 'approach', 'move here']
        }

        self.location_keywords = ['near', 'by', 'next to', 'beside', 'in front of', 'behind', 'left of', 'right of']
        self.object_keywords = ['the', 'a', 'an', 'my', 'your']  # Common object determiners

    def parse_command(self, text: str) -> Optional[Command]:
        """Parse voice command text into structured command"""
        text = text.lower().strip()

        # Find action
        action = self._extract_action(text)
        if not action:
            return None

        # Extract target object
        target = self._extract_target(text, action)

        # Extract location
        location = self._extract_location(text)

        # Extract parameters
        parameters = self._extract_parameters(text)

        return Command(
            action=action,
            target=target,
            location=location,
            parameters=parameters
        )

    def _extract_action(self, text: str) -> Optional[str]:
        """Extract the primary action from text"""
        for action, keywords in self.action_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return action
        return None

    def _extract_target(self, text: str, action: str) -> Optional[str]:
        """Extract the target object based on context"""
        # Common patterns for target extraction
        patterns = [
            r'pick up (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)',
            r'grasp (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)',
            r'take (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)',
            r'clean (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)',
            r'go to (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)',
            r'move to (?:the |a |an )*(.+?)(?:\s+and|\s+then|\s+from|\s+on|\s+at|$)'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                target = match.group(1).strip()
                # Remove trailing prepositions
                target = re.sub(r'\s+(?:on|at|in|to)$', '', target)
                return target

        return None

    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location information"""
        for loc_keyword in self.location_keywords:
            if loc_keyword in text:
                # Extract everything after location keyword
                start_idx = text.find(loc_keyword)
                location_part = text[start_idx + len(loc_keyword):].strip()

                # Extract the specific location
                location = location_part.split()[0] if location_part.split() else None
                return location
        return None

    def _extract_parameters(self, text: str) -> dict:
        """Extract additional parameters"""
        params = {}

        # Extract numerical parameters
        numbers = re.findall(r'\d+', text)
        if numbers:
            params['numbers'] = [int(n) for n in numbers]

        # Extract time-related information
        if 'minute' in text or 'second' in text:
            params['time_sensitive'] = True

        # Extract urgency indicators
        if any(word in text for word in ['quickly', 'fast', 'hurry', 'urgent']):
            params['urgent'] = True

        return params
```

## Integration with Robotic Systems

### ROS 2 Integration
```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import Image
from builtin_interfaces.msg import Time

class VoiceCommandRobot(Node):
    def __init__(self):
        super().__init__('voice_command_robot')

        # Publishers
        self.command_publisher = self.create_publisher(String, 'voice_commands', 10)
        self.goal_publisher = self.create_publisher(PoseStamped, 'goal_pose', 10)

        # Subscribers
        self.voice_subscriber = self.create_subscription(
            String, 'transcribed_text', self.voice_callback, 10
        )

        # Initialize Whisper and command interpreter
        self.whisper_recognizer = WhisperSpeechRecognizer()
        self.command_interpreter = VoiceCommandInterpreter()

        # Robot state
        self.current_pose = None
        self.is_executing = False

    def voice_callback(self, msg):
        """Handle incoming voice commands"""
        if self.is_executing:
            self.get_logger().info("Robot is busy, ignoring command")
            return

        command_text = msg.data
        self.get_logger().info(f"Received command: {command_text}")

        # Parse the command
        command = self.command_interpreter.parse_command(command_text)
        if command:
            self.execute_command(command)
        else:
            self.get_logger().warn(f"Could not parse command: {command_text}")

    def execute_command(self, command):
        """Execute parsed command on robot"""
        self.is_executing = True
        self.get_logger().info(f"Executing command: {command.action}")

        try:
            if command.action == 'move':
                self.execute_move_command(command)
            elif command.action == 'pick':
                self.execute_pick_command(command)
            elif command.action == 'place':
                self.execute_place_command(command)
            elif command.action == 'clean':
                self.execute_clean_command(command)
            elif command.action == 'stop':
                self.execute_stop_command(command)
            else:
                self.get_logger().warn(f"Unknown action: {command.action}")

        except Exception as e:
            self.get_logger().error(f"Error executing command: {e}")
        finally:
            self.is_executing = False

    def execute_move_command(self, command):
        """Execute move command"""
        # Determine target location based on command
        if command.location:
            target_pose = self.get_location_pose(command.location)
        elif command.target:
            target_pose = self.get_object_pose(command.target)
        else:
            self.get_logger().warn("No location or target specified for move command")
            return

        if target_pose:
            self.goal_publisher.publish(target_pose)
            self.get_logger().info(f"Moving to {target_pose}")

    def execute_pick_command(self, command):
        """Execute pick command"""
        if command.target:
            object_pose = self.get_object_pose(command.target)
            if object_pose:
                # Execute pick action
                self.execute_pick_action(object_pose, command.target)
            else:
                self.get_logger().warn(f"Could not find {command.target}")
        else:
            self.get_logger().warn("No object specified for pick command")

    def get_location_pose(self, location_name):
        """Get pose for named location"""
        # This would typically query a map or location database
        locations = {
            'kitchen': PoseStamped(),
            'living room': PoseStamped(),
            'bedroom': PoseStamped(),
            'office': PoseStamped()
        }

        if location_name in locations:
            return locations[location_name]
        return None

    def get_object_pose(self, object_name):
        """Get pose for named object using perception system"""
        # This would typically use computer vision to locate objects
        # For now, return a placeholder
        return PoseStamped()
```

## Advanced Voice Processing

### Context-Aware Command Processing
```python
class ContextAwareCommandProcessor:
    def __init__(self):
        self.context = {
            'current_location': None,
            'visible_objects': [],
            'recent_actions': [],
            'user_preferences': {}
        }
        self.command_interpreter = VoiceCommandInterpreter()

    def process_command_with_context(self, command_text, robot_state):
        """Process command considering current context"""
        # Update context with current state
        self._update_context(robot_state)

        # Parse command
        command = self.command_interpreter.parse_command(command_text)
        if not command:
            return None

        # Resolve ambiguities using context
        resolved_command = self._resolve_with_context(command)

        return resolved_command

    def _update_context(self, robot_state):
        """Update context with current robot state"""
        self.context['current_location'] = robot_state.get('location')
        self.context['visible_objects'] = robot_state.get('visible_objects', [])
        self.context['battery_level'] = robot_state.get('battery_level')

    def _resolve_with_context(self, command):
        """Resolve command ambiguities using context"""
        resolved = command

        # If no location specified but context has current location
        if not resolved.location and self.context['current_location']:
            resolved.location = self.context['current_location']

        # If target is ambiguous, use context to disambiguate
        if resolved.target and self.context['visible_objects']:
            resolved.target = self._disambiguate_target(resolved.target)

        # Add context-based parameters
        if self.context['battery_level'] < 0.2:
            if not resolved.parameters:
                resolved.parameters = {}
            resolved.parameters['energy_conserving'] = True

        return resolved

    def _disambiguate_target(self, target):
        """Disambiguate target object using visible objects"""
        visible_objects = self.context['visible_objects']

        # Simple matching - in practice, this would use more sophisticated NLP
        for obj in visible_objects:
            if target.lower() in obj.lower() or obj.lower() in target.lower():
                return obj

        return target  # Return original if no match found
```

## Voice Command Validation

### Command Validation System
```python
class VoiceCommandValidator:
    def __init__(self):
        self.robot_capabilities = {
            'navigation': True,
            'manipulation': True,
            'grasping_range': 1.0,  # meters
            'max_load': 2.0,  # kg
            'safe_operations': ['move', 'pick', 'place', 'stop']
        }

    def validate_command(self, command, robot_state):
        """Validate command against robot capabilities and safety constraints"""
        errors = []

        # Check if action is supported
        if command.action not in self.robot_capabilities['safe_operations']:
            errors.append(f"Action '{command.action}' not supported")

        # Check navigation constraints
        if command.action in ['move', 'go', 'navigate']:
            if not self._is_navigation_safe(command, robot_state):
                errors.append("Navigation to specified location is not safe")

        # Check manipulation constraints
        if command.action in ['pick', 'grasp', 'take']:
            if not self._is_manipulation_safe(command, robot_state):
                errors.append("Manipulation not safe or possible")

        # Check load constraints
        if command.action in ['pick', 'grasp'] and command.target:
            if not self._is_load_acceptable(command.target):
                errors.append("Object too heavy to grasp safely")

        return len(errors) == 0, errors

    def _is_navigation_safe(self, command, robot_state):
        """Check if navigation is safe"""
        # Check if target location is accessible
        # Check for obstacles
        # Check if within operational area
        return True  # Placeholder - implement actual checks

    def _is_manipulation_safe(self, command, robot_state):
        """Check if manipulation is safe"""
        # Check if object is within grasping range
        # Check if robot has manipulation capabilities
        # Check if object is graspable
        return True  # Placeholder - implement actual checks

    def _is_load_acceptable(self, target_object):
        """Check if object load is acceptable"""
        # This would typically query object database for weight
        # For now, assume all objects are within weight limit
        return True
```

## Performance Optimization

### Efficient Voice Processing Pipeline
```python
import asyncio
import concurrent.futures
from typing import Callable

class OptimizedVoiceProcessor:
    def __init__(self, model_size="base"):
        self.whisper_model = whisper.load_model(model_size)
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)
        self.command_queue = asyncio.Queue()

    async def process_voice_pipeline(self, audio_data: bytes) -> Optional[Command]:
        """Optimized pipeline for voice processing"""
        try:
            # Step 1: Transcribe audio (in thread pool for CPU-intensive work)
            transcription_task = self.executor.submit(
                self._transcribe_audio, audio_data
            )

            # Step 2: Parse command while transcription is ongoing
            transcription = await asyncio.get_event_loop().run_in_executor(
                None, transcription_task.result
            )

            if not transcription.strip():
                return None

            # Step 3: Interpret command
            command = self._interpret_command(transcription)

            # Step 4: Validate command
            is_valid, errors = self._validate_command(command)

            if not is_valid:
                self._handle_invalid_command(errors)
                return None

            return command

        except Exception as e:
            self._handle_processing_error(e)
            return None

    def _transcribe_audio(self, audio_data):
        """CPU-intensive transcription in separate thread"""
        audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        result = self.whisper_model.transcribe(audio_array)
        return result["text"]

    def _interpret_command(self, text: str) -> Command:
        """Interpret transcribed text"""
        interpreter = VoiceCommandInterpreter()
        return interpreter.parse_command(text)

    def _validate_command(self, command: Command) -> tuple[bool, list]:
        """Validate command safety and feasibility"""
        validator = VoiceCommandValidator()
        return validator.validate_command(command, {})
```

## Error Handling and Robustness

### Robust Voice Command System
```python
import logging
from enum import Enum

class RecognitionState(Enum):
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    ERROR = "error"

class RobustVoiceCommandSystem:
    def __init__(self):
        self.state = RecognitionState.IDLE
        self.error_count = 0
        self.max_errors = 5
        self.error_recovery_timeout = 30  # seconds

        # Initialize components
        self.whisper_model = whisper.load_model("base")
        self.command_interpreter = VoiceCommandInterpreter()
        self.command_validator = VoiceCommandValidator()

        # Setup logging
        self.logger = logging.getLogger(__name__)

    def handle_voice_input(self, audio_data):
        """Main entry point for voice input with error handling"""
        try:
            self.state = RecognitionState.PROCESSING

            # Transcribe audio
            transcription = self._safe_transcribe(audio_data)
            if not transcription:
                raise ValueError("Could not transcribe audio")

            self.logger.info(f"Transcription: {transcription}")

            # Interpret command
            command = self.command_interpreter.parse_command(transcription)
            if not command:
                raise ValueError(f"Could not interpret command: {transcription}")

            # Validate command
            is_valid, errors = self.command_validator.validate_command(command, {})
            if not is_valid:
                raise ValueError(f"Invalid command: {errors}")

            # Reset error counter on success
            self.error_count = 0

            return command

        except Exception as e:
            self._handle_error(e)
            return None
        finally:
            self.state = RecognitionState.IDLE

    def _safe_transcribe(self, audio_data):
        """Transcribe with error handling and fallbacks"""
        try:
            # Primary transcription
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            result = self.whisper_model.transcribe(audio_array)
            return result["text"]
        except Exception as e:
            self.logger.error(f"Primary transcription failed: {e}")

            # Try with different parameters
            try:
                result = self.whisper_model.transcribe(
                    audio_array,
                    fp16=False  # Fallback to full precision
                )
                return result["text"]
            except Exception as e2:
                self.logger.error(f"Transcription completely failed: {e2}")
                return None

    def _handle_error(self, error):
        """Handle processing errors"""
        self.error_count += 1
        self.logger.error(f"Voice processing error {self.error_count}: {error}")

        if self.error_count >= self.max_errors:
            self.logger.critical("Too many errors, system entering safe mode")
            self._enter_safe_mode()

    def _enter_safe_mode(self):
        """Enter safe mode when too many errors occur"""
        self.state = RecognitionState.ERROR
        # Implement safe mode logic (stop robot, wait for reset, etc.)
        self.logger.info("System in safe mode, waiting for manual reset")
```

## Summary

Voice-to-Action systems form the foundation for natural human-robot interaction, enabling robots to understand and respond to spoken commands. The implementation involves several critical components: robust speech recognition using OpenAI Whisper, intelligent command interpretation that understands context and intent, and safe integration with robotic systems. Key considerations include real-time processing requirements, noise robustness, command validation, and error handling. The streaming audio processing capabilities enable continuous interaction, while context-aware interpretation allows robots to understand commands in relation to their current state and environment. In the next lesson, we'll explore cognitive planning systems that translate these voice commands into sequences of robotic actions.