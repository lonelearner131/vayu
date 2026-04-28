import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/database_service.dart';
import '../models/threat.dart';

class AlertSidebar extends StatelessWidget {
  const AlertSidebar({super.key});

  @override
  Widget build(BuildContext context) {
    final threats = context.watch<DatabaseService>().activeThreats;

    return Container(
      width: 350,
      color: const Color(0xFF15171C), // Deep dark background
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.all(20),
            color: const Color(0xFF1E2128),
            child: const Row(
              children: [
                Icon(Icons.warning_amber_rounded, color: Color(0xFF00FFCC)),
                SizedBox(width: 12),
                Text(
                  'ACTIVE ALERTS',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 2,
                    color: Colors.white,
                  ),
                ),
              ],
            ),
          ),
          const Divider(height: 1, color: Color(0xFF262A33)),
          Expanded(
            child: threats.isEmpty
                ? const Center(
                    child: Text(
                      'No Active Threats',
                      style: TextStyle(color: Colors.white54),
                    ),
                  )
                : ListView.builder(
                    itemCount: threats.length,
                    itemBuilder: (context, index) {
                      return _buildThreatCard(threats[index]);
                    },
                  ),
          ),
        ],
      ),
    );
  }

  Widget _buildThreatCard(Threat threat) {
    Color severityColor;
    switch (threat.severity) {
      case 'Critical':
        severityColor = Colors.redAccent;
        break;
      case 'High':
        severityColor = Colors.orangeAccent;
        break;
      case 'Medium':
        severityColor = Colors.amber;
        break;
      default:
        severityColor = const Color(0xFF00FFCC); // Low/Unknown -> Default accent
    }

    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFF1E2128),
        borderRadius: BorderRadius.circular(8),
        border: Border(left: BorderSide(color: severityColor, width: 4)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            crossAxisAlignment: CrossAxisAlignment.start, // Align top in case text wraps
            children: [
              // 🔥 THE FIX: Expanded tells the text to wrap instead of overflowing!
              Expanded(
                child: Text(
                  threat.threatType.toUpperCase(),
                  style: TextStyle(
                    color: severityColor,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 1,
                  ),
                ),
              ),
              const SizedBox(width: 8), // Small buffer between text and badge
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: severityColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(4),
                ),
                child: Text(
                  threat.severity.toUpperCase(),
                  style: TextStyle(
                    color: severityColor,
                    fontSize: 10,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            'Confidence: ${(threat.confidenceScore * 100).toStringAsFixed(1)}%',
            style: const TextStyle(color: Colors.white70, fontSize: 13),
          ),
          const SizedBox(height: 8),
          Text(
            threat.recommendedAction,
            style: const TextStyle(color: Colors.white, fontSize: 14),
          ),
        ],
      ),
    );
  }
}