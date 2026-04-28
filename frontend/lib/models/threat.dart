class Threat {
  final String id;
  final bool threatDetected;
  final String threatType;
  final String severity;
  final double confidenceScore;
  final String recommendedAction;
  
  // Coordinates (future-proofing in case backend adds them, defaulting otherwise)
  final double latitude;
  final double longitude;

  Threat({
    required this.id,
    required this.threatDetected,
    required this.threatType,
    required this.severity,
    required this.confidenceScore,
    required this.recommendedAction,
    this.latitude = 20.5937,
    this.longitude = 78.9629,
  });

  factory Threat.fromJson(String id, Map<dynamic, dynamic> json) {
    // Basic jitter to avoid complete overlaps if coordinates aren't provided by the AI
    final double defaultLat = 20.5937 + (id.hashCode % 10) * 0.5;
    final double defaultLng = 78.9629 + (id.hashCode % 10) * 0.5;

    return Threat(
      id: id,
      // 🔥 FIX: Updated to match Gemini's exact camelCase keys in Firebase!
      threatDetected: json['threatDetected'] ?? false,
      threatType: json['threatType'] ?? 'Unknown',
      severity: json['severity'] ?? 'Low',
      confidenceScore: (json['confidenceScore'] ?? 0.0).toDouble(),
      recommendedAction: json['recommendedAction'] ?? '',
      // latitude and longitude are already correct!
      latitude: json['latitude']?.toDouble() ?? defaultLat,
      longitude: json['longitude']?.toDouble() ?? defaultLng,
    );
  }
}