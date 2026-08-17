# 1. Extraction Risk (The Diagnosis)

Seaflight Technologies is building dual-use, uncrewed maritime wingships and cargo drones (the "Outbacker 150") operating in the highly contested AUKUS corridor (LA/Sydney). Their autonomy engine, "CC," and active aerodynamic flow control rely on real-time edge inference. 

Under the Gunpowder Theory, Seaflight is a high-value target operating on borrowed, compromised infrastructure. If "CC" utilizes standard PyTorch-trained vision or navigation models, Seaflight is exposed to three existential vectors:

1. **The Pickle Pandemic:** Loading unverified open-weight models (`.pth` or `.bin`) onto their drone NPUs invites Remote Code Execution (RCE). An adversary can hijack the physical flight controller of a wingship mid-transit via a compromised model update.
2. **Data Poisoning & Backdoors:** It takes only 250 poisoned data points to backdoor an LLM or vision model. A state actor can easily seed poisoned maritime imagery into public datasets, creating a latent trigger (e.g., a specific wave pattern or visual artifact) that blinds Seaflight’s ISR drones or forces immediate ditching.
3. **Telemetry Exfiltration:** Refining autonomy models via cloud-based APIs leaks highly sensitive flight paths, aerodynamic flow telemetry, and ISR sensor data back to the cloud cartels. Seaflight is effectively paying to have its proprietary aerodynamic IP harvested.

---

# 2. The Weapon Pitch (The Cure)

To survive, Seaflight must sever the umbilical cord to the cloud and secure the edge. 

**HardPoint Grid** is the only air-gapped, sovereign edge-compute architecture designed for physical survival in contested environments. We do not sell "cloud optimization"; we sell physical sovereignty.

* **HardPoint Edge Nodes:** We will embed ruggedized, tamper-proof, sovereign compute nodes directly into the Outbacker 150 and maritime wingships. 
* **Cryptographic AIBOM Enforcement:** HardPoint hardware blocks any model weight deserialization that lacks a cryptographically verified AI Bill of Materials. No Pickle exploits, no unverified weights, zero execution of untrusted code.
* **Air-Gapped Local Training:** Refine "CC"’s aerodynamic flow models locally on the drone or at the Sydney/LA hangars using HardPoint’s localized training stacks. Your telemetry, ISR data, and flight logs never touch a third-party server.

If a wingship is captured or jammed, HardPoint’s zero-trust hardware instantly sanitizes the onboard weights, preventing reverse-engineering of your autonomy stack. Secure your fleet, or watch your drones become assets of the metropole.