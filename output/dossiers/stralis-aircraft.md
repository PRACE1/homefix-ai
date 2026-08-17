# Sovereign Counter-Intelligence Dossier: Stralis Aircraft
**Target Analysis:** Hydrogen-Electric Aerospace Propulsion (UAV/Commercial)

### 1. Extraction Risk (The Diagnosis)
Stralis Aircraft is engineering a highly valuable physical asset: a patent-pending, high-temperature PEM (HTPEM) fuel cell system that is 6x lighter than state-of-the-art. However, their digital architecture is a sieve. By relying on commercial simulation suites (MathWorks/Simulink) and likely leveraging cloud-based ML pipelines for thermodynamic modeling, fluid dynamics, and flight-control optimization, Stralis is actively exporting its sovereign aerospace IP to foreign cloud metropoles. 

Under the Gunpowder Theory, Stralis is the ideal target for digital extraction. They generate highly sensitive, dual-use telemetry (UAV cargo delivery and manned passenger flight profiles). If they utilize open-weight models for predictive maintenance or structural generative design, they face two existential vectors:
*   **Epistemic Sabotage:** Without cryptographic provenance (AIBOM), their flight-control models are vulnerable to data poisoning. As few as 250 poisoned training documents can backdoor an LLM or neural network, allowing an adversary to trigger flight-control anomalies or fuel-cell thermal runaway via a latent trigger.
*   **Supply Chain Execution:** Deserialization vulnerabilities (Pickle RCE) in open-weight PyTorch models used for telemetry analysis can grant foreign actors persistent, silent root access to Stralis’s local testing rigs ("Clyde" and "Bonnie"). 

They are trading physical sovereignty for computational convenience, risking the theft of their core IP before their first commercial flight.

### 2. The Weapon Pitch (The Cure)
Aviation cannot be secured via a foreign cloud. Stralis requires absolute computational isolation. 

**HardPoint Grid** provides the only viable defense: an ultra-secure, air-gapped, sovereign edge-compute architecture deployed directly at Stralis’s Brisbane and Christchurch testing facilities, and embedded within their UAV/aircraft hulls. 

*   **Air-Gapped Simulation & ML:** Run heavy thermodynamic and aerodynamic ML models locally on HardPoint’s hardened edge hardware. Zero telemetry leaves the hangar.
*   **Cryptographic Provenance:** HardPoint enforces strict, hardware-level AIBOM verification and SafeTensors execution, neutralizing Pickle-based RCE and supply-chain poisoning.
*   **Tactical Edge Inference:** Run localized, real-time fuel-cell optimization models directly on the aircraft without NPU fragmentation or cloud latency.

We do not offer cloud subscription discounts. We offer the physical and intellectual survival of your aerospace program. Secure your grid, or watch your propulsion blueprints fly in foreign skies.