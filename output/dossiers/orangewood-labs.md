# 1. Extraction Risk (The Diagnosis)

Orangewood Labs is attempting to "democratize" industrial robotics via "RoboGPT" across high-value physical vectors: visual inspection, powder coating, and precision bin picking. By deploying LLM-driven robotics, they have introduced a catastrophic vulnerability: the convergence of physical kinetic force with cloud-dependent intelligence. 

If "RoboGPT" relies on cloud-based APIs (OpenAI, Anthropic), Orangewood is actively exfiltrating proprietary factory layouts, real-time visual inspection telemetry, and industrial process IP back to the metropole's cloud servers. They are paying to have their clients' operational secrets harvested.

Worse, if they utilize open-weight models to run at the edge, they are blind to the supply chain. A single malicious Python Pickle payload embedded in their model weights—a vector infecting 95% of Hugging Face models—grants remote code execution (RCE) directly to the robot's physical controller. Furthermore, with just 250 poisoned documents, an adversary can backdoor "RoboGPT," turning a heavy spray-painting or bin-picking arm into a kinetic weapon or a bricked asset. Orangewood has traded physical sovereignty for cheap, unverified "open" weights.

# 2. The Weapon Pitch (The Cure)

Orangewood Labs does not need "democratization"; they need physical containment. 

HardPoint Grid provides the only viable cure: an ultra-secure, air-gapped, sovereign edge-compute architecture designed specifically for kinetic industrial environments. 

Instead of routing "RoboGPT" through vulnerable cloud pipelines or unverified open-source weights, HardPoint Grid localizes the entire compute stack directly on the factory floor. We deliver ruggedized, tamper-proof edge hardware running cryptographically verified, zero-trust local LLMs. 

Our architecture:
* **Eliminates the cloud telemetry leak** by keeping all visual inspection and spatial data on-premise.
* **Neutralizes Pickle-based RCE vectors** through hardware-level sandboxing and cryptographic AIBOM verification.
* **Secures the NPU compiler toolchain**, preventing foreign hardware lock-in or firmware-level sabotage.

We do not offer marginal cost savings. We offer the survival of the physical assembly line. With HardPoint Grid, Orangewood Labs can guarantee their enterprise clients absolute physical sovereignty: robots that execute commands, protect proprietary telemetry, and cannot be weaponized by a remote adversary.