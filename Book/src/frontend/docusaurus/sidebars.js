// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
      items: [
        'module1/intro',
        'module1/ros2-nodes-topics-services',
        'module1/bridging-python-agents-ros',
        'module1/urdf-humanoids',
        'module1/module1-summary'
      ],
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin (Gazebo & Unity)',
      items: [
        'module2/intro',
        'module2/physics-simulation-gazebo',
        'module2/high-fidelity-rendering-unity',
        'module2/sensor-simulation',
        'module2/module2-summary'
      ],
    },
    {
      type: 'category',
      label: 'Module 3: The AI-Robot Brain (NVIDIA Isaac™)',
      items: [
        'module3/intro',
        'module3/nvidia-isaac-sim',
        'module3/isaac-ros-vslam',
        'module3/nav2-path-planning',
        'module3/module3-summary'
      ],
    },
    {
      type: 'category',
      label: 'Module 4: Vision-Language-Action (VLA)',
      items: [
        'module4/intro',
        'module4/chapter1-introduction-to-vision-language-action-systems',
        'module4/chapter2-voice-command-processing-with-openai-whisper',
        'module4/chapter3-cognitive-planning-for-task-decomposition',
        'module4/chapter4-autonomous-humanoid-capstone-project',
        'module4/module4-summary'
      ],
    },
    {
      type: 'category',
      label: 'Appendices',
      items: [
        'glossary',
        'references'
      ],
    }
  ],
};

module.exports = sidebars;