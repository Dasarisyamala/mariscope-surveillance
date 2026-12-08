# Limitations

- SAR detections can include false positives near shore and in cluttered scenes.
- AIS coverage and quality vary by region, vessel, receiver, and source.
- SAR and AIS timestamps rarely coincide; projection and tolerance choices affect matches.
- Automated training labels may not represent ground truth.
- Results from one region, scene, or model version do not generalise automatically.
- Risk (priority) scores are review prioritisation aids, not findings about activity.
- Free AIS feeds can have receiver, network, rate, and regional coverage gaps.
- Live positions are retained in process memory until a persistent indexed store
  is introduced; restarting the backend clears the live track window.
